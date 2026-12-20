"""Finite review model of IVX-INF §4.2. Run with Python 3.10+ and no dependencies."""
from dataclasses import dataclass, replace
from itertools import permutations
import json
from pathlib import Path
import re
from random import Random
import unittest


def examples():
    design = Path(__file__).resolve().parents[2] / "design/IVX-INF"
    doc = (design / "IVX_Native_Infotainment_Architecture_v0.1.md").read_text()
    return [json.loads(body) for body in re.findall(r"```json\n(.*?)\n```", doc, re.S)]


@dataclass(frozen=True)
class Tune:
    request: str
    epoch: int
    session: int
    revision: int
    hz: int
    deadline: int
    profile: str = "profile-a"


@dataclass(frozen=True)
class ProviderLoss:
    epoch: int
    session: int


@dataclass(frozen=True)
class Timer:
    operation: Tune
    generation: int


@dataclass(frozen=True)
class Snapshot:
    epoch: int
    session: int
    profile: str
    revision: int
    hz: int
    observed: int
    valid_until: int


def on_channel(hz):
    # Synthetic plan for the example only.
    return 87_900_000 <= hz <= 107_900_000 and (hz - 87_900_000) % 200_000 == 0


card, action = examples()
tune = Tune(action["requestId"], action["serviceEpoch"], action["providerSession"],
            action["expectedStateRevision"], action["arguments"]["frequencyHz"],
            action["deadlineMonotonicNs"])


class Radio:
    """One trusted caller, one profile, one target and one in-flight request."""

    def __init__(self, epoch=4, session=7, profile="profile-a"):
        self.epoch = epoch
        self.session = session
        self.profile = profile
        self.timer = None
        self.generation = 0
        self.revision = 29
        self.hz = 100_900_000
        self.now = 0
        self.observation_floor = 0
        self.history = {}
        self.pending = None
        self.dispatched = 0

    def submit(self, op, allowed=True):
        if not allowed:
            return "DENIED"
        if self.session is None or (op.epoch, op.session, op.profile) != (
                self.epoch, self.session, self.profile):
            return "STALE"
        if op.request in self.history:
            prior, status = self.history[op.request]
            return status if prior == op else "CONFLICT"
        if self.now >= op.deadline:
            return "TIMED_OUT"
        if op.revision != self.revision:
            return "STALE"
        if self.pending:
            return "BUSY"
        if self.hz is None:
            return "UNAVAILABLE"
        if not on_channel(op.hz):
            return "INVALID"
        self.pending = op
        self.generation += 1
        self.timer = Timer(op, self.generation)
        self.dispatched += 1
        self.history[op.request] = (op, "DISPATCHED")
        return "DISPATCHED"

    def _finish(self, status):
        op = self.pending
        self.history[op.request] = (op, status)
        self.pending = self.timer = None

    def lose_provider(self, loss):
        if self.session is None or loss != ProviderLoss(self.epoch, self.session):
            return
        self.session = self.hz = None
        if self.pending is not None:
            self._finish("UNCONFIRMED")

    def expire(self, timer):
        if (self.pending is None or self.timer != timer
                or timer.operation != self.pending):
            return
        self.now = timer.operation.deadline
        self.observation_floor = self.now
        self.hz = None  # The old station may no longer be tuned.
        self._finish("UNCONFIRMED")

    def refresh(self, sample):
        """Install an independently verified snapshot after uncertainty."""
        if self.session is None or self.pending is not None:
            return False
        if (sample.epoch, sample.session, sample.profile) != (
                self.epoch, self.session, self.profile):
            return False
        if (sample.revision <= self.revision or not on_channel(sample.hz)
                or not self.observation_floor <= sample.observed <= self.now < sample.valid_until):
            return False
        self.observation_floor = sample.observed
        self.revision, self.hz = sample.revision, sample.hz
        return True

    def event(self, kind, op=tune):
        current = self.pending
        if current is None or op != current:
            return
        if kind == "ack":
            self.history[op.request] = (op, "ACKNOWLEDGED")
            return
        if kind == "rejected":
            status = "REJECTED"
        elif kind == "applied":
            # The fixture supplies checked configuration and fresh sample evidence.
            self.hz = current.hz
            self.revision += 1
            status = "CONFIRMED"
        else:
            raise ValueError(kind)
        self._finish(status)


class PresetChoice:
    """One applied presentation and a service-owned preset list fixture."""

    def __init__(self):
        self.scope = ("profile-a", card["activityId"], "view-3", 7, 12)
        self.rows = list(card["options"])
        self.presets = {"p1": 100_900_000, "p2": 101_100_000}
        self.consumed = False
        self.dismissed = False

    def select(self, option_id, scope, radio, allowed=True):
        if self.consumed or self.dismissed or scope != self.scope:
            return "STALE"
        if option_id not in self.presets or option_id not in {o["id"] for o in self.rows}:
            return "INVALID"
        status = radio.submit(replace(tune, hz=self.presets[option_id]), allowed)
        if status in {"DISPATCHED", "ACKNOWLEDGED", "CONFIRMED", "UNCONFIRMED", "REJECTED"}:
            # Even a terminal record for this exact ID proves prior admission.
            self.consumed = True
        elif status != "BUSY":
            self.dismissed = True
        return status


class Contract(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(card["kind"], "choice")
        self.assertEqual([o["id"] for o in card["options"]], ["p1", "p2"])
        self.assertEqual((action["capability"], action["target"]), ("radio.tune", "fm0"))
        r = Radio()
        self.assertEqual(r.submit(tune), "DISPATCHED")
        r.event("ack")
        self.assertEqual((r.hz, r.revision), (100_900_000, 29))
        r.event("applied")
        self.assertEqual((r.hz, r.revision), (101_100_000, 30))
        self.assertEqual(r.submit(tune), "CONFIRMED")
        self.assertEqual(r.dispatched, 1)

    def test_choice(self):
        r = Radio()
        choice = PresetChoice()
        selected = choice.rows[1]["id"]
        choice.rows.reverse()
        self.assertEqual(choice.select("unknown", choice.scope, r), "INVALID")
        for index in range(len(choice.scope)):
            changed = list(choice.scope)
            changed[index] = None
            self.assertEqual(choice.select(selected, tuple(changed), r), "STALE")
        self.assertEqual(r.dispatched, 0)
        self.assertEqual(choice.select(selected, choice.scope, r), "DISPATCHED")
        self.assertEqual(r.pending, tune)
        self.assertEqual(choice.select(selected, choice.scope, r), "STALE")
        self.assertEqual(r.dispatched, 1)

    def test_guards(self):
        r = Radio()
        self.assertEqual(r.submit(tune, allowed=False), "DENIED")
        for change, expected in [
            (dict(epoch=3), "STALE"), (dict(session=6), "STALE"),
            (dict(revision=28), "STALE"), (dict(deadline=0), "TIMED_OUT"),
            (dict(hz=101_000_000), "INVALID"), (dict(hz=108_100_000), "INVALID")
        ]:
            self.assertEqual(r.submit(replace(tune, **change)), expected)
        self.assertEqual(r.dispatched, 0)
        r.submit(tune)
        self.assertEqual(r.submit(tune), "DISPATCHED")
        self.assertEqual(r.submit(replace(tune, hz=101_300_000)), "CONFLICT")
        self.assertEqual(r.submit(replace(tune, request="other")), "BUSY")
        for change in (dict(session=6), dict(request="other"), dict(hz=101_300_000)):
            r.event("applied", replace(tune, **change))
        self.assertEqual(r.revision, 29)
        r.event("rejected")
        self.assertEqual(r.submit(tune), "REJECTED")
        self.assertEqual(r.dispatched, 1)

    def test_stale_loss_and_timer(self):
        r = Radio()
        r.submit(tune)
        r.lose_provider(ProviderLoss(4, 6))
        r.lose_provider(ProviderLoss(3, 7))
        other = replace(tune, request="other", deadline=tune.deadline + 1)
        r.expire(Timer(other, r.generation))
        r.expire(Timer(tune, r.generation - 1))
        self.assertEqual((r.session, r.hz, r.now), (7, 100_900_000, 0))
        self.assertEqual((r.pending, r.history[tune.request][1]), (tune, "DISPATCHED"))
        r.event("applied")
        r.lose_provider(ProviderLoss(4, 7))
        self.assertIsNone(r.hz)
        self.assertEqual(r.history[tune.request][1], "CONFIRMED")

    def test_late_snapshot(self):
        r = Radio()
        r.submit(tune)
        r.expire(r.timer)
        r.event("applied")
        self.assertIsNone(r.hz)
        sample = Snapshot(4, 7, tune.profile, 30, tune.hz, r.now, r.now + 10)
        for changes in (dict(session=6), dict(epoch=3), dict(profile="profile-b"),
                        dict(revision=29), dict(observed=r.now-1), dict(valid_until=r.now),
                        dict(observed=r.now+1), dict(hz=101_000_000)):
            self.assertFalse(r.refresh(replace(sample, **changes)))
            self.assertIsNone(r.hz)
        r.now += 2  # A still-fresh observation can arrive after sampling.
        self.assertTrue(r.refresh(sample))
        self.assertEqual((r.hz, r.revision), (101_100_000, 30))
        self.assertEqual(r.submit(tune), "UNCONFIRMED")
        self.assertEqual(r.dispatched, 1)
        r.lose_provider(ProviderLoss(4, 7))
        self.assertFalse(r.refresh(replace(sample, revision=31)))

    def test_choice_admission(self):
        r = Radio()
        other = replace(tune, request="other")
        r.submit(other)
        card = PresetChoice()
        self.assertEqual(card.select("p2", card.scope, r), "BUSY")
        self.assertFalse(card.consumed or card.dismissed)
        r.event("rejected", other)
        self.assertEqual(card.select("p2", card.scope, r), "DISPATCHED")
        self.assertTrue(card.consumed)
        for target, permitted, reason in ((Radio(), False, "DENIED"),
                                          (Radio(profile="b"), True, "STALE")):
            card = PresetChoice()
            self.assertEqual(card.select("p2", card.scope, target, permitted), reason)
            self.assertFalse(card.consumed)
            self.assertTrue(card.dismissed)
            self.assertEqual(card.select("p2", card.scope, Radio()), "STALE")
            self.assertEqual(target.dispatched, 0)

    def test_interleaved_generations(self):
        rng = Random(501)
        for epoch, session, profile in ((4, 8, "profile-a"), (5, 7, "profile-b"),
                                        (4, 7, "profile-b")):
            r = Radio(epoch, session, profile)
            op = replace(tune, epoch=epoch, session=session, profile=profile)
            self.assertEqual(r.submit(op), "DISPATCHED")
            events = [(r.expire, Timer(tune, 1)), (r.event, "applied"),
                      (r.lose_provider, ProviderLoss(epoch, session-1)),
                      (r.lose_provider, ProviderLoss(epoch-1, session)),
                      (r.submit, tune)]
            for _ in range(50):
                rng.shuffle(events)
                for callback, value in events:
                    callback(value)
                self.assertEqual((r.pending, r.session, r.now, r.dispatched), (op, session, 0, 1))
            r.event("applied", op)
            self.assertEqual(r.history[op.request][1], "CONFIRMED")

    def test_event_orders(self):
        for order in permutations(("ack", "applied", "expiry", "loss")):
            with self.subTest(order=order):
                r = Radio()
                r.submit(tune)
                timer = r.timer
                for event in order:
                    if event == "loss":
                        r.lose_provider(ProviderLoss(tune.epoch, tune.session))
                    elif event == "expiry":
                        r.expire(timer)
                    else:
                        r.event(event)
                first_terminal = next(e for e in order if e != "ack")
                confirmed = first_terminal == "applied"
                expected = "CONFIRMED" if confirmed else "UNCONFIRMED"
                self.assertEqual(r.history[tune.request][1], expected)
                self.assertEqual(r.revision, 30 if confirmed else 29)
                self.assertIsNone(r.hz)
                self.assertEqual(r.submit(tune), "STALE")
                self.assertEqual(r.dispatched, 1)


if __name__ == "__main__":
    unittest.main()
