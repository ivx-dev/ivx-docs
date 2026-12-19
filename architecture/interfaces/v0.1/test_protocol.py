"""Small host oracle for selected IVX-API-001 traces, using generated descriptors."""
from pathlib import Path
import sys
import unittest

from check_contract import messages

pb = messages(Path(sys.argv.pop(1)))
SCOPE = dict(service_epoch=4, provider_session=7, profile_session=2, target=1)
DIAL = dict(control=pb.RIGHT, device_session=5, experience_epoch=18)
NOW = 100
END = 200


def wire(value):
    data = value.SerializeToString()
    if len(data) > 4096:
        raise ValueError("review profile payload exceeds limit")
    return type(value).FromString(data)


def decision(revision=41, mode=pb.FM_STEP, **changes):
    values = dict(**DIAL, **SCOPE, activity=3, binding_revision=revision, mode=mode,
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

    def __init__(self):
        self.offer = self.active = self.deferred = None
        self.last = self.revision = 0
        self.held = False
        self.nina = 8

    def propose(self, d):
        if (any(getattr(d, k) != v for k, v in DIAL.items()) or d.profile_session != 2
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
                or any(getattr(ack, k) != v for k, v in DIAL.items())):
            return
        if ack.reason != pb.OK or ack.through_sequence < self.last or now >= self.offer.valid_until_ns:
            self.offer = None
            return
        self.last = ack.through_sequence
        self.active, self.offer = self.offer, None

    def route(self, event, now=NOW):
        if (event.control != pb.RIGHT or event.device_session != 5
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
        common = dict(**DIAL, target=d.target, profile_session=d.profile_session,
                      binding_revision=d.binding_revision, sequence=event.sequence,
                      detents=event.detents)
        if d.mode == pb.MAP_ZOOM:
            return wire(pb.ZoomStep(**common, activity=d.activity, valid_until_ns=d.valid_until_ns))
        return wire(pb.TuneStep(**common, request_id=event.sequence, service_epoch=d.service_epoch,
                                provider_session=d.provider_session, catalog_revision=1,
                                expected_state_revision=d.state_revision, deadline_ns=d.valid_until_ns))


def request():
    dial = Dial()
    dial.propose(decision())
    dial.apply(receipt())
    return dial.route(turn(11))


class Service:
    """Single request slot with fixed caller and plan. No transport or hardware."""

    def __init__(self):
        self.op = None
        self.calls = 0
        self.phase = pb.PHASE_UNKNOWN
        self.revision = 29
        self.hz = 100_900_000

    def submit(self, op, now=NOW, permitted=True):
        if not permitted:
            return pb.FORBIDDEN
        if (any(getattr(op, k) != v for k, v in {**SCOPE, **DIAL}.items())
                or op.binding_revision != 41 or op.catalog_revision != 1):
            return pb.STALE
        if self.op and self.op.request_id == op.request_id:
            return pb.OK if self.op == op else pb.CONFLICT
        if op.deadline_ns <= now:
            return pb.EXPIRED
        if not op.request_id or not op.sequence or not 0 < abs(op.detents) <= 8:
            return pb.INVALID
        if op.expected_state_revision != self.revision:
            return pb.STALE
        if self.op:
            return pb.BUSY
        self.op = wire(op)
        self.calls += 1
        self.phase = pb.DISPATCHED
        return pb.OK

    def result(self, phase, op, now=NOW, evidence_id=0, hz=0):
        if self.phase not in (pb.DISPATCHED, pb.ACKNOWLEDGED) or self.op != op:
            return
        if now >= self.op.deadline_ns:
            self.phase = pb.UNCONFIRMED
        elif phase == pb.ACKNOWLEDGED:
            self.phase = phase
        elif (phase == pb.CONFIRMED and evidence_id
              and hz == self.hz + self.op.detents * 200_000):
            self.phase, self.hz = phase, hz
            self.revision += 1


class Protocol(unittest.TestCase):
    def setUp(self):
        self.d = Dial()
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
        op = request()
        query = wire(pb.ReadOutcome(**SCOPE, request_id=op.request_id))
        service = Service()
        service.submit(op)
        service.result(pb.ACKNOWLEDGED, op)

        def lookup(q):
            if (any(getattr(q, key) != value for key, value in SCOPE.items())
                    or q.request_id != service.op.request_id):
                return wire(pb.TuneOutcome(reason=pb.NOT_FOUND))
            return wire(pb.TuneOutcome(**SCOPE, request_id=q.request_id, reason=pb.OK,
                                       outcome_revision=2, phase=service.phase))

        self.assertEqual(lookup(query).phase, pb.ACKNOWLEDGED)
        self.assertEqual(lookup(query).effect_revision, 0)
        query.provider_session += 1
        self.assertEqual(lookup(query), pb.TuneOutcome(reason=pb.NOT_FOUND))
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
            d = Dial()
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
        self.assertEqual(service.submit(request(), permitted=False), pb.FORBIDDEN)
        self.assertEqual(service.submit(request(), now=END), pb.EXPIRED)
        for key in (*SCOPE, *DIAL, "binding_revision", "catalog_revision", "expected_state_revision"):
            op = request()
            setattr(op, key, 0)
            self.assertEqual(service.submit(op), pb.STALE)
        self.assertEqual(service.calls, 0)

    def test_duplicate_and_effect(self):
        service = Service()
        op = request()
        self.assertEqual(service.submit(op), pb.OK)
        self.assertEqual(service.submit(wire(op)), pb.OK)
        changed = wire(op)
        changed.detents = -1
        self.assertEqual(service.submit(changed), pb.CONFLICT)
        service.result(pb.ACKNOWLEDGED, op)
        service.result(pb.CONFIRMED, changed, evidence_id=7, hz=101_100_000)
        service.result(pb.CONFIRMED, op, hz=101_100_000)
        self.assertEqual((service.phase, service.revision), (pb.ACKNOWLEDGED, 29))
        service.result(pb.CONFIRMED, op, evidence_id=7, hz=101_100_000)
        self.assertEqual((service.phase, service.revision), (pb.CONFIRMED, 30))
        self.assertEqual(service.submit(op), pb.OK)
        self.assertEqual(service.calls, 1)

    def test_late_effect(self):
        service = Service()
        op = request()
        service.submit(op)
        service.result(pb.CONFIRMED, op, now=END, evidence_id=7, hz=101_100_000)
        self.assertEqual((service.phase, service.revision), (pb.UNCONFIRMED, 29))

    def test_cursor(self):
        snapshot = wire(pb.RadioSnapshot(**SCOPE, reason=pb.OK, state_revision=29,
                                        stream_sequence=70, frequency_hz=100_900_000,
                                        observed_ns=90, valid_until_ns=END))

        def accept(delta):
            if any(getattr(delta, k) != v for k, v in SCOPE.items()):
                return "discard"
            if delta.stream_sequence <= snapshot.stream_sequence:
                return "discard"
            if (delta.stream_sequence != snapshot.stream_sequence + 1
                    or delta.base_revision != snapshot.state_revision
                    or delta.state_revision <= delta.base_revision
                    or not 0 < delta.observed_ns <= NOW < delta.valid_until_ns):
                return "refresh"
            return "apply"

        delta = pb.RadioChange(**SCOPE, base_revision=29, state_revision=30, stream_sequence=71,
                               observed_ns=NOW, valid_until_ns=END, frequency_hz=101_100_000)
        self.assertEqual(accept(wire(delta)), "apply")
        for key, value, expected in (("stream_sequence", 70, "discard"),
                                     ("stream_sequence", 72, "refresh"),
                                     ("base_revision", 28, "refresh"),
                                     ("profile_session", 1, "discard"),
                                     ("valid_until_ns", NOW, "refresh")):
            altered = wire(delta)
            setattr(altered, key, value)
            self.assertEqual(accept(altered), expected)


if __name__ == "__main__":
    unittest.main(verbosity=2)
