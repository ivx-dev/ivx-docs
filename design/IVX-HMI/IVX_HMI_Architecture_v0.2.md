# IVX — Human–Machine Interface Architecture

| Document control | Value |
|---|---|
| Identifier | IVX-HMI-001 |
| Version | 0.2 |
| Status | Foundational design accepted; detailed contracts proposed for implementation review |
| Parent | IVX-SYS-001 System Concept & Reference Architecture v0.6 |
| Related | IVX-DEV, IVX-SW, IVX-PLT, IVX-AI, IVX-AUD, IVX-CON, IVX-VEH |
| Scope | Central infotainment, agentic interaction, contextual physical controls and optional supplementary displays |

## 1. Product definition and purpose

IVX provides a persistent, voice-first, agent-centric vehicle experience in which conversational intelligence, graphical interfaces and context-aware physical controls operate as complementary modalities of one interaction system. Nina is the primary intelligent interface, not an assistant bolted onto an application launcher. The user should be able to begin an interaction by speaking, continue it by touch or rotation, and return to conversation without losing the activity or its meaning.

This document is the foundation for subsequent implementation specifications and coding-agent assignments. It defines intent, responsibilities, contracts, examples, failure behavior and validation targets. It is not a claim that the proposed software exists or has been validated. Normative SHALL statements define design requirements; illustrative values, wire formats, names and policies remain proposed until their detailed specifications are reviewed.

IVX is voice-first, not voice-only. Conventional native functions must remain usable without Nina, network access where the function permits, or a connected phone. Persistent experience means continuity of permitted context and tasks, not permanent microphone capture, indefinite retention or unrestricted vehicle access.

## 2. Foundational interaction principles

| ID | Principle | Requirement |
|---|---|---|
| HMI-P01 | Agent-first | Nina SHALL be the primary intelligent interaction interface. |
| HMI-P02 | Persistent experience | Permitted preferences, activity context and task state SHALL survive application switches and eligible vehicle sessions. |
| HMI-P03 | Multimodal continuity | Voice, touch and rotary interaction SHALL operate on shared semantic state without forcing the user to restart a task. |
| HMI-P04 | Eyes-free operation | Common operations SHALL be accessible through voice or tactile input with minimal visual demand. Eyes-free is a design objective, not a validated safety claim. |
| HMI-P05 | Context-aware control | Rotary functions SHALL dynamically bind to the active interaction context. |
| HMI-P06 | Synchronized feedback | Main display, dial displays, RGB feedback and spoken responses SHALL reflect consistent authoritative state. |
| HMI-P07 | Predictability | Remapping SHALL be signaled, stable during manipulation and recoverable. |
| HMI-P08 | User sovereignty | The user SHALL be able to interrupt, override, cancel or correct agent actions. |
| HMI-P09 | Graceful degradation | Native infotainment SHALL remain available independently of Nina. |
| HMI-P10 | Deterministic execution | Agent requests SHALL pass the same authorization and domain validation as other inputs. |
| HMI-P11 | Attention economy | Presentation SHALL be proportionate to the task and applicable distraction policy. |
| HMI-P12 | Privacy | Capture, retention and cross-session restoration SHALL respect explicit permissions and user/profile boundaries. |

### 2.1 Engineering principles

Reuse AGL UCB application/display infrastructure, Qt Quick/QML and eligible Neptune 3 UI components. Retain the existing HAL and Perotheia/Theia middleware. Prefer ordinary QML components over a new template engine; do not build a custom compositor without demonstrated need. Separate presentation, policy, domain logic and hardware transport. Use typed service contracts and observable state. Support Dragon Q6A and Raspberry Pi 4 development/validation through common interfaces and capability discovery, not assumed hardware parity. Treat CarPlay and Android Auto as mandatory first-class projection experiences. Keep safety-critical instrumentation and real-time vehicle control outside IVX.

## 3. Interaction model and continuity

An activity is a user-oriented task or experience, not necessarily a process or visible application. A conversation may continue while navigation remains visible and radio plays. A foreground application is one context source; it does not automatically own every input or the conversational floor.

Distinguish personal memory (Nina), transient interaction state (Experience Orchestration), authoritative domain state (services), and presentation state (HMI). Persist only explicitly eligible context. Never restore stale microphone grants, authorization tokens, pending confirmations or physical input bindings blindly after restart. Revalidate restored tasks against current user, vehicle state, service availability and policy.

Examples:
- User says “play jazz”, then adjusts volume physically; Nina observes the actual volume and can understand “a little quieter”.
- User requests a destination, reviews a structured card, selects it by touch and continues the conversation while navigation remains foreground.
- User says “I'm cold”; Nina requests an authorized climate adjustment. A temporary dial binding permits further adjustment, and “put it back” refers to the previous confirmed value, not an invented value.
- User interrupts a long spoken response to answer a call. Conversation state may be retained, but microphone ownership is revoked and must be reacquired legitimately.
- On the next vehicle session, a permitted unfinished itinerary may be offered for continuation; an old confirmation is not automatically executed.
- Switching from native radio to projection does not destroy Nina's personal context or force a new conversation.

## 4. Logical architecture and responsibility boundaries

```mermaid
flowchart TD
 U[User] --> V[Voice / Nina]
 U --> T[Touch / QML]
 U --> R[Rotary peripherals]
 V --> E[Experience Orchestration L8]
 T --> H[HMI Shell L7]
 R --> P[Peripheral service]
 P --> H
 H <--> E
 V --> S[Authorized domain services]
 H --> S
 S --> H
 S --> V
 E --> H
 H --> A[AGL layout / Wayland compositor]
 H --> P
 P --> R
```

| Responsibility | Owner |
|---|---|
| Intent, personal context, agentic tasks, conversational floor | Nina / Metis / FSTTM, L6 |
| Activity, attention, interaction and presentation policy | Experience Orchestrator, L8 |
| Context binding selection, lifetime, priority | Context Binding Manager, logical L8 component |
| Rendering, input routing, policy enforcement at presentation boundary | IVX HMI Shell, L7 |
| Surface composition and application infrastructure | Selected AGL mechanisms |
| Domain state, business rules and authorization | Infotainment and vehicle services |
| Audio focus and microphone arbitration | Audio service, distinct resources |
| Device discovery, USB protocol, feedback delivery | Host peripheral service |
| Encoder/touch acquisition and local rendering | ESP32 dial firmware |
| Process supervision and deployed package updates | Assigned systemd/AGL/Theia lifecycle owners. Mender delivers packages; UCM admits, activates and recovers them (IVX-PLT-003) |

These are logical responsibilities, not mandated process boundaries. Assign exactly one restart/supervision authority per process in the platform specification. Experience policy must survive Nina loss. Service-level authorization remains independent of presentation grants. A visual focus grant never implies microphone, audio, conversational floor or vehicle command authority.

## 5. Cockpit presentation and applications

The approved device uses an upper 7.9-inch 1280 × 400 landscape capacitive touchscreen and a lower enclosure with two Elecrow CrowPanel ESP32 1.28-inch 240 × 240 rotary displays and central 6+1 microphone array. Dragon Q6A is the primary target; Pi 4 is a development/validation target. No additional climate display is required.

The asymmetric main display has a primary application region on the left and Nina presence on the right, with logical system controls, notifications and modal overlays. Exact pixel allocations, styling and animation are deferred. Nina presence communicates availability, interaction state and her conversation; it must not imply listening when capture is inactive. Her contextual cards are IVI Core plugins shown in the primary region, never over her face (§5.1). Native mode retains conventional controls; projection may occupy the primary region only if the receiver permits it, otherwise use an approved full-screen viewport. When Nina is unavailable, show an honest degraded state and preserve native navigation between applications.

Application categories: native (navigation, media, radio, phone, climate, vehicle, settings), intelligent (Nina presence and tasks; her cards are IVI Core plugins), projected (CarPlay, Android Auto), system (launcher, notifications, connectivity, diagnostics). Applications request logical roles rather than physical connectors.

Native application structure: QML View → observable Presentation Model → typed Service Client → authoritative Domain Service. QML must not implement vehicle bus logic, Bluetooth protocol, audio arbitration or agentic reasoning. Desktop simulation substitutes service clients, not the domain contracts.

## 5.1 Accepted hybrid persona and interaction presentation

Nina SHALL be persistently visible by default in an independently managed persona panel, with explicit user minimization and restoration. Minimizing or hiding the persona does not terminate the agent, cancel tasks, erase conversation or confer microphone permission. The primary panel hosts navigation, native applications and agentic interaction surfaces. Panel allocation is dynamic; expanding selection/action cards may occupy the primary panel subject to attention and projection constraints. Restore the previous valid activity after a temporary presentation ends.

Render the Nina persona natively in Qt Quick, with Nina's own view (built from the `nina-car` repository, whose Qt sources descend from nina-kiosk `qt/`; corrected 2026-12-21, see HMI-ADR-030). The view only presents: it draws Nina's face (persona frames mixed in a shader, with a software-renderer fallback) and her conversation, and it sends user acts back. It holds no Nina logic. It talks to Nina's core only over the typed gRPC `panel.v1` contract, the same panel her other screens use. Her view uses Qt GRPC for this; Qt GRPC is offered under GPL-3.0 or a commercial Qt licence only, so shipping it is a distribution decision still open under [practice review decision 7](../../architecture/IVX_Practice_Review_v0.1.md#owner-direction-and-decisions). The view runs as a separate process with its own window (`nina-car`), a mandatory persona component started together with L8 and not discovered by IVI Core (HMI-ADR-031). The System UI supervises it and places its window over the persona region under contract `ivx.persona/1`. On the 1280×400 display that region is 370×400: the System UI's header (her name and the minimize control) takes the top 64 px and her window covers the 370×336 below it. No cards are drawn over her face: every card is a separate feature plugin loaded by IVI Core, and Nina supplies typed card data only. Native Qt Quick/QML is the default for agentic cards, selections, confirmations, navigation controls, task progress and other HMI interactions. A separate primary-panel content WebView stays available on demand for web resources or appropriate web-based presentation. Qt WebEngineView is a candidate for that content WebView, not a verified platform dependency. The persona does not depend on a web engine.

**The view opens no audio device (decision of 22 December 2026).** Nina's view as it comes from her home reads the speaker's monitor for lip sync and the microphone's two channels for where the speaker is, through PulseAudio's recorder. In the car neither is the view's to open: what is captured, by whom and when is the audio service's decision (IVX-AUD), a monitor of the cabin's output carries calls and other people's media, and the image has no PulseAudio server. The view takes the level of her speech and the direction of the person speaking as values, from her core over the panel contract and, for direction, from the audio service once it provides one. Until those exist the view runs without them and says so in its log at start; a silent fallback is not acceptable.

| Surface | Responsibility | Lifecycle |
|---|---|---|
| Persona view (native Qt Quick) | Nina's visual identity, expressions and conversation, driven by `panel.v1` | Independent of foreground activity; user-minimizable; keeps running while hidden |
| Native QML interaction | Typed cards, expanding details, selection and actions | Activity-scoped |
| Content WebView | Web resources and appropriate web content | On demand, activity-scoped |

Keep the persona view and untrusted external content apart. The persona view is admitted native code whose only Nina interface is `panel.v1`; it has no vehicle interface and no capture authority. External content runs in an isolated content-WebView profile with no bridge to Nina or the vehicle. Validate navigation, permissions and any native bridge messages for the content WebView. Persona rendering failure must not stop Nina or native applications; show a truthful fallback. On both targets, verify the persona shader on the target GPU (with the software fallback), memory, resizing and crash recovery, and verify the content WebView's engine availability, licensing and sandbox. Exact geometry and resource budgets remain open.

Example: Nina offers three destinations while navigation is active. Native cards show the options, expand selected details and expose permitted actions. Voice, touch and rotary selection produce the same semantic result; selection is not itself authorization to execute. The previous navigation activity is restored after dismissal. A web resource may instead be displayed in the primary-panel content WebView without replacing the persona.

## 5.2 Nina as an independent agentic subsystem

Treat Nina as a black box at the IVX integration boundary. Her internal architecture includes the semantic core/world, Metis rules and the Pi agentic framework core loop, which may assist in discerning actions, alongside intentions/actions, memory and conversational management. This is a conceptual inventory, not a mandated execution topology. IVX must not depend on which internal reasoning mechanism produces a request.

The external contract covers observations, capability discovery, typed action requests, correlated execution results (confirmed/rejected/unconfirmed), semantic presentation requests, modality-independent interaction events, persona state and lifecycle/health. Experience Orchestration determines presentation policy; HMI renders and enforces it; domain services independently authorize execution. Nina may request presentation but does not directly control layout or execute arbitrary QML. Native operation remains independent of Nina.

Potential Nina refactoring is limited initially to placing and resizing her separate persona window, separating presentation from runtime lifecycle, exposing semantic presentation and interaction events, and integrating capability discovery and correlated results. The actual refactoring scope requires inspection of Nina; detailed external contracts belong in IVX-AI. Preserve Nina as a general-purpose agent rather than making its reasoning architecture automotive-specific.

## 6. Context-aware multimodal feedback and physical interaction

The design is inspired by Škoda Smart Dials and the open-source TrailCurrent Godwit implementation. Three complementary mechanisms are foundational:

1. Dynamic remapping: the active context selects a semantic dial function, rather than forcing nested touchscreen navigation.
2. Synchronized signifiers: round display icon, label, value, units and background match the active main UI; addressable RGB rings provide peripheral magnitude, temperature or status cues.
3. Hybrid touch and tactile cycling: center touch/press selects a sub-mode in the same order as the main UI; bezel rotation adjusts the selected value.

The selected Elecrow hardware's center touchscreen is described by the project owner as the press/click input rather than a mechanical bezel switch. Godwit documentation may describe a push switch; verify the exact purchased hardware and firmware behavior before defining event mappings. Do not assume mechanical press support. Provide adequate touch targets, debounce and accidental-touch rejection. RGB hardware support and brightness behavior also require bench validation.

### 6.1 Proposed binding matrix

| Context | Left dial | Right dial |
|---|---|---|
| Home | Master volume | Cabin temperature |
| Navigation | Master volume | Map zoom |
| Radio / SDR | Master volume | Frequency or preset |
| Media | Master volume | Track / browsing |
| Climate | Driver climate | Passenger climate |
| Phone | Call volume | Permitted call/contact selection |
| Ambient lighting | Master volume | Brightness / colour |
| Settings | Master volume | Selection / adjustment |
| Nina task | Master volume | Relevant temporary task control |
| Projection | Master volume | Receiver-supported input only |

The matrix supersedes fixed climate/audio assignments as a design direction; individual bindings remain proposed. Volume is normally predictable on the left, with explicit exceptions such as dual-zone climate. Define an accessible route back to volume in those contexts. Never assume unavailable vehicle features: capability discovery governs available modes.

### 6.2 Detailed scenarios

**Navigation:** right dial zooms the active map without pinch gestures. Left retains volume. Main map and dial feedback update together. If navigation is not available, show unavailable rather than sending an unrelated command. A route maneuver may provide optional peripheral feedback, never mandatory guidance or safety signaling.

**Radio:** right dial tunes FM frequency or cycles presets, with mode explicitly indicated. Tuning step and band come from the radio service and regional configuration. Display requested tuning as pending until confirmed; on failure show only a still-valid confirmed frequency. Mark an uncertain effect unknown until a fresh snapshot arrives. Left remains master volume.

**Dual-zone climate.** Live vehicle zones are read-only. Exercise the following adjustments only in a visibly labelled simulator. Each dial controls its corresponding simulated zone. Center touch cycles temperature, fan, airflow and seat/zone options in the exact displayed order, omitting unsupported capabilities. Temperature uses cool-to-warm cues plus numeric value and units. Fan uses magnitude; airflow uses a semantic icon; seat heating uses discrete levels. Changes to one zone must not accidentally affect the other. If only a single zone exists, adapt the available controls.

**Lighting:** brightness and colour are distinct modes; center touch changes mode and rotation adjusts it. A rainbow or colour cycle is permitted only where supported. This is a future/optional vehicle comfort integration, not a commitment to implement RV power systems.

**Energy and system status:** Godwit demonstrates green/red circuit and energy status feedback. IVX may adopt supplementary status patterns where data exists. Never present unverified data as healthy or substitute RGB for mandatory warnings.

**Agentic adjustment:** Nina interprets “I'm cold”, requests an authorized setpoint change, waits for confirmation and offers temporary dial control. Rotation changes the same domain value; Nina observes it. “Undo” is evaluated against current state and permission. If the vehicle gateway is read-only, Nina must explain that adjustment is unavailable; simulation may demonstrate the flow without commanding a real vehicle.

**Context switch mid-rotation:** user is tuning radio when navigation becomes foreground. Hold the existing binding for the active gesture, then apply the new binding after a defined idle boundary and updated signifiers. If the old capability becomes invalid, stop accepting its events immediately rather than redirecting them.

**Incoming call.** A call may take presentation priority while a locked or moving dial retains its eligible target. Re-evaluate the binding when the call ends. On the first credible ring AUD revokes active and pending conversational capture for Nina and the projected assistant and fences late grants. Exclusive call capture requires confirmed answer and verified backend release. After decline, missed call or hang-up each assistant needs fresh user activation and new authorization. Passive wake follows separate privacy and capture policy.

## 7. Context Binding Manager (CBM)

CBM is a logical component of Experience Orchestration, not necessarily a separate executable. It selects bindings from foreground activity, user selection, conversation, vehicle context and capability availability. HMI enforces the binding and peripheral service transports it. Firmware reports physical events and renders descriptors; it does not decide which domain capability to invoke.

### 7.1 Proposed semantic contract

| Field | Meaning |
|---|---|
| controlId | Stable left/right identity |
| contextId | Activity or conversation reference |
| capability | Typed operation reference, not arbitrary executable code |
| target | Zone, stream or resource identifier |
| value / stateRevision | Confirmed service value and version |
| range / step / enum | Valid adjustment constraints |
| visual | Icon, label, units, graphic token |
| rgb | Approved pattern, magnitude and brightness |
| subModes | Ordered supported parameters |
| priority / owner | Arbitration metadata |
| lifetime / expiry | Temporary or persistent binding |
| bindingRevision / sessionId | Stale event protection |
| restoration | Valid previous binding or default |

Illustrative simulator payload for the logical binding

```json
{
  "controlId": "right",
  "contextId": "climate-adjustment",
  "capability": "climate.setTemperature",
  "source": "SIMULATOR",
  "target": "passenger",
  "value": 23,
  "range": {"min": 16, "max": 30, "step": 0.5},
  "visual": {"label": "Passenger", "unit": "°C", "icon": "temperature"},
  "rgb": {"pattern": "thermal"},
  "bindingRevision": 42,
  "sessionId": "example-session",
  "lifetime": "temporary",
  "restoration": "previous-valid"
}
```

Illustrative event: controlId=right, sessionId=example-session, bindingRevision=42, sequence=107, kind=rotate, delta=+1. Reject unknown session, duplicate sequence, stale revision, invalid delta or unavailable capability. Translate to a typed domain request, validate authorization and bounds, then publish confirmed state. Relative events must not be blindly replayed after reconnect. Define coalescing and rate limits without losing final user intent.

### 7.2 Arbitration and lifecycle

[EXP §5](../IVX-EXP/) governs attention. Active calls take presentation priority. For a dial, first fence ineligible targets, preserve a valid held gesture and respect explicit locks. For an unlocked idle control, L8 applies the eligible activity ranking and deterministic tie-break. Ringing alone never seizes a dial. Audio preemption is independent.

L8 selects the descriptor. L7 alone interprets physical input and submits a typed domain operation under that descriptor. A choice card returns a selection to its registered initiator instead. Verify both visible feedback and a queue cut that excludes buffered old input. Reapply after a gap or lost proof. Use the latest synchronized domain revision on each new request. Binding revision alone cannot establish state freshness. See [API §7](../IVX-API/).

Proposed lifecycle: Unbound → Offered → Applied → Active → Suspended/Expired → Restored or Unbound. A new revision requires the applied boundary above. During uncertain transitions reject or quarantine input rather than applying it to the wrong function. Temporary bindings expire on task completion, cancellation, timeout, profile change, service loss or policy invalidation. Restoration revalidates the previous context. Unsolicited background activity must not seize controls.

USB is the example transport pending DEV qualification. On disconnect mark the dial unavailable; invalidate its session. On reconnect perform discovery, capability negotiation and full state resynchronization before accepting input. On host restart do not replay stale commands. On Nina crash remove Nina-owned temporary requests and retain valid native bindings. On Experience service loss use a defined conservative native fallback, not stale agent grants. On firmware mismatch disable unsupported functions and report diagnostics.

## 8. Feedback, attention and accessibility

Feedback channels share semantic state but need not repeat every event. Spoken confirmation should be concise and context-appropriate; do not speak every encoder detent. Display pending, confirmed, denied and unavailable states distinctly. RGB is supplementary: never rely on colour alone for important information. Proposed vocabulary: thermal blue-to-warm gradient; audio magnitude; navigation supplementary directional cue; system availability; Nina interaction state. Avoid distracting flashing, excessive brightness and confusion with instrument-cluster telltales. Provide day/night brightness policy and accessible labels. Listening indicators must derive from actual capture state.

Example: a service rejects a temperature change. Dial and main screen revert to the confirmed setpoint, show a brief unavailable/denied indication, and Nina explains only if relevant. Never announce success merely because a request was sent.

## 9. Agentic presentation and structured cards

Nina requests semantic cards rather than arbitrary executable QML. Card types include destination, communication confirmation, vehicle observation, task progress, media suggestion, clarification and error. The HMI validates schemas, Experience evaluates presentation policy, and the domain service authorizes any action independently.

A card contract should carry type/schema version, authenticated source, activity ID, content, provenance/freshness, priority, expiry, action identifiers and confirmation requirements. Action labels are presentation only; capability and typed arguments are validated against a registry. Reject unknown schemas, unsupported actions and stale cards. No arbitrary scripts, URLs as commands, or direct bus access.

Examples: destination card offers Start/Cancel; outgoing call card identifies recipient and requires applicable confirmation; cabin temperature card shows observed value and freshness; itinerary progress card supports cancellation; unavailable service card offers retry only when valid. A confirmation expires when its target changes or its context becomes invalid. A card must not outlive its authority.

## 10. Projection, audio and independent resources

Projection is not a mandatory capability. Android Auto is planned as an IVX feature plugin; CarPlay is not planned for now. Wired USB first and wireless target remain proposed sequencing. Receiver service owns sessions, decode, input transport and audio/mic routing; HMI owns permitted presentation. Embedded alongside Nina is preferred only when receiver/certification permits. Full-screen fallback must preserve an approved exit path and restore native activity after disconnect. Do not overlay arbitrary content on a restricted projection surface or inject unsupported rotary events.

Keep activity, visual attention, touch/rotary focus, audio focus, microphone capture, FSTTM conversational floor and vehicle authorization distinct. Use the six agreed audio focus primitives (GAIN, GAIN_TRANSIENT, GAIN_TRANSIENT_MAY_DUCK, LOSS, LOSS_TRANSIENT, LOSS_TRANSIENT_CAN_DUCK). Navigation prompts may duck media; follow the two-assistant interruption and recovery rules in §6.2. Nina spoken output may resume only after focus, policy and intent re-evaluation. Manual pause remains authoritative. Prevent competing assistant capture and acoustic feedback. Detailed audio rules belong in IVX-AUD.

## 11. Display roles and vehicle boundary

Logical roles: MAIN_CONSOLE, AUXILIARY, REMOTE_NAVIGATION, PASSENGER (future). External DRIVER_CLUSTER and HEAD_UP_DISPLAY are not IVX-owned safety surfaces. AGL UHMI / Remote Virtio GPU are candidates for supplementary remote navigation, subject to technical verification. The independent cluster owns final composition and must continue if IVX crashes, updates or disconnects. Mandatory speed, telltales and warnings remain outside IVX. Rotary displays are managed peripherals, not Wayland outputs.

Vehicle access uses existing HAL, KUKSA/VSS, FlexRay gateway and deterministic capability authorization. Start with read-only real vehicle integration and simulated writes. No safety-critical control or ADAS is introduced. Cabin camera, external camera belt, gaze and gesture are deferred context sources, not initial implementation requirements.

## 12. Technology and reuse strategy

| Technology/reference | Disposition |
|---|---|
| AGL UCB / Yocto / Linux / Wayland | Reuse selected upstream release and downstream meta-ivx layers |
| Qt Core, Quick, QML, Controls | Primary UI technology |
| Qt Multimedia | Evaluate against AGL/PipeWire services |
| AGL compositor, layout, application management | Reuse; reconcile lifecycle ownership with Theia |
| Neptune 3 UI | Adapt its patterns for controls, cards, lists, dialogs, media/climate and templates. Its QML is GPL-3.0 or commercial ([research](../../research/neptune3/README.md)), so copy no source without a licence decision. Decision of 22 December 2026: IVX code is Apache-2.0 by default, and a component may be GPL or LGPL where a dependency requires it; each such component is named with its reason when it is introduced |
| Qt Interface Framework | Evaluate against existing HAL/service interfaces |
| Qt Application Manager | Not adopted. Its package manifest was compared with ours; see the plugin model below |
| Qt Quick 3D / Surrounding Reality | Deferred/reference |
| Qt GRPC | GPL-3.0 (no LGPL option). Used by Nina's view (`nina-car`) for `panel.v1`; no IVX repository links it. A binary that links it is distributed under GPL-3.0 as a whole, its Apache-2.0 sources included. GPL-3.0 and LGPL-3.0 (Qt itself) both require that the owner of a consumer device can install a modified version of the covered component, which the signed image and the update path must allow for before a product decision (M6) |
| Qt Safe Renderer | Outside scope |
| TrailCurrent Godwit | Rotary firmware, protocol, host integration and simulator reference |
| Škoda Smart Dials | Industrial interaction reference |
| Nina / Metis | Persistent intelligence |
| Perotheia / Theia | AUTOSAR-inspired middleware; package-based OTA, not A/B |

Godwit's own sources are MIT-licensed per prior repository inspection, but its recipes also declare GPL-2.0-or-later components ([research](../../research/godwit/README.md)); preserve notices for reused code and audit dependencies. It is an experimental, substantially agent-developed project; review and test independently. Investigate dial-common, dial-left, dial-right, dial-common/docs/protocol.md, hmi/src/dials.cpp, hmi/src/knobs.*, hmi/qml/Simulator.qml and os/boards/dragon-q6a. These are candidate paths from prior inspection, not a pinned reuse inventory. Evaluate vendor-defined USB HID and CDC diagnostics. Do not copy its direct EGLFS architecture into the agreed AGL/Wayland design. Verify exact upstream revision, license and dependency compatibility before extraction. Neptune similarly requires per-file license and Qt-version audit.

## 13. QML and repository organization

Proposed modules: IVX.Theme (tokens), IVX.Controls (basic controls), IVX.Components (cards/lists/media), IVX.Layouts (layout primitives), IVX.Templates (ordinary reusable pages), IVX.Models (observable presentation state), IVX.Intelligence (Nina's card plugins; her presence is her own window). Use standard QML composition, not a proprietary template language.

```qml
import QtQuick
import IVX.Controls
import IVX.Templates
ApplicationPage {
    title: qsTr("Radio")
    RadioStationList {
        model: radioModel.stations
        onStationSelected: stationId => radioModel.tune(stationId)
    }
}
```

Illustrative API only. The structure first proposed here (shell/, modules/, apps/, integration/, with CMake presets) was not built. The ivx-hmi repository as it stands is `system-ui/` (shell, layout manager, presentation host, persona supervision), `ivi-core/` (registry, plugin and backend lifecycle), `experience/` (the L8 reference), `framework/` (the feature plugin interface), `features/` (feature packages, Radio first), `tools/feature/` (the feature generator) and `tests/`. Bazel is the build entry point; Qt's CMake runs behind it.

Experience policy is the logical component `ivx-experience`; it lives in ivx-hmi `experience/` as a plain C++ package with no Qt dependency. Firmware belongs in ivx-firmware, domain implementations in corresponding service repositories, and platform integration in meta-ivx/meta-ivx-bsp and ivx-platform. These are planned ownership boundaries, not claims that all repositories exist.

## 14. Implementation decomposition for coding agents

| Work package | Deliverable | Dependencies / acceptance |
|---|---|---|
| HMI-WP01 | AGL/Qt/Neptune reuse inventory | Pinned versions, license audit, REUSE/ADAPT/REPLACE/DEVELOP decisions |
| HMI-WP02 | Godwit rotary investigation | Pinned source, protocol and hardware capability matrix, bench test plan |
| HMI-WP03 | Desktop shell | 1280×400 logical regions, switching, Nina unavailable fallback |
| HMI-WP04 | QML component library | Reusable controls/templates, theme, component tests |
| HMI-WP05 | Simulated domain models | Typed operations, confirmed/pending/denied state, deterministic fixtures |
| HMI-WP06 | Context Binding Manager | Arbitration, revisions, lifetime, restoration, unit tests |
| HMI-WP07 | Peripheral service and firmware | Discovery, event/feedback transport, reconnect, diagnostics |
| HMI-WP08 | Native application skeletons | Radio/media/climate/phone/settings using shared models |
| HMI-WP09 | Nina and structured cards | Cross-modal continuity, schema validation, cancellation, degraded operation |
| HMI-WP10 | AGL integration | Actual compositor/layout/lifecycle integration on both targets |
| HMI-WP11 | Projection and audio integration | Receiver capability gates, focus and capture tests |
| HMI-WP12 | Auxiliary display and validation | Optional remote navigation isolation, end-to-end evidence |

Start WP01/WP02 and desktop simulation in parallel. Minimum executable prototype: asymmetric shell, launcher, Nina placeholder, media/radio/climate skeletons, reusable controls, simulated service APIs, application switching and unavailable fallback. No dependency on live Nina, FlexRay or projection for this prototype. Projection feasibility starts early despite later integration. Each agent task must identify requirements, allowed files, dependencies, interface contracts, tests, licensing and non-goals; no invented hardware support or unreviewed framework replacement.

## 15. Validation and acceptance scenarios

All tests below are planned, not executed. Separate invariant contract tests from target-specific graphics, decode, touch, USB, audio, SDR, networking, suspend and inference tests. Record results for Q6A and Pi 4 without requiring identical performance.

| ID | Scenario | Expected result |
|---|---|---|
| HMI-T01 | Voice starts media; dial adjusts volume; voice follows up | Shared confirmed state and context |
| HMI-T02 | Native radio with Nina stopped | Native operation continues |
| HMI-T03 | Navigation to radio switch | Right dial remaps with synchronized signifiers |
| HMI-T04 | Switch during active rotation | No detent applied to unintended capability |
| HMI-T05 | Dual-zone mode cycling | Correct zone and same order as main UI |
| HMI-T06 | Unsupported climate mode | Omitted or explicitly unavailable |
| HMI-T07 | Agent temporary binding expires | Valid previous/default binding restored |
| HMI-T08 | Stale/duplicate event | Rejected, no duplicate adjustment |
| HMI-T09 | USB unplug/reconnect | New session and full resync before input |
| HMI-T10 | Domain denies command | No false success; confirmed state retained |
| HMI-T11 | Ring during either assistant’s active or pending capture | Indicator follows actual cutoff. Show unavailable audio on failed isolation. No silent reactivation. |
| HMI-T12 | Manual pause before interruption | Playback remains paused |
| HMI-T13 | Projection viewport unsupported | Approved full-screen fallback |
| HMI-T14 | Projection disconnect | Native activity restored |
| HMI-T15 | Invalid/expired agent card | Rejected; no capability execution |
| HMI-T16 | Nina crash during temporary binding | Native fallback and stale grant cleanup |
| HMI-T17 | Experience crash/restart | Conservative fallback; revalidated state |
| HMI-T18 | Profile change / vehicle restart | No cross-profile leakage or stale confirmation |
| HMI-T19 | Cluster link lost / IVX restart | Independent cluster unaffected |
| HMI-T20 | RGB unavailable or colour not distinguishable | Labels/value still convey meaning |
| HMI-T21 | Real vehicle read-only mode | Writes denied; simulation clearly separated |
| HMI-T22 | Package update interrupts HMI | Quiesce, recover, revalidate bindings and state |
| HMI-T23 | Network unavailable | Offline-capable native functions remain usable |
| HMI-T24 | Dial touch bounce / rapid rotation | Debounced input, bounded rate, correct final value |
| HMI-T25 | Service state changes externally | All modalities converge on authoritative state |

Measure input-to-feedback latency, synchronization delay, dropped/duplicate events, recovery time, CPU/memory and usability on each target. Numeric thresholds, distraction assessment method and test hardware matrix are to be established in detailed design; no safety certification is implied.

Additional planned acceptance scenarios:

| ID | Scenario | Expected result |
|---|---|---|
| HMI-T26 | Minimize and restore persona during conversation | Agent and task continuity preserved |
| HMI-T27 | Persona view crashes or loses its `panel.v1` connection | Native HMI and agent remain independent; honest fallback |
| HMI-T28 | External WebView attempts privileged bridge access | Denied |
| HMI-T29 | Expand/select card by voice, touch or rotary | Equivalent semantic result; authorization remains independent |
| HMI-T30 | Temporary card dismissed | Previous valid activity restored |
| HMI-T31 | Nina internal reasoning mechanism changes | External contract remains compatible |

## 16. Architecture decision register

| ADR | Decision | Status |
|---|---|---|
| HMI-ADR-001 | Qt Quick/QML | Agreed |
| 002 | Selective Neptune reuse | Agreed |
| 003 | AGL compositor/layout reuse | Agreed |
| 004 | Separate HMI and Experience responsibilities | Foundational direction |
| 005 | Shared semantic operations | Foundational direction |
| 006 | Structured agentic cards | Proposed contract |
| 007 | Logical display roles | Foundational direction |
| 008 | Context switching with explicit signifiers | Supersedes fixed-only mapping |
| 009 | Desktop simulation | Proposed |
| 010 | Common QML modules | Proposed |
| 011 | Native operation independent of Nina | Agreed |
| 012 | Receiver-independent presentation | Proposed |
| 013 | Godwit reference | Agreed |
| 014 | Voice-first agent-centric interaction | Agreed |
| 015 | Persistent cross-modal continuity | Agreed |
| 016 | Dynamic context-aware rotary binding | Agreed |
| 017 | Synchronized multimodal feedback | Agreed |
| 018 | CBM within Experience | Proposed detailed design |
| 019 | Firmware independent of domain semantics | Proposed detailed design |
| 020 | Temporary agent-driven bindings | Proposed detailed design |
| 021 | Predictable ownership/restoration | Foundational direction |
| HMI-ADR-022 | Persistent user-minimizable persona panel | Agreed |
| HMI-ADR-023 | Reuse existing persona through embedded WebView | Superseded by HMI-ADR-030 (2026-12-21) |
| HMI-ADR-024 | Native QML agentic cards and action selection | Agreed |
| HMI-ADR-025 | Independent on-demand content WebView | Agreed |
| HMI-ADR-026 | Semantic presentation independent of renderer | Agreed |
| HMI-ADR-027 | Dynamic panels and expanding cards | Agreed |
| HMI-ADR-028 | Separate persona, content and native interaction lifecycles | Agreed |
| HMI-ADR-029 | Nina black-box integration; internal reasoning independently evolves | Agreed |
| HMI-ADR-030 | Nina persona rendered by Nina's native Qt Quick view over typed gRPC `panel.v1`, in the System UI persona region; no persona WebView | Agreed (2026-12-21) |
| HMI-ADR-031 | Nina is a mandatory persona component: its own process and window, started with L8 (not discovered by IVI Core), supervised and placed by the System UI under `ivx.persona/1`, updatable on its own (Mender); no cards over her face, every card is an IVI Core plugin | Agreed (2026-12-22) |

## 17. Open design and verification items

Select AGL release and confirm Q6A BSP; audit Neptune and Godwit at pinned revisions; verify Elecrow center touch/mechanical input and RGB capability; settle exact dial defaults, priority ties, gesture boundaries, timeout and brightness vocabulary; define IPC and schema versions; reconcile process supervision with Theia; define privacy/retention and profile restoration; validate projection receiver access, licensing and permitted viewport; define measurable latency/usability targets and applicable distraction requirements. Package-based OTA recovery and migration contracts belong in IVX-PLT. None of these are represented as completed integration.

## 18. References

- [AGL Unified Code Base](https://www.automotivelinux.org/software/unified-code-base/)
- [Qt Automotive](https://www.qt.io/development/qt-in-automotive)
- [Neptune 3 UI](https://github.com/qtproject/qt-apps-neptune3-ui)
- [TrailCurrent Godwit](https://github.com/trailcurrentoss/TrailCurrentGodwit)
- Škoda Smart Dials — interaction inspiration supplied by project owner.
- [Nina](https://github.com/nina-ai-dev/nina-live), [Metis](https://github.com/metis-lang-dev), [Perotheia](https://github.com/perotheia)
- [Qt Surrounding Reality](https://www.qt.io/qt-surrounding-reality-hmi-template)
- [Apple MFi](https://mfi.apple.com/), [Android for Cars](https://developer.android.com/training/cars) (not a receiver SDK).

Revision 0.1 consolidates the accepted HMI philosophy and earlier logical architecture proposals. Detailed contracts and examples are deliberately included to support later decomposition; they must not be mistaken for implemented or validated features.

Revision 0.2 records the accepted hybrid WebView/QML presentation design and Nina black-box integration boundary. No implementation or platform validation is implied.

Correction 2026-12-21 (HMI-ADR-030): the persona is rendered natively in Qt Quick by Nina's own view, not a WebView. Native rendering performs better, and Nina's typed `panel.v1` contract already serves her other screens. The content WebView is unchanged.

## 19. Plugin model and manifest (decision of 22 December 2026)

The owner's decision, with its second part of the same day. An IVX plugin is built on Nina's plugin contract and has a native view and, where it needs them, rules of hers and a system part. It has one manifest, `plugin.yaml`, in the car's own form. **Car plugins are packages of their own, listed in a marketplace of the car's** (below): nothing packaged for Nina Live is installed in a car, because a car plugin carries Qt binaries, her rules and a presenter in WASM together, and a Live plugin carries none of the first. What the two share is source: her ontology, her plugin contract, and the logic of a plugin that is ported. This replaces the separate IVX feature manifest; Qt Application Manager's package manifest was compared and is not adopted (its `id`, `version`, `categories`, `capabilities` and `intents` correspond to `name`, `version`, `category`, `needs` and the module's `tools`).

| Part | What it is | Where it runs | Manifest |
|---|---|---|---|
| Module | The presenter and the domain logic, a WASM module on Nina's plugin contract (nina-live `wasmplug/ABI.md`): tools, `/ui` routes, a tick, events | A plugin host process of its own, in a WASM interpreter | `module:` (exists) |
| View | What the person sees: a Qt/QML plugin in a shared library, with its presentations (card, full), icon and launcher entry | Loaded by IVI Core into the System UI process | `view:` (new) |
| Rules | Her rules for the plugin's field, where it has any: a Metis composition built into an image | Her agent, beside her other images. In the car it is accepted only when built on the car's director | `skill:` |
| System part | What must exist on the device outside the plugin: a daemon, a package, a device. For the radio, `mpd`, which plays the stream | A service of the platform, provided by the image | `system:` (new) |

Manifest additions, all optional for a plugin that has no such part:

| Key | Meaning |
|---|---|
| `targets: [ivx]` | The target platform. A car plugin names `ivx`, and the machines its view is built for; a manifest that names no target of the car is skipped |
| `needs: [name/version, ...]` | The facilities the device must offer (`ivx-view/1`, `audio-focus/1`). System parts are named under `system`, not here. Checked at install and at activation, never found missing at the first call |
| `brings: [plugin, ...]` | Plugins installed with it (as today) |
| `category: branch/group` | Its group in the store and the launcher; branches and groups are the marketplace's |
| `view: {title, library, qml, presentations, icon, order, launcher, ui}` | `title` is the name shown to the person (`name` is an id) and is required. The shared library (a bare file name, found under the installed plugin's `view/<machine>/`) and QML module, the presentations as today's `ui.json` has them, and `ui`: the `/ui` routes the view may call. Each must be one of `module.routes`, which carries the JSON schema of its request and answer |
| `module.limits` | The bounds the host applies to the module: memory, time per call |
| `system: {services: [{name, version?, provided_by, audio}]}` | Each service it relies on by name, who provides it (the image), and what its sound is. No unit, address or socket: those are the platform's. The audio entry is a request; the platform's table assigns the role, and a manifest that disagrees with it is refused |

Runtime rules:

1. **The view decides nothing and holds no state.** It calls its own module's `/ui` routes and draws the answers and events, each carrying a revision. After a restart of either side the view subscribes, then reads a snapshot.
2. **The module's process is not the System UI's child.** The platform's process manager owns it, so it outlives a System UI crash and is still there when the System UI returns.
3. **A module cannot corrupt its host or the System UI. It can still fail:** trap, loop, or ask for memory without end. The host bounds memory and time per call, reports a module that exceeds them, and restarts it. The host itself is native code under the process manager.
4. **One instance of a module's state.** In the car Nina does not load a plugin's module into her own process; she reaches its tools over MCP served by the plugin host. A plugin works with Nina stopped.
5. **Sound and vehicle go through the platform.** A module asks the audio service for focus through a host facility and obeys the answer; it never sets a volume. IVX's typed contracts (Artheia) remain the interface of platform services: audio, L8, the dial, the vehicle.
6. **A system part is the image's.** A plugin names what it needs; installing a plugin never installs a daemon. Activation is refused when a named part is absent.

### 19.1 The car's marketplace, installing and loading (decision of 22 December 2026)

The owner's decision: the car has a marketplace of its own to redistribute its plugins, for now a Git repository without signatures; signatures and proper redistribution come later. Plugins that are useful at home are ported, not shared: the internet radio is the first, the personalities (eight, each with its voice) are next, then cards such as weather and the plugins that rest on a person's online services. Porting them is how the marketplace, the installer and the loader get built.

| Question | Decision |
|---|---|
| Where it is | `ivx-dev/ivx-plugins`: the listing, and the tools that check it. A plugin's source stays in its own repository; the listing names it by commit |
| What a listing entry holds | Name, version, title, group, what it needs and brings, the machines its view is built for, and for every file of the package its size and SHA-256 |
| Without signatures | A package is still identified by its hashes: nothing is unpacked whose hash differs from the listing, and the listing is read from a pinned commit. That protects against a wrong or damaged file, not against whoever can write the repository; until listings are signed, installing from the marketplace is for development images only (the bench, the emulator), and a product image loads only what the image carries |
| Installing | A platform tool, not IVI Core and not a plugin, fetches, checks and unpacks a package into the installed-plugins directory and removes it again. Installing a plugin never installs a system part: a plugin whose system parts the image lacks is refused at install, by name |
| Loading | IVI Core scans the image's directory, and on a development image the installed one, and loads as §19 says. A name present in both is the image's: the installed copy is refused and logged |
| Defaults | What the image carries is default and not removable: Nina's personality in the car is one of these. The marketplace may list such a plugin for its version; it cannot remove it |

Settled by the first plugin, the internet radio (`web-radio`; the Qt fixture keeps the id `radio`), from the proposals of both sides:

| Question | Decision |
|---|---|
| Where a plugin is installed | One copy, one directory per plugin, read by IVI Core and by the plugin host alike: the image's (`/usr/share/ivx/plugins/<name>/`) and, on a development image only until listings are signed, the installed one (`/var/lib/ivx/plugins/<name>/`). A view is native code inside the System UI, so `ivx-view/1` is compatibility, not isolation |
| Reading the manifest | Strict YAML: duplicate keys, anchors, aliases and tags refused. Unknown keys under `view` and `system` are refused; elsewhere they are Nina's and ignored. A plugin whose `targets` lacks `ivx` is skipped |
| The plugin host | Nina's plugin runtime as a process of its own, one per plugin, interpreting the module with bounds from its first version. Built in nina-live (GPL-3.0) today; a separate process, so the licence does not reach the System UI |
| What a plugin host may take | One host per plugin, so its memory is counted per plugin. Measured in the emulator image on 22 December 2026 with the radio (amd64, interpreted, by nina-controller): with the module built by Go the host settles at 88 MB, with the same module built by TinyGo at 23 MB (high-water mark 33 MB); the module itself is 2.6 MB against 256 KB. So: a module for the car is the small build (TinyGo for a Go module); `module.limits.memory_pages` is set from a measured day of use with half again as margin (the radio: 32 pages, 2 MiB); and a host for a plugin of the radio's size stays under **32 MB settled and 48 MB at its high-water mark**. A plugin that needs more says so in its listing and is accepted by a decision, not by default. The host runs with a Go memory limit (`GOMEMLIMIT=48MiB`) as a bound for a worse module. The numbers for aarch64 come with the board and replace these |
| Who owns the host process | Theia's supervisor, as every process IVX brings (PLT-002 §4, the owner's decision of 22 December 2026), and nobody else: the supervisor starts the host of every enabled plugin, restarts it after a crash and stops it. IVI Core never starts, stops or restarts a host; it finds the hosts that run and attaches to them (§19.2). The host makes its two sockets itself and is not started by a first connection. The two systemd unit templates built first (`nina-plugin@.socket`, `nina-plugin@.service`) stay on development images until the supervisor can start and stop a child at run time and keep a crashing host down |
| View to host | HTTP/1.1 on a unix socket per plugin, events as a server-sent stream. Every answer and event carries `{start, revision}`; `start` differs at every module start. The view opens the event stream, reads a snapshot, then applies events above it; a gap, another `start` or a reconnection means reading the snapshot again. Only the snapshot and events set the view's state; the answer to a call does not. No request is repeated by itself. The QML gets a model object, never the socket. **This wire is the first one, not the permanent one**: it was taken because the module's contract already speaks `/ui` routes, and a fake host that assumed another event form went unnoticed until the first run on a target. The candidate for the permanent wire is Qt GRPC with Qt Protobuf, typed on both sides (§19.2); because the QML sees only the model object, the change touches that object and the host's socket and no view |
| Nina to host | MCP on a second unix socket of the same host. The two sockets are meant to have different access; while the System UI, Nina and applications run as one user that separation is by path only, a known limit until the image has separate users |
| A module reaching a system part | `service://NAME`, lines as frames. The platform's table (`/etc/ivx/services.d/NAME.yaml`: the process's name with its supervisor, socket, audio role) places the name; a module never names or learns an address |
| Sound | The audio service is a process of its own, so that a System UI crash ends no lease (IVX-AUD). A caller is identified by its peer credentials and control group, never by a message; the stream of a system part is recognised by the unit its process belongs to. The facility `audio-focus/1` has `focus`, `release`, `intent` (what the person asked for) and `state`, and events `granted`, `delayed`, `denied`, `ducked`, `paused`, `lost`, `resumed` (with whether to resume) and `revoked`. One plugin owns a playing service |

Decided since, and then reversed by the owner on the same day: plugin hosts were to stay systemd's, for socket activation and for the audio service identifying them by their unit's control group. They go under Theia's supervisor with everything else IVX brings; what that needs from the supervisor is listed in PLT-002 §4. One open point closes with it, and was sharpened on the same day (§19.2): a disabled plugin's host is stopped by its supervisor because the platform's record says the plugin is disabled, not on IVI Core's request.

Still open: what the person can do when a plugin's view cannot be loaded while its host plays (the host is the supervisor's and goes on; the master mute works, and a stop from the System UI's own controls is not specified yet); which of two media features gets Home's one media slot (by `order` for now; by L8's selection once the reference carries it); signed listings and installing after the image is built; separate users for the view's and Nina's sockets; the frozen form of the audio port (the first one is a local socket with the message names of IVX-AUD §8; its typed form follows when the message set has settled: an Artheia interface of the audio service, which becomes a node like every backend, reached by the System UI over gRPC and by plugin hosts over Theia's transport, §19.2).

### 19.2 Three lifecycles, and the wire between view and presenter (owner's direction of 22 December 2026)

A presenter must outlive a crash of the System UI. So the three things that were spoken of as "the plugin's lifecycle" have three owners:

| Lifecycle | Owner | What it covers |
|---|---|---|
| Execution | Theia's supervisor | Starting and stopping a plugin host, restarting it after a crash, keeping a crash-looping one down. Installing and updating a plugin belongs to the platform as well: the update service on a product image, the installer of §19.1 on a development image |
| Presentation | IVI Core | Finding the hosts that run, loading and unloading a plugin's QML view, connecting and reconnecting to its host |
| Experience | L8 | Which activity has the screen and the person's attention |

Inside the host: the plugin host runs the module, and the presenter (the module) holds its own state.

**Attaching is not starting.** When the System UI starts, or starts again, IVI Core finds each running host, connects, reads one consistent snapshot, follows the changes after it and builds the view from that. Attaching a view must not initialise the presenter or reset its state; the `{start, revision}` pair on every answer and event is what lets a view tell a presenter that went on from one that started anew.

**A view is a projection of something that runs without it.** When the person goes from the radio to navigation, L8 moves the attention, IVI Core may unload the radio's view, the radio's presenter goes on and the sound goes on under IVX-AUD's policy. Coming back builds the view again from the presenter's state of that moment.

**What survives what.** A module can trap or run out of its bounds, and the host is a program that can crash, so the guarantee is continuity across failures of the presentation, not a presenter that never ends:

| What fails | The presenter's state |
|---|---|
| The System UI crashes or is restarted | Kept, in memory |
| A view is unloaded | Kept, in memory |
| The connection between view and host breaks | Kept, in memory |
| The module faults or the host crashes | Lost unless the plugin wrote it to its data folder; the view sees another `start` and reads the snapshot again |
| The plugin is updated | Carried over only where the plugin migrates its stored state |
| The device restarts | Only what the plugin stored |

Shown so far, once, in an emulator guest set up by hand (s-231e13df step 5): the System UI restarted while the radio played, the sound went on and the card showed it playing; the host killed while it played, muted within 0.3 s and the view said its state may be old. Not shown: the supervisor in the owner's role, which waits for Theia's answers on a child that is not a Theia node and on starting and stopping a child at run time (PLT-002 §4).

**The lower part of a plugin is an Artheia node (owner's direction of 23 December 2026).** Whatever runs under Theia's supervisor has to be in the supervisor's tree and in the network graph, and both are generated from the Artheia model. So a backend that IVX brings (a plugin host, the audio service, the vehicle observer) is declared as a node, not started as a foreign program. The supervisor can run a program that is not a Theia node, but such a program is outside what the platform gives a node (the owner, 23 December 2026): the keep-alive and the watchdog (the supervisor would see it end, and not see it hang), the control of heap and memory, and the graveyard, where what a crashed process left is kept for the post-mortem. Read in Theia `e99e18e0`: the memory cap of a process is set by the supervisor before it starts the program (`mem_limit` in the manifest, an address-space limit), and the crash record is written by a library inside the crashing process and handed out by the supervisor (`GetTombstone`, the `tombstone_dir` of the tree). That is the reason to make a backend a node, and the foreign-program form is left for what cannot be one (the System UI as a Qt process, until it carries the runtime's beat):

| What the model gives a backend | From the language (`art-lang-grammar`, Artheia `82dbf93`) |
|---|---|
| Its place in the process tree | A `composition` is one process; a `cluster` is what is installed together; the supervisor's tree and `executor.json` are generated from them |
| Its address | `tipc type=… instance=…` on the node; a node type used several times is a `prototype` that replaces only the address |
| Supervision | `reporting = true`: the supervisor's watchdog sees its heartbeat, and it can be started, stopped and restarted through the supervisor's control surface (`StartChild`, `TerminateChild`, `RestartChild`, `DeleteChild`) |
| Its interfaces | Ports of four kinds on two interface flavours: `server`/`client` on a `clientServer` interface (a call and its answer), `sender`/`receiver` on a `senderReceiver` interface (published data) |
| Its settings | `config` and `params`, kept by Theia's persistency |
| Its messages | `message` and `enum`, from which the `.proto` is generated: the same definitions the System UI and a Go process use |

For a plugin this reads: one node type `PluginHost` with a `server` port for the view's calls (the snapshot, an action), a `sender` port for its events, a `client` port to the audio service; each plugin is a prototype of it with its own address, in a composition of its own, so that it is one process the supervisor restarts alone. The plugin host is a Go program, so it is a node of Theia's Go runtime (working on a branch of Theia on 22 December, not merged).

Which transport where follows from that:

| Link | Transport |
|---|---|
| The System UI to a backend (a view to its plugin host, the volume control to the audio service) | gRPC, with Qt GRPC as the client. AGL still speaks plain HTTP in places; IVX does not copy that |
| A backend to a backend (a plugin host to the audio service, anything to Theia's own services) | Theia's transport, the ports of the model |
| Nina to a plugin's tools | MCP, her tool protocol |

If Unix-domain sockets under gRPC give trouble on the target, the fallback for the first row is Theia's transport as well, which has streams, framed messages and broadcast.

Open, each with the `theia` agent or the proof (s-1fe70fc0), none decided here:

- **How the System UI's gRPC reaches a node.** Either each backend also serves gRPC on a socket of its own, or Theia's communication service, which today bridges gRPC to Theia's transport for external tools, does it for all of them, so that the System UI holds one connection.
- **A plugin installed after the image was built** has no address and no place in a graph generated at build time. It needs a rule: an address range for plugin hosts and a child added at run time.
- **Who may speak on Theia's transport.** A Unix socket tells a service who called; an address on Theia's transport does not, and on 22 December a second process that bound a node's address received its calls. Backends of different trust on one transport need that closed: the runtime refusing a second owner, and the system's access policy limiting who may open such a socket.
- **The Go runtime** has no state machines and no tracing yet and is not merged.
- **The memory bound of a Go node.** The supervisor's cap is an address-space limit, and that cannot bound a Go program: measured on amd64 (nina-controller, 23 December, `notes/go-address-space.md` on s-1fe70fc0), no Go program starts below about 720 MiB of address space, while the plugin host with the radio uses 34 MB. For a Go node the bound has to be the control group's memory limit, set by whoever starts the process, with `GOMEMLIMIT` beside it.
- **The crash record of a Go node.** Go's runtime owns the signals, so the C++ tombstone library does not apply; Go's own form is a crash output file with every goroutine's stack (`runtime/debug.SetCrashOutput`), which the Go runtime would have to write where the supervisor looks.
- **A control group of its own for each child, with a known name.** The audio service knows a plugin host today by its systemd unit's control group and refuses everyone else. Under the supervisor that unit is gone; the same fact has to come from a control group the supervisor (or Theia's `osi` service, which already keeps a slice for the firewall's per-service rules) gives each child. This also answers the memory bound above, and it is settled before the audio port moves.

**The wire.** Decided by the owner on 22 December 2026: HTTP with a server-sent stream is not kept. It is a valid way to talk across languages, but every route, body shape and event form on it is a convention of ours that nothing checks, and we do not want that overhead. It also gives nothing that gRPC lacks and lacks what gRPC has: on HTTP/1.1 every call waits for its own connection and the event stream holds another, where gRPC carries calls and streams side by side on one connection, each either awaited or not. Both faults of the first target run came from exactly this: an event form that only one side knew, and a plugin host that was never found again once Qt had used up its six connections to it (s-231e13df step 5). The view's wire, and after it the audio port, carry **protobuf messages defined once, in Artheia's language** (`.art`), as IVX's contract profile already is (IVX-API-001): Artheia's generator writes the `.proto` and the bounds file from the model, and each end's code is generated from that `.proto`. Nobody writes a `.proto` by hand, and the System UI, a plugin's host and a C++ service cannot disagree about a message. Between the System UI and a backend they travel on gRPC; between backends, which are Artheia nodes (below), on Theia's transport.

| From the one model | Generated with |
|---|---|
| `.proto` and the bounds (`.options`) | Artheia (`gen-fc --proto-out`, as ivx `bazel/contract.bzl` does for profile v0.2) |
| C and C++ message code | `protoc` with nanopb |
| Qt message and client classes | `qtprotobufgen`, `qtgrpcgen` |
| Go message and service code | `protoc-gen-go`, `protoc-gen-go-grpc` |

What the generator gives and what we add, from the `theia` agent's reading of Artheia `82dbf93` (23 December 2026):

| Point | Rule for IVX |
|---|---|
| The `.proto` holds messages and enums only, `proto3`, the package name with dots as underscores, no options | The gRPC service file (which call, which stream) is written by hand and imports the generated `.proto`; it is the only hand-written part. Go's import path is given to its generator as a flag |
| A field's number is its position in the message | A message only grows at its end. A removed field stays as `reserved`. Inserting or reordering is a new message |
| Nothing promises this across Artheia versions | The Artheia commit is pinned, the generated `.proto` is committed beside the model, and CI fails when a regeneration changes it or when a change breaks the wire |
| Field names are kept as written | No field is named like a keyword of C, C++, Go or QML (`class`, `switch`, `type`, `default`, …); the check that guards the model refuses one |
| Bounds are only in the `.options` file, which only nanopb reads | An end that does not use nanopb enforces nothing by itself. Where both ends are Qt and Go (a view and its plugin host), the bound is checked by code generated from the same `.options`, or the proof (s-1fe70fc0) shows another way; an unbounded message between two processes is not accepted |

The encoders:

| End | Encoder |
|---|---|
| The System UI (QML through IVI Core's model object) | Qt Protobuf, with Qt GRPC as the client |
| A Go process (the plugin host, Nina) | Go's protobuf |
| A C or C++ service (the audio service, native parts) | nanopb, as Theia and IVX's native contract stack use it: it encodes almost in place and is much faster than the general library, at the price of a fixed upper bound for every array and string, which a contract on a head unit should state anyway. It is the same wire format, so the three ends understand each other |

Every repeated field and string therefore has a stated bound in the model, which the generator writes to the options file, and a message that does not fit is refused, not cut. Qt GRPC is the candidate for carrying the messages (calls and streams, generated on each side); what is open is only how, and one proof answers it before the first interface is converted. Checked on 22 December 2026 against the emulator image and its SDK:

| Question | Found |
|---|---|
| Is it in our AGL image? | Yes: `qtgrpc` 6.12.0 with its QML plugins is in the image and in the SDK's target sysroot, beside `grpc` 1.80.0 and `protobuf` 6.33.6 |
| Unix-domain sockets? | The library carries the `unix` and `unix-abstract` address schemes and connects through Qt's local socket. Read from the library; not yet run |
| Server side? | Qt GRPC is a client only. The System UI is the client on each link, which fits; the servers are the Go host and the C++ audio service |
| Code generators? | **Missing from the SDK**: `qtprotobufgen` and `qtgrpcgen` are in neither sysroot, so a Qt client cannot be generated with it yet |
| Host build? | Not checked: the Bazel build's Qt needs the same module |
| Licence | As the image's licence manifest records it for `qtgrpc`: commercial, or LGPL-3.0-only, or GPL-2.0-only |
| nanopb? | `libprotobuf-nanopb0` 0.4.9.1 is in the image; IVX's native contract stack (ivx `sitl/native`) already generates its messages with it |

Before the first interface is converted, one proof on the image (s-1fe70fc0): a generated Qt client in QML against a Go server and against a C++ server that encodes with nanopb, on a Unix socket, with a snapshot call and a server stream; the three encoders shown to agree byte for byte on bounded messages; the caller's identity established the way the audio port needs it; and the memory of each end measured. For the audio port the proof also weighs the lighter form, the same protobuf messages as packets on today's socket, against Qt GRPC. The lifecycle ownership above does not wait for it: it holds on today's wire, which stays until its replacement is proved and no further convention is built on it.
