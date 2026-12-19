# 3. Perotheia and the IVX component model

[Layer map](../README.md) · [Vehicle abstraction](../vehicle.md) · [AGL foundation](../agl.md) · [Types and ports](package.art) · [Composition](component.art)

**Design principle.** Perotheia is AUTOSAR-inspired and addresses selected Adaptive AUTOSAR responsibilities in the IVX architecture using Theia and its own Artheia language. Use the standard to identify responsibilities and external interoperability requirements. Define the actual system in typed messages, actors, ports, compositions and deployment constraints. There is no requirement to reproduce standard APIs internally, introduce SOAP, or turn each responsibility into a microservice. Formal conformance is outside this review.

## Concrete model

The two Artheia files describe a bounded part of the cockpit. The diagram below shows the native paths. The [second view](../nina/README.md) follows the ambient sample and the optional Nina request through the same composition. The model accepts vehicle speed and two distinct peripheral inputs. It permits a local audio request, represents a live comfort request as unavailable and exposes a read-only availability query. It contains no generic bus operation, arbitrary signal setter or diagnostics control port.

```mermaid
flowchart LR
  V["VehicleObserver"] -->|SpeedFeed| I["InteractionBoundary"]
  R["RotaryAdapter"] -->|PresenceFeed| I
  R -->|AudioSteps| I
  R -->|ComfortSteps| I
  I -->|VolumeRequests| A["AudioAuthority"]
  I -->|ComfortRequests| C["ReadOnlyComfort"]
  A -->|VolumeFeedback| R
  C -->|ComfortFeedback| R
  N["NativeClient"] -->|Availability query| I
```

| Constraint | How the model expresses it | Remaining runtime duty |
| --- | --- | --- |
| Vehicle observation only | VehicleObserver has two sender ports and no command receiver. | Authenticate publishers and subscribers. Check provenance, expiry and permissions. Restrict real broker grants independently. |
| Illustrative typed semantic routes | AudioStep and ComfortStep use distinct types and interfaces. Swapped wiring fails generation. | Verify physical identity, bind current mode, establish presence and reject duplicate or expired steps. |
| Local volume authority | Only AudioAuthority emits MediaVolumeState. An absolute state cannot be connected to the signed-delta port. | Confirm backend gain, enforce 0–100 percent, order feedback by revision and handle missing audio. |
| No live actuation | ReadOnlyComfort has only the typed ComfortUnavailable output. It cannot emit a successful command in this model. | Restrict broker credentials to observed values. Simulation must stay explicitly separate. |
| Scoped reading | VehiclePlugin adds vehicle identity to a typed sample. It has no command output. | Verify that discovery binds this source to this vehicle and isolates it from home data. |
| Delegation | Only MetisDirector can send AdmittedQuieter. Only CommandJournal can send RecordedLowerMusic. AudioReceipt and MusicObservation use different ports. | Consume a valid admission once, append before dispatch, recheck policy and correlate the actual effect. |
| Bounded native query | ReadAvailability returns speed quality and separate presence flags. It cannot carry an arbitrary command. | Enforce client authorization and timeout. A missing reply means unavailable. |

The fixed left-comfort/right-audio routes are a deliberately bounded historical fixture, not the IVX peripheral contract. Production follows IVX-HMI v0.2 and IVX-PLT: stable physical left/right identity, generic gesture events and L8 binding revisions; typed semantic requests are emitted only after binding resolution. Do not implement the fixture's role-specific ingress as a HAL API. A replacement executable model and tests for mid-gesture remapping, stale bindings, reconnect and Nina loss are required before implementation. Session and sequence are scoped to a producer and role. Reserve zero for uninitialized session and sequence. A fresh session invalidates prior events and feedback. Treat unknown origin or default quality as unavailable. Timestamps and deadlines use one host monotonic clock. A later cross-host binding must normalize clocks explicitly.

## Execution and management

Theia's [system model](https://github.com/perotheia/theia/blob/60e029ec796c860c53fffa669fd1106943b3a189/system/system.art) separates node, composition and cluster. A node is a thread with typed ports. A composition is a process. A cluster bundles compositions for distribution. The single study composition makes interface connections explicit without selecting the final deployment. The Nina nodes describe obligations at integration boundaries. They do not select a process layout or require a second world, log or director. NativeClient represents the client side of a contract. It does not embed the QML application into the supervisor.

Use [actor mailboxes](https://github.com/perotheia/theia/blob/60e029ec796c860c53fffa669fd1106943b3a189/platform/runtime/include/GenServer.hh) for local exchanges and the existing [Theia TIPC multiplexer](https://github.com/perotheia/theia/blob/60e029ec796c860c53fffa669fd1106943b3a189/platform/runtime/include/TipcMux.hh) for required process crossings. Keep timing-sensitive data distinct from operator management. No deterministic deadline or target TIPC availability is inferred from a valid model. Theia's [Com bridge](https://github.com/perotheia/theia/blob/60e029ec796c860c53fffa669fd1106943b3a189/services/com/README.md) exposes management views externally. It does not establish a vehicle SOME/IP or ara::com provider.

| Responsibility | Existing Theia model surface | IVX boundary |
| --- | --- | --- |
| Execution | [SupervisorControlIf, SupervisorEventIf, NodeReportIf](https://github.com/perotheia/theia/blob/60e029ec796c860c53fffa669fd1106943b3a189/system/supervisor/package.art) | One supervisor per assigned child. Keep native controls and upstream units separately owned. |
| Communication | [ComDaemon and ComGrpcProxy](https://github.com/perotheia/theia/blob/60e029ec796c860c53fffa669fd1106943b3a189/system/services/com/component.art) | Authorized management edge. Use typed actor connections internally. |
| State | [StateMgmtCtl and SmStateStream](https://github.com/perotheia/theia/blob/60e029ec796c860c53fffa669fd1106943b3a189/system/services/sm/package.art) | Quiesce before updates. State transitions do not grant vehicle authority. |
| Health | [PhmReportIf, PhmHealthStream, PhmCtlIf](https://github.com/perotheia/theia/blob/60e029ec796c860c53fffa669fd1106943b3a189/system/services/phm/package.art) | Observe liveness, timing and logical faults. Escalate through state policy without creating another restart loop. |
| Diagnostics and logging | [UdsIf](https://github.com/perotheia/theia/blob/60e029ec796c860c53fffa669fd1106943b3a189/system/services/diag/package.art) and [LogRecordStream](https://github.com/perotheia/theia/blob/60e029ec796c860c53fffa669fd1106943b3a189/system/services/log/package.art) | Restrict diagnostic authority. Record reason and correlation information without persisting private conversation content. |
| Persistency | [PerClientIf and PerManagerIf](https://github.com/perotheia/theia/blob/60e029ec796c860c53fffa669fd1106943b3a189/system/services/per/package.art) | Version configuration and snapshots. Never restore live grants or rotary deltas after restart. |
| Package lifecycle | [UpdateCtl and UcmProgressStream](https://github.com/perotheia/theia/blob/60e029ec796c860c53fffa669fd1106943b3a189/system/services/ucm/package.art) | Coordinate request, provisional health, confirm or cancel with the [recovery contract](../../integration.md#perotheiatheia). |

## Static verification

From this directory use [Artheia at the revision pinned by Theia](https://github.com/perotheia/artheia/tree/d210760983964d32170952e872aa094625d49aa0) and protoc. The model uses temporary addresses scoped to this example. No deployment address is reserved.

```sh
set -eu
out=$(mktemp -d)
artheia parse component.art
artheia check-addresses component.art
artheia gen-netgraph component.art --out "$out/graph.json"
artheia proto emit package.art --out "$out/schema"
protoc -I "$out/schema" --descriptor_set_out="$out/model.pb" "$out/schema/"*.proto
python3 check_model.py "$out/graph.json"
```

The model contains 12 nodes, 40 ports and 20 connections. The check compares declared owners, port directions and all permitted connections. It rejected four altered graphs with an extra vehicle input, a missing connection, an incorrect sender or a substituted comfort success message. A separate negative test swapping the left input to the audio interface failed with an interface mismatch. These are structural checks. They do not prove actor behavior, scheduling, physical wiring, authentication, latency or failover.
