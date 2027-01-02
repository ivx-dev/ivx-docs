# IVX Software Stack

**IVX-SW-001  /  Version 0.4  /  20 December 2026  /  Consolidation for review**

## 1. Scope and design authority

IVX delivers native infotainment and a persistent assistant on a downstream Automotive Grade Linux (AGL) Unified Code Base (UCB) distribution. Drivers must be able to answer calls, change volume and tune the radio even when Nina is unavailable. Android Automotive OS (AAOS) informs the design. IVX runs Linux independently of Android.

**Authority.** [SYS §01](../../system/IVX-SYS-001/) sets product scope. [DEV §02](../IVX-DEV/) defines physical identity and placement. HMI and EXP define interaction, domain services decide effects, API defines shared lifecycle and SEC constrains trust. VAL grades evidence and IMP schedules delivery. Record conflicting decisions in the [decision register](../../architecture/decisions/) before implementation.

### Product boundary

| Scope | Software responsibility |
| --- | --- |
| Native console | Navigation, media, FM radio, phone, contacts, settings, notifications, vehicle information and comfort interaction. Touch, rotary and voice share service operations. |
| Nina and Metis | Conversation, memory, tasks and contextual cards. The assistant may request an action. The service decides whether to execute it. |
| Phone integration | Bluetooth calling and media plus both Apple CarPlay and Android Auto. Receiver access can delay validation. Both remain required for product acceptance. |
| Displays | IVX owns the main console and may drive auxiliary displays. The independent cluster can accept or remove optional navigation content. |
| Outside IVX | Hard real-time control, mandatory telltales, critical display composition and ADAS perception or control stay outside the IVX soft real-time domain. Vehicle hazard controls remain independent. |
| Deferred | Cabin and exterior surround cameras. Preserve future interfaces only. Cabin sensing needs privacy, consent and retention decisions. Exterior sensing needs a separate safety assessment. |

### Changes in v0.4

This revision connects the subsystem contracts to the ten layers. It preserves the product scope, the two independent board qualifications, package recovery and the read-only vehicle boundary.

The component inventory is provisional. No release, installed package set, physical test result, receiver approval or formal conformance claim follows from this design.

## 2. Logical architecture

The ten layers describe responsibility. A service may use several layers without traversing each one. Security, diagnostics, lifecycle and policy apply across the stack. AGL supplies components at multiple layers.

| Layer | Responsibility and principal components |
| --- | --- |
| L9 Applications | Navigation, Media, Radio, Phone, Nina (her persona component is mandatory and starts with L8), Climate, Vehicle, Settings, CarPlay and Android Auto. Apps display state and request operations. |
| L8 IVX Experience | Activity, attention and contextual controls: Nina-independent activity and attention policy. Choose the active surface and permitted interruptions even when L6 is offline. |
| L7 HMI & IVI Core | System UI, IVI Core (Qt plugins, feature discovery and lifecycle, backend processes), presentation and placement, including the persona component's window. Qt Quick/QML, candidate Neptune 3 UI controls and templates, AGL layout and compositor, input routing, local and remote surfaces. |
| L6 Agentic intelligence | Nina runtime, Metis and semantic reasoning, context, memory, tasks, routines and conversational floor management through FSTTM. |
| L5 Infotainment | Audio focus, voice, media, radio, navigation, telephony, contacts, messaging, notifications, settings and the common Projection Service. |
| L4 Connectivity | BlueZ, HFP, A2DP, AVRCP, PBAP, MAP, Wi-Fi, USB, Ethernet and the two projection receivers. Manage transport and profile sessions. |
| L3 Vehicle abstraction | KUKSA Databroker and VSS for observations. Capability gateway and Vehicle API for operations. Existing read-only FlexRay gateway feeds the required KUKSA provider/mapper; VSS is canonical. |
| L2 Perotheia/Theia automotive middleware (AUTOSAR-inspired) | Execution, communication, state, diagnostics, persistency, logging, health and package-based OTA. Formal AUTOSAR conformance remains unverified. |
| L1 Upstream platform | AGL UCB, Yocto/OpenEmbedded, Linux, systemd, Wayland, PipeWire, WirePlumber, networking and platform security. |
| L0 HAL and BSP | Existing hardware abstraction layer (HAL), Qualcomm and Raspberry Pi backends, board support, graphics, audio, inference and peripheral drivers. |

### Example control path

When Nina requests a call, L6 submits the same typed operation as the L9 Phone app. L5 checks permission and call state, then uses L4 hands-free connectivity. L8 governs presentation, L7 routes input and L5 arbitrates audio. A rejected request leaves the call state unchanged. A visible card grants no permission.

## 3. Platform and deployment

[IVX-PLT-002](../IVX-PLT/IVX_Communication_and_Process_Deployment_v0.1.md) specifies the proposed TIPC/Theia, native AGL and Qt presentation RPC boundaries. No alternative operation authority is introduced.

Start with an executable AGL UCB reference image. Keep product recipes in meta-ivx and board configuration in meta-ivx-bsp. Record release and image manifests before replacing upstream services. Retain the existing hardware abstraction layer (HAL).

### T1 evidence on both targets

| Evidence | Required result |
| --- | --- |
| Common contract | Run the same service and HAL suite on both boards. Check discovery, request and event schemas, units, permission denial, unavailable capabilities, error handling and reconnect. Applications use no board-specific APIs. |
| Raspberry Pi 4 | Boot the AGL reference image for development and validation. Establish a repeatable service baseline. Product hardware parity is outside this target’s role. |
| Radxa Dragon Q6A | Bring up the Qualcomm QCS6490, 8 GB prototype in parallel. Validate its BSP and cockpit peripherals independently against product requirements. |
| Per-board record | For each board record display and touch, graphics, USB load, audio channels, SDR reception, networking, power and suspend/resume, inference acceleration and CPU or authorized remote fallback. Report measured performance, missing features and blockers separately. |

Compare contract behavior across boards. Hardware capabilities and performance may differ. An absent device can pass the unavailable-capability test while its hardware test remains blocked.

### Process supervision

IVX-PLT assigns exactly one active supervisor per process in the deployment inventory. Only that owner starts, stops or restarts its process. Disable conflicting restart rules.

| Supervisor | Proposed scope |
| --- | --- |
| systemd | OS daemons and supervisor processes, including Theia itself. |
| applaunchd (the AGL launcher) | It only asks systemd to start `agl-app@<id>.service`; systemd supervises the assigned native apps. Surface registration alone gives no restart authority over another supervisor’s clients. |
| Theia | Assigned automotive processes. Evaluate ART descriptions and actor execution against the actual image. |

On crash or planned stop, the supervisor signals the lost session. The HMI clears stale input and surfaces. Audio and projection services revoke grants before a replacement can reacquire them. During an update the owner suppresses automatic restart until Theia releases the hold.

### 3.1 Package updates and recovery

Yocto builds initial images and packages. Perotheia/Theia owns deployed package transactions. IVX-PLT must define base OS, bootloader and unbootable-device recovery separately. Application package recovery establishes no base OS recovery guarantee. This design assumes no A/B root filesystem switch.

| Responsibility | Accountable role and handoff |
| --- | --- |
| Signing | The release signer signs approved package artifacts. Theia SHALL verify signatures against configured trust anchors before staging (not yet implemented at the pinned Theia revision; Mender checks its own artifact signature separately). |
| Repository metadata | The release publisher signs and publishes versions, hashes, dependencies and compatibility constraints. Theia rejects invalid metadata or unresolved dependencies. |
| Package transaction | Theia stages the candidate set, records the previous set and data versions, then journals each activation step durably. |
| Quiescence and restart | Theia coordinates the update. Each process supervisor drains work, holds restarts, confirms grant cleanup and restarts only on release. |
| Data migration | The service owner supplies a versioned migrator and compatibility checks. Theia runs it with writers stopped and records checkpoints. |
| Health acceptance | Service owners supply readiness probes. Theia checks package and schema compatibility plus required service health before committing the set and admitting traffic. |
| Recovery | Theia reconciles the journal on boot or failed checks. Keep affected services isolated until a compatible set passes health checks. IVX-PLT owns escalation if recovery fails. |

### Recovery paths for T6

**Reversible change.** Restore the previous package set and its matching data snapshot together. Verify schema compatibility and health before resuming writes.

**Irreversible change.** Require a tested forward path before activation. Retain a compatible signed package and an idempotent migrator that can resume from durable checkpoints. After interruption, finish migration and validate the new pair. If recovery fails, keep the service stopped and report the failure. Never start an old binary against incompatible data.

**Evidence.** Cut power during activation and separately during migration. After each reboot, capture the journal, package and schema versions, health checks and first permitted write. Exercise both recovery paths, including a failed restart.

## 4. Cockpit and peripheral interfaces

The Waveshare 7.9-inch display presents one asymmetric 1280 × 400 landscape console with USB touch. The panel's native mode is 400 × 1280 portrait, so landscape comes from an output rotation in the compositor; HDMI versus DSI is unresolved until the board, panel and wiring are validated. Native applications occupy the left and Nina the right. IVX-HMI owns the pixel split. The two adjacent knobs sit below the screen with a concealed seven-aperture microphone array between them.

### Display and input roles

| Role | Contract |
| --- | --- |
| Main console | Reuse the AGL compositor, application and layout infrastructure. L8 selects activity and permitted interruptions. L7 applies layout, input focus and touch transforms. Preserve native controls when Nina exits. |
| Left rotary | Stable left identity on a 1.28-inch, 240 × 240 Elecrow CrowPanel ESP32. Normally master volume, call volume during eligible calls. |
| Right rotary | Same module, independent session. Context selects FM tune, map zoom or another eligible target. Both rotaries use the peripheral service outside the Wayland output list. |
| Auxiliary | Bind optional outputs by logical role. Resolve connector names in the backend. The main console must work with no auxiliary display. |
| Remote navigation | Publish only supplementary guidance to an optional virtual surface. The receiving cluster decides placement and removal. Preserve independent instruments and telltales through IVX loss, restart and update. |

### Reuse and decisions

Use Qt Quick/QML. Evaluate Neptune 3 UI controls, cards, templates and theme patterns individually against Qt versions, dependencies and licensing before extraction. Keep the existing application manager wherever practical. Avoid a general-purpose template engine. Review commercial and GPL-only modules explicitly.

Assess Qt Interface Framework against the existing HAL. Qt Automotive and Surrounding Reality remain references for later evaluation. Evaluate AGL Unified HMI and remote rendering for optional navigation. Transport and stale-content removal timing remain open.

**Dynamic controls.** Use the [HMI §6 matrix](../IVX-HMI/IVX_HMI_Architecture_v0.2.md) and [EXP §7](../IVX-EXP/). Dual-zone climate may use both displays with a visible return to volume. Live climate is read-only. Only a labelled simulator may exercise adjustments. Firmware reports physical identity, ordered gestures and feedback evidence. L8 selects the target. L7 applies it after the face and queue boundary are proven, latches a valid gesture and submits the typed operation once. Revoke invalid targets immediately. The service checks authority and state and owns the effect. Keep touch available while a dial is blocked.

**Bench handoff to IVX-DEV.** Confirm native display mode, touch coordinates, readable feedback and knob identity after reconnect. Select ESP32 transport, firmware protocol and power arrangement using measured hardware. Check USB capacity, cooling, antenna placement and supply margins under combined load.

## 5. Native services and assistant behavior

Native applications and Nina use the same semantic APIs. Touch and rotary input invoke service operations through the HMI. Voice adapters submit equivalent requests. A service returns state or an explicit failure so the HMI can show what actually happened.

| Service | Operations and limits |
| --- | --- |
| Media and radio | Select sources, play, pause, tune, store presets and expose metadata. Acquire USB IQ samples from the RTL-SDR path with an external antenna. Start with FM. Stereo, RDS and DAB+ depend on decoder and reception tests. |
| Navigation | Provide position, route, ETA, guidance and manoeuvre events. Keep local navigation independent of any remote surface. Map, routing and GNSS providers remain open. |
| Phone and contacts | Expose call state, answer, reject, hang up and permitted outgoing calls. Apply device grants to contact, call history and message access. Section 6 covers the transport. |
| Settings and notifications | Manage profiles, preferences, authorized configuration and notification dismissal. Let L8 decide whether presentation should wait. |
| Comfort and vehicle | Display observed state and request typed capabilities. In read-only operation, show unavailable commands clearly. Never imply success from a request alone. |

### Proposed interaction policy

**Common service contract.** Follow [API §§3–7](../IVX-API/) for discovery, authenticated callers, version compatibility and synchronization. Apply a scoped snapshot and contiguous changes. Suspend dependent input on gaps. One initiator submits a typed request with a unique ID, current target revision and deadline. Admission and provider acknowledgement leave the effect pending. Require correlated evidence for confirmation. On uncertainty query the retained outcome and refresh state. Bound retention and admission capacity, and reject old IDs after eviction. Never replay a relative operation. [INF](../IVX-INF/) defines native effects and [SEC](../IVX-SEC/) governs grants and data handling.

The planned ivx-experience repository houses L8 policy separately from the Nina runtime. L8 accepts activity and driving context without requiring Nina and sends allowed surfaces, interruptions and input targets to IVX-HMI. The L7 shell in ivx-hmi enforces presentation and input routing. Each service deterministically checks authorization for every request.

Nina’s visible app is separate from its L6 runtime. Metis reasons over permitted context, memory and tasks. A card or voice request cannot override policy. Section 7 separates audio focus from the conversational floor.

**Loss of service.** On assistant failure, release its input and audio claims, dismiss stale cards and retain native controls. On network loss, expose unavailable remote features. Do not silently repeat deferred operations after reconnect.

**Open privacy decisions.** Apply SEC requirements for identity, consent, deletion and retention. AI and SEC must qualify the local/cloud split and offline task behavior. Limit adapters to granted data and recheck permissions before resuming a task.

## 6. Phone and projection

L4 owns pairing, device selection, reconnect, transport and per-profile grants. L5 exposes call and media operations to all clients. A Bluetooth connection alone grants no permission to read personal data.

| Profile | Required behavior |
| --- | --- |
| HFP | Hands-free incoming and outgoing call state, answer, reject, hang up and two-way SCO audio. Coordinate call focus and microphone ownership. |
| A2DP | Receive phone media as a sink. Observe pause and resume decisions from audio focus. |
| AVRCP | Route transport controls and metadata to the selected playback session. |
| PBAP | Retrieve permitted contacts and call history. Handle denied access without disabling basic calling. |
| MAP | Offer messages only where supported and authorized. Respect presentation policy. |

### Two required receivers

Phone projection is not mandatory. Android Auto is planned as an IVX feature plugin around a receiver runtime available without a licence fee; CarPlay is not planned for now. Each L4 receiver that is built needs its own access, licence terms and viewport assessment. Establish a wired USB path first and evaluate wireless Wi-Fi/Bluetooth afterward. AAOS is an architectural reference. It supplies neither receiver.

### Proposed common Projection Service

| State | L5 coordination with L4, L7 and L8 |
| --- | --- |
| Connect | Identify the active phone and receiver. Check supported modes and grants. Keep the native UI available during negotiation or refusal. |
| Present | Use side-by-side presentation with Nina only if this receiver permits the actual viewport and touch mapping passes. Otherwise use permitted full-screen projection with native return. Record a blocker if neither mode works. |
| Interact | Route video, touch, eligible rotary events, call state, media, navigation prompts and assistant capture to the active session. Keep a single owner for each input and microphone route. |
| Exit or disconnect | Invalidate the session, release capture and audio claims, remove video and restore native input. Reconcile calls and playback with current user intent before resuming. |

Test the complete sequence separately for each receiver. A simulated session can exercise the common service while access is pending. It cannot satisfy receiver acceptance.

## 7. Audio focus and conversation

Use AAOS-inspired semantics without an Android runtime dependency. IVX-AUD owns playback, gain and capture policy at L5. Qualify backend enforcement through PipeWire and WirePlumber. FSTTM decides who speaks next. A conversational turn alone cannot grant audio focus or microphone access.

| Focus primitive | Meaning |
| --- | --- |
| AUDIOFOCUS_GAIN | Request sustained playback. |
| AUDIOFOCUS_GAIN_TRANSIENT | Request temporary focus. |
| AUDIOFOCUS_GAIN_TRANSIENT_MAY_DUCK | Allow existing playback at lower gain. |
| AUDIOFOCUS_LOSS | Release focus until a new grant. |
| AUDIOFOCUS_LOSS_TRANSIENT | Suspend until focus returns. |
| AUDIOFOCUS_LOSS_TRANSIENT_CAN_DUCK | Lower gain during the interruption. |

### Proposed interactions

| Event | Decision and recovery |
| --- | --- |
| Incoming call | At first credible ring revoke active and pending conversational capture for Nina and the projected assistant. Fence late callbacks and suspend incompatible playback and speech. Require confirmed answer and verified backend release before exclusive call capture. Show unavailable audio if isolation fails. |
| Call ends, is missed or declined | Release call capture. Each assistant needs fresh user activation and new authorization. Passive wake follows separate privacy and capture policy. Preserve manual pause. |
| Interrupted speech | Duck media for guidance. FSTTM may reconsider a Nina response only if current focus, presentation policy and user intent all permit it. Otherwise discard it. |
| Phone assistant or Nina | Grant only one capture session. If busy, report unavailability. Revoke a stale grant on disconnect or process loss. |
| Playback recovery | Recheck remaining claims and user intent. Manual pause overrides any automatic resume. |

For a permitted vehicle advisory, define its interaction with calls and guidance separately. Independent mandatory warnings must remain functional without IVX. Final priorities, gains, concurrent routes and timing belong to IVX-AUD.

**Acoustic evidence.** Verify which channels and firmware processing the Sipeed 6+1 USB array exposes. Test beamforming, localization, echo cancellation, full-duplex speech and barge-in with the installed port geometry, cooling and rotary noise. Compare output through the candidate DAC/amplifier or vehicle interface before selecting a route.

## 8. Vehicle access and failure isolation

Begin with simulated signals, then connect a read-only FlexRay feed. Keep actuation disabled during both stages. A displayed signal, an authenticated session and permission to execute a specific operation are separate facts.

### Observation and command boundaries

KUKSA/VSS is mandatory for vehicle-platform independence; Artheia is the internal IVX interface model. The IVX Vehicle Observer consumes authorized KUKSA gRPC observations and publishes typed events using local Theia mailboxes or generated RemoteCodec/Protobuf over AF_TIPC according to placement. Static deployment JSON is separate from mutable configuration through typed PER (etcd backend); neither stores current telemetry. See PLT-002 for durability and revision checks. See [IVX-VEH](../IVX-VEH/).

| Path | Access contract |
| --- | --- |
| FlexRay to KUKSA | The existing gateway decodes frames. The KUKSA provider/mapper filters and maps values to versioned Vehicle Signal Specification (VSS) paths with units and timestamps. A KUKSA datapoint carries a value and a timestamp only, so validity and source age have to travel as companion signals or as an absent value; they are not a field of the datapoint. Confirm host transport and signal mapping with IVX-DEV and IVX-VEH. |
| KUKSA to consumers | Authorize reads and subscriptions for native clients and Nina context. Mark stale or invalid data unavailable. Agree freshness limits per signal before using it as a precondition. |
| Client to capability gateway | For a future operation, accept a typed request with caller identity and parameters. Check entitlement, driving context, current state, freshness and bounds. Deny when required evidence is absent. |
| Vehicle API to service | Only separately approved operations may reach an appropriate service adapter, subject to a separate approved scope change. Expose no raw bus writes or arbitrary signal mutation. Return a result and distinguish acknowledgement from observed state. |

### Proposed negative tests

**Stale comfort state.** Freeze a simulated signal and expire its freshness limit. Both UI and assistant must report the unavailable state. Requesting a change must cause zero outbound operations. Repeat with a denied caller and out-of-range parameter in a mock service.

**Gateway loss.** Disconnect the observation feed. Clear stale values and subscriptions, preserve native media and calling, then require a fresh authorized snapshot before displaying recovered state.

**Cluster independence.** Stop remote navigation, break the link, restart IVX and interrupt an IVX update. The receiving cluster must remove invalid guidance and continue independent instrumentation and telltales throughout. The receiving system owns timeout and removal policy.

**Open decisions.** Select the VSS version, gateway mapping, IPC schema, identity model, audit retention and permitted operations. Review driver-distraction rules and failure behavior before any move beyond read-only integration.

## 9. Component and package inventory

The AGL release, image identifier and target manifests remain open. The table records candidate providers and proposed design owners. For every row, installed package names, versions, license terms and board availability are unverified. An entry does not imply inclusion in an AGL image.

| Domain | Candidate and intended disposition | Design owner |
| --- | --- | --- |
| Build and OS | Reuse AGL UCB, Yocto/OpenEmbedded, Linux, systemd, networking, logging and security. Inventory upstream units. | IVX-PLT |
| BSP and HAL | Adapt Pi 4 and Qualcomm backends behind the existing HAL. Check graphics, USB, power and inference. | IVX-PLT |
| Display and shell | Reuse Wayland and AGL layout. Adapt Qt Quick/QML and eligible Neptune 3 UI elements. | IVX-HMI |
| Audio and voice | Evaluate ALSA, PipeWire and WirePlumber routes. Add focus and capture policy. | IVX-AUD |
| Bluetooth | Reuse BlueZ where supported. Identify HFP backend and verify each permitted profile. | IVX-CON |
| Projection | Integrate separate CarPlay and Android Auto receivers via a common service. Access pending. | IVX-CON |
| Media and radio | Evaluate AGL media services, GStreamer and librtlsdr. Add FM controls and source selection. | IVX-SW |
| Navigation | Evaluate reference navigation, GNSS, map rights and guidance APIs. Provider open. | IVX-SW |
| Vehicle | Adapt KUKSA/VSS and the FlexRay gateway. Add capability checks. | IVX-VEH |
| Intelligence | Integrate Nina, Metis and FSTTM through permitted service adapters. | IVX-AI |
| Runtime and OTA | Integrate Perotheia/Theia and package recovery with platform lifecycle. | IVX-PLT |

### Completing the inventory

For each target, attach the build manifest, recipe revisions, installed package versions, license evidence, running unit, exposed API and test result. Classify each service as REUSE, ADAPT, REPLACE, DEVELOP or UNRESOLVED. Assign a lifecycle owner and justify each replacement against an upstream contract test. Keep unavailable entries explicit.

## 10. Acceptance plan and revision record

All checks below are proposed and unexecuted. Record the build, target, test inputs, expected and observed behavior, logs and reviewer for each run. Report blocked cases separately from passing cases.

| Check | Evidence required for acceptance |
| --- | --- |
| T1 · Platform | Run §3 and capture §9 inventories on both boards. Report invariant contract results separately from hardware measurements. Force a crash and an update stop. Verify one supervisor, no stale grants and no premature restart. |
| T2 · Native | Stop Nina and disconnect the network. Test FM, volume, simulated comfort and rotary feedback. Test navigation offline for local guidance or explicit unavailability. Separately test online routing, guidance and loss of provider access. |
| T3 · Phone | Pair, reconnect and deny contact access. Answer, reject and end calls. Check duplex audio, metadata and media recovery. Confirm a manual pause survives a call. |
| T4 · Projection | Run §6 for Android Auto; CarPlay is not in this release (the owner, 2 January 2027). Record permitted viewports, touch accuracy, call and mic routing, disconnect and native return. Require a pass for each receiver of the release and track approval evidence separately. |
| T5 · Assistant | Test cards, denied operations, task persistence and native fallback. Run VAL-IT07/09 with active and pending capture separately for each assistant. Test delayed release, answer, decline, missed call and hang-up against §7. Check Nina speech against focus, policy and intent. Preserve manual pause. Record §7 acoustic results. |
| T6 · Updates | Reject invalid signatures and missing dependencies. Cut power during activation and migration separately. Prove compatible package and data versions after rollback and after irreversible forward recovery using §3.1 evidence. |
| T7 · Vehicle | Run §8 on simulated and read-only feeds. Confirm stale data handling and zero writes. With remote navigation enabled, verify independent cluster operation on loss and update. |

### Revision history and sources

**v0.1** consolidated the initial technology baseline. **v0.2** added AGL reuse, Bluetooth and projection. **v0.3** aligns the ten layers, dual targets, package OTA, device boundaries and acceptance plan with IVX-SYS-001 v0.6.

**v0.4** reconciles [v0.3](IVX_Software_Stack_v0.3.md) with the current [document baseline](../../README.md#document-baseline). Markdown is the maintained edition. Historical Word files describe their labelled revisions.
