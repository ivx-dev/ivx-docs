"""Small host oracle for selected IVX-API-001 traces, using generated descriptors."""
from itertools import count
from pathlib import Path
import sys
import unittest

from check_contract import messages

pb = messages(Path(sys.argv.pop(1)))
SCOPE = dict(service_epoch=4, provider_session=7, profile_session=2, target=1)
AUTHORITY = dict(**SCOPE, permission_revision=3, catalog_revision=1)
DIAL = dict(control=pb.RIGHT, device_session=5, experience_epoch=18)
NOW = 100
END = 200


def wire(value):
    data = value.SerializeToString()
    if len(data) > 4096:
        raise ValueError("review profile payload exceeds limit")
    return type(value).FromString(data)


def decision(revision=41, mode=pb.FM_STEP, **changes):
    values = dict(**DIAL, **AUTHORITY, activity=3, binding_revision=revision, mode=mode,
                  state_revision=29, valid_until_ns=END)
    values.update(changes)
    return wire(pb.BindingDecision(**values))


def receipt(revision=41, through=10, **changes):
    values = dict(**DIAL, binding_revision=revision, through_sequence=through, reason=pb.OK)
    values.update(changes)
    return wire(pb.FaceReceipt(**values))


def turn(sequence, **changes):
    values = dict(control=pb.RIGHT, device_session=5, sequence=sequence,
                  detents=1, received_ns=NOW)
    values.update(changes)
    return wire(pb.RawTurn(**values))


class Dial:
    """One physical device session. The fake host captures a sequence cut at face apply."""

    def __init__(self, request_ids, **device):
        self.ids = request_ids  # Shared by all devices and modalities of this caller.
        self.device = {**DIAL, **device}
        self.authority = AUTHORITY.copy()
        self.offer = self.active = self.deferred = None
        self.last = self.revision = 0
        self.held = False
        self.nina = 8

    def invalidate(self, **changes):
        # Trusted owner notification, already fenced against obsolete generations.
        self.authority.update(changes)
        self.offer = self.active = self.deferred = None
        self.held = False

    def propose(self, d):
        if (any(getattr(d, k) != v for k, v in self.device.items())
                or any(getattr(d, k) != v for k, v in self.authority.items())
                or d.binding_revision <= self.revision or d.valid_until_ns <= NOW
                or d.mode not in (pb.FM_STEP, pb.MAP_ZOOM)
                or (d.nina_session and d.nina_session != self.nina)):
            return
        self.revision = d.binding_revision
        if self.held:
            self.deferred = d
        else:
            self.offer, self.active = d, None

    def release(self):
        self.held = False
        if self.deferred:
            self.offer, self.active, self.deferred = self.deferred, None, None

    def lose_nina(self):
        self.nina = 0
        if self.deferred and self.deferred.nina_session:
            self.deferred = None
        if self.offer and self.offer.nina_session:
            self.offer = None
        if self.active and self.active.nina_session:
            self.active = None
            self.release()

    def apply(self, ack, now=NOW):
        if (not self.offer or ack.binding_revision != self.offer.binding_revision
                or any(getattr(ack, k) != v for k, v in self.device.items())):
            return
        if ack.reason != pb.OK or ack.through_sequence < self.last or now >= self.offer.valid_until_ns:
            self.offer = None
            return
        self.last = ack.through_sequence
        self.active, self.offer = self.offer, None

    def route(self, event, now=NOW):
        if (event.control != self.device["control"]
                or event.device_session != self.device["device_session"]
                or event.sequence <= self.last):
            return None
        gap = event.sequence != self.last + 1
        self.last = event.sequence
        if self.active is None:
            return None
        d = self.active
        if (gap or not 0 < abs(event.detents) <= 8
                or not 0 < event.received_ns <= now < d.valid_until_ns):
            self.held = False
            self.active = self.deferred = None
            return None
        self.held = True
        common = dict(**self.device, **self.authority,
                      binding_revision=d.binding_revision, sequence=event.sequence,
                      detents=event.detents)
        if d.mode == pb.MAP_ZOOM:
            return wire(pb.ZoomStep(**common, activity=d.activity, valid_until_ns=d.valid_until_ns))
        return wire(pb.TuneStep(**common, request_id=next(self.ids),
                                expected_state_revision=d.state_revision, deadline_ns=d.valid_until_ns))


def request(ids):
    dial = Dial(ids)
    dial.propose(decision())
    dial.apply(receipt())
    return dial.route(turn(11))


def matches(message, expected):
    return all(getattr(message, key) == value for key, value in expected.items())


def snapshot(sequence=70, revision=29, hz=100_900_000, now=NOW, **scope):
    return wire(pb.RadioSnapshot(**{**SCOPE, **scope}, reason=pb.OK, state_revision=revision,
                                 stream_sequence=sequence, frequency_hz=hz,
                                 observed_ns=now, valid_until_ns=now + 100))


class Mirror:
    """One scoped subscription. A gap requires an authoritative snapshot."""

    def __init__(self):
        self.state = None
        self.ready = False
        self.floor = 0

    @property
    def current(self):
        return self.state if self.ready else None

    def suspend(self, now):
        self.ready = False
        self.floor = max(self.floor, now)
        return "refresh"

    def install(self, value, now):
        if (not matches(value, SCOPE) or value.reason != pb.OK
                or not value.state_revision or not value.stream_sequence
                or not self.floor <= value.observed_ns <= now < value.valid_until_ns
                or not on_channel(value.frequency_hz)):
            return False
        old = self.state
        if old and (value.stream_sequence < old.stream_sequence
                    or value.state_revision < old.state_revision
                    or value.observed_ns < old.observed_ns
                    or (value.state_revision == old.state_revision
                        and value.frequency_hz != old.frequency_hz)):
            return False
        self.state, self.ready = wire(value), True
        return True

    def change(self, value, now=NOW):
        if not matches(value, SCOPE):
            return "discard"
        if not self.ready:
            return "refresh"
        old = self.state
        if value.stream_sequence < old.stream_sequence:
            return "discard"
        if value.stream_sequence == old.stream_sequence:
            fields = ("state_revision", "frequency_hz", "observed_ns", "valid_until_ns")
            if all(getattr(old, k) == getattr(value, k) for k in fields):
                return "discard"
            return self.suspend(now)
        if (value.stream_sequence != old.stream_sequence + 1
                or value.base_revision != old.state_revision
                or value.state_revision <= value.base_revision
                or not self.install(pb.RadioSnapshot(
                    **SCOPE, reason=pb.OK, state_revision=value.state_revision,
                    stream_sequence=value.stream_sequence, frequency_hz=value.frequency_hz,
                    observed_ns=value.observed_ns, valid_until_ns=value.valid_until_ns), now)):
            return self.suspend(now)
        return "apply"


def on_channel(hz):
    return 87_900_000 <= hz <= 107_900_000 and (hz - 87_900_000) % 200_000 == 0


class Service:
    """One principal and fixed radio scope. Retained outcomes outlive active work."""

    def __init__(self, capacity=4):
        self.active = None
        self.records = {}
        self.capacity = capacity
        self.highest = self.calls = 0
        self.bindings = {pb.RIGHT: 5, pb.LEFT: 6}
        self.mirror = Mirror()
        self.mirror.install(snapshot(), NOW)

    def lookup(self, query, permitted=True):
        if not permitted or not matches(query, SCOPE) or query.request_id not in self.records:
            return wire(pb.TuneOutcome(reason=pb.NOT_FOUND))
        return wire(self.records[query.request_id][1])

    def submit(self, op, now=NOW, permitted=True):
        if not permitted:
            return pb.FORBIDDEN
        if not matches(op, AUTHORITY):
            return pb.STALE
        if op.request_id in self.records:
            prior, _ = self.records[op.request_id]
            return pb.OK if prior == op else pb.CONFLICT
        if (op.request_id <= self.highest or op.experience_epoch != 18
                or self.bindings.get(op.control) != op.device_session or op.binding_revision != 41):
            return pb.STALE
        if op.deadline_ns <= now:
            return pb.EXPIRED
        if not op.sequence or not 0 < abs(op.detents) <= 8:
            return pb.INVALID
        state = self.mirror.state
        if not self.mirror.ready or now >= state.valid_until_ns:
            return pb.UNAVAILABLE
        if op.expected_state_revision != state.state_revision:
            return pb.STALE
        if not on_channel(state.frequency_hz + op.detents * 200_000):
            return pb.INVALID
        if self.active or len(self.records) >= self.capacity:
            return pb.BUSY
        self.active = wire(op)
        self.highest = op.request_id
        self.records[op.request_id] = (self.active, pb.TuneOutcome(
            **SCOPE, request_id=op.request_id, reason=pb.OK, phase=pb.DISPATCHED,
            outcome_revision=1))
        self.calls += 1
        return pb.OK

    def evict(self, now):
        # Synthetic reconciliation interval of 20 ns beyond each deadline.
        for key, (op, _) in list(self.records.items()):
            if op != self.active and now >= op.deadline_ns + 20:
                del self.records[key]

    def result(self, phase, op, now=NOW, evidence_id=0, hz=0):
        if self.active != op:
            return
        outcome = self.records[op.request_id][1]
        state = self.mirror.state
        if now >= op.deadline_ns:
            outcome.phase, outcome.reason = pb.UNCONFIRMED, pb.EXPIRED
            self.mirror.suspend(now)
        elif phase == pb.ACKNOWLEDGED and outcome.phase == pb.DISPATCHED:
            outcome.phase = phase
        elif (phase == pb.CONFIRMED and evidence_id and self.mirror.ready
              and op.expected_state_revision == state.state_revision
              and hz == state.frequency_hz + op.detents * 200_000):
            fresh = snapshot(state.stream_sequence + 1, state.state_revision + 1, hz, now)
            if not self.mirror.install(fresh, now):
                return
            outcome.phase = phase
            outcome.effect_revision, outcome.evidence_id = fresh.state_revision, evidence_id
        else:
            return
        outcome.outcome_revision += 1
        if outcome.phase in (pb.CONFIRMED, pb.UNCONFIRMED):
            self.active = None

    def refresh(self, sample, now):
        if (self.active or sample.state_revision <= self.mirror.state.state_revision
                or sample.stream_sequence <= self.mirror.state.stream_sequence):
            return False
        return self.mirror.install(sample, now)


def lookup(service, op):
    return service.lookup(pb.ReadOutcome(**SCOPE, request_id=op.request_id))


class Protocol(unittest.TestCase):
    def setUp(self):
        self.ids = count(1001)
        self.d = Dial(self.ids)
        self.d.propose(decision())

    def test_negotiation(self):
        def negotiate(req):
            if req.major != 1:
                return wire(pb.RadioOffer(reason=pb.UNSUPPORTED))
            if req.profile_session != SCOPE["profile_session"]:
                return wire(pb.RadioOffer(reason=pb.FORBIDDEN))
            return wire(pb.RadioOffer(**SCOPE, major=1, minor=0, reason=pb.OK,
                                      min_hz=87_900_000, max_hz=107_900_000,
                                      step_hz=200_000, valid_until_ns=END,
                                      catalog_revision=1, can_step=True))

        req = pb.DescribeRadio(major=1, max_minor=3, profile_session=2)
        offer = negotiate(wire(req))
        self.assertEqual((offer.reason, offer.minor, offer.can_step), (pb.OK, 0, True))
        req.profile_session = 3
        self.assertEqual(negotiate(wire(req)), pb.RadioOffer(reason=pb.FORBIDDEN))
        req.major = 2
        self.assertEqual(negotiate(wire(req)), pb.RadioOffer(reason=pb.UNSUPPORTED))

    def test_outcome_lookup(self):
        op = request(self.ids)
        query = wire(pb.ReadOutcome(**SCOPE, request_id=op.request_id))
        service = Service()
        service.submit(op)
        service.result(pb.ACKNOWLEDGED, op)

        self.assertEqual(service.lookup(query).phase, pb.ACKNOWLEDGED)
        self.assertEqual(service.lookup(query).effect_revision, 0)
        query.provider_session += 1
        self.assertEqual(service.lookup(query), pb.TuneOutcome(reason=pb.NOT_FOUND))
        self.assertEqual(service.calls, 1)

    def test_s01_gesture_and_barrier(self):
        self.d.apply(receipt())
        self.assertIsInstance(self.d.route(turn(11)), pb.TuneStep)
        self.d.propose(decision(42, pb.MAP_ZOOM))
        self.assertIsInstance(self.d.route(turn(12)), pb.TuneStep)
        self.d.release()
        self.assertIsNone(self.d.route(turn(13)))
        self.d.apply(receipt(41, 13))
        self.assertIsNone(self.d.active)
        self.d.apply(receipt(42, 14))
        self.assertIsNone(self.d.route(turn(14)))  # arrived late from old face
        self.assertIsInstance(self.d.route(turn(15)), pb.ZoomStep)
        self.assertIsNone(self.d.route(turn(15)))

    def test_unproven_barrier(self):
        for ack in (receipt(reason=pb.FAILED), receipt(device_session=3),
                    receipt(experience_epoch=9), receipt(control=pb.LEFT)):
            d = Dial(self.ids)
            d.propose(decision())
            d.apply(ack)
            self.assertIsNone(d.route(turn(11)))
        self.d.apply(receipt(), now=END)
        self.assertIsNone(self.d.route(turn(11), now=END))

    def test_gap_requires_resync(self):
        self.d.apply(receipt())
        self.assertIsNone(self.d.route(turn(12)))
        self.assertIsNone(self.d.route(turn(13)))
        self.d.propose(decision(42))
        self.d.apply(receipt(42, 13))
        self.assertIsInstance(self.d.route(turn(14)), pb.TuneStep)

    def test_s02_revoke_temporary_then_reapply_native(self):
        self.d.propose(decision(42, pb.MAP_ZOOM, nina_session=8))
        self.d.apply(receipt(42))
        self.assertIsInstance(self.d.route(turn(11)), pb.ZoomStep)
        self.d.lose_nina()
        self.assertIsNone(self.d.route(turn(12)))
        self.d.propose(decision(43))
        self.d.apply(receipt(43, 12))
        self.assertIsInstance(self.d.route(turn(13)), pb.TuneStep)

    def test_caller_and_stale_scope(self):
        service = Service()
        self.assertEqual(service.submit(request(self.ids), permitted=False), pb.FORBIDDEN)
        self.assertEqual(service.submit(request(self.ids), now=END), pb.EXPIRED)
        for key in (*SCOPE, *DIAL, "binding_revision", "catalog_revision", "expected_state_revision"):
            op = request(self.ids)
            setattr(op, key, 0)
            self.assertEqual(service.submit(op), pb.STALE)
        self.assertEqual(service.calls, 0)

    def test_duplicate_and_effect(self):
        service = Service()
        op = request(self.ids)
        self.assertEqual(service.submit(op), pb.OK)
        self.assertEqual(service.submit(wire(op)), pb.OK)
        changed = wire(op)
        changed.detents = -1
        self.assertEqual(service.submit(changed), pb.CONFLICT)
        service.result(pb.ACKNOWLEDGED, op)
        service.result(pb.CONFIRMED, changed, evidence_id=7, hz=101_100_000)
        service.result(pb.CONFIRMED, op, hz=101_100_000)
        self.assertEqual((lookup(service, op).phase, service.mirror.state.state_revision), (pb.ACKNOWLEDGED, 29))
        service.result(pb.CONFIRMED, op, evidence_id=7, hz=101_100_000)
        self.assertEqual((lookup(service, op).phase, service.mirror.state.state_revision), (pb.CONFIRMED, 30))
        self.assertEqual(service.submit(op), pb.OK)
        self.assertEqual(service.calls, 1)

    def test_late_effect(self):
        service = Service()
        op = request(self.ids)
        service.submit(op)
        service.result(pb.CONFIRMED, op, now=END, evidence_id=7, hz=101_100_000)
        self.assertEqual((lookup(service, op).phase, service.mirror.state.state_revision), (pb.UNCONFIRMED, 29))

        self.assertIsNone(service.active)
        self.assertIsNone(service.mirror.current)
        later = request(self.ids)
        later.expected_state_revision, later.deadline_ns = 30, 300
        self.assertEqual(service.submit(later, now=201), pb.UNAVAILABLE)
        for sample in (snapshot(71, 30, now=END, provider_session=6),
                       snapshot(71, 30, now=END, profile_session=3),
                       snapshot(71, 30, now=END, service_epoch=3),
                       snapshot(71, 30, now=END - 1), snapshot(70, 30, now=END),
                       snapshot(71, 29, now=END), snapshot(71, 30, now=210)):
            self.assertFalse(service.refresh(sample, now=202))
        self.assertTrue(service.refresh(snapshot(71, 30, 101_100_000, now=201), now=202))
        self.assertEqual(service.mirror.current.frequency_hz, 101_100_000)
        self.assertEqual(service.submit(later, now=203), pb.OK)
        service.result(pb.CONFIRMED, op, now=204, evidence_id=9, hz=101_100_000)
        self.assertEqual(lookup(service, op).phase, pb.UNCONFIRMED)
        self.assertEqual(service.active, later)
        self.assertEqual(service.calls, 2)

    def test_scoped_ids_and_terminal_history(self):
        service = Service(capacity=3)
        requests = []
        for i, (side, session) in enumerate(((pb.RIGHT, 5), (pb.LEFT, 6), (pb.RIGHT, 7))):
            device = dict(control=side, device_session=session)
            service.bindings[side] = session
            dial = Dial(self.ids, **device)
            dial.propose(decision(state_revision=29+i, **device))
            dial.apply(receipt(**device))
            op = dial.route(turn(11, **device))
            self.assertEqual(service.submit(op), pb.OK)
            service.result(pb.CONFIRMED, op, evidence_id=7+i, hz=101_100_000 + i*200_000)
            self.assertIsNone(service.active)
            requests.append(op)
        self.assertEqual(len({o.request_id for o in requests}), 3)
        self.assertEqual({o.sequence for o in requests}, {11})
        for i, op in enumerate(requests):
            self.assertEqual(service.submit(op), pb.OK)
            self.assertEqual(lookup(service, op).effect_revision, 30+i)
        self.assertEqual(service.calls, 3)

    def test_capacity_and_eviction(self):
        service = Service(capacity=1)
        first = request(self.ids)
        second = request(self.ids)
        second.deadline_ns = 400
        service.submit(first)
        self.assertEqual(service.submit(second), pb.BUSY)
        service.result(pb.CONFIRMED, first, now=150, evidence_id=8, hz=101_100_000)
        second.expected_state_revision = 30
        service.evict(219)
        self.assertEqual(service.submit(second, now=219), pb.BUSY)
        self.assertEqual(lookup(service, first).phase, pb.CONFIRMED)
        service.evict(220)
        self.assertEqual(lookup(service, first).reason, pb.NOT_FOUND)
        first.deadline_ns = 400
        first.expected_state_revision = 30
        self.assertEqual(service.submit(first, now=220), pb.STALE)
        self.assertEqual(service.submit(second, now=220), pb.OK)
        self.assertEqual(service.calls, 2)

    def test_revocation(self):
        for key in ("service_epoch", "provider_session", "profile_session",
                    "catalog_revision", "permission_revision"):
            changed = {key: AUTHORITY[key] + 1}
            d = Dial(self.ids)
            d.propose(decision(**changed))
            self.assertIsNone(d.offer)
            d.propose(decision())
            d.apply(receipt())
            self.assertIsInstance(d.route(turn(11)), pb.TuneStep)
            d.propose(decision(42, pb.MAP_ZOOM))
            self.assertTrue(d.held)
            self.assertIsNotNone(d.deferred)
            d.invalidate(**changed)
            d.release()
            d.apply(receipt(42, 12))
            self.assertIsNone(d.route(turn(13)))
            d.propose(decision(43))
            self.assertIsNone(d.offer)
            d.propose(decision(44, **changed))
            d.invalidate(**{key: AUTHORITY[key] + 2})
            d.apply(receipt(44, 13))
            self.assertIsNone(d.route(turn(14)))
            self.assertIsNone(d.active)

    def test_cursor(self):
        mirror = Mirror()
        self.assertTrue(mirror.install(snapshot(), NOW))
        delta = wire(pb.RadioChange(**SCOPE, base_revision=29, state_revision=30, stream_sequence=71,
                                    observed_ns=NOW, valid_until_ns=END, frequency_hz=101_100_000))
        self.assertEqual(mirror.change(delta), "apply")
        self.assertEqual(mirror.change(delta), "discard")
        self.assertEqual(mirror.current.stream_sequence, 71)
        conflict = wire(delta)
        conflict.frequency_hz = 101_300_000
        self.assertEqual(mirror.change(conflict), "refresh")
        self.assertIsNone(mirror.current)
        self.assertFalse(mirror.install(snapshot(), NOW))
        self.assertTrue(mirror.install(snapshot(71, 30, 101_100_000), NOW))
        delta.stream_sequence = 73
        delta.base_revision, delta.state_revision = 31, 32
        self.assertEqual(mirror.change(delta), "refresh")
        delta.stream_sequence = 72
        delta.base_revision, delta.state_revision = 30, 31
        self.assertEqual(mirror.change(delta), "refresh")
        self.assertIsNone(mirror.current)
        self.assertTrue(mirror.install(snapshot(73, 32), NOW))
        self.assertEqual(mirror.change(delta), "discard")
        delta.stream_sequence, delta.base_revision, delta.state_revision = 74, 32, 33
        delta.profile_session = 9
        self.assertEqual(mirror.change(delta), "discard")
        delta.profile_session = SCOPE["profile_session"]
        self.assertEqual(mirror.change(delta), "apply")
        delta.stream_sequence = 75
        self.assertEqual(mirror.change(delta), "refresh")
        self.assertFalse(mirror.ready)

    def test_gap_blocks_commands(self):
        service = Service()
        op = request(self.ids)
        gap = pb.RadioChange(**SCOPE, stream_sequence=72, base_revision=30, state_revision=31)
        self.assertEqual(service.mirror.change(gap), "refresh")
        self.assertEqual(service.submit(op), pb.UNAVAILABLE)
        self.assertEqual(service.calls, 0)
        self.assertTrue(service.refresh(snapshot(72, 31, now=101), 101))
        op.expected_state_revision = 31
        self.assertEqual(service.submit(op, now=101), pb.OK)


if __name__ == "__main__":
    unittest.main(verbosity=2)
