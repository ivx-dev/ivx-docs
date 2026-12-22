# Native control contract profile · IVX-API-001 v0.1

[Design](../../../design/IVX-API/IVX_Service_and_Interface_Contracts_v0.1.md) · [Interface register](../README.md) · [Original Artheia study](../../../research/agl/models/perotheia/)

This profile replaces the fixed left-comfort and right-audio example for dynamic control review. Five logical nodes share one review composition. The physical host exposes unsigned session and sequence counters and signed turns. L8 selects the target, L7 applies it, Radio receives only tune steps and the map camera receives only zoom steps. The graph exposes no generic invocation or vehicle writer.

## Reproduce

Use Python 3.10+, [Artheia d210760](https://github.com/perotheia/artheia/tree/d210760983964d32170952e872aa094625d49aa0) on the Python import path, `protoc` and Python `protobuf`. From the repository root run

```sh
sh architecture/interfaces/v0.1/check.sh
```

The [GitHub Actions workflow](../../../.github/workflows/service-contracts.yml) checks out the pinned generator with read-only permissions. To reproduce the CLI subset with an existing checkout at that revision, use a fresh Python virtual environment, install [its pinned dependencies](ci-requirements.txt) and run from the documentation repository root.

```sh
python3 -m pip install --no-deps -r architecture/interfaces/v0.1/ci-requirements.txt
export PYTHONPATH=/absolute/path/to/artheia
sh architecture/interfaces/v0.1/check.sh
```

The [runner](check.sh) parses [component.art](component.art), checks address uniqueness and emits a netgraph. It generates protobuf sources from [package.art](package.art) into a temporary directory. The [compatibility check](check_contract.py) reads compiled descriptors and compares the node owners, typed ports, routes, fields, enums and candidate dispatch IDs against [contract.lock](contract.lock). A mismatch fails before the [behavioral tests](test_protocol.py). Review the generated diff against the prior released baseline before changing the lock. Never update it automatically in CI.

## Source and deployment constraints

The [Theia revision used in the original investigation](https://github.com/perotheia/theia/tree/60e029ec796c860c53fffa669fd1106943b3a189) pins the same generator.

| Source | Observed constraint | Review rule |
|---|---|---|
| [GenServer](https://github.com/perotheia/theia/blob/60e029ec796c860c53fffa669fd1106943b3a189/platform/runtime/include/GenServer.hh#L1-L25) | Calls block a caller. Casts are asynchronous. | Use calls for bounded discovery, snapshot and outcome lookup. A cast needs separate outcome evidence. |
| [Message header](https://github.com/perotheia/theia/blob/60e029ec796c860c53fffa669fd1106943b3a189/platform/runtime/include/TheiaMsgHeader.hh) and [NodeRef](https://github.com/perotheia/theia/blob/60e029ec796c860c53fffa669fd1106943b3a189/platform/runtime/include/NodeRef.hh#L185-L214) | The header is 24 bytes. The outbound cast buffer is 4 KiB. Cast correlation may be zero. | Cap fixture payloads at 4 KiB, carry operation IDs in the message and test the actual endpoint limits before deployment. |
| [RemoteCodec](https://github.com/perotheia/theia/blob/60e029ec796c860c53fffa669fd1106943b3a189/platform/runtime/include/RemoteCodec.hh#L29-L45) and [probe spelling](https://github.com/perotheia/artheia/blob/d210760983964d32170952e872aa094625d49aa0/artheia/gen_server/probe/wire.py#L28-L39) | The runtime uses a 16-bit dispatch ID based on the generated type name. | The lock predicts IDs for this package and rejects duplicate or zero IDs. Compare actual generated registrations for the complete target composition before allocating endpoints. |
| [TipcMux](https://github.com/perotheia/theia/blob/60e029ec796c860c53fffa669fd1106943b3a189/platform/runtime/include/TipcMux.hh#L102-L119) | Optional conflation uses one mailbox slot per message type. | A single shared turn type can carry two controls. Never enable conflation on it. Use a scoped replacement policy only for independently complete snapshots. |

## Host evidence and limits

20 December 2026 · Artheia d210760, libprotoc 3.12.4. The graph contained 5 nodes, 26 ports, 13 connections, 15 message types and 4 enums. Seventeen synthetic tests exercise negotiation, typed message round trips, lookup, stale scopes, acknowledgement, gaps, one active gesture, Nina loss, duplicate operations and late effects. The fake clock starts at 100 ns. The initial grant expires at 200 ns. Recovery fixtures use fresh grants with later deadlines. The ±8 detent bound, synthetic band and time limits apply only to these traces.

| Host rule | Regression check |
|---|---|
| A shared monotonic ID allocator serves one principal. The fixture serializes new admissions in increasing ID order. | Right and left turns and a reconnected device all use event sequence 11. Each gets its own request and observable result. |
| One active slot and a bounded result table are independent. Retain records through the deadline plus a synthetic 20 ns. Preserve an admitted-ID high-water mark after eviction. | Distinct tunes complete sequentially. A full table returns busy. Lookup survives completion, eviction returns no record and an expired ID cannot be dispatched again. |
| A mirror tracks the current sequence and revision. Gaps and conflicting duplicates suspend input. Uncertainty clears the current value until a fresh snapshot reconciles it. | Reject old, future and mismatched observations. A fresh snapshot allows a new request without modifying the previous terminal result. |
| Provider, service, catalogue, permission and profile invalidation override held gestures. | Revoke active, pending and deferred bindings. Stale decisions and receipts cannot restore them. |

For API-T06/07 the fake service reads a trusted local view of the applied dial grant. It checks the sequence cut and rejects a withdrawn revision even for a newly allocated ID. A separate radio mirror supplies the shell’s current expected state revision. Two consecutive gestures use revisions 29 and 30 under binding 41. The Nina recovery trace rejects 41 after restoring 43 and checks the confirmed outcome. A missing provider callback expires on an injected clock tick. The local checks do not qualify distributed grant propagation, callback scheduling or actual hardware.

Two temporary negative variants were also checked. Wiring `shell.tune` to `camera.zoom` failed interface checking. Narrowing `TuneStep.request_id` to uint32 produced a lock mismatch. Neither variant is part of the accepted graph.

The fake assumes a trusted host sequence cut, a known caller, one active gesture per device, a fixed plan and one process. It omits presentation assets, the full L8 descriptor, real timers, concurrent producers, persistent journals, hardware and security enforcement. Address uniqueness is local to this example. The tests do not establish C++ codec interoperability, an AF_TIPC socket, firmware support, authentication or timing on either board.

## Defects found by composing the traces · 22 December 2026

An independent review ran the oracle's parts together instead of one trace at a time. The seventeen tests still pass; each row below is a behaviour the tests do not reach. The probes drove the unmodified `test_protocol.py` classes. Until a row is closed, do not build a wire binding on the rule it concerns. Rows marked *decision* need an owner choice before the model changes.

| # | What happens | Why it matters | To close |
|---|---|---|---|
| D1 | `Tuning` is a one-way `senderReceiver` port, while the oracle's `submit()` returns the refusal reason to its caller as a Python return value. A refused request leaves no record: an invalid `TuneStep` is refused, and `Lookup` then answers `NOT_FOUND`. | API §6 requires a recorded `DENIED` with a reason, and INF relies on `BUSY`. On a real cast the caller would never learn of a refusal. | *Decision:* make `Tuning` a call that returns the outcome, or record pre-admission refusals so `Lookup` returns them. |
| D2 | After a refusal, the same request ID with different content is accepted and dispatched. Two tests rely on this by editing a refused operation in place. | It contradicts "never rewrite a submitted request" (EXP §7.3) and `CONFLICT` for changed content (API §6). | Tests allocate a new request ID; state in API §6 that a refused ID is never reused. |
| D3 | Admission uses a high-water mark of request IDs. With two dials, when ID 1002 is admitted first, the never-seen ID 1001 is `STALE` and has no record. | API §4 only asks for unique IDs. The eviction rule works only if IDs increase per caller, which nothing states and concurrent producers break. | *Decision:* require strictly increasing IDs per caller incarnation and service epoch, or bound reuse another way. |
| D4 | The service's check of the applied binding reads the dial object's memory (`self.bindings`). The `Radio` node has no port that delivers a binding or its withdrawal. | API §7 says the service gets the applied grant "from trusted policy". In the model no message carries it, so a distributed service cannot make the check. | *Decision:* name who delivers the applied grant to the service, or reduce the service's check to permission and expected revision. |
| D5 | Composed with the service, the S01 trace loses a detent: turn 11 is admitted, turn 12 is `BUSY` while 11 is pending and `STALE` after 11 confirms. One dispatch for two detents. | A relative step that carries the expected state revision, with one request in flight, yields one step per confirmation. Fast turning drops steps. | *Decision:* L7 accumulates detents while a request is pending and sends one new request, or relative steps stop carrying the expected revision. |
| D6 | `RawTurn` and `FaceReceipt` arrive on separate ports. If turn 15 arrives before the receipt that cuts at 14, the binding never activates, later turns are dropped and L8 is not told. A receipt with no `through_sequence` activates the binding. | The cut assumes one ordered stream per device, which the model does not give. | State in API §7 that receipt and turns share one ordered stream per device session, and fail the application explicitly otherwise. Verify against Theia's ordering. |
| D7 | Deferral ("defer until the gesture ends") has no message, `Reason` has no deferred value, `RawTurn` has no gesture-end marker, and the apply timeout names no clock. | L8 can time out a binding that L7 later activates. | *Decision:* name the owner of the apply timeout and of the gesture idle timer; add the deferred outcome. |
| D8 | `BindingDecision` in the model is the L8→L7 message that EXP calls `BindingDescriptor`; EXP uses `BindingDecision` for the Nina↔L8 exchange. | Two exchanges share one name. | Rename the model message to `BindingDescriptor` and regenerate the lock. |
| D9 | The operation deadline is copied from the binding lease expiry (`deadline_ns = valid_until_ns`). | An unanswered tune holds the single in-flight slot until the lease ends. No document names the clock; a monotonic clock that stops in suspend also lets leases outlive a sleep. | *Decision:* a per-request deadline set by the caller, and one named clock (`CLOCK_BOOTTIME` on Linux). |
| D10 | `ZoomStep` carries `service_epoch`, `provider_session` and `catalog_revision`, which the oracle fills from the radio's scope. | The map camera is owned by the HMI (INF §2); the radio's scope does not fence it. | *Decision:* drop the fields or define the map owner's scope. |

D2, D3, D5, D6 and D9 were reproduced on 22 December with the probes kept on the review subject. None of them is a result about Theia, a socket or a board.

### Rulings · 22 December 2026

The owner delegated these decisions to the integration controller. They are implemented as **profile v0.2** in a new directory beside this one. v0.1 stays as it is: its lock digest is pinned by the integration manifest and by G0 evidence, so it is not edited.

| # | Ruling | Why this and not the alternative |
|---|---|---|
| D1 | `Tuning` stays a cast. Every submitted request gets exactly one terminal `TuneOutcome` on the existing `Outcomes` port, refusals before admission included, and `OutcomeQuery` returns it while it is retained. Refusals are kept in their own bounded store per caller, separate from the store of admitted operations. | A call would block the caller, which is the UI, for the length of a tune. A separate store keeps a flood of invalid requests from evicting real results. |
| D2 | A request ID is spent once it has been submitted, whatever the outcome. The same ID with different content is `CONFLICT`; the same ID with the same content returns the recorded outcome. The tests allocate a new ID after a refusal. | This is what API §6 already says; the oracle disagreed with it. |
| D3 | Request IDs increase strictly per caller incarnation within a service epoch, and a caller submits in allocation order. One process with several controls (the System UI with two dials) is one caller with one allocator and one ordered send path. An ID at or below the caller's high-water mark that has no record is refused `STALE`, and under D1 that refusal is recorded. | The bounded table needs a high-water mark to forget safely. A caller that cannot keep its own sends ordered is defective, and the rule makes that visible instead of silent. |
| D4 | L8 delivers each grant and each withdrawal to the service that owns the target, on a new port from `Experience` to `Radio`. The grant carries the control, target, binding revision and validity. A request carries its binding revision, and the service checks it against the grant it holds. The sequence cut stays L7's check: only L7 sees the turns. | L8 is the one decision writer, so the service hears the decision from it and no longer depends on the memory of the process it is supposed to check. |
| D5 | While a request is in flight, L7 accumulates the detents that arrive and sends them as **one** request when the confirmation comes, with the signed sum, the first and last event sequence, and the expected state revision read at send time. `TuneStep` gains the sequence range. Nothing is dropped, and `BUSY` is no longer a normal answer to turning fast. | Dropping the expected revision from relative steps would let a step apply to a state the user never saw. Accumulating keeps the fence and loses no input. |
| D6 | Turns and face receipts for one device session travel on one ordered stream: `FaceReceipt` moves onto the `Physical` interface beside `RawTurn`. A receipt with no `through_sequence` is `INVALID` and activates nothing. | The cut means "after this turn", which has a meaning only within one order. |
| D7 | L8 owns the apply timeout, on its lease clock. L7 owns the gesture idle timer (a named configuration value) because only L7 sees the turns. When L7 defers an application because a gesture is active, it says so at once with a `DEFERRED` receipt state; L8 then waits up to a bounded gesture limit and withdraws the offer if it passes. | Each timer sits with the party that can observe its condition, and L8 can tell "deferred" from "lost". |
| D8 | The model's `BindingDecision` is renamed `BindingDescriptor`. `BindingDecision` remains EXP's name for the Nina to L8 exchange. | One name, one exchange. |
| D9 | The caller sets a deadline per request: the earlier of now plus an operation budget (a named configuration value) and the lease expiry. Every expiry in the profile is measured on one named clock, `CLOCK_BOOTTIME` on Linux. | An unanswered request then frees the in-flight slot after the budget, and a lease cannot outlive a suspend. |
| D10 | `ZoomStep` loses `service_epoch`, `provider_session` and `catalog_revision`. The map camera is local to the HMI, so a zoom step is fenced by binding revision and device session only. | The radio's scope says nothing about the map. |

API §6 and §7, INF §6 and EXP §7 are aligned to these rulings when v0.2 lands, so the prose and the profile change together.
