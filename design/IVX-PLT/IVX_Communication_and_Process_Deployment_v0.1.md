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
| PLT-COM-01 | Artheia defines typed ports and permitted connections. Within a process use Theia local typed mailboxes; across IVX-managed Theia processes use generated RemoteCodec with Protobuf over AF_TIPC. TIPC is used as a node-local cluster: the firewall admits no TIPC traffic from outside the device, and the debug interface is the only way in, so it SHALL be absent or authenticated in a production image. That closes the network side. On the device TIPC still gives no peer identity (it has no `SO_PEERCRED` equivalent, and any local process may bind or connect to a service type), so a process that runs content IVX does not control (the content WebView's renderer, a projection receiver runtime, a third-party application) SHALL be started without access to the address family, for example with systemd `RestrictAddressFamilies=~AF_TIPC`. The official AGL 22.0.1 Pi 4 image ships no TIPC kernel module; the kernel option has to be enabled in the IVX image. Cross-host deployment requires separate qualification. |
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
| Perotheia | Artheia typed ports; generated Protobuf for remote binding | Theia local mailbox / RemoteCodec | In-process mailbox / AF_TIPC across processes |
| AGL interoperability | Upstream service .proto or native API | gRPC/HTTP/2 where supported | TCP or Unix domain sockets according to actual endpoint |
| Nina presentation | Versioned presentation contract | Qt-compatible RPC | Local socket or TCP; selection pending |
| Linux infrastructure | Native subsystem contracts | D-Bus, Wayland, PipeWire etc. | Existing sockets/shared memory as applicable |

Deployment SHALL declare process placement, allowed peers, endpoint IDs, codecs, size limits and verified principals; reject undeclared routes and duplicate owners before launch. Preserve operation ID, scope, deadline and outcome across bindings. Retain the deterministic local profile and generate a remote profile of the same contracts. No universal AGL transport is assumed. Verify each pinned upstream endpoint. TIPC performance is a design motivation, not a measured result; benchmark latency, jitter, throughput and CPU cost on the actual targets. TIPC cluster membership does not establish authorization.

## 3. Logical communication and lifecycle ownership

```mermaid
flowchart LR
  N[Nina runtime] <--> S[Nina system adapter]
  N <--> P[Nina presentation adapter]
  S -->|Presentation request| E[L8 Experience]
  E -->|Decision and binding| H[L7 native Shell]
  H -->|Applied or dismissed| E
  P -->|Versioned view data| H
  H -->|Scoped feedback to registered initiator| P
  H <-->|Native operation and outcome| D[L5 domain owner]
  S <-->|Delegated operation and outcome| D
  D <-->|Provider contract| A[Domain adapter]
  A <-->|Upstream protocol| B[Native AGL provider]
```

Logical roles may be co-located. L8 is not a command router. A physical turn produces one L7 submission under the applied binding; a card returns a typed selection to exactly one registered initiator, which alone may submit the resulting action. Preserve Nina semantic authorization and independent domain checks. L5 serializes operations and decides outcomes from provider evidence.

| Process | Default lifecycle owner |
|---|---|
| Theia supervisor, AGL infrastructure, unit-backed cockpit | systemd |
| L8, assigned domain workers and IVX adapters, Nina's agent and its headless adapters | Theia |
| Nina's persona window (`nina-car`, `ivx.persona/1`) | System UI, as its child (HMI-ADR-031) |
| Native AGL applications | Declared upstream owner; AGL activation client requests launch, not independent restart |
| Nina runtime | External owner to be declared before deployment; absent in M0 SITL |
| Gateway, mapper, broker, PER and etcd | Declare actual owner per executable in deployment inventory; no duplicate restart policy |

Follow [PLT-001 §5](IVX_Platform_and_Deployment_v0.1.md#5-startup-supervision-and-recovery). **Measured on Theia `8271ece` by its maintainer on 22 December 2026 (host, x86-64):** four crashes of one child within five seconds make its sub-supervisor escalate; the supervisor then stops every child, a healthy sibling in another branch included, and its process stays alive with no children, so systemd sees no failure and restarts nothing. The supervisor is modelled on Erlang/OTP's (the owner, 22 December 2026), and its specification is not in question: a supervisor whose restart intensity is exceeded stops its children and ends, and its parent deals with that as with any child. Two things follow. Staying alive after the top supervisor has ended is a defect against that model, in which the node goes down and whatever started it starts it again. And how far one failure reaches is decided by the tree and its intensities, which are IVX's deployment: today's manifest keeps every service in one `services_sup`, so one failing service takes all of them. The stop of a sibling in another branch is the engine's: when a sub-supervisor exceeds its intensity the whole tree is asked to end, without the parent's strategy being consulted (read in `platform/supervisor/impl/core/runtime.cpp` at `8271ece` by the image's maintainer). The owner's decision, as Theia's maintainer and the image's maintainer both report it: the supervisor's policies stay as they are, and one group over its budget restarts the whole stack through systemd. So IVX plans for exactly that: a service that crashes four times in five seconds costs a restart of all Theia services, and IVX does not design sub-trees to contain it. On that host PER aborted at start when etcd did not answer, and under the supervisor that alone took the stack down. **On the emulator image** (the same Theia packages, the image's own etcd client library) the escalation is confirmed: one child killed repeatedly ends with none of the 13 children and the unit still active. PER without etcd is not: there all 13 services, PER included, came up and stayed up with etcd masked. The difference is the etcd client library, as the owner recalled: Theia's checkout builds its vendored client (0.2.14), whose constructor throws when etcd does not answer; the image has 0.15.4, whose constructor does not, but its watch is then dead. So in today's image PER starts without etcd, reports its backend healthy, and delivers no configuration change until it is restarted. The fix for both is merged (Theia `target/agl` `075a402`, 22 December 2026: PER survives an etcd outage); PLT-COM-T07 stays open until the image is built from it and shows a change delivered after etcd was stopped and started. From Theia `target/agl` `075a402` the supervisor's process exits with a failure when it escalates, so systemd sees it. Its unit restarts it always and never gives up (`Restart=always`, and `StartLimitIntervalSec=0` in the `[Unit]` section, where systemd reads it): the owner's instruction as Theia's maintainer reports it. Until the image is built from that commit: etcd is started and answering before the supervisor's unit starts, and a boot check counts the supervisor's children. IVX's manifest keeps its one group of services. 

**Who supervises what (the owner's decision of 22 December 2026).** systemd starts Theia's supervisor, and every daemon, service and user component that IVX brings runs under that supervisor: the platform services, the System UI, the audio service, Nina's agent, the plugin hosts and the system parts IVX adds, such as the player. Theia's design has no node outside the supervisor, and a daemon that can crash outside any supervision the product controls is what this rules out. What AGL ships as its own services (the compositor, PipeWire and WirePlumber, the databroker, the application launcher) stays systemd's: IVX controls what it can and accepts what it cannot. This replaces the earlier placement of plugin hosts and system parts in systemd units of their own.

What the move needs from the supervisor is asked of Theia's maintainer first; none of it changes the supervisor's policies:

| Need | Why |
|---|---|
| A child that is not a Theia node | The player and the Qt System UI send no heartbeat today and read no `--tipc` argument |
| Children started and stopped at run time | A plugin installed, enabled or disabled after boot; with socket activation gone, a host is started because IVI Core asks for it |
| A restart type per child, as OTP has them (permanent, transient, temporary) | A plugin host that keeps crashing must stay down and be reported, and must not spend the budget whose end restarts the whole stack, the System UI and the sound with it |
| A user and privileges per child | The System UI runs as the session's user, on the compositor's socket; plugin hosts should not run as it |
| Which child a process is | The audio service identified a caller and a stream by the systemd unit of its process; it needs the same answer from the supervisor |
| Order against AGL's units | The System UI needs the compositor, the audio service needs PipeWire; both are systemd's |
| The supervisor's own start must not hold back the first picture | In today's image the supervisor's unit starts only when the device certificate exists, etcd answers and the network is online (read in meta-ivx-emu `247065f`, not tested). With the System UI as its child, a car that is not provisioned, has a broken etcd or no network would show no Home, and no screen to provision it from. Those waits have to move inside the tree, to the services that need them, without spending a restart budget; the first frame and the recovery path depend on none of them (PLT-003) |

Until those are answered the units built so far stay as they are on development images, and nothing new is built on socket activation or on a property only a systemd unit has.

 Theia-owned cockpit is an alternative profile pending launcher/compositor evidence. One Theia supervisor with two independently restartable children satisfies T01. Lifecycle and surface activation are separate.

## 4. Nina Presenter integration contract

Nina core SHALL remain independent of IVX, Qt and TIPC. Require independently configurable, concurrent system-facing and view-facing adapters, standalone/headless deployment, asynchronous bounded communication, external supervision, readiness, graceful shutdown, health and structured logs. The system-facing adapter maps Nina's external semantic contract to Artheia; the view-facing adapter exposes presentation state and interaction feedback to Qt. Nina runtime-to-presenter transport is upstream-owned and not assumed to be TIPC.

**Go processes on Theia (owner's direction, 22 December 2026).** nina-car and the plugin host are Go; Theia's runtime is C++ and intentionally slim. Go processes join Theia through a Go runtime that is a port of the C++ one, generated from the same Artheia model and compatible on the wire, and not by wrapping the C++ runtime. The port is Theia's work; IVX asks that it needs no cgo, is importable as a Go module without Bazel, and is checked against the C++ runtime by an interoperability test. Until it exists, Nina's system-facing adapter and the plugin host reach IVX through the local sockets their own contracts define.

Use versioned snapshots and incremental updates, stable IDs, session/epoch, revision, correlation and expiry. Reject stale events after reconnect; do not replay operations. Distinguish requested, accepted, applied, visible, dismissed and failed presentation states. Preserve API request/result semantics and SEC authenticated identity, grants and revocation. L8 alone arbitrates activity, attention and bindings; L7 submits typed operations under the applied-binding contract; domain owners decide and confirm effects. Qt RPC cannot provide an alternate operation path or microphone grant. Native operation survives presenter or Nina failure. Exact upstream extension points remain blocked pending Nina implementation.

L7 SHALL join view data and L8 decision regardless of arrival order. Display actionable content only when the unexpired decision matches presentation ID, initiator session, activity, profile, policy epoch and authorized content revision. Changed actionable options require a matching decision; revoke dependent content and reject queued input on owner loss, revocation or profile change. Reconnect requires verified snapshot and current policy; never replay selections. Keep eligibility, applied/visible state, choice and business outcome distinct. View channel carries bounded feedback only, not arbitrary code, capture grants or domain commands. M0 uses fake Presenter; upstream extension and Qt RPC remain open.

## 5. AGL adapters and progressive replacement

Keep upstream endpoints and lifecycle unchanged. Examples: audio via PipeWire/WirePlumber, Bluetooth via BlueZ D-Bus, vehicle observation via KUKSA, application/compositor management via supported AGL interfaces. Validate each API and endpoint against the pinned image. An IVX adapter owns translation, bounded queues, timeout/cancellation, correlation, error mapping, identity binding, snapshot recovery and stale-state handling. No automatic replay of uncertain operations. Native service remains authoritative for observed results. Except for the required KUKSA/VSS abstraction, later IVX-native implementations may replace an adapter/backend behind the same contract; no consumer rewrite or dual authority. Preserve independent safety cluster and live vehicle read-only boundary.

T02 is connectivity-only: use a pinned upstream gRPC schema and simulated endpoint to demonstrate connection, typed read/response, bounded timeout, disconnect and reconnection. Record protocol revision, endpoint and receiver-side trace. Domain behavior and operation confirmation remain in the owning subsystem specifications.

### 5.1 Required vehicle abstraction and parameter plane

KUKSA/VSS is an exception to optional backend replacement: it SHALL remain the required vehicle-platform-independent signal abstraction. Deploy the existing FlexRay gateway and KUKSA provider/mapper alongside IVX; gateway acquires/decodes, mapper filters and normalizes to pinned VSS, Databroker exposes authorized observations over gRPC, and IVX Vehicle Observer distributes typed Artheia observations using the placement-specific binding. Future Theia vehicle platforms may replace the provider only. No raw bus access or live vehicle writes. See [IVX-VEH §4](../IVX-VEH/IVX_Vehicle_Integration_v0.1.md#4-observation-pipeline-and-schema-boundaries).

IVX uses Perotheia's typed PER persistency service for mutable runtime configuration (GetConfig, PutConfig, WatchConfig); PER owns access to the selected etcd backend. Where that etcd runs is open: the official AGL image has no etcd, the emulator image adds one on the device, and IVX-PLT-003 assumes remote etcd may be unavailable. Static deployment parameters are generated per-component JSON read at boot, not mutable PER state. Live observations remain in the gateway/mapper/KUKSA/observer path, never restored from configuration. Each configuration class declares writer, schema, data revision checks (distinct from schema digest), and unavailable-storage policy. Degraded memory fallback cannot substantiate durability; permissions and mappings must not silently adopt volatile settings. Treat ConfigUpdated as invalidation, not a revision-bearing update; after gaps/restart obtain a fresh typed snapshot and verify revision where supported, otherwise block revision-sensitive use until verified. Test etcd unavailable at boot, accepted volatile write, restart and resynchronization; report durable versus volatile explicitly. See [PER contract](https://github.com/perotheia/theia/blob/6f4c4d991d7e229252c1fc46a70fafd5f5419c7c/system/services/per/package.art), [PerClient](https://github.com/perotheia/theia/blob/6f4c4d991d7e229252c1fc46a70fafd5f5419c7c/services/per/impl/PerClient_handlers.cc) and [runtime events](https://github.com/perotheia/theia/blob/6f4c4d991d7e229252c1fc46a70fafd5f5419c7c/system/platform/runtime/package.art) cited in the review; verify actual integration pin. Declare lifecycle owners individually.

## 6. Build, deployment and M0 acceptance

Bazel/Bzlmod builds and tests shared C++/Qt/QML, Artheia-generated interfaces and Theia components. BitBake integrates artifacts into AGL images. SITL uses the same production components with fake external providers; Python tooling is permitted, not a Python cockpit. Pin source revisions and toolchains.

| Test | Required M0 evidence |
|---|---|
| PLT-COM-T01 | One supervisor, two independently restartable PIDs, registered AF_TIPC endpoints, generated remote routes, typed read/response and asynchronous event with receiver trace; disable route and require failure without local fallback. Remote cast return is not delivery proof. Preserve local regression profile; remote NOT_RUN until passed, BLOCKED if capability missing. |
| PLT-COM-T02 | Using a pinned upstream gRPC schema and simulated endpoint, demonstrate connection, typed read and response, bounded timeout, disconnect and successful reconnection. Record endpoint, protocol revision and receiver-side trace. |
| PLT-COM-T03 | Native Qt/C++ fake Presenter: opposite arrival orders, changed option, stale click, reconnect and native survival; preserve AC05 interactive dial-to-radio. Actual Nina integration separately BLOCKED. |
| PLT-COM-T04 | Inventory process, executable, owner, endpoint, readiness, restart and dependencies; a duplicate owner is prevented by construction (one address per node in the graph, each program started once by the supervisor; owner's decision of 23 December 2026) and seen by the inventory if one appears; restart affected child after dispatch, fence old generations and require fresh synchronization. |
| PLT-COM-T05 | Audit selected direct/transitive dependencies for SOME/IP and ara::com separately from negative tests proving zero unauthorized commands, capture and vehicle writes. |
| PLT-COM-T06 | One clean candidate, named by its `ivx` commit (until 25 December 2026: "pinned candidate"); report legacy suite and integrated S01–S08 separately, link IMP, VAL-G0 and requirements register. Archive evidence. |
| PLT-COM-T07 | PER configuration fault test: unavailable etcd at boot, volatile write not durable, restart and verified resynchronization; fail closed for permissions and mappings. |

**What T07's Theia half found (ivx `sitl/per` on Theia `e99e18e0`, 23 December 2026; answers from the `theia` agent).** On that Theia, and on its main `bfa3cb40`, a read of PER during an etcd outage equals a key never written, a refused write names a version conflict, and a snapshot taken during an outage replaces the earlier backup with an empty one and answers ok. So today a reader cannot fail closed on PER's reply, and no PER snapshot is taken while etcd may be down. The `theia` agent calls these faults and has a fix on Theia's branch `fix/per-store-unavailable` (`9f76ff12`, not merged): a reply carries a status, 0 for answered and 4 for store unavailable. IVX's rule for M1, with that Theia: a reader of permissions or mappings fails closed on any status but 0 and on a call without a reply; a write that timed out is read back before it is repeated. By Theia's design a subscription to a key does not outlive PER's restart and nobody is told, so a subscriber of ours repeats its subscription periodically and after a status 4.

The simulated gRPC endpoint in T02 need not be KUKSA. The real KUKSA/VSS mapper SITL slice is a separate vehicle work package before M4; do not confuse generic gRPC smoke evidence with vehicle integration evidence.

Host tests do not qualify cross-board TIPC, target kernel/bearers, real AGL endpoints, Nina integration, security enforcement, timing or hardware. Record these separately as NOT_RUN/BLOCKED until evidence exists. Target qualification includes multi-node loss/rejoin, endpoint access control, lifecycle and resource budgets. No silent transport substitution when a mandatory host test is blocked.

## 7. Review questions and references

Confirm Qt RPC technology, Nina upstream adapter contract, AGL compositor/launcher ownership, TIPC target configuration and per-service endpoint/security profiles before freezing deployment. Review API/SEC compatibility and update G0 source lock after merge.

References: [AGL Vimba documentation](https://docs.automotivelinux.org/en/vimba/) (verify selected release endpoints during implementation); [Theia](https://github.com/perotheia/theia); [Artheia](https://github.com/perotheia/artheia). Pin exact revisions in integration manifests. This document selects architecture, not evidence of working upstream integration.

## 8. Revision record

v0.1 review revision: addresses [consolidated Codex review](https://github.com/ivx-dev/ivx-docs/pull/10#pullrequestreview-6432935051), including PER, lifecycle, local/remote binding, presentation join, uncertain outcomes and pre-M4 vehicle gate. Tests are requirements, not results. Follow-up review narrows T01/T02 to connectivity and adds strict validation register coverage.
