"""Small host oracle for IVX-API-001 profile v0.2 (v0.1 with rulings D1-D10).

The classes model the parties of the review composition: Dial is L7's binding
and send path for one physical control, Caller its one principal (allocator,
ordered send path, one request in flight per service), Host stamps the one
ordered input stream, Experience is L8, Service is the Radio. Messages are the
generated descriptors (check.sh passes their directory). test_dN_* is the named
regression test of ruling DN; v01_check.py shows each of them failing on v0.1.
"""
from itertools import count
import json
import os
from pathlib import Path
import sys
import unittest

from check_contract import messages
import rulings

DIRECTORY = Path(sys.argv.pop(1))
pb = messages(DIRECTORY)
SCOPE = dict(service_epoch=4, provider_session=7, profile_session=2, target=1)
AUTHORITY = dict(**SCOPE, permission_revision=3, catalog_revision=1)
DIAL = dict(control=pb.RIGHT, device_session=5, experience_epoch=18)
NOW = 100
END = 200

# D9: every *_ns below is a CLOCK_BOOTTIME reading. The fake clock is injected.
CLOCK = "CLOCK_BOOTTIME"
OP_BUDGET_NS = 30        # D9: an operation's deadline is at most send time plus this
APPLY_TIMEOUT_NS = 20    # D7: L8 withdraws an offer not applied within this, on its lease clock
GESTURE_IDLE_NS = 10     # D7: L7 ends a gesture after this long without a turn
GESTURE_LIMIT_NS = 50    # D7: L8 waits this long after DEFERRED, then withdraws
REFUSALS = 4             # D1: refusals retained per caller, apart from admitted operations
TERMINAL = None          # set below, once pb is known


def wire(value):
    data = value.SerializeToString()
    if len(data) > 4096:
        raise ValueError("review profile payload exceeds limit")
    return type(value).FromString(data)


def descriptor(revision=41, mode=pb.FM_STEP, **changes):
    values = dict(**DIAL, **AUTHORITY, activity=3, binding_revision=revision, mode=mode,
                  state_revision=29, valid_until_ns=END)
    values.update(changes)
    return wire(pb.BindingDescriptor(**values))


def receipt(revision=41, through=10, **changes):
    """A face receipt on the input stream (D6a: kind RECEIPT of PhysicalEvent)."""
    values = dict(**DIAL, kind=pb.RECEIPT, binding_revision=revision,
                  through_sequence=through, reason=pb.OK)
    values.update(changes)
    return wire(pb.PhysicalEvent(**values))


def turn(sequence, **changes):
    """A turn on the input stream (D6a: kind TURN of PhysicalEvent)."""
    values = dict(control=pb.RIGHT, device_session=5, kind=pb.TURN, sequence=sequence,
                  detents=1, received_ns=NOW)
    values.update(changes)
    return wire(pb.PhysicalEvent(**values))


class Host:
    """D6a: the peripheral host stamps one stream sequence per device session."""

    def __init__(self):
        self.streams = {}

    def stamp(self, event):
        key = (event.control, event.device_session)
        self.streams[key] = self.streams.get(key, 0) + 1
        stamped = wire(event)
        stamped.stream_sequence = self.streams[key]
        return stamped

    def turn(self, sequence, **changes):
        return self.stamp(turn(sequence, **changes))

    def receipt(self, revision=41, through=10, **changes):
        return self.stamp(receipt(revision, through, **changes))


def grant(d):
    """D4: what L8 sends the service for an applied FM binding."""
    return wire(pb.ServiceGrant(control=d.control, device_session=d.device_session,
                                experience_epoch=d.experience_epoch,
                                binding_revision=d.binding_revision, target=d.target,
                                valid_until_ns=d.valid_until_ns))


def withdrawn(d, reason=pb.LOST):
    """L8 -> L7 (D7)."""
    return wire(pb.BindingWithdrawn(control=d.control, device_session=d.device_session,
                                    experience_epoch=d.experience_epoch,
                                    binding_revision=d.binding_revision, reason=reason))


def revoked(d, reason=pb.LOST):
    """L8 -> the service: the grant withdrawn, in its own type (D4a)."""
    return wire(pb.GrantWithdrawn(control=d.control, device_session=d.device_session,
                                  experience_epoch=d.experience_epoch,
                                  binding_revision=d.binding_revision, target=d.target,
                                  reason=reason))


def matches(message, expected):
    return all(getattr(message, key) == value for key, value in expected.items())


def snapshot(sequence=70, revision=29, hz=100_900_000, now=NOW, **scope):
    return wire(pb.RadioSnapshot(**{**SCOPE, **scope}, reason=pb.OK, state_revision=revision,
                                 stream_sequence=sequence, frequency_hz=hz,
                                 observed_ns=now, valid_until_ns=now + 100))


def on_channel(hz):
    return 87_900_000 <= hz <= 107_900_000 and (hz - 87_900_000) % 200_000 == 0


class Caller:
    """D3: one principal (the System UI): one allocator and one ordered send path
    for all its controls. D5: at most one relative step in flight to the service,
    whichever control it came from; controls with turns waiting are served in
    the order their first waiting turn arrived."""

    def __init__(self, first=1001):
        self.ids = count(first)
        self.sent = []
        self.pending = None    # request ID in flight to the service
        self.waiting = []      # dials with summed turns, in order of the first

    def send(self, op):
        self.pending = op.request_id
        self.sent.append(op)
        return op

    def outcome(self, o, now=NOW):
        """An outcome on the Outcomes port. A terminal one frees the slot, and the
        next waiting control's sum goes out as one request."""
        if o.request_id != self.pending or o.phase not in TERMINAL:
            return None
        self.pending = None
        while self.waiting:
            op = self.waiting.pop(0).flush(now)
            if op is not None:
                return op
        return None


class Dial:
    """L7's view of one physical device session. Turns and receipts arrive on one
    ordered stream (D6). One request in flight; turns meanwhile are summed (D5)."""

    def __init__(self, caller, **device):
        self.caller = caller
        self.device = {**DIAL, **device}
        self.authority = AUTHORITY.copy()
        self.offer = self.active = self.deferred = None
        self.last = self.revision = self.cut = 0
        self.radio = Mirror()
        self.radio.install(snapshot(), NOW)
        self.held = False
        self.touched = 0
        self.nina = 8
        self.stream = 0        # D6a: the last stream sequence taken
        self.carry = None      # [detents, first, last] summed while in flight
        self.applied = []      # BindingApplied to L8

    def report(self, d, reason):
        self.applied.append(wire(pb.BindingApplied(**self.device, binding_revision=d.binding_revision,
                                                   reason=reason)))

    def invalidate(self, **changes):
        # Trusted owner notification, already fenced against obsolete generations.
        self.authority.update(changes)
        self.offer = self.active = self.deferred = None
        self.held = False
        self.carry = None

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
            self.report(d, pb.DEFERRED)  # D7: at once, so L8 can tell deferred from lost
        else:
            self.offer, self.active = d, None

    def withdraw(self, w):
        """D7: L8 withdraws an offer, a deferral or the active binding."""
        if any(getattr(w, k) != v for k, v in self.device.items()):
            return
        for slot in ("offer", "deferred", "active"):
            d = getattr(self, slot)
            if d is not None and d.binding_revision == w.binding_revision:
                setattr(self, slot, None)
                if slot == "active":
                    self.held, self.carry = False, None

    def release(self):
        self.held = False
        if self.deferred:
            self.offer, self.active, self.deferred = self.deferred, None, None

    def tick(self, now):
        """D7: L7 owns the gesture idle timer; only L7 sees the turns."""
        if self.held and now - self.touched >= GESTURE_IDLE_NS:
            self.release()

    def lose_nina(self):
        self.nina = 0
        if self.deferred and self.deferred.nina_session:
            self.deferred = None
        if self.offer and self.offer.nina_session:
            self.offer = None
        if self.active and self.active.nina_session:
            self.active = None
            self.release()

    def drop(self):
        """As for a missing turn: the binding stops until a fresh receipt."""
        self.held = False
        self.active = self.deferred = self.carry = None

    def handle(self, message, now=NOW):
        """D6, D6a: the one ordered stream from the host, turns and receipts in one
        type. A gap or a reorder in the host's stream sequence is a missing turn."""
        if (message.control != self.device["control"]
                or message.device_session != self.device["device_session"]):
            return None
        if message.stream_sequence != self.stream + 1:
            self.stream = max(self.stream, message.stream_sequence)
            self.drop()
            return None
        self.stream = message.stream_sequence
        if message.kind == pb.RECEIPT:
            return self.apply(message, now)
        if message.kind == pb.TURN:
            return self.route(message, now)
        return None

    def apply(self, ack, now=NOW):
        if (not self.offer or ack.binding_revision != self.offer.binding_revision
                or any(getattr(ack, k) != v for k, v in self.device.items())):
            return
        d = self.offer
        self.offer = None
        if not ack.through_sequence:
            self.report(d, pb.INVALID)     # D6: no cut, no activation, L8 told
        elif ack.reason != pb.OK:
            self.report(d, ack.reason)
        elif now >= d.valid_until_ns:
            self.report(d, pb.EXPIRED)
        elif ack.through_sequence < self.last:
            self.report(d, pb.STALE)       # D6: a cut before a turn already seen
        else:
            self.last = self.cut = ack.through_sequence
            self.active = d
            self.report(d, pb.OK)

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
            self.drop()
            return None
        self.held, self.touched = True, now
        if d.mode == pb.MAP_ZOOM:
            # D10: fenced by binding revision and device session, not the radio's scope.
            return wire(pb.ZoomStep(**self.device, activity=d.activity, target=d.target,
                                    sequence=event.sequence, detents=event.detents,
                                    binding_revision=d.binding_revision,
                                    profile_session=self.authority["profile_session"],
                                    permission_revision=self.authority["permission_revision"],
                                    valid_until_ns=d.valid_until_ns))
        if self.caller.pending is not None:
            if self.carry is None:
                self.carry = [event.detents, event.sequence, event.sequence]
                if self not in self.caller.waiting:
                    self.caller.waiting.append(self)
            else:
                self.carry[0] += event.detents
                self.carry[2] = event.sequence
            return None
        return self.send(d, event.detents, event.sequence, event.sequence, now)

    def send(self, d, detents, first, last, now):
        state = self.radio.current
        if (state is None or now >= state.valid_until_ns or state.state_revision < d.state_revision
                or not matches(d, SCOPE)):
            return None
        op = wire(pb.TuneStep(**self.device, **self.authority,
                              binding_revision=d.binding_revision, detents=detents,
                              first_sequence=first, last_sequence=last,
                              request_id=next(self.caller.ids),
                              expected_state_revision=state.state_revision,
                              deadline_ns=min(now + OP_BUDGET_NS, d.valid_until_ns)))  # D9
        return self.caller.send(op)

    def flush(self, now=NOW):
        """D5: this control's summed turns as one request, if it can still go."""
        carry, self.carry = self.carry, None
        if carry and carry[0] and self.active and self.active.mode == pb.FM_STEP:
            return self.send(self.active, carry[0], carry[1], carry[2], now)
        return None

    def outcome(self, o, now=NOW):
        return self.caller.outcome(o, now)


def request(caller):
    """An operation as the caller sends it, for tests of the service. No service
    answers it here, so the caller's flight slot is not held, before or after."""
    dial = Dial(caller)
    dial.propose(descriptor())
    dial.apply(receipt())
    caller.pending = None
    op = dial.route(turn(11))
    caller.pending = None
    return op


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


class Service:
    """The Radio for one caller and a fixed scope. Admitted operations and refusals
    are retained apart (D1); every submission gets one terminal outcome on the
    Outcomes port (outbox), and the applied grants come from L8 only (D4)."""

    def __init__(self, capacity=4, granted=True, refusals=REFUSALS):
        self.active = None
        self.records = {}       # admitted: request_id -> (op, outcome)
        self.refused = {}       # refusals, oldest first, at most `refusals`
        self.capacity, self.refusal_capacity = capacity, refusals
        self.highest = self.calls = 0
        self.grants = {}        # control -> ServiceGrant, from L8 (D4)
        self.consumed = {}      # control -> (device_session, last sequence dispatched)
        self.mirror = Mirror()
        self.mirror.install(snapshot(), NOW)
        self.outbox = []        # Outcomes and Changes, in send order
        if granted:
            self.grant(grant(descriptor()))

    def grant(self, g):
        held = self.grants.get(g.control)
        if g.target == SCOPE["target"] and (held is None or g.binding_revision > held.binding_revision):
            self.grants[g.control] = wire(g)

    def withdraw(self, w):
        held = self.grants.get(w.control)
        if (w.target == SCOPE["target"] and held is not None
                and held.binding_revision <= w.binding_revision):
            del self.grants[w.control]

    def receive(self, message):
        """The Grants port (D4): a grant, or its withdrawal in its own type (D4a)."""
        if isinstance(message, pb.ServiceGrant):
            self.grant(message)
        elif isinstance(message, pb.GrantWithdrawn):
            self.withdraw(message)

    def emit(self, message):
        self.outbox.append(wire(message))

    def outcomes(self, request_id=None):
        return [m for m in self.outbox if isinstance(m, pb.TuneOutcome)
                and (request_id is None or m.request_id == request_id)]

    def lookup(self, query, permitted=True):
        found = self.records.get(query.request_id) or self.refused.get(query.request_id)
        if not permitted or not matches(query, SCOPE) or not found:
            return wire(pb.TuneOutcome(reason=pb.NOT_FOUND))
        return wire(found[1])

    def submit(self, op, now=NOW, permitted=True):
        self.expire(now)
        # Authority first, before any record is read: a sender without it is
        # answered in its own scope, and neither spends nor reads the caller's IDs.
        if not permitted or not matches(op, AUTHORITY):
            reason = pb.FORBIDDEN if not permitted else pb.STALE
            self.emit(pb.TuneOutcome(**{k: getattr(op, k) for k in SCOPE}, request_id=op.request_id,
                                     outcome_revision=1, phase=pb.DENIED, reason=reason))
            return reason
        known = self.records.get(op.request_id) or self.refused.get(op.request_id)
        if known:
            prior, outcome = known
            if prior == op:                                   # D2: the recorded outcome again
                self.emit(outcome)
                return outcome.reason
            self.emit(pb.TuneOutcome(**SCOPE, request_id=op.request_id, outcome_revision=1,
                                     phase=pb.DENIED, reason=pb.CONFLICT))
            return pb.CONFLICT                                # D2: the record is not touched
        reason = self.admit(op, now)
        self.highest = max(self.highest, op.request_id)       # D3: spent, whatever the outcome
        if reason != pb.OK:                                   # D1: recorded and sent
            outcome = pb.TuneOutcome(**SCOPE, request_id=op.request_id, outcome_revision=1,
                                     phase=pb.DENIED, reason=reason)
            while len(self.refused) >= self.refusal_capacity:
                del self.refused[next(iter(self.refused))]
            self.refused[op.request_id] = (wire(op), outcome)
            self.emit(outcome)
            return reason
        self.active = wire(op)
        self.consumed[op.control] = (op.device_session, op.last_sequence)
        outcome = pb.TuneOutcome(**SCOPE, request_id=op.request_id, reason=pb.OK,
                                 phase=pb.DISPATCHED, outcome_revision=1)
        self.records[op.request_id] = (self.active, outcome)
        self.emit(outcome)
        self.calls += 1
        return pb.OK

    def admit(self, op, now):
        if op.request_id <= self.highest:
            return pb.STALE                                   # D3: at or below the high-water mark
        if op.deadline_ns <= now:
            return pb.EXPIRED
        held = self.grants.get(op.control)
        session, sequence = self.consumed.get(op.control, (None, 0))
        floor = sequence if op.device_session == session else 0
        if (held is None or op.binding_revision != held.binding_revision
                or op.device_session != held.device_session
                or op.experience_epoch != held.experience_epoch
                or now >= held.valid_until_ns or op.deadline_ns > held.valid_until_ns
                or op.first_sequence <= floor):
            return pb.STALE                                   # D4: against the grant L8 sent
        span = op.last_sequence - op.first_sequence + 1
        if (not op.first_sequence or op.last_sequence < op.first_sequence
                or not 0 < abs(op.detents) <= 8 * span):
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
        return pb.OK

    def expire(self, now):
        if self.active and now >= self.active.deadline_ns:
            self.result(pb.UNCONFIRMED, self.active, now=now)

    def evict(self, now):
        self.expire(now)
        # Synthetic reconciliation interval of 20 ns beyond each deadline.
        for key, (op, _) in list(self.records.items()):
            if op != self.active and now >= op.deadline_ns + 20:
                del self.records[key]

    def result(self, phase, op, now=NOW, evidence_id=0, hz=0):
        if self.active != op:
            return
        outcome = self.records[op.request_id][1]
        state = self.mirror.state
        change = None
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
            change = pb.RadioChange(**SCOPE, base_revision=state.state_revision,
                                    state_revision=fresh.state_revision,
                                    stream_sequence=fresh.stream_sequence, frequency_hz=hz,
                                    observed_ns=fresh.observed_ns,
                                    valid_until_ns=fresh.valid_until_ns)
            outcome.phase = phase
            outcome.effect_revision, outcome.evidence_id = fresh.state_revision, evidence_id
        else:
            return
        outcome.outcome_revision += 1
        if change is not None:
            self.emit(change)
        self.emit(outcome)
        if outcome.phase in (pb.CONFIRMED, pb.UNCONFIRMED):
            self.active = None

    def refresh(self, sample, now):
        if (self.active or sample.state_revision <= self.mirror.state.state_revision
                or sample.stream_sequence <= self.mirror.state.stream_sequence):
            return False
        return self.mirror.install(sample, now)


class Experience:
    """L8, the one decision writer. It owns the apply timeout on its lease clock (D7)
    and delivers grants and withdrawals to the service that owns the target (D4)."""

    def __init__(self):
        self.pending = {}     # binding_revision -> [descriptor, deadline]
        self.applied = {}     # control -> descriptor
        self.to_shell = []    # BindingDescriptor, BindingWithdrawn
        self.to_service = []  # ServiceGrant, GrantWithdrawn

    def offer(self, d, now):
        self.pending[d.binding_revision] = [d, now + APPLY_TIMEOUT_NS]
        self.to_shell.append(d)

    def on_applied(self, a, now):
        entry = self.pending.get(a.binding_revision)
        if entry is None or entry[0].control != a.control:
            return
        if a.reason == pb.DEFERRED:
            entry[1] = now + GESTURE_LIMIT_NS
            return
        del self.pending[a.binding_revision]
        if a.reason != pb.OK:
            return
        d = entry[0]
        previous = self.applied.get(d.control)
        if previous is not None and previous.mode == pb.FM_STEP:
            self.to_service.append(revoked(previous, pb.CANCELED_BY_OWNER))
        self.applied[d.control] = d
        if d.mode == pb.FM_STEP:
            self.to_service.append(grant(d))

    def tick(self, now):
        for revision, (d, deadline) in list(self.pending.items()):
            if now >= deadline:
                del self.pending[revision]
                self.to_shell.append(withdrawn(d, pb.EXPIRED))

    def revoke(self, control, reason=pb.LOST):
        d = self.applied.pop(control, None)
        if d is not None:
            self.to_shell.append(withdrawn(d, reason))
            if d.mode == pb.FM_STEP:
                self.to_service.append(revoked(d, reason))


def routes():
    graph = json.loads((DIRECTORY / "graph.json").read_text())
    composition, = graph["compositions"]
    return [(e["source"]["prototype"] + "." + e["source"]["port"],
             e["target"]["prototype"] + "." + e["target"]["port"], e["messages"])
            for e in composition["connections"]]


def deliver(sender, message, receivers):
    """Deliver by the generated graph only: a message reaches a receiver port only
    if a route from `sender` to it carries the message's type."""
    name = type(message).DESCRIPTOR.name
    for source, target, carried in routes():
        if source == sender and name in carried and target in receivers:
            receivers[target](message)


def lookup(service, op):
    return service.lookup(pb.ReadOutcome(**SCOPE, request_id=op.request_id))


def pump(service, *dials, now=NOW):
    """The Changes and Outcomes ports to L7 (one caller, one or more dials), in
    order. Returns what L7 sends back."""
    sent = []
    messages_, service.outbox = service.outbox, []
    for m in messages_:
        if isinstance(m, pb.RadioChange):
            for dial in dials:
                dial.radio.change(m, now)
        elif isinstance(m, pb.TuneOutcome):
            op = dials[0].caller.outcome(m, now)
            if op is not None:
                sent.append(op)
    return sent


def settle(dial, op, now=NOW):
    """A terminal outcome for `op` without a service (barrier tests)."""
    return dial.outcome(wire(pb.TuneOutcome(**SCOPE, request_id=op.request_id,
                                            phase=pb.CONFIRMED, reason=pb.OK)), now)


TERMINAL = (pb.CONFIRMED, pb.UNCONFIRMED, pb.DENIED)


class Protocol(unittest.TestCase):
    """The seventeen v0.1 traces, carried to v0.2."""

    def setUp(self):
        self.caller = Caller()
        self.ids = self.caller.ids
        self.d = Dial(self.caller)
        self.d.propose(descriptor())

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
        op = request(self.caller)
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
        d, h = self.d, Host()
        d.handle(h.receipt())
        op = d.handle(h.turn(11))
        self.assertIsInstance(op, pb.TuneStep)
        settle(d, op)
        d.propose(descriptor(42, pb.MAP_ZOOM))
        self.assertEqual(d.applied[-1].reason, pb.DEFERRED)
        self.assertIsInstance(d.handle(h.turn(12)), pb.TuneStep)
        d.release()
        self.assertIsNone(d.handle(h.turn(13)))     # offered, not applied: no binding
        d.handle(h.receipt(41, 13))                 # the old binding's receipt applies nothing
        self.assertIsNone(d.active)
        self.assertIsNone(d.handle(h.turn(14)))     # before the cut, in stream order
        d.handle(h.receipt(42, 14))
        self.assertEqual(d.applied[-1].reason, pb.OK)
        self.assertIsInstance(d.handle(h.turn(15)), pb.ZoomStep)
        self.assertIsNone(d.handle(h.turn(15)))

    def test_unproven_barrier(self):
        for ack in (receipt(reason=pb.FAILED), receipt(device_session=3),
                    receipt(experience_epoch=9), receipt(control=pb.LEFT)):
            d = Dial(self.caller)
            d.propose(descriptor())
            d.apply(ack)
            self.assertIsNone(d.route(turn(11)))
        self.d.apply(receipt(), now=END)
        self.assertEqual(self.d.applied[-1].reason, pb.EXPIRED)
        self.assertIsNone(self.d.route(turn(11), now=END))

    def test_gap_requires_resync(self):
        self.d.apply(receipt())
        self.assertIsNone(self.d.route(turn(12)))
        self.assertIsNone(self.d.route(turn(13)))
        self.d.propose(descriptor(42))
        self.d.apply(receipt(42, 13))
        self.assertIsInstance(self.d.route(turn(14)), pb.TuneStep)

    def test_s02_revoke_temporary_then_reapply_native(self):
        service = Service(granted=False)
        d = self.d
        d.apply(receipt())
        service.grant(grant(d.active))
        d.propose(descriptor(42, pb.MAP_ZOOM, nina_session=8))
        d.apply(receipt(42))
        service.withdraw(revoked(descriptor(), pb.CANCELED_BY_OWNER))  # L8: 41 replaced by a zoom
        self.assertIsInstance(d.route(turn(11)), pb.ZoomStep)
        d.lose_nina()
        self.assertIsNone(d.route(turn(12)))
        self.assertEqual(service.submit(request(self.caller)), pb.STALE)
        d.propose(descriptor(43))
        d.apply(receipt(43, 12))
        service.grant(grant(d.active))
        restored = d.route(turn(13))
        self.assertEqual(service.submit(restored), pb.OK)
        service.result(pb.CONFIRMED, restored, evidence_id=9, hz=101_100_000)
        stale = wire(restored)
        stale.binding_revision, stale.request_id = 41, next(self.ids)
        stale.first_sequence = stale.last_sequence = 14
        stale.expected_state_revision = 30
        self.assertEqual(service.submit(stale), pb.STALE)
        self.assertEqual((service.calls, lookup(service, restored).phase), (1, pb.CONFIRMED))

    def test_two_gestures_one_binding(self):
        self.d.apply(receipt())
        service = Service()
        for i in range(2):
            now = NOW + 2*i
            op = self.d.route(turn(11+i, received_ns=now), now=now)
            self.assertEqual((op.binding_revision, op.expected_state_revision), (41, 29+i))
            self.assertEqual(service.submit(op, now), pb.OK)
            service.result(pb.CONFIRMED, op, now+1, 8+i, 101_100_000+i*200_000)
            self.assertEqual(lookup(service, op).effect_revision, 30+i)
            self.assertEqual(pump(service, self.d, now=now+1), [])
            self.d.release()
            replay = wire(op)
            replay.request_id = next(self.ids)
            replay.expected_state_revision = 30+i
            self.assertEqual(service.submit(replay, now+1), pb.STALE)
        self.assertEqual(service.calls, 2)

    def test_withdrawn_grant_and_missing_state(self):
        self.d.apply(receipt())
        service = Service()
        queued = self.d.route(turn(11))
        self.d.radio.suspend(NOW)
        self.assertIsNone(self.d.route(turn(12)))
        self.d.invalidate(permission_revision=4)
        service.withdraw(revoked(descriptor(), pb.FORBIDDEN))   # L8, on the same change
        self.assertEqual(service.submit(queued), pb.STALE)
        self.assertEqual(service.calls, 0)

    def test_missing_provider_callback(self):
        service = Service()
        op = request(self.caller)
        self.assertEqual(service.submit(op), pb.OK)
        service.expire(op.deadline_ns)
        self.assertIsNone(service.active)
        self.assertIsNone(service.mirror.current)
        self.assertEqual(lookup(service, op).phase, pb.UNCONFIRMED)
        service.evict(op.deadline_ns + 20)
        self.assertEqual(lookup(service, op).reason, pb.NOT_FOUND)

    def test_caller_and_stale_scope(self):
        service = Service()
        self.assertEqual(service.submit(request(self.caller), permitted=False), pb.FORBIDDEN)
        self.assertEqual(service.submit(request(self.caller), now=END), pb.EXPIRED)
        for key in (*SCOPE, *DIAL, "binding_revision", "catalog_revision", "expected_state_revision"):
            op = request(self.caller)
            setattr(op, key, 0)
            self.assertEqual(service.submit(op), pb.STALE)
        self.assertEqual(service.calls, 0)

    def test_duplicate_and_effect(self):
        service = Service()
        op = request(self.caller)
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
        op = request(self.caller)
        service.submit(op)
        service.result(pb.CONFIRMED, op, now=END, evidence_id=7, hz=101_100_000)
        self.assertEqual((lookup(service, op).phase, service.mirror.state.state_revision), (pb.UNCONFIRMED, 29))
        self.assertIsNone(service.active)
        self.assertIsNone(service.mirror.current)
        service.grant(grant(descriptor(42, valid_until_ns=300)))
        later = request(self.caller)
        later.expected_state_revision, later.deadline_ns = 30, 300
        later.binding_revision, later.first_sequence, later.last_sequence = 42, 12, 12
        self.assertEqual(service.submit(later, now=201), pb.UNAVAILABLE)
        for sample in (snapshot(71, 30, now=END, provider_session=6),
                       snapshot(71, 30, now=END, profile_session=3),
                       snapshot(71, 30, now=END, service_epoch=3),
                       snapshot(71, 30, now=END - 1), snapshot(70, 30, now=END),
                       snapshot(71, 29, now=END), snapshot(71, 30, now=210)):
            self.assertFalse(service.refresh(sample, now=202))
        self.assertTrue(service.refresh(snapshot(71, 30, 101_100_000, now=201), now=202))
        self.assertEqual(service.mirror.current.frequency_hz, 101_100_000)
        retry = wire(later)
        retry.request_id = next(self.ids)                       # D2: a refused ID is spent
        self.assertEqual(service.submit(retry, now=203), pb.OK)
        service.result(pb.CONFIRMED, op, now=204, evidence_id=9, hz=101_100_000)
        self.assertEqual(lookup(service, op).phase, pb.UNCONFIRMED)
        self.assertEqual(service.active, retry)
        self.assertEqual(service.calls, 2)

    def test_scoped_ids_and_terminal_history(self):
        service = Service(capacity=3, granted=False)
        requests = []
        for i, (side, session) in enumerate(((pb.RIGHT, 5), (pb.LEFT, 6), (pb.RIGHT, 7))):
            device = dict(control=side, device_session=session)
            dial = Dial(self.caller, **device)
            dial.propose(descriptor(41 + i, state_revision=29+i, **device))
            dial.apply(receipt(41 + i, **device))
            service.grant(grant(dial.active))
            self.assertTrue(dial.radio.install(service.mirror.current, NOW))
            op = dial.route(turn(11, **device))
            self.assertEqual(service.submit(op), pb.OK)
            service.result(pb.CONFIRMED, op, evidence_id=7+i, hz=101_100_000 + i*200_000)
            pump(service, dial)
            self.assertIsNone(service.active)
            requests.append(op)
        self.assertEqual(len({o.request_id for o in requests}), 3)
        self.assertEqual({o.first_sequence for o in requests}, {11})
        for i, op in enumerate(requests):
            self.assertEqual(service.submit(op), pb.OK)
            self.assertEqual(lookup(service, op).effect_revision, 30+i)
        self.assertEqual(service.calls, 3)

    def test_capacity_and_eviction(self):
        service = Service(capacity=1)
        first = request(self.caller)
        second = request(self.caller)
        second.first_sequence = second.last_sequence = 12
        service.submit(first)
        self.assertEqual(service.submit(second), pb.BUSY)
        service.result(pb.CONFIRMED, first, now=110, evidence_id=8, hz=101_100_000)
        service.grant(grant(descriptor(42, valid_until_ns=400)))
        again = wire(second)
        again.request_id = next(self.ids)
        again.binding_revision, again.deadline_ns, again.expected_state_revision = 42, 400, 30
        service.evict(first.deadline_ns + 19)
        self.assertEqual(service.submit(again, now=first.deadline_ns + 19), pb.BUSY)
        self.assertEqual(lookup(service, first).phase, pb.CONFIRMED)
        service.evict(first.deadline_ns + 20)
        self.assertEqual(lookup(service, first).reason, pb.NOT_FOUND)
        late = wire(first)
        late.binding_revision, late.first_sequence, late.last_sequence = 42, 13, 13
        late.deadline_ns, late.expected_state_revision = 400, 30
        self.assertEqual(service.submit(late, now=first.deadline_ns + 20), pb.STALE)
        last = wire(again)
        last.request_id = next(self.ids)
        self.assertEqual(service.submit(last, now=first.deadline_ns + 20), pb.OK)
        self.assertEqual(service.calls, 2)

    def test_revocation(self):
        for key in ("service_epoch", "provider_session", "profile_session",
                    "catalog_revision", "permission_revision"):
            changed = {key: AUTHORITY[key] + 1}
            d = Dial(Caller())
            d.propose(descriptor(**changed))
            self.assertIsNone(d.offer)
            d.propose(descriptor())
            d.apply(receipt())
            self.assertIsInstance(d.route(turn(11)), pb.TuneStep)
            d.propose(descriptor(42, pb.MAP_ZOOM))
            self.assertTrue(d.held)
            self.assertIsNotNone(d.deferred)
            d.invalidate(**changed)
            d.release()
            d.apply(receipt(42, 12))
            self.assertIsNone(d.route(turn(13)))
            d.propose(descriptor(43))
            self.assertIsNone(d.offer)
            d.propose(descriptor(44, **changed))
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
        op = request(self.caller)
        gap = pb.RadioChange(**SCOPE, stream_sequence=72, base_revision=30, state_revision=31)
        self.assertEqual(service.mirror.change(gap), "refresh")
        self.assertEqual(service.submit(op), pb.UNAVAILABLE)
        self.assertEqual(service.calls, 0)
        self.assertTrue(service.refresh(snapshot(72, 31, now=101), 101))
        retry = wire(op)
        retry.request_id, retry.expected_state_revision = next(self.ids), 31
        self.assertEqual(service.submit(retry, now=101), pb.OK)


class Rulings(unittest.TestCase):
    """One named regression test per ruling. Each fails on v0.1 (v01_check.py)."""

    def setUp(self):
        self.caller = Caller()
        self.ids = self.caller.ids
        self.model = rulings.model(DIRECTORY)

    def bound(self, **device):
        d = Dial(self.caller, **device)
        d.propose(descriptor(**device))
        d.apply(receipt(**device))
        return d

    def test_d1_refusal_recorded_and_sent(self):
        service = Service()
        op = request(self.caller)
        op.detents = 99
        self.assertEqual(service.submit(op), pb.INVALID)
        sent, = service.outcomes(op.request_id)
        self.assertEqual((sent.phase, sent.reason), (pb.DENIED, pb.INVALID))
        self.assertEqual((lookup(service, op).phase, lookup(service, op).reason), (pb.DENIED, pb.INVALID))
        # Exactly one terminal outcome per submission across a trace with an admitted one.
        good = request(self.caller)
        self.assertEqual(service.submit(good), pb.OK)
        service.result(pb.CONFIRMED, good, evidence_id=1, hz=101_100_000)
        terminal = [o for o in service.outcomes() if o.phase in TERMINAL]
        self.assertEqual(sorted(o.request_id for o in terminal), [op.request_id, good.request_id])
        # A flood of refusals evicts only refusals: the admitted record stays.
        flood = []
        for i in range(REFUSALS + 2):
            bad = request(self.caller)
            bad.first_sequence = bad.last_sequence = 12 + i
            bad.detents = 99
            service.submit(bad)
            flood.append(bad)
        self.assertEqual(lookup(service, good).phase, pb.CONFIRMED)
        self.assertEqual(lookup(service, flood[0]).reason, pb.NOT_FOUND)
        self.assertEqual(lookup(service, flood[-1]).reason, pb.INVALID)
        self.assertEqual(len(service.refused), REFUSALS)
        # The Outcomes port is the route that carries it.
        self.assertIn(("radio.outcome", "shell.outcome", ["TuneOutcome"]), routes())

    def test_d2_spent_request_id(self):
        service = Service()
        op = request(self.caller)
        bad = wire(op)
        bad.detents = 99
        self.assertEqual(service.submit(bad), pb.INVALID)
        self.assertEqual(service.submit(op), pb.CONFLICT)       # same ID, corrected content
        self.assertEqual((service.calls, lookup(service, op).reason), (0, pb.INVALID))
        self.assertEqual(service.submit(bad), pb.INVALID)       # same ID, same content
        self.assertEqual(service.outcomes(op.request_id)[-1].reason, pb.INVALID)
        fresh = wire(op)
        fresh.request_id = next(self.ids)
        self.assertEqual(service.submit(fresh), pb.OK)
        self.assertEqual(service.calls, 1)
        # A sender without authority neither spends nor reads the caller's IDs.
        service = Service()
        op = request(self.caller)
        outsider = wire(op)
        outsider.profile_session = 3
        self.assertEqual(service.submit(outsider), pb.STALE)
        self.assertEqual(service.submit(op, permitted=False), pb.FORBIDDEN)
        self.assertEqual(service.outcomes()[0].profile_session, 3)   # its own scope
        self.assertEqual(lookup(service, op).reason, pb.NOT_FOUND)
        self.assertEqual(service.submit(op), pb.OK)
        self.assertEqual(service.submit(outsider), pb.STALE)          # not CONFLICT, not the record
        last = service.outcomes()[-1]
        self.assertEqual((last.phase, last.reason, last.profile_session), (pb.DENIED, pb.STALE, 3))
        self.assertEqual(lookup(service, op).phase, pb.DISPATCHED)

    def test_d3_ids_increase_per_caller(self):
        service = Service(granted=False)
        right = self.bound()
        left = self.bound(control=pb.LEFT, device_session=6)
        for d in (right, left):
            service.grant(grant(d.active))
        a = right.route(turn(11))
        settle(right, a)            # frees the slot without a service (D5)
        b = left.route(turn(11, control=pb.LEFT, device_session=6))
        self.assertEqual([o.request_id for o in self.caller.sent], [a.request_id, b.request_id])
        self.assertLess(a.request_id, b.request_id)             # one allocator, send order
        self.assertEqual(service.submit(b), pb.OK)              # a defective caller: b first
        service.result(pb.CONFIRMED, b, evidence_id=1, hz=101_100_000)
        a.expected_state_revision = 30
        self.assertEqual(service.submit(a), pb.STALE)           # never seen, below the mark
        self.assertEqual((lookup(service, a).phase, lookup(service, a).reason), (pb.DENIED, pb.STALE))
        self.assertEqual(service.calls, 1)
        # A refused ID raises the mark too: an older, never-sent ID is then STALE.
        service = Service()
        low, high = request(self.caller), request(self.caller)
        high.detents = 99
        self.assertEqual(service.submit(high), pb.INVALID)
        self.assertEqual(service.submit(low), pb.STALE)
        self.assertEqual(service.calls, 0)

    def test_d4_grant_reaches_radio_by_route(self):
        negative = os.environ.get("IVX_NEGATIVE_VARIANT") == "D4"
        if negative:
            with self.assertRaises(AssertionError):
                rulings.d4(self.model)
        else:
            rulings.d4(self.model)
        service = Service(granted=False)
        l8 = Experience()
        d = Dial(self.caller)
        l8.offer(descriptor(), NOW)
        deliver("policy.grant", l8.to_shell.pop(), {"shell.decision": d.propose})
        d.apply(receipt())
        l8.on_applied(d.applied[-1], NOW)
        for m in l8.to_service:
            deliver("policy.service", m, {"radio.grant": service.receive})
        l8.to_service.clear()
        op = d.route(turn(11))
        if negative:
            # The graph without policy.service -> radio.grant: the Radio never
            # holds the grant, refuses the request and records why.
            self.assertEqual(service.submit(op), pb.STALE)
            self.assertEqual(lookup(service, op).reason, pb.STALE)
            self.assertEqual(service.calls, 0)
            return
        self.assertEqual(service.submit(op), pb.OK)
        service.result(pb.CONFIRMED, op, evidence_id=1, hz=101_100_000)
        self.assertEqual(pump(service, d), [])
        # L8 withdraws (Nina lost, a remap): the next request is refused by the
        # service on its own, without reading L7's memory.
        l8.revoke(pb.RIGHT)
        for m in l8.to_service:
            deliver("policy.service", m, {"radio.grant": service.receive})
        self.assertNotIn(pb.RIGHT, service.grants)
        late = wire(op)
        late.request_id, late.expected_state_revision = next(self.ids), 30
        late.first_sequence = late.last_sequence = 12
        self.assertEqual(service.submit(late), pb.STALE)
        self.assertEqual(service.calls, 1)

    def test_d4a_one_connection_per_type(self):
        """Theia dispatches by type and names a broadcast group by the type alone:
        the grant's withdrawal has its own type, so L7's BindingWithdrawn never
        reaches the Radio and the Radio's GrantWithdrawn never reaches L7."""
        if os.environ.get("IVX_NEGATIVE_VARIANT") == "D4A":
            with self.assertRaises(AssertionError):
                rulings.d4a(self.model)
            return
        rulings.d4a(self.model)
        targets = {}
        for source, target, carried in routes():
            for name in carried:
                targets.setdefault(name, set()).add(target)
        self.assertEqual(targets["BindingWithdrawn"], {"shell.decision"})
        self.assertEqual(targets["GrantWithdrawn"], {"radio.grant"})

    def test_d5_two_dials_one_caller(self):
        """Two dials of one caller turning at once: one request in flight to the
        service; the other turns are summed per control and sent after each
        terminal outcome, in the order their first waiting turn arrived."""
        service = Service(granted=False)
        right = self.bound()
        left = self.bound(control=pb.LEFT, device_session=6)
        for d in (right, left):
            service.grant(grant(d.active))
        a = right.route(turn(11))
        self.assertEqual(service.submit(a), pb.OK)
        self.assertIsNone(left.route(turn(11, control=pb.LEFT, device_session=6)))
        self.assertIsNone(right.route(turn(12)))
        self.assertIsNone(left.route(turn(12, control=pb.LEFT, device_session=6)))
        self.assertEqual(self.caller.waiting, [left, right])
        service.result(pb.CONFIRMED, a, evidence_id=1, hz=101_100_000)
        b, = pump(service, right, left)
        self.assertEqual((b.control, b.detents, b.first_sequence, b.last_sequence,
                          b.expected_state_revision), (pb.LEFT, 2, 11, 12, 30))
        self.assertEqual(service.submit(b), pb.OK)
        service.result(pb.CONFIRMED, b, evidence_id=2, hz=101_500_000)
        c, = pump(service, right, left)
        self.assertEqual((c.control, c.detents, c.first_sequence, c.last_sequence,
                          c.expected_state_revision), (pb.RIGHT, 1, 12, 12, 31))
        self.assertEqual(service.submit(c), pb.OK)
        service.result(pb.CONFIRMED, c, evidence_id=3, hz=101_700_000)
        self.assertEqual(pump(service, right, left), [])
        self.assertEqual(service.mirror.state.frequency_hz, 100_900_000 + 4 * 200_000)
        self.assertNotIn(pb.BUSY, [o.reason for o in service.outcomes()])
        self.assertEqual(service.calls, 3)

    def test_d5_fast_turns_are_summed(self):
        service = Service()
        d = self.bound()
        first = d.route(turn(11))
        self.assertEqual(service.submit(first), pb.OK)
        self.assertIsNone(d.route(turn(12)))                    # in flight: summed, not sent
        self.assertIsNone(d.route(turn(13)))
        self.assertEqual(len(self.caller.sent), 1)
        stray = wire(pb.TuneOutcome(**SCOPE, request_id=first.request_id - 1,
                                    phase=pb.DENIED, reason=pb.STALE))
        self.assertIsNone(d.outcome(stray))                     # not ours: the slot stays held
        self.assertEqual(self.caller.pending, first.request_id)
        service.result(pb.CONFIRMED, first, evidence_id=1, hz=101_100_000)
        second, = pump(service, d)
        self.assertEqual((second.detents, second.first_sequence, second.last_sequence), (2, 12, 13))
        self.assertEqual(second.expected_state_revision, 30)    # read at send time
        self.assertEqual(service.submit(second), pb.OK)
        service.result(pb.CONFIRMED, second, evidence_id=2, hz=101_500_000)
        self.assertEqual(pump(service, d), [])
        self.assertEqual(service.mirror.state.frequency_hz, 100_900_000 + 3 * 200_000)
        self.assertNotIn(pb.BUSY, [o.reason for o in service.outcomes()])
        self.assertEqual(service.calls, 2)
        rulings.d5(self.model)

    def test_d5_two_detents_two_steps(self):
        """The composed S01 trace: two detents turned fast give two steps applied,
        one request in flight at a time, nothing answered BUSY."""
        service = Service()
        d = self.bound()
        in_flight = 0
        op = d.route(turn(11))
        self.assertEqual(service.submit(op), pb.OK)
        self.assertIsNone(d.route(turn(12)))
        in_flight = max(in_flight, 1 if service.active else 0)
        service.result(pb.CONFIRMED, op, evidence_id=1, hz=101_100_000)
        op, = pump(service, d)
        self.assertEqual((op.detents, op.first_sequence, op.last_sequence), (1, 12, 12))
        self.assertEqual(service.submit(op), pb.OK)
        service.result(pb.CONFIRMED, op, evidence_id=2, hz=101_300_000)
        self.assertEqual(pump(service, d), [])
        self.assertEqual((service.calls, service.mirror.state.frequency_hz), (2, 101_300_000))
        self.assertEqual(in_flight, 1)
        self.assertNotIn(pb.BUSY, [o.reason for o in service.outcomes()])

    def test_d6_receipts_in_the_turn_stream(self):
        rulings.d6(self.model)
        d = Dial(self.caller)
        d.propose(descriptor())
        h = Host()
        d.handle(h.receipt(41, through=0))                        # no cut
        self.assertEqual((d.active, d.applied[-1].reason), (None, pb.INVALID))
        self.assertIsNone(d.handle(h.turn(11)))
        d, h = Dial(self.caller), Host()
        d.propose(descriptor())
        self.assertIsNone(d.handle(h.turn(15)))                  # the stream says 15 came first
        d.handle(h.receipt(41, 14))
        self.assertEqual((d.active, d.applied[-1].reason), (None, pb.STALE))

    def test_d6a_stream_gap_or_reorder_is_a_missing_turn(self):
        """A gap or a reorder in the host's stream sequence stops the binding as a
        missing turn does, even where the device's own sequence looks whole."""
        for broken in ("gap", "reorder"):
            d, h = Dial(Caller()), Host()
            d.propose(descriptor())
            d.handle(h.receipt(41, 10))
            first, lost, after = h.turn(11), h.stamp(turn(12, detents=0)), h.turn(12)
            self.assertIsInstance(d.handle(first), pb.TuneStep)
            settle(d, d.caller.sent[-1])
            if broken == "gap":                       # a stream message is lost
                self.assertIsNone(d.handle(after))
            else:                                     # two arrive in the wrong order
                self.assertIsNone(d.handle(after))
                self.assertIsNone(d.handle(lost))
            self.assertIsNone(d.active, broken)
            self.assertIsNone(d.handle(h.turn(13)), broken)
            d.propose(descriptor(42))                 # a fresh offer and receipt resume
            d.handle(h.receipt(42, 13))
            self.assertIsInstance(d.handle(h.turn(14)), pb.TuneStep, broken)

    def test_d7_deferred_then_applied_or_withdrawn(self):
        rulings.d7(self.model)
        l8 = Experience()
        d = self.bound()
        l8.applied[pb.RIGHT] = descriptor()
        d.route(turn(11, received_ns=100), now=100)             # a gesture is active
        l8.offer(descriptor(42, pb.MAP_ZOOM), 100)
        d.propose(l8.to_shell.pop())
        self.assertEqual(d.applied[-1].reason, pb.DEFERRED)      # said at once
        l8.on_applied(d.applied[-1], 100)
        l8.tick(100 + APPLY_TIMEOUT_NS)                          # past the apply timeout
        self.assertEqual(l8.to_shell, [])                        # not withdrawn: deferred
        d.tick(105)
        self.assertIsNotNone(d.deferred)
        d.tick(100 + GESTURE_IDLE_NS)                            # L7's idle timer ends the gesture
        d.handle(Host().receipt(42, 11), now=111)
        self.assertEqual(d.applied[-1].reason, pb.OK)
        l8.on_applied(d.applied[-1], 111)
        self.assertEqual(l8.applied[pb.RIGHT].binding_revision, 42)
        # A gesture that outlasts the limit: L8 withdraws, L7 drops the deferral.
        l8 = Experience()
        d = self.bound()
        d.route(turn(11, received_ns=100), now=100)
        l8.offer(descriptor(42, pb.MAP_ZOOM), 100)
        d.propose(l8.to_shell.pop())
        l8.on_applied(d.applied[-1], 100)
        for i, now in enumerate(range(105, 160, 5)):
            d.route(turn(12 + i, received_ns=now), now=now)
            d.tick(now)
            l8.tick(now)
        w, = l8.to_shell
        self.assertEqual((type(w), w.binding_revision, w.reason), (pb.BindingWithdrawn, 42, pb.EXPIRED))
        deliver("policy.grant", w, {"shell.decision": d.withdraw})
        self.assertIsNone(d.deferred)
        d.tick(200)
        self.assertEqual((d.offer, d.active.binding_revision), (None, 41))
        # The receipt and the withdrawal cross: L7 applies 42 just as L8's apply
        # timeout withdraws it. L8 ignores the late OK and grants nothing; L7
        # drops the binding when the withdrawal arrives.
        l8 = Experience()
        service = Service(granted=False)
        d = Dial(self.caller)
        l8.offer(descriptor(42), 100)
        d.propose(l8.to_shell.pop())
        l8.tick(100 + APPLY_TIMEOUT_NS)
        d.handle(Host().receipt(42, 10), now=119)
        l8.on_applied(d.applied[-1], 121)
        self.assertEqual((d.active.binding_revision, l8.to_service), (42, []))
        w, = l8.to_shell
        deliver("policy.grant", w, {"shell.decision": d.withdraw})
        self.assertIsNone(d.active)
        self.assertIsNone(d.route(turn(11)))
        self.assertEqual(service.grants, {})

    def test_d8_one_name_per_exchange(self):
        rulings.d8(self.model)
        self.assertIn(("policy.grant", "shell.decision", ["BindingDescriptor", "BindingWithdrawn"]), routes())

    def test_d9_deadline_from_the_budget(self):
        service = Service()
        op = request(self.caller)
        self.assertEqual(op.deadline_ns, NOW + OP_BUDGET_NS)     # not the lease expiry (200)
        self.assertLess(op.deadline_ns, END)
        self.assertEqual(service.submit(op), pb.OK)
        service.expire(op.deadline_ns)                          # unanswered: freed at the budget
        self.assertIsNone(service.active)
        self.assertEqual(lookup(service, op).phase, pb.UNCONFIRMED)
        near = Dial(self.caller)
        near.propose(descriptor(valid_until_ns=110))
        near.apply(receipt())
        self.assertEqual(near.route(turn(11)).deadline_ns, 110)  # the lease when it is earlier
        self.assertEqual(CLOCK, "CLOCK_BOOTTIME")
        self.assertIn("CLOCK_BOOTTIME", (Path(__file__).parent / "package.art").read_text())

    def test_d10_zoom_not_fenced_by_radio_scope(self):
        rulings.d10(self.model)
        d = Dial(self.caller)
        d.propose(descriptor(mode=pb.MAP_ZOOM))
        d.apply(receipt())
        zoom = d.route(turn(11))
        self.assertEqual((zoom.binding_revision, zoom.device_session), (41, 5))
        self.assertFalse({"service_epoch", "provider_session", "catalog_revision"}
                         & {f.name for f in zoom.DESCRIPTOR.fields})


if __name__ == "__main__":
    unittest.main(verbosity=2)
