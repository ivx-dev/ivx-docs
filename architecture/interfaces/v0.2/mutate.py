"""Mutation check for the v0.2 oracle: each entry reverts one ruling in a copy of
test_protocol.py and expects that ruling's named test to fail. Exit 0 when every
mutation is killed. Usage: python3 mutate.py <generated-dir>   (check.sh runs it)"""
from pathlib import Path
import shutil, subprocess, sys, tempfile

HERE = Path(__file__).resolve().parent
MUTATIONS = [
    # (name, test, original text, mutated text)
    ("D1 refusal not recorded", "test_d1", "self.refused[op.request_id] = (wire(op), outcome)", "pass"),
    ("D1 refusal not sent", "test_d1", "            self.emit(outcome)\n            return reason", "            return reason"),
    ("D1 refusals unbounded", "test_d1", "while len(self.refused) >= self.refusal_capacity:", "while len(self.refused) >= self.refusal_capacity + 100:"),
    ("D2 changed content re-answered", "test_d2", "if prior == op:", "if True:"),
    ("D2 records read before authority", "test_d2",
     "        if not permitted or not matches(op, AUTHORITY):\n            reason = pb.FORBIDDEN",
     "        if op.request_id in self.records or op.request_id in self.refused:\n            pass\n        elif not permitted or not matches(op, AUTHORITY):\n            reason = pb.FORBIDDEN"),
    ("D3 no high-water mark", "test_d3", "        if op.request_id <= self.highest:\n            return pb.STALE", "        pass"),
    ("D3 refusals do not raise the mark", "test_d3", "self.highest = max(self.highest, op.request_id)       # D3",
     "self.highest = max(self.highest, op.request_id) if reason == pb.OK else self.highest  # D3"),
    ("D4 grant ignored", "test_d4", "            self.grants[g.control] = wire(g)", "            pass"),
    ("D4 withdrawal ignored", "test_d4", "            del self.grants[w.control]", "            pass"),
    ("D5 sent while in flight", "test_d5", "if self.caller.pending is not None:", "if False:"),
    ("D5 one in flight per control, not per caller", "test_d5_two_dials",
     "        if self.caller.pending is not None:\n            if self.carry is None:",
     "        if self.caller.pending is not None and self.caller.sent[-1].control == event.control:\n            if self.carry is None:"),
    ("D5 outcome for another request frees the slot", "test_d5",
     "if o.request_id != self.pending or o.phase not in TERMINAL:", "if o.phase not in TERMINAL:"),
    ("D5 waiting controls served last first", "test_d5_two_dials", "op = self.waiting.pop(0).flush(now)", "op = self.waiting.pop().flush(now)"),
    ("D6a stream sequence not checked", "test_d6a", "if message.stream_sequence != self.stream + 1:", "if False:"),
    ("D4a grant withdrawal as BindingWithdrawn", "test_d4", "elif isinstance(message, pb.GrantWithdrawn):", "elif isinstance(message, pb.BindingWithdrawn):"),
    ("D5 not summed", "test_d5", "self.carry[0] += event.detents", "self.carry[0] = event.detents"),
    ("D5 revision read before the change", "test_d5", "        if change is not None:\n            self.emit(change)\n        self.emit(outcome)",
     "        self.emit(outcome)\n        if change is not None:\n            self.emit(change)"),
    ("D6 receipt without a cut activates", "test_d6", "if not ack.through_sequence:", "if False:"),
    ("D6 cut before a seen turn activates", "test_d6", "elif ack.through_sequence < self.last:", "elif False:"),
    ("D7 DEFERRED not reported", "test_d7", "self.report(d, pb.DEFERRED)", "pass"),
    ("D7 L8 ignores DEFERRED", "test_d7", "entry[1] = now + GESTURE_LIMIT_NS", "pass"),
    ("D7 gesture limit unbounded", "test_d7", "entry[1] = now + GESTURE_LIMIT_NS", "entry[1] = now + 10**9"),
    ("D7 no idle timer in L7", "test_d7", "if self.held and now - self.touched >= GESTURE_IDLE_NS:", "if False:"),
    ("D7 late OK after withdrawal granted", "test_d7", "        if entry is None or entry[0].control != a.control:\n            return",
     "        if entry is None:\n            entry = [descriptor(a.binding_revision), 0]\n        if entry[0].control != a.control:\n            return"),
    ("D7 withdrawal leaves the active binding", "test_d7", "        for slot in (\"offer\", \"deferred\", \"active\"):", "        for slot in (\"offer\", \"deferred\"):"),
    ("D9 deadline is the lease", "test_d9", "deadline_ns=min(now + OP_BUDGET_NS, d.valid_until_ns)", "deadline_ns=d.valid_until_ns"),
]


def main():
    generated = Path(sys.argv[1]).resolve()
    survivors = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for f in ("check_contract.py", "rulings.py", "package.art"):
            shutil.copy(HERE / f, tmp / f)
        source = (HERE / "test_protocol.py").read_text()
        for name, test, old, new in MUTATIONS:
            if source.count(old) != 1:
                print(f"BROKEN  {name}: the original text is not found once")
                survivors.append(name)
                continue
            (tmp / "test_protocol.py").write_text(source.replace(old, new))
            run = subprocess.run([sys.executable, "-B", "test_protocol.py", str(generated), "-k", test],
                                 cwd=tmp, capture_output=True, text=True)
            killed = run.returncode != 0
            print(f"{'killed ' if killed else 'SURVIVED'} {name} ({test})")
            if not killed:
                survivors.append(name)
    print(f"{len(MUTATIONS) - len(survivors)} of {len(MUTATIONS)} mutations killed")
    return 1 if survivors else 0


if __name__ == "__main__":
    sys.exit(main())
