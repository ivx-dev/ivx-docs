"""Shows each defect that rulings D1-D10 fix, on profile v0.1 and its oracle.

    python3 v01_check.py <v0.1 generated dir>      (check.sh runs it)

The model checks (rulings.py) must fail on v0.1's graph and descriptors, and the
v0.1 oracle must still behave as the review found. Exit 0 when every defect is
reproduced; a defect that no longer shows means this file or v0.1 changed.
"""
import importlib.util
from itertools import count
from pathlib import Path
import sys

import rulings

HERE = Path(__file__).resolve().parent
generated = Path(sys.argv[1]).resolve()

sys.argv = [sys.argv[0], str(generated)]
spec = importlib.util.spec_from_file_location("v01_oracle", HERE.parent / "v0.1" / "test_protocol.py")
v01 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v01)
pb = v01.pb


def bound(ids, **device):
    d = v01.Dial(ids, **device)
    d.propose(v01.decision(**device))
    d.apply(v01.receipt(**device))
    return d


def d1():
    service = v01.Service()
    op = v01.request(count(1001))
    op.detents = 99
    reason = service.submit(op)
    found = v01.lookup(service, op).reason
    assert (reason, found) == (pb.INVALID, pb.NOT_FOUND), (reason, found)
    assert not hasattr(service, "outbox")
    return "a refused request (INVALID) leaves no record: lookup gives NOT_FOUND, and no outcome is sent"


def d2():
    service = v01.Service()
    op = v01.request(count(1001))
    bad = v01.wire(op)
    bad.detents = 99
    first, second = service.submit(bad), service.submit(op)
    assert (first, second) == (pb.INVALID, pb.OK), (first, second)
    return "a refused ID resubmitted with other content is accepted (INVALID, then OK), not CONFLICT"


def d3():
    ids = count(1001)
    service = v01.Service()
    a, b = v01.request(ids), v01.request(ids)
    assert service.submit(b) == pb.OK
    reason, found = service.submit(a), v01.lookup(service, a).reason
    assert (reason, found) == (pb.STALE, pb.NOT_FOUND), (reason, found)
    return "an ID below the high-water mark is STALE but not recorded (lookup NOT_FOUND)"


def d4():
    service = v01.Service()
    grant = next(iter(service.bindings.values()))
    assert isinstance(grant, v01.Dial), type(grant)
    return "the Radio reads the grant from L7's own Dial object, not from a message"


def d5():
    service = v01.Service()
    d = bound(count(1001))
    first = d.route(v01.turn(11))
    assert service.submit(first) == pb.OK
    second = d.route(v01.turn(12))
    reason = service.submit(second)
    assert second is not None and reason == pb.BUSY, (second, reason)
    return "a second detent while the first is in flight is sent at once and answered BUSY"


def d6():
    d = v01.Dial(count(1001))
    d.propose(v01.decision())
    d.apply(pb.FaceReceipt(**v01.DIAL, binding_revision=41, reason=pb.OK))
    assert d.active is not None
    return "a receipt with no through_sequence activates the binding"


def d7():
    d = bound(count(1001))
    d.route(v01.turn(11))
    d.propose(v01.decision(42, pb.MAP_ZOOM))
    assert d.deferred is not None and not hasattr(d, "applied")
    return "an offer made during a gesture is deferred silently: L8 cannot tell it from a lost one"


def d9():
    op = v01.request(count(1001))
    assert op.deadline_ns == v01.END, op.deadline_ns
    assert "CLOCK_BOOTTIME" not in (HERE.parent / "v0.1" / "package.art").read_text()
    return f"the operation deadline is the lease expiry ({op.deadline_ns}), and no clock is named"


# Amendments that fix what v0.2 itself introduced; check.sh shows them failing
# on a variant instead.
NOT_V01 = {"D4a": "v0.1 had no type on two connections; c0f2176 did, see the D4a variant"}

BEHAVIOUR = {"D1": d1, "D2": d2, "D3": d3, "D4": d4, "D5": d5, "D6": d6, "D7": d7, "D9": d9}


def main():
    missing = []
    model = rulings.model(generated)
    for name, check in rulings.MODEL.items():
        if name in NOT_V01:
            print(f"v0.1 {name} model: not a v0.1 defect ({NOT_V01[name]})")
            continue
        try:
            check(model)
        except AssertionError as e:
            print(f"v0.1 {name} model: fails as expected: {str(e)[:160]}")
        else:
            print(f"v0.1 {name} model: PASSES, expected to fail")
            missing.append(name + " model")
    for name, check in BEHAVIOUR.items():
        try:
            print(f"v0.1 {name} oracle: {check()}")
        except AssertionError as e:
            print(f"v0.1 {name} oracle: defect NOT reproduced: {e}")
            missing.append(name + " oracle")
    total = len(rulings.MODEL) - len(NOT_V01) + len(BEHAVIOUR)
    print(f"{total - len(missing)} of {total} v0.1 defects reproduced")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
