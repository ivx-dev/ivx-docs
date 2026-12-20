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
