# IVX — Platform & Deployment

| Document control | Value |
|---|---|
| Identifier | IVX-PLT-001 |
| Version | 0.1 · 19 December 2026 |
| Status | Reviewed preliminary design · no target validation claimed |
| Parent | [IVX-SYS-001 v0.6](../../system/IVX-SYS-001/) |
| Related | [Device v0.3](../IVX-DEV/) · [Software Stack v0.4](../IVX-SW/IVX_Software_Stack_v0.4.md) · [HMI v0.2](../IVX-HMI/IVX_HMI_Architecture_v0.2.md) · [Audio v0.1](../IVX-AUD/IVX_Audio_Architecture_v0.1.md) · [Connectivity v0.1](../IVX-CON/IVX_Connectivity_v0.1.md) |
| Implementation | `ivx-platform`, `meta-ivx`, `meta-ivx-bsp` |

## 1. Decisions and scope

IVX boots a downstream AGL UCB platform into a native Qt cockpit. The platform supplies the board integration, process lifecycle, device access and package recovery needed to keep that cockpit available. A missing phone, network, vehicle feed or Nina instance must leave a usable local shell.

The parent fixes AGL, the existing HAL, Perotheia/Theia and package-based updates. This draft proposes the ownership, interfaces, state transitions and tests below. **SHALL** denotes a requirement for review. Paths, message names and process groupings are illustrative. No upstream release, hardware backend or deployment topology is approved by this draft.

| ID | Invariant |
|---|---|
| PLT-01 | Both boards SHALL expose the same capability and failure semantics. Applications SHALL use domain services independently of board type. |
| PLT-02 | Each process SHALL have one lifecycle owner. A launch request, a surface grant and a restart decision are distinct. |
| PLT-03 | A lost session SHALL invalidate its grants, input and pending requests before a replacement becomes active. |
| PLT-04 | A dial SHALL retain physical identity across mode changes. Its meaning belongs to the current HMI binding. |
| PLT-05 | Theia SHALL admit a deployed package set only with compatible data and successful health checks. |
| PLT-06 | The native shell SHALL recover independently of optional integrations. Mandatory instrumentation, warnings, hazard controls and hard real-time vehicle control remain external. |

## 2. Architecture and repository ownership

See [IVX-PLT-002 — Communication and Process Deployment](IVX_Communication_and_Process_Deployment_v0.1.md) for the proposed communication-stack selection and deployment contract.

```mermaid
flowchart TB
  Pins["ivx · pinned integration manifest"] --> Build["Yocto / AGL UCB"]
  Product["meta-ivx · product recipes"] --> Build
  Board["meta-ivx-bsp · machine integration"] --> Build
  Platform["ivx-platform · platform software and descriptions"] --> Product
  Build --> Image["Initial board image"]
  Build --> Packages["Signed package set and metadata"]
  Image --> Init["systemd"]
  Init --> Session["AGL compositor and launch infrastructure"]
  Init --> Theia["Perotheia / Theia"]
  Packages --> Theia
  Session --> Shell["L7 native shell"]
  Theia --> Workers["Assigned workers"]
  Shell --> Services["Authorized domain services"]
  Workers --> Services
  Services --> HAL["Existing HAL and target backends"]
```

Arrows show inputs, startup and dependencies. A package transaction coordinates several process owners without transferring their restart authority. AGL supplies facilities across the logical layers of IVX-SW §2.

| Repository | Proposed contents | Boundary |
|---|---|---|
| [ivx](https://github.com/ivx-dev/ivx) | Integration manifest, upstream revisions, target configurations and release definitions | Pins sources and build inputs for a reproducible release. |
| `ivx-platform` | `contracts/`, `adapters/`, `peripherals/`, `deployment/`, `health/`, `tests/contracts/` | Shared host integration, Artheia descriptions, lifecycle and recovery probes. Reuse the existing HAL and Theia runtime. |
| [meta-ivx](https://github.com/ivx-dev/meta-ivx) | `recipes-core/images/ivx-ivi.bb`, package groups, session policy, HMI and platform recipes, common OEQA cases | Select product packages and configure service ownership. Package artifacts from their owning repositories. |
| [meta-ivx-bsp](https://github.com/ivx-dev/meta-ivx-bsp) | Machine includes, kernel fragments, firmware selections, display and input configuration, boot layout where required, board OEQA cases | Keep exceptions machine-scoped. Retain vendor sources in their pinned upstream layers. |

Use Artheia to describe typed messages, permitted connections and assigned processes. Prefer local actor exchange for time-sensitive work. Verify Theia transport, ABI and TIPC on the target before assigning cross-process routes. Keep external AGL protocols at adapters. Adaptive AUTOSAR informs the division of responsibilities. No formal interoperability or timing guarantee follows from the model.

## 3. Build and target qualification

**Evidence boundary.** The [pinned Pi inspection](https://github.com/ivx-dev/ivx-docs/blob/018260e7a78d5995aef9aedee662acb33d219b9f/research/agl/evidence/README.md) found Vimba 22.0.1, 4,150 installed packages from 415 recipes and a Qt demo session. This makes Vimba a comparison candidate. The [board investigation](https://github.com/ivx-dev/ivx-docs/blob/018260e7a78d5995aef9aedee662acb33d219b9f/research/agl/boards.md) is under review. Neither board has been validated by this specification.

| Target | First experiment | Stop condition |
|---|---|---|
| Raspberry Pi 4 development target | Use the published Qt image as a controlled reference. Record `raspberrypi4-64`, media hash, UART boot, failed units, display mode and renderer. Repeat with the smallest IVX session change. | Missing boot evidence, software rendering mistaken for acceleration, or an unexplained package or service change. |
| Radxa Dragon Q6A, QCS6490, 8 GB prototype | Confirm board revision, known-good UEFI and removable EFI media. Evaluate `radxa-dragon-q6a` with its DTB, GPU and firmware inputs in a separate build directory. | Conflicting providers, unresolved firmware terms, unverified boot prerequisite or an incompatible graphics stack. |

For Q6A, the inspected [Radxa layer](https://github.com/radxa/meta-radxa-dragon/blob/bf84c2cc62a814eda9f03c1c2ccceb7c81fab127/conf/layer.conf) and [Qualcomm layer](https://github.com/qualcomm-linux/meta-qcom/blob/6495e805af873e408145db1538a67dcd950b1c55/conf/layer.conf) both declare `qcom`. First evaluate Radxa as the sole provider of that collection. Pin its required firmware mixin separately. Verify layer dependencies and the selected kernel, DTB, GPU and firmware before attempting an image. The following are planned metadata checks in an initialized build environment.

```sh
bitbake-layers show-layers
bitbake -p
bitbake-layers show-appends
bitbake -e virtual/kernel
bitbake -n agl-ivi-demo-qt
```

A successful [metadata check](https://docs.yoctoproject.org/dev/dev-manual/layers.html) permits a minimal boot experiment. Follow with Qt Wayland. On each board capture EDID, logical geometry, acceleration and touch coordinates at all four corners and center. The Pi reference configures a 90° rotation. Verify the physical panel first and apply any required transform once. Require an unclipped 1280 × 400 landscape surface. Repeat after touch reconnect and resume.

For each build, retain the pinned manifest, layer order, effective configuration, image digest, package and license inventory, build logs, test results and release decision. Review redistribution separately for firmware, GPU, Qt/WebView, fonts, codecs and receiver binaries. Isolate demo credentials and debug access in disposable test images. Production candidates SHALL omit demo keys, permissive debug login and unreviewed services.

## 4. HAL, observation and peripheral contracts

The existing HAL is intended to be authoritative, but it has not been located: the [AGL research](../../research/agl/integration.md) found no definitive implementation. Until its repository and revision are named, treat every HAL statement in SYS, SW and VEH as a requirement on an unidentified component. IVX-PLT owns obtaining its repository, revision, license, generated interfaces, backend list and contract suite from the HAL maintainer. IVX-DEV supplies board wiring, device identities and firmware revisions. The exact binding remains **open**. Candidate udev, DRM, libinput, ALSA and USB observations are diagnostic evidence below that boundary. Any compatibility adapter remains internal to `ivx-platform`.

Run one suite with a fake backend and then the Pi and Q6A backends. Compare discovery, units, range, ordering, permission errors, absence, disconnect and resynchronization. Separately measure GPU behavior, simultaneous USB touch, SDR, microphone, phone and dial load, duplex audio, network recovery, thermal limits, power transitions and inference capability. Explicit absence may pass the protocol test while the hardware requirement remains blocked.

| Logical exchange | Required information | Receiver rule |
|---|---|---|
| Capability snapshot | Producer session, revision, capability ID, available modes, units and bounds | Replace cached state on a new session. Distinguish unsupported, disconnected, denied and unknown. |
| Device event | Physical ID, session, sequence, monotonic receive time, active binding revision, event kind and typed value | Reject duplicates and old revisions. On a gap suspend relative input and resynchronize without inventing steps. |
| Feedback descriptor and receipt | Physical ID, session, binding revision, confirmed state revision, label, value, units and optional visual/RGB cues | Require matching application acknowledgement or proven equivalent synchronization. Never reflect a display update as input. |
| Domain request and result | Authenticated caller, request ID, typed operation, target, expected revision, deadline and outcome | The owning service checks permissions and state. Acknowledgement alone leaves the effect unconfirmed. |

**Audio handoff.** For the initial single cabin zone, publish the endpoints that can fulfill `CABIN_OUTPUT`, `CABIN_MIC`, `CALL_OUTPUT` and `CALL_MIC`. [IVX-AUD §12](../IVX-AUD/IVX_Audio_Architecture_v0.1.md#12-routing-telephony-and-projection) owns route policy. Verify Sipeed channel exposure and firmware processing before enabling host echo cancellation. The official image ships only PipeWire's null echo-cancel plugin (`pipewire-spa-plugins-aec-null`); a real canceller (for example the WebRTC one) has to be added to the image first. On USB microphone loss or audio graph restart, invalidate obsolete handles and leases. Require policy reconciliation and confirmed backend enforcement before granting capture again. Never substitute an unapproved microphone.

### 4.1 Contextual rotary input

[IVX-HMI-001 §§6–7](../IVX-HMI/IVX_HMI_Architecture_v0.2.md#7-context-binding-manager-cbm) governs binding. The left comfort and right audio defaults in historical SW v0.3 §4 and fixed paths in [research PR #2](https://github.com/ivx-dev/ivx-docs/pull/2) are examples. Neither side has a permanent domain role.

1. Firmware and the host peripheral service discover left and right independently. Negotiate signed detents and supported center touch down/up events. Verify actual touch, press and RGB capabilities. Dial displays remain peripheral endpoints.
2. L8’s Context Binding Manager chooses a capability, target and lifetime. L7 applies the descriptor through the peripheral service. Require applied face evidence and an ordered input boundary covering buffered events. A revision echo alone proves neither. If equivalent flush and feedback cannot be demonstrated, block the affected input.
3. For an active gesture, retain the previous valid binding through its end. If invalidated, cancel and discard ambiguous input. Never apply a late tuning step to zoom. L7 routes a matching event to one typed operation. The service validates it and publishes confirmed state.
4. Expiry, unplug, profile change, service loss or Nina failure cancels affected temporary bindings. Revalidate native defaults and synchronize before reuse. Reconnect creates a new session. Both dials can address distinct climate zones when supported.

The existing FlexRay gateway feeds KUKSA. IVX-VEH owns authorized VSS reads, provenance and expiry. Live writes remain disabled. A simulation may demonstrate an adjustment with explicitly simulated feedback. No peripheral, web surface or agent receives a generic vehicle operation port.

## 5. Startup, supervision and recovery

| Process or resource | Proposed lifecycle owner | Coordination |
|---|---|---|
| Linux services, compositor, audio and network daemons, Theia supervisor | systemd | Unit dependencies and bounded restart policy. Preserve diagnostic access if the UI fails. |
| Native shell and AGL-launched applications backed by systemd units | systemd for each such unit | AGL launch infrastructure requests activation and reports status. L8 selects activity and L7 manages focus. Disable competing relaunch loops. |
| Assigned automotive workers | Theia | One declared owner per child. A systemd unit may start the supervisor only. |
| Persona view and content renderer processes | Persona: the System UI, which starts and supervises Nina's native Qt view as its child under `ivx.persona/1` (HMI-ADR-031). Content: the hosting WebView runtime, within the owning app | Separate privileges; the persona reaches Nina only over `panel.v1`, and the content WebView has its own profile with no privileged bridge. Restart a failed renderer independently. L7 replaces the lost surface with an honest fallback. |

The deployment manifest SHALL record executable, owner, launch mechanism, dependencies, readiness check, restart budget, update group and cleanup hook. A missing or duplicate owner fails review. Verify actual [AGL launch behavior](https://git.automotivelinux.org/src/applaunchd/tree/src/systemd_manager.c?id=c32fe42f40d0af8b31b6113a3140f52b83be7769) on the selected image. Replace the demo homescreen dependency explicitly before removing it.

**Boot sequence.** Reconcile pending package transactions before admitting affected writers. Start the compositor and native shell. Publish native readiness only after first frame, usable local input and successful navigation to a native activity. Discover optional services independently. A missing L8 service permits only conservative native functions. L6 Nina is a peer. Treat its internal reasoning as opaque.

**Loss and power transitions.** On process loss, invalidate sessions, clear stale surfaces and grants, then restart within the owner’s budget. On suspend, stop new operations, revoke capture, drain writes and persist eligible state. On resume, rediscover devices and request fresh snapshots. Never restore relative input, pending confirmations, capture or projection grants. Keep the persona view independently minimizable, native cards in QML and external content in an isolated WebView. Confirm GPU, memory and crash behavior on each board.

## 6. Package deployment and recovery

[IVX-PLT-003](IVX_Image_Composition_and_OTA_v0.1.md) proposes the factory image contents, launcher split, package eligibility and independent repair path for this transaction.

Perotheia/Theia owns the deployed package transaction. Yocto creates the initial image and package inputs. RPM/DNF in the reference image and the [Theia SWP implementation](https://github.com/perotheia/theia/blob/60e029ec796c860c53fffa669fd1106943b3a189/platform/runtime/ota/README.md) are integration evidence. Any Mender transport or installer is subordinate to the transaction owner. The design assumes no A/B root filesystem switch.

| Stage | Accountable owner | Required handoff or durable evidence |
|---|---|---|
| Construct | IVX release engineering | Pinned build, approved target package set, dependencies, migration tools and compatibility matrix. |
| Sign and publish | Release signer and repository publisher | Signed artifacts and versioned distribution metadata covering hashes, target, dependencies and compatibility. Maintain an approved trust-anchor policy. |
| Verify and stage | Theia | Reject untrusted, stale or incompatible sets before quiescence. Check space, power prerequisites and recovery assets. Journal transaction ID, old and new sets, data versions and intended recovery strategy. |
| Quiesce | Theia coordinates each lifecycle owner | Hold restarts and new work. Drain operations, release grants, freeze writers and confirm checkpoints. Abort safely if any required owner cannot drain. |
| Activate and migrate | Theia invokes installer and service-owned migrators | Journal intent before each change and completion afterward. Keep traffic isolated. Persist resumable migration checkpoints. |
| Accept | Theia and service owners | Start provisionally. Verify schema compatibility, readiness, dependencies and required smoke tests. Durably commit before reopening normal writes. |
| Recover | Theia | Reconcile incomplete steps against installed artifacts and data. Keep incompatible services stopped and expose a diagnostic reason. |
| Repair base OS or boot chain | IVX-PLT with IVX-DEV | Qualify board-specific authenticated service media, restore procedure and data disposition independently. Unbootable-device repair remains open. |

### 6.1 Transaction state model

```mermaid
stateDiagram-v2
  [*] --> Active
  Active --> Staged: verified set and recovery assets
  Staged --> Active: abort before activation
  Staged --> Quiesced: owners drained and restart holds confirmed
  Quiesced --> Installing: intent durable and writers stopped
  Installing --> Migrating: package set reconciled
  Migrating --> Provisional: data compatible
  Provisional --> Active: healthy and commit durable
  Quiesced --> Recovering: stop or reboot
  Installing --> Recovering: failure or reboot
  Migrating --> Recovering: failure or reboot
  Provisional --> Recovering: failure or reboot
  Recovering --> Provisional: compatible pair restored or advanced
  Recovering --> Isolated: no verified path
  Isolated --> Recovering: approved repair available
```

On boot, read the last durable transaction record and compare it with installed versions before choosing a transition. A partially acquired hold must be released on a pre-activation abort. In `Provisional`, admit only health probes and explicitly isolated test operations. Bound repeated recovery attempts and escalate persistent failure to platform repair.

**Reversible migration.** Restore the previous package set and matching data snapshot together. Recheck schema and health before resuming traffic.

**Irreversible migration.** Require a tested compatible signed forward recovery set and idempotent migrator before activation. Resume from the last durable checkpoint. If recovery fails, isolate the service. An old binary must never open incompatible data. A symlink change or successful installer exit alone proves neither recovery path.

## 7. Acceptance and implementation order

All cases are planned. Record hardware, image and firmware revisions, starting state, stimulus, observed transitions, timestamps, logs, owner and pass, fail or blocked disposition. Repeat board-dependent checks per target.

| Case | Stimulus | Required evidence | Parent |
|---|---|---|---|
| PLT-T01 | Cold boot and restart both targets | §3 metadata and panel evidence, native readiness and one lifecycle owner per process | SW T1 |
| PLT-T02 | Compare fake, Pi and Q6A capability suites | Matching errors, units and reconnect semantics plus distinct hardware reports | SW T1 |
| PLT-T03 | Change activity mid-gesture, inject duplicate and old revisions, unplug and reconnect | No redirected step, new session and synchronized feedback before reuse | HMI-T03–09, T24 |
| PLT-T04 | Stop Nina, L8, persona renderer and content renderer separately | Native controls remain usable, temporary claims disappear, privileged content access denied | HMI-T16–18, T26–28 |
| PLT-T05 | Restart PipeWire and WirePlumber separately. Crash a managed worker, then repeat under an update hold | One restart owner, no stale grants and no premature restart | SW T1, HMI-T22, AUD-T24–26, T31 |
| PLT-T06 | Reject invalid artifact, missing dependency and insufficient recovery space | Old set stays active with recorded rejection | SW T6 |
| PLT-T07 | Interrupt activation and migration separately for both recovery strategies, then fail health | Journal, package/data pair and first permitted write show recovery or safe isolation | SW T6 |
| PLT-T08 | Suspend during projection, lose gateway and interrupt remote navigation | Reacquire grants explicitly, stale data unavailable, zero vehicle writes and independent cluster continuity | SW T4, T7 |
| PLT-T09 | Withhold consent, replay command after restart, change volume manually, reorder feedback, omit effect revision, expire source and collide sessions | No unauthorized or duplicate dispatch, no false confirmation, newest valid state wins | SW T2, T5, T7 |

The [research model checks](https://github.com/ivx-dev/ivx-docs/blob/018260e7a78d5995aef9aedee662acb33d219b9f/research/agl/models/nina/README.md#what-the-model-checks) check a fixed Artheia graph and nine isolated Metis cases with admission and causal association supplied as inputs. They provide no runtime evidence for dynamic binding, the director, transaction durability or audio readback. PLT-T03 and PLT-T09 require independent runtime tests.

## 8. Proposed work packages

| Package | Repository lead | Exit evidence |
|---|---|---|
| PLT-W01 · Reference session | `meta-ivx` | Pi image delta, cold boot record, working Qt Wayland surface, touch map and usable shell with optional services absent |
| PLT-W02 · Board qualification | `meta-ivx-bsp` | Q6A metadata report, minimal boot, graphics and per-board capability matrix |
| PLT-W03 · HAL and peripheral service | `ivx-platform` | Authoritative HAL revision, shared backend suite and contextual gesture traces |
| PLT-W04 · Lifecycle | `ivx-platform` with `meta-ivx` | Single-owner inventory, bounded worker recovery and clean update hold |
| PLT-W05 · Package recovery | `ivx-platform` with release engineering | Interruption results for both migration strategies and a separate board repair procedure |

Start W01 and W02 in parallel. Use fake devices for W03 while the source and hardware are identified. Release selection, HAL revision, TIPC support, restart budgets, power constraints, trust provisioning and boot repair remain open until their evidence is reviewed.

## Review disposition

Pi 4 is a development reference, Q6A the primary product target. Identical capability/error contracts do not imply identical feature availability or performance. HAL source and owner identification is a prerequisite to binding; do not create a parallel HAL. The package recovery design is a qualification contract, not evidence of working OTA. Production activation requires power-loss tests, signed payload verification and compatible data recovery; no A/B or base OS rollback is assumed.
