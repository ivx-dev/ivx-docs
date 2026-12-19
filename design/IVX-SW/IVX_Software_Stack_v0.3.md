# IVX Software Stack

**IVX-SW-001  /  Version 0.3  /  19 December 2026  /  Review draft**

## 1. Scope and design authority

IVX delivers native infotainment and a persistent assistant on a downstream Automotive Grade Linux (AGL) Unified Code Base (UCB) distribution. Drivers must be able to answer calls, change volume and tune the radio even when Nina is unavailable. Android Automotive OS (AAOS) informs the design. IVX runs Linux independently of Android.

**Authority.** IVX-SYS-001 v0.6 governs scope. Device Design v0.3 defines the physical prototype. This revision realigns Software Stack v0.2 with both. Baseline statements record existing decisions. Proposed policies and tests need review. Open items require evidence before an implementation choice.

### Product boundary

| Scope | Software responsibility |
| --- | --- |
| Native console | Navigation, media, FM radio, phone, contacts, settings, notifications, vehicle information and comfort interaction. Touch, rotary and voice share service operations. |
| Nina and Metis | Conversation, memory, tasks and contextual cards. The assistant may request an action. The service decides whether to execute it. |
| Phone integration | Bluetooth calling and media plus both Apple CarPlay and Android Auto. Receiver access can delay validation. Both remain required for product acceptance. |
| Displays | IVX owns the main console and may drive auxiliary displays. The independent cluster can accept or remove optional navigation content. |
| Outside IVX | Hard real-time control, mandatory telltales, critical display composition and ADAS perception or control stay outside the IVX soft real-time domain. Vehicle hazard controls remain independent. |
| Deferred | Cabin and exterior surround cameras. Preserve future interfaces only. Cabin sensing needs privacy, consent and retention decisions. Exterior sensing needs a separate safety assessment. |

### Changes for review

This draft separates experience policy from intelligence, adds the Pi 4 development path alongside Q6A, assigns deployed package updates to Perotheia/Theia and defines failure tests for projection, audio, vehicle access and optional displays.

The component inventory is provisional. No release, installed package set, physical test result, receiver approval or formal conformance claim follows from this design.

## 2. Logical architecture

The ten layers describe responsibility. A service may use several layers without traversing each one. Security, diagnostics, lifecycle and policy apply across the stack. AGL supplies components at multiple layers.

| Layer | Responsibility and principal components |
| --- | --- |
| L9 Applications | Navigation, Media, Radio, Phone, Nina, Climate, Vehicle, Settings, CarPlay and Android Auto. Apps display state and request operations. |
| L8 Experience | Activity, attention and interaction policy. Decide which native or projected surface to present and when a card may interrupt. |
| L7 HMI | Qt Quick/QML, candidate Neptune 3 UI controls and templates, AGL layout and compositor, input routing, local and remote surfaces. |
| L6 Intelligence | Nina runtime, Metis reasoning, context, memory, tasks, routines and conversational floor management through FSTTM. |
| L5 Infotainment | Audio focus, voice, media, radio, navigation, telephony, contacts, messaging, notifications, settings and the common Projection Service. |
| L4 Connectivity | BlueZ, HFP, A2DP, AVRCP, PBAP, MAP, Wi-Fi, USB, Ethernet and the two projection receivers. Manage transport and profile sessions. |
| L3 Vehicle abstraction | KUKSA Databroker and VSS for observations. Capability gateway and Vehicle API for operations. FlexRay mapping and applicable SOME/IP or ara::com adapters. |
| L2 Adaptive AUTOSAR | Perotheia/Theia covers execution, communication, state, diagnostics, persistency, logging, health and package-based OTA. Formal AUTOSAR conformance remains unverified. |
| L1 Upstream platform | AGL UCB, Yocto/OpenEmbedded, Linux, systemd, Wayland, PipeWire, WirePlumber, networking and platform security. |
| L0 HAL and BSP | Existing hardware abstraction layer (HAL), Qualcomm and Raspberry Pi backends, board support, graphics, audio, inference and peripheral drivers. |

### Example control path

When Nina requests a call, L6 submits the same typed operation as the L9 Phone app. L5 checks permission and call state, then uses L4 hands-free connectivity. L8 governs presentation, L7 routes input and L5 arbitrates audio. A rejected request leaves the call state unchanged. A visible card grants no permission.

## 3. Platform and deployment

Start with an executable AGL UCB reference image. Keep product recipes in meta-ivx and board configuration in meta-ivx-bsp. Record the selected release and image manifest before replacing any service. Preserve upstream contracts behind IVX adapters and test each replacement separately.

| Target | Bring-up and evidence |
| --- | --- |
| Raspberry Pi 4 | Use the selected reference image for initial bring-up. Record the build and service inventory. Exercise display, touch, audio and connectivity as the development reference. |
| Radxa Dragon Q6A | Bring up the Qualcomm QCS6490, 8 GB prototype in parallel. Verify BSP, graphics, USB, networking, audio, power states and suspend/resume independently. Pi results cannot establish Q6A support. |
| Shared HAL | Use existing capability interfaces for both targets. Run identical app contracts against each backend. Detect missing acceleration and evaluate CPU or authorized remote inference. Keep board APIs below the application boundary. |

### Proposed lifecycle split

| Owner | Scope to confirm against the running image |
| --- | --- |
| systemd | Boot the OS, platform daemons and Theia supervisor. Avoid independent restart policies for processes managed by Theia. |
| AGL infrastructure | Retain upstream application integration, surface registration and layout. Document any launch or restart behavior before assigning an app to Theia. |
| Perotheia/Theia | Supervise assigned automotive processes, health and package transitions. Evaluate ART descriptions and actor execution. Record one start, stop and restart owner per process. |

### Package updates

Yocto builds initial images and packages. Perotheia/Theia manages deployed package evolution. This design excludes A/B root filesystem switching.

**Proposed recovery contract.** Verify signatures and dependencies before activation. Record the prior working set and migration plan, coordinate controlled restarts with each owner and check service health before accepting the new set. On interruption or failed health checks, recover a consistent package and data state. Specify the rollback mechanism and handling of irreversible migrations before testing. Section 10 defines the evidence.

## 4. Cockpit and peripheral interfaces

The Waveshare 7.9-inch display presents one asymmetric 1280 × 400 landscape console over HDMI with USB touch. Native applications occupy the left and Nina the right. IVX-HMI will set the pixel split. The two adjacent knobs sit below the screen with a concealed seven-aperture microphone array between them.

### Display and input roles

| Role | Contract |
| --- | --- |
| Main console | Reuse the AGL compositor, application and layout infrastructure. L8 selects activity and permitted interruptions. L7 applies layout, input focus and touch transforms. Preserve native controls when Nina exits. |
| Left rotary | Default to comfort and climate. The peripheral service reports events and drives feedback on the 1.28-inch, 240 × 240 Elecrow CrowPanel ESP32. Indicate the active mode. |
| Right rotary | Default to volume and media. Require explicit selection and visible feedback for context changes. Both knobs use a peripheral service outside the Wayland output list. |
| Auxiliary | Bind optional outputs by logical role. Resolve connector names in the backend. The main console must work with no auxiliary display. |
| Remote navigation | Publish only supplementary guidance to an optional virtual surface. The receiving cluster decides placement and removal. Preserve independent instruments and telltales through IVX loss, restart and update. |

### Reuse and decisions

Use Qt Quick/QML. Evaluate Neptune 3 UI controls, cards, templates and theme patterns individually against Qt versions, dependencies and licensing before extraction. Keep the existing application manager wherever practical. Avoid a general-purpose template engine. Review commercial and GPL-only modules explicitly.

Assess Qt Interface Framework against the existing HAL. Qt Automotive and Surrounding Reality remain references for later evaluation. Evaluate AGL Unified HMI and remote rendering for optional navigation. Transport and stale-content removal timing remain open.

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

Keep the visible Nina app separate from its runtime. Metis supports reasoning over permitted context, memory and tasks. Nina can propose a structured card or operation. Deterministic service policy checks authorization. L8 constrains interruptions and visual complexity according to driving context. L7 retains input routing. Section 7 separates audio focus from the conversational floor.

**Loss of service.** On assistant failure, release its input and audio claims, dismiss stale cards and retain native controls. On network loss, expose unavailable remote features. Do not silently repeat deferred operations after reconnect.

**Open privacy decisions.** IVX-AI must define the local/cloud split, identity boundaries, retention, deletion, consent and offline task behavior. Limit adapters to granted data and recheck permissions before resuming a task.

## 6. Phone and projection

L4 owns pairing, device selection, reconnect, transport and per-profile grants. L5 exposes call and media operations to all clients. A Bluetooth connection alone grants no permission to read personal data.

| Profile | Required behavior for review |
| --- | --- |
| HFP | Hands-free incoming and outgoing call state, answer, reject, hang up and two-way SCO audio. Coordinate call focus and microphone ownership. |
| A2DP | Receive phone media as a sink. Observe pause and resume decisions from audio focus. |
| AVRCP | Route transport controls and metadata to the selected playback session. |
| PBAP | Retrieve permitted contacts and call history. Handle denied access without disabling basic calling. |
| MAP | Offer messages only where supported and authorized. Respect presentation policy. |

### Two required receivers

Apple CarPlay and Android Auto are separate mandatory product capabilities. Each L4 receiver needs its own access, licensing, certification and viewport assessment. Establish a wired USB path first and evaluate wireless Wi-Fi/Bluetooth afterward. AAOS is an architectural reference. It supplies neither receiver.

### Proposed common Projection Service

| State | L5 coordination with L4, L7 and L8 |
| --- | --- |
| Connect | Identify the active phone and receiver. Check supported modes and grants. Keep the native UI available during negotiation or refusal. |
| Present | Prefer an embedded surface beside Nina when the receiver permits it and input mapping passes. Otherwise use a permitted full-screen mode with a route back to native UI. If neither fits, record the blocker. |
| Interact | Route video, touch, eligible rotary events, call state, media, navigation prompts and assistant capture to the active session. Keep a single owner for each input and microphone route. |
| Exit or disconnect | Invalidate the session, release capture and audio claims, remove video and restore native input. Reconcile calls and playback with current user intent before resuming. |

Test the complete sequence separately for each receiver. A simulated session can exercise the common service while access is pending. It cannot satisfy receiver acceptance.

## 7. Audio focus and conversation

Use AAOS-inspired semantics without an Android runtime dependency. A proposed L5 focus service arbitrates playback, gain and capture through PipeWire and WirePlumber. FSTTM decides who speaks next. A conversational turn alone cannot grant audio focus or microphone access.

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
| Call during media or Nina | Suspend incompatible playback and speech. On answer, transfer capture exclusively to the call. Keep projected assistants and Nina off the mic until release. |
| Guidance during playback | Duck radio or media and interrupt Nina if necessary. FSTTM may then resume, summarize or abandon the utterance after focus returns. |
| Phone assistant or Nina | Grant only one capture session. If busy, report unavailability. Revoke a stale grant on disconnect or process loss. |
| End of interruption | Recompute all active claims. Restore gain or playback only when remaining claims and user intent permit. A manual pause persists. |

For a permitted vehicle advisory, define its interaction with calls and guidance separately. Independent mandatory warnings must remain functional without IVX. Final priorities, gains, concurrent routes and timing belong to IVX-AUD.

**Acoustic evidence.** Verify which channels and firmware processing the Sipeed 6+1 USB array exposes. Test beamforming, localization, echo cancellation, full-duplex speech and barge-in with the installed port geometry, cooling and rotary noise. Compare output through the candidate DAC/amplifier or vehicle interface before selecting a route.

## 8. Vehicle access and failure isolation

Begin with simulated signals, then connect a read-only FlexRay feed. Keep actuation disabled during both stages. A displayed signal, an authenticated session and permission to execute a specific operation are separate facts.

### Observation and command boundaries

| Path | Contract for review |
| --- | --- |
| FlexRay to KUKSA | The existing gateway decodes frames. Map values to versioned Vehicle Signal Specification (VSS) paths with units, timestamps and quality. Confirm host transport and signal mapping with IVX-DEV and IVX-VEH. |
| KUKSA to consumers | Authorize reads and subscriptions for native clients and Nina context. Mark stale or invalid data unavailable. Agree freshness limits per signal before using it as a precondition. |
| Client to capability gateway | For a future operation, accept a typed request with caller identity and parameters. Check entitlement, driving context, current state, freshness and bounds. Deny when required evidence is absent. |
| Vehicle API to service | Only separately approved operations may reach an appropriate service adapter, including SOME/IP or ara::com where applicable. Expose no raw bus writes or arbitrary signal mutation. Return a result and distinguish acknowledgement from observed state. |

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

For each target, attach the build manifest, recipe revisions, installed package versions, license evidence, running unit, exposed API and test result. Classify each service as reuse, adapt, replace or missing. Assign a lifecycle owner and justify each replacement against an upstream contract test. Keep unavailable entries explicit.

## 10. Acceptance plan and revision record

All checks below are proposed and unexecuted. Record the build, target, test inputs, expected and observed behavior, logs and reviewer for each run. Report blocked cases separately from passing cases.

| Check | Evidence required for acceptance |
| --- | --- |
| T1 · Platform | Boot Pi 4 and Q6A independently. Capture §9 inventories, exercise common HAL contracts, touch, networking, audio and suspend/resume. Force a process exit and verify that only its assigned supervisor restarts it. |
| T2 · Native | With Nina stopped and the network disconnected, tune FM, adjust volume, use the comfort UI in simulation and check rotary feedback. Demonstrate basic navigation with the selected provider under its supported connectivity conditions. |
| T3 · Phone | Pair, reconnect and deny contact access. Answer, reject and end calls. Check duplex audio, metadata and media recovery. Confirm a manual pause survives a call. |
| T4 · Projection | Run §6 separately for CarPlay and Android Auto. Record permitted viewports, touch accuracy, call and mic routing, disconnect and native return. Require a pass for each receiver and track approval evidence separately. |
| T5 · Assistant | Exercise cards, shared API denial and a persistent task. Interrupt speech with guidance and answer a call during projected voice capture. Verify exclusive capture, nested focus recovery and native control after Nina exits. Record §7 acoustic results. |
| T6 · Updates | Reject an invalid signature and missing dependency. Interrupt installation and migration, force a failed restart and demonstrate rollback or recovery to compatible packages and data. |
| T7 · Vehicle | Run §8 on simulated and read-only feeds. Confirm stale data handling and zero writes. With remote navigation enabled, verify independent cluster operation on loss and update. |

### Revision history and sources

**v0.1** consolidated the initial technology baseline. **v0.2** added AGL reuse, Bluetooth and projection. **v0.3** aligns the ten layers, dual targets, package OTA, device boundaries and acceptance plan with IVX-SYS-001 v0.6.

Primary inputs are System Concept & Reference Architecture v0.6 §§01–06, IVX Cockpit Device Design v0.3 §§01–04 and IVX Software Stack v0.2 §§1–7. See the accompanying consistency review for individual findings and unresolved evidence. Auxiliary displays are optional. Camera integration is outside initial acceptance.
