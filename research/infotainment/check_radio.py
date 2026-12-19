"""Finite review model of IVX-INF §4.2. Run with Python 3.10+ and no dependencies."""
from dataclasses import dataclass, replace
from itertools import permutations
import json
from pathlib import Path
import re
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


card, action = examples()
tune = Tune(action["requestId"], action["serviceEpoch"], action["providerSession"],
            action["expectedStateRevision"], action["arguments"]["frequencyHz"],
            action["deadlineMonotonicNs"])


class Radio:
    """One trusted caller, one profile, one target and one in-flight request."""

    def __init__(self):
        self.session = 7
        self.revision = 29
        self.hz = 100_900_000
        self.now = 0
        self.history = {}
        self.pending = None
        self.dispatched = 0

    def submit(self, op, allowed=True):
        if not allowed:
            return "DENIED"
        if (op.epoch, op.session) != (4, self.session):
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
        # Synthetic plan for the example only.
        if not 87_900_000 <= op.hz <= 107_900_000 or (op.hz - 87_900_000) % 200_000:
            return "INVALID"
        self.pending = op
        self.dispatched += 1
        self.history[op.request] = (op, "DISPATCHED")
        return "DISPATCHED"

    def event(self, kind, op=tune):
        if kind == "expiry":
            self.now = op.deadline
        if kind == "loss":
            self.session = None
            self.hz = None
        if self.pending is None:
            return
        current = self.pending
        if self.session is None or self.now >= current.deadline:
            status = "UNCONFIRMED"
        elif op != current:
            return
        elif kind == "ack":
            status = "ACKNOWLEDGED"
        elif kind == "rejected":
            status = "REJECTED"
        elif kind == "applied":
            # The fixture supplies checked configuration and fresh sample evidence.
            self.hz = current.hz
            self.revision += 1
            status = "CONFIRMED"
        else:
            raise ValueError(kind)
        self.history[current.request] = (current, status)
        if status != "ACKNOWLEDGED":
            self.pending = None


class PresetChoice:
    """One applied presentation and a service-owned preset list fixture."""

    def __init__(self):
        self.scope = ("profile-a", card["activityId"], "view-3", 7, 12)
        self.rows = list(card["options"])
        self.presets = {"p1": 100_900_000, "p2": 101_100_000}
        self.consumed = False

    def select(self, option_id, scope, radio):
        if self.consumed or scope != self.scope:
            return "STALE"
        if option_id not in self.presets or option_id not in {o["id"] for o in self.rows}:
            return "INVALID"
        self.consumed = True
        return radio.submit(replace(tune, hz=self.presets[option_id]))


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

    def test_event_orders(self):
        for order in permutations(("ack", "applied", "expiry", "loss")):
            with self.subTest(order=order):
                r = Radio()
                r.submit(tune)
                for event in order:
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
