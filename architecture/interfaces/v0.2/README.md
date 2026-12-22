# Native control contract profile · IVX-API-001 v0.2

[Design](../../../design/IVX-API/IVX_Service_and_Interface_Contracts_v0.1.md) · [Interface register](../README.md) · [Profile v0.1, its defects and the rulings](../v0.1/README.md#defects-found-by-composing-the-traces--22-december-2026)

v0.2 is v0.1 with rulings D1–D10 applied to the model, the oracle, the tests and the lock, amended in place on 22 December 2026 for what Theia's transport gives (D4a, D6a and one request in flight per caller; IVX-API §2, §7). No gate had pinned the first v0.2 lock (c0f2176). The rulings and the defects behind them are recorded in the v0.1 README. v0.1 is not edited: its lock digest is pinned by G0 evidence, and CI keeps checking it.

## Reproduce

Use Python 3.10+, [Artheia d210760](https://github.com/perotheia/artheia/tree/d210760983964d32170952e872aa094625d49aa0) on the Python import path, `protoc` and Python `protobuf`, as for v0.1. From the repository root:

```sh
python3 -m pip install --no-deps -r architecture/interfaces/v0.2/ci-requirements.txt
export PYTHONPATH=/absolute/path/to/artheia
sh architecture/interfaces/v0.2/check.sh
```

The [runner](check.sh) does six things, and stops at the first failure:

1. It generates the graph and descriptors from [component.art](component.art) and [package.art](package.art), and compares them with [contract.lock](contract.lock) using [check_contract.py](check_contract.py) (unchanged from v0.1).
2. It runs the [oracle](test_protocol.py): the seventeen v0.1 traces carried over, and one named regression test per ruling.
3. It runs the [mutation check](mutate.py). Each entry reverts one ruling in a copy of the oracle and expects that ruling's test to fail.
4. D4 negative variant: the same profile without `connect policy.service to radio.grant`, generated again. `test_d4` must find that the model check fails and that the `Radio` refuses the request.
5. D4a negative variant: the `Grants` interface as c0f2176 had it, carrying `BindingWithdrawn`, generated again. `test_d4a` must find that a message type then rides two connections.
6. It generates v0.1 again, checks it against v0.1's own lock, and runs [v01_check.py](v01_check.py). That script shows each defect on v0.1: the [model checks](rulings.py) must fail on v0.1's graph, and v0.1's oracle must still behave as the review found.

The [workflow](../../../.github/workflows/service-contracts.yml) runs v0.1's and v0.2's checks.

## What changed from v0.1

| # | Model (package.art, component.art) | Oracle | Regression test |
|---|---|---|---|
| D1 | none: `Outcomes` already exists | Every submission gets one terminal `TuneOutcome` on the Outcomes port. A refusal is `DENIED` with its reason, kept in a separate store of four per caller and readable by `ReadOutcome` | `test_d1_refusal_recorded_and_sent` |
| D2 | none | A spent ID with the same content gets the recorded outcome again. With other content it is `CONFLICT`, and the record is not touched. Authority (permission, scope) is checked before any record is read, as in v0.1: a sender without it is answered in its own scope and neither spends nor reads the caller's IDs. The v0.1 tests that edited a refused request now take a new ID | `test_d2_spent_request_id` |
| D3 | none | `Caller` gives the System UI one allocator and one ordered send path for both dials. An ID at or below the high-water mark is `STALE` and recorded, and refusals raise the mark too | `test_d3_ids_increase_per_caller` |
| D4 | `ServiceGrant`, `GrantWithdrawn`; interface `Grants`; port `Experience.service` → `Radio.grant` | `Experience` (L8) sends a grant when an FM binding is applied, and a `GrantWithdrawn` when it is replaced or revoked. The `Radio` checks requests against the grant it holds. Delivery follows the generated graph | `test_d4_grant_reaches_radio_by_route`; negative variant |
| D4a | `GrantWithdrawn` is its own type: no message type rides more than one connection (Theia dispatches by type and names a broadcast group by the type alone). Counted: every type of a senderReceiver route and the request of a clientServer route; a call's reply returns on the call's correlation. Theia confirmed this from its dispatch code and a two-process test (theia main 6f4c4d99, s-e6ae0573): a reply is handed only to the waiting call, never to a `handle_cast`, even where both nodes handle that type as a cast. A request is not exempt: a node's inbound table has one entry per type, shared by casts and calls | none | `test_d4a_one_connection_per_type`; negative variant |
| D5 | `TuneStep.sequence` replaced by `first_sequence`, `last_sequence` | One request in flight per caller and service (`Caller.pending`), whichever control it came from. Turns that arrive meanwhile are summed per control; on the terminal outcome (`CONFIRMED`, `UNCONFIRMED`, `DENIED`) the next waiting control's sum goes out as one request with the expected revision read then; controls are served in the order their first waiting turn arrived. An outcome for another request does not free the slot | `test_d5_fast_turns_are_summed`, `test_d5_two_detents_two_steps` (the composed S01 trace), `test_d5_two_dials_one_caller` |
| D6 | Turns and receipts in one ordered stream from the host | A receipt with no `through_sequence` is reported `INVALID`, and one cut before a turn already seen is `STALE` | `test_d6_receipts_in_the_turn_stream` |
| D6a | `RawTurn` and `FaceReceipt` replaced by one type, `PhysicalEvent` (`kind` TURN or RECEIPT) with a `stream_sequence` the host stamps per device session; the device's own event `sequence` is kept | A gap or a reorder in the stream sequence is a missing turn: the binding stops until a fresh receipt, even where the device sequence looks whole | `test_d6a_stream_gap_or_reorder_is_a_missing_turn` |
| D7 | `Reason.DEFERRED = 14`; `BindingWithdrawn` on `Decisions` (L8 → L7) only | L7 reports `DEFERRED` at once and runs the gesture idle timer. L8 owns the apply timeout and, after `DEFERRED`, a bounded gesture limit, after which it withdraws the offer | `test_d7_deferred_then_applied_or_withdrawn` |
| D8 | `BindingDecision` renamed `BindingDescriptor` | the same | `test_d8_one_name_per_exchange` |
| D9 | header comment: every `*_ns` is `CLOCK_BOOTTIME` | Deadline = min(send time + operation budget, lease expiry) | `test_d9_deadline_from_the_budget` |
| D10 | `ZoomStep` drops `service_epoch`, `provider_session`, `catalog_revision` | A zoom step is fenced by binding revision and device session only | `test_d10_zoom_not_fenced_by_radio_scope` |

Dispatch IDs of the new or renamed types, from the lock: `BindingDescriptor` 0xb553, `BindingWithdrawn` 0x342c, `ServiceGrant` 0x9966, `GrantWithdrawn` 0x0aed, `PhysicalEvent` 0xfe18. The port that carries L8's offers to L7 keeps its v0.1 name, `Experience.grant`. The new port to the Radio is `Experience.service`.

## Host evidence and limits

22 December 2026, on the build machine. Artheia d210760, libprotoc 3.12.4, Python 3.10 (the integration workspace's environment).

- **The graph:** 5 nodes, 26 ports, 13 connections (v0.1's receipt route out, the grant route in), 17 message types and 5 enums. The lock has 67 lines.
- **`check.sh` result:**
  - 31 oracle tests pass: 17 carried from v0.1 and 14 ruling tests (three for D5, one each for D4a and D6a);
  - 26 of 26 mutations are killed;
  - the D4 variant refuses the request, and the D4a variant fails the one-connection check;
  - 6 of 6 model checks that apply to v0.1 fail on it (D4a does not apply: v0.1 had no type on two connections), and 8 of 8 v0.1 behaviours reproduce the review's findings;
  - v0.1's own `check.sh` still passes, unchanged.
- **Synthetic values.** The fake clock starts at 100 ns; the first lease expires at 200 ns. The ±8 detent bound applies per turn, and to a summed request ±8 times the number of turns in its range. The operation budget (30 ns), the apply timeout (20 ns), the gesture idle time (10 ns), the gesture limit (50 ns) and the four retained refusals are constants of these traces only, not proposed values. The real values are configuration (D7, D9) and are not set here.

| Host rule | Regression check |
|---|---|
| Exactly one terminal outcome per submission, refusals included | `test_d1`: refusals and an admitted request in one trace; refusals evict only refusals |
| A spent ID is never accepted with other content | `test_d2` |
| A sender without authority neither spends nor reads the caller's IDs | `test_d2`, second half |
| A refused ID raises the high-water mark | `test_d3`, second half |
| The Radio's grant comes only over `policy.service → radio.grant` | `test_d4` delivers messages by the routes in `graph.json`; the variant without the route refuses |
| No turn lost while a request is in flight, and no `BUSY` from turning fast, on one dial or two | `test_d5_*` |
| No message type on two connections | `test_d4a`; D4a variant |
| A lost or reordered stream message stops the binding | `test_d6a` |
| The cut is checked in the order of the one stream | `test_d6` |
| L8 can tell deferred from lost, and a gesture cannot hold an offer for ever; a receipt crossing a withdrawal grants nothing | `test_d7` |
| An unanswered request frees the slot after the budget, not the lease | `test_d9` |

**What this does not show.** It is a host oracle in Python, as v0.1 was. Nothing here is a result about Theia, TIPC, a socket or a board. What Theia's transport gives was read and measured by Theia's maintainer (IVX-API §2), and the amendments follow from it: one message type per connection (D4a), and one type with a stream sequence for the input stream, because Theia orders nothing between two types (D6a). Still open:

- which transport each connection uses: a broadcast (best effort, no order, nothing for a late joiner), a connected reference (ordered, chosen in handwritten node code) or a call. The oracle delivers in order and never loses a message unless a test drops one; the native stack in the integration workspace uses in-process mailboxes. The choice per connection is M0 close step 4;
- the 4 KiB cast limit for the new messages. Each is far below it, but measured only by the oracle's `wire()` and the native nanopb round trip;
- the real timer values, and the clock in a running system.

The integrated scenarios (M0 close step 3) and the transport evidence (step 4) are where those are shown.
