# IVX — Communication and Process Deployment

| Document control | Value |
|---|---|
| Identifier | IVX-PLT-002 |
| Version | 0.1 · 21 December 2026 |
| Status | Proposed for review; no runtime or target qualification claimed |
| Parent | [IVX-PLT-001](IVX_Platform_and_Deployment_v0.1.md) |
| Related | [SW](../IVX-SW/) · [API](../IVX-API/) · [SEC](../IVX-SEC/) · [EXP](../IVX-EXP/) · [IMP](../IVX-IMP/) |

## 1. Scope and decisions

IVX retains three communication stacks. SHALL denotes a proposed normative requirement pending review. Perotheia is Adaptive AUTOSAR-inspired, not a claim of AUTOSAR conformance. SOME/IP and ara::com are not selected IVX implementation dependencies. Existing FlexRay access remains through the existing read-only gateway; no new vehicle write path is authorized.

| ID | Decision |
|---|---|
| PLT-COM-01 | Theia/Artheia typed component communication SHALL use native TIPC with Protobuf within and between Perotheia compute nodes. |
| PLT-COM-02 | Native AGL services SHALL retain their existing protocols. gRPC/Protobuf over HTTP/2 and TCP or Unix domain sockets is the selected interoperability approach where the upstream service supports it. D-Bus, Wayland, PipeWire and other native APIs remain intact. |
| PLT-COM-03 | Nina Presenter SHALL support an independently pluggable Qt-compatible presentation RPC adapter alongside its system-facing adapter. Exact Qt RPC technology and endpoint remain open. |
| PLT-COM-04 | Domain adapters SHALL translate at the IVX/AGL boundary; do not port upstream AGL to TIPC or create a generic unrestricted protocol bridge. |
| PLT-COM-05 | Each process SHALL have exactly one lifecycle owner; surface activation is distinct from process startup and restart. |
| PLT-COM-06 | Provider replacement SHALL preserve the logical domain contract, authority and failure semantics. |
| PLT-COM-07 | Artheia remains the IVX interface source of truth. Protobuf compatibility alone does not establish RPC interoperability or trust. |
| PLT-COM-08 | Transport selection SHALL NOT bypass API, SEC, EXP or domain service authority. |

## 2. Communication layers

| Domain | Interface and serialization | Middleware | Transport |
|---|---|---|---|
| Perotheia | Artheia, generated Protobuf | Theia component runtime | AF_TIPC |
| AGL interoperability | Upstream service .proto or native API | gRPC/HTTP/2 where supported | TCP or Unix domain sockets according to actual endpoint |
| Nina presentation | Versioned presentation contract | Qt-compatible RPC | Local socket or TCP; selection pending |
| Linux infrastructure | Native subsystem contracts | D-Bus, Wayland, PipeWire etc. | Existing sockets/shared memory as applicable |

No universal AGL transport is assumed. Verify each pinned upstream endpoint. TIPC performance is a design motivation, not a measured result; benchmark latency, jitter, throughput and CPU cost on the actual targets. TIPC cluster membership does not establish authorization.

## 3. Logical process topology

```mermaid
flowchart TD
  SD[systemd] --> TH[Theia supervisor]
  SD --> OS[AGL system infrastructure]
  TH --> L8[L8 Experience process]
  TH --> NP[Nina Presenter process]
  TH --> AD[IVX domain adapter processes]
  TH --> GUI[IVX Qt/QML cockpit candidate]
  L8 <-->|Artheia / TIPC| NP
  L8 <-->|Artheia / TIPC| AD
  L8 <-->|Typed L7/L8 interface| GUI
  NP <-->|Qt presentation RPC| GUI
  AD <-->|gRPC or native API| OS
  NR[Nina runtime] <-->|Nina external contract| NP
```

Arrows to supervised processes indicate lifecycle ownership, not data flow. The diagram is a proposed logical placement; Nina runtime deployment and exact L7/L8 binding must be confirmed. Native AGL applications may remain under the AGL launcher/systemd ownership arrangement. The cockpit may be Theia-owned only if compositor registration and AGL launch policy allow exclusive ownership. No dual restart policy.

## 4. Nina Presenter integration contract

Nina core SHALL remain independent of IVX, Qt and TIPC. Require independently configurable, concurrent system-facing and view-facing adapters, standalone/headless deployment, asynchronous bounded communication, external supervision, readiness, graceful shutdown, health and structured logs. The system-facing adapter maps Nina's external semantic contract to Artheia; the view-facing adapter exposes presentation state and interaction feedback to Qt. Nina runtime-to-presenter transport is upstream-owned and not assumed to be TIPC.

Use versioned snapshots and incremental updates, stable IDs, session/epoch, revision, correlation and expiry. Reject stale events after reconnect; do not replay operations. Distinguish requested, accepted, applied, visible, dismissed and failed presentation states. Preserve API request/result semantics and SEC authenticated identity, grants and revocation. L8 alone arbitrates activity, attention and bindings; L7 submits typed operations under the applied-binding contract; domain owners decide and confirm effects. Qt RPC cannot provide an alternate operation path or microphone grant. Native operation survives presenter or Nina failure. Exact upstream extension points remain blocked pending Nina implementation.

## 5. AGL adapters and progressive replacement

Keep upstream endpoints and lifecycle unchanged. Examples: audio via PipeWire/WirePlumber, Bluetooth via BlueZ D-Bus, vehicle observation via KUKSA, application/compositor management via supported AGL interfaces. Validate each API and endpoint against the pinned image. An IVX adapter owns translation, bounded queues, timeout/cancellation, correlation, error mapping, identity binding, snapshot recovery and stale-state handling. No automatic replay of uncertain operations. Native service remains authoritative for observed results. Except for the required KUKSA/VSS abstraction, later IVX-native implementations may replace an adapter/backend behind the same contract; no consumer rewrite or dual authority. Preserve independent safety cluster and live vehicle read-only boundary.

### 5.1 Required vehicle abstraction and parameter plane

KUKSA/VSS is an exception to optional backend replacement: it SHALL remain the required vehicle-platform-independent signal abstraction. Deploy the existing FlexRay gateway and KUKSA provider/mapper alongside IVX; gateway acquires/decodes, mapper filters and normalizes to pinned VSS, Databroker exposes authorized observations over gRPC, and IVX Vehicle Observer distributes typed Artheia/TIPC observations. Future Theia vehicle platforms may replace the provider only. No raw bus access or live vehicle writes. See [IVX-VEH §4](../IVX-VEH/IVX_Vehicle_Integration_v0.1.md#4-observation-pipeline-and-schema-boundaries).

Perotheia etcd is the persistent parameter plane, separate from live signal distribution. Verify the existing parameter service, key ownership, revisions, authentication, startup and outage behavior; do not write high-frequency telemetry or restore stale observations from etcd. Declare lifecycle owners for gateway, mapper, broker and parameter service individually. Exact mapper availability, gateway interface and etcd API are open implementation verification items.

## 6. Build, deployment and M0 acceptance

Bazel/Bzlmod builds and tests shared C++/Qt/QML, Artheia-generated interfaces and Theia components. BitBake integrates artifacts into AGL images. SITL uses the same production components with fake external providers; Python tooling is permitted, not a Python cockpit. Pin source revisions and toolchains.

| Test | Required M0 evidence |
|---|---|
| PLT-COM-T01 | Two distinct Theia-supervised host processes exchange generated Protobuf request/result over actual AF_TIPC; record PIDs, configuration, revisions and trace. |
| PLT-COM-T02 | Domain adapter exchanges typed requests/results with a simulated AGL-compatible gRPC endpoint; test timeout, disconnect and uncertain outcome. No upstream AGL modification. |
| PLT-COM-T03 | Native Qt/C++ smoke application uses shared production interface and fake presentation adapter; verify reconnect snapshot and stale event rejection. Actual Nina adapter remains separately BLOCKED until upstream is available. |
| PLT-COM-T04 | Deployment inventory lists process, executable, owner, endpoint, startup/readiness, restart and dependencies; exercise restart without duplicate owner or replay. |
| PLT-COM-T05 | Build dependency audit excludes SOME/IP and ara::com as IVX implementation dependencies; verify read-only vehicle policy and no alternate operation path. |
| PLT-COM-T06 | Rerun M0 golden scenarios and existing G0 checks from clean pinned checkout; archive evidence. |

The simulated gRPC endpoint in T02 need not be KUKSA. The real KUKSA/VSS mapper SITL slice is a separate vehicle work package before M4; do not confuse generic gRPC smoke evidence with vehicle integration evidence.

Host tests do not qualify cross-board TIPC, target kernel/bearers, real AGL endpoints, Nina integration, security enforcement, timing or hardware. Record these separately as NOT_RUN/BLOCKED until evidence exists. Target qualification includes multi-node loss/rejoin, endpoint access control, lifecycle and resource budgets. No silent transport substitution when a mandatory host test is blocked.

## 7. Review questions and references

Confirm Qt RPC technology, Nina upstream adapter contract, AGL compositor/launcher ownership, TIPC target configuration and per-service endpoint/security profiles before freezing deployment. Review API/SEC compatibility and update G0 source lock after merge.

References: [AGL Vimba documentation](https://docs.automotivelinux.org/en/vimba/) (verify selected release endpoints during implementation); [Theia](https://github.com/perotheia/theia); [Artheia](https://github.com/perotheia/artheia). Pin exact revisions in integration manifests. This document selects architecture, not evidence of working upstream integration.
