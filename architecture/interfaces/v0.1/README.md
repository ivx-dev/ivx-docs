# Native control contract profile · IVX-API-001 v0.1

[Design](../../../design/IVX-API/IVX_Service_and_Interface_Contracts_v0.1.md) · [Interface register](../README.md) · [Original Artheia study](../../../research/agl/models/perotheia/)

This profile replaces the fixed left-comfort and right-audio example for dynamic control review. Five logical nodes share one review composition. The physical host exposes unsigned session and sequence counters and signed turns. L8 selects the target, L7 applies it, Radio receives only tune steps and the map camera receives only zoom steps. The graph exposes no generic invocation or vehicle writer.

## Reproduce

Use Python 3.10+, [Artheia d210760](https://github.com/perotheia/artheia/tree/d210760983964d32170952e872aa094625d49aa0) on PATH, `protoc` and Python `protobuf`. From the repository root run

```sh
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

20 December 2026 · Artheia d210760, libprotoc 3.12.4. The graph contained 5 nodes, 26 ports, 13 connections, 15 message types and 4 enums. Ten synthetic tests exercise negotiation, typed message round trips, lookup, stale scopes, acknowledgement, gaps, one active gesture, Nina loss, duplicate operations and late effects. The fake clock starts at 100 ns and expires at 200 ns. The ±8 detent bound, synthetic band, one request slot and fixed profile apply only to these traces.

Two temporary negative variants were also checked. Wiring `shell.tune` to `camera.zoom` failed interface checking. Narrowing `TuneStep.request_id` to uint32 produced a lock mismatch. Neither variant is part of the accepted graph.

The fake assumes a trusted host sequence cut, a known caller, one active control, a fixed plan and one process. It omits presentation assets, the full L8 descriptor, real timers, concurrent producers, persistent journals, hardware and security enforcement. Address uniqueness is local to this example. The tests do not establish C++ codec interoperability, an AF_TIPC socket, firmware support, authentication or timing on either board.
