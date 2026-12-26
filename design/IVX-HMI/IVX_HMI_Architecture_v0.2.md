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

### 8.1 Automotive typography and readability

Use Roboto Flex as the development baseline and evaluate Neue Frutiger World as the preferred commercial-production candidate, subject to licensing, target rendering and readability validation. Production selection is not frozen. The typography policy applies to native Qt Quick presentations, System UI and controlled web content; supplementary dial displays require their own physical-size and glance validation. It does not extend IVX ownership to mandatory instrument-cluster warnings.

| Font | License (reported; verify exact distributed files) | Recommendation |
|---|---|---|
| Neue Frutiger World | Commercial | Research-backed first choice |
| Roboto Flex | SIL OFL | Research-tested free alternative; development baseline |
| Fira Sans | SIL OFL | Humanist alternative |
| Source Sans 3 | SIL OFL | Humanist alternative |
| Atkinson Hyperlegible Next | SIL OFL | Character differentiation |
| Noto Sans | SIL OFL | Multilingual interfaces and fallback candidate |

Proposed starting specification, not a validated production requirement:

| Parameter | Specification |
|---|---|
| Font family | Neue Frutiger World or Roboto Flex |
| Normal text weight | 400 |
| Important information | 500–600 |
| Critical warnings (within IVX scope) | 600–700 |
| Character width | 100%, non-condensed |
| Target physical x-height | 4.3 mm at 760 mm viewing distance |
| Target angular x-height | Approximately 20 arcminutes |
| Numerical displays | Tabular numerals where supported |
| Text case | Sentence case |
| Readability validation reference | ISO 15008 |
| Glance behavior measurement reference | ISO 15007 |

The physical x-height and viewing distance reproduce the experimental conditions of the research reported in the supplied typography recommendation. The suggested weights are engineering starting points, not experimentally validated recommendations from that paper. Roboto Flex was reported as directly evaluated; the other open-source alternatives were not evaluated in that study. The reported sample of 30 young adult drivers does not establish a universally optimal typeface. The paper's bibliographic identity and results must be verified before treating these research claims as established evidence. Verify applicable editions and scope of ISO 15008 and ISO 15007; citing them does not establish compliance.

#### Native Qt Quick implementation

Provide shared typography tokens in the IVX HMI design system, used by System UI and generated native feature presentations. Package approved local font assets and license notices, register the family through Qt, and verify variable-axis and tabular-numeral support against the pinned target Qt build. Use explicit supported weights/axes or tested static instances when variable-font support is insufficient. Verify fallback coverage for required languages and avoid silent substitution that changes metrics. Determine pixel sizes from measured physical display density and actual rendered glyph x-height, not nominal point size or screen resolution alone. Validate on the main display and physical dials separately; host screenshots are not physical readability evidence.

#### Controlled web content reference

The following CSS is a starting configuration for web-based HMI content, not the native Qt implementation. The font asset must be locally packaged and its supported axes verified.

```css
@font-face {
    font-family: "Roboto Flex";
    src: url("RobotoFlex.woff2") format("woff2");
    font-weight: 100 1000;
}

:root {
    font-family: "Roboto Flex", sans-serif;
    font-weight: 400;
    font-optical-sizing: none;
    font-variation-settings:
        "wght" 400,
        "wdth" 100,
        "opsz" 20;
}

.instrument-value {
    font-weight: 500;
    font-variant-numeric: tabular-nums;
    font-variation-settings: "wght" 500, "wdth" 100, "opsz" 20;
}
```

The explicit weight axis on the numerical style prevents an inherited low-level weight setting from overriding the intended 500 weight. Optical size 20 is a tuning candidate, not a physical x-height specification.

#### Implementation and validation evidence

Implement the shared typography baseline with Roboto Flex in the native HMI; verify font packaging, license notices, actual family/axis selection, tabular numerals, multilingual fallback and layout stability. Record exact font version, Qt version, display dimensions, viewing distance and measured x-height. Evaluate legibility, contrast, day/night rendering and glance behavior under representative conditions, including older drivers. Compare the commercial candidate only when licensing permits. No font acquisition, implementation, study verification or physical validation is claimed by this section.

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
| HMI-ADR-032 | Cards as in Nina Live, whose design is taken as it is; the departures are listed with their reasons (§20.11). IVI Core lays out, IVI Experience decides the focus and keeps the one record of what is open, Nina asks when a tool of hers succeeded; glyphs of the docked cards at Nina's picture; the encoders move between, expand and close cards | Proposed (2026-12-23), owner's direction |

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

**Superseded in one point (26 December 2026):** IVX plugins are written in C++ (the owner's decision). There is no WASM module and no interpreter in the car: the "Module" row below and the WAMR answer further down are history. The `module:` form that IVI Core's reader still accepts is to be removed. All plugins are published in the car's public marketplace for M3 (the owner, 26 December 2026); a plugin's system part (units, device rules, mounts) comes only by the bundle.

The owner's decision, with its second part of the same day. An IVX plugin is built on Nina's plugin contract and has a native view and, where it needs them, rules of hers and a system part. It has one manifest, `plugin.yaml`, in the car's own form. **Car plugins are packages of their own, listed in a marketplace of the car's** (below): nothing packaged for Nina Live is installed in a car, because a car plugin carries Qt binaries, her rules and a presenter in WASM together, and a Live plugin carries none of the first. What the two share is source: her ontology, her plugin contract, and the logic of a plugin that is ported. This replaces the separate IVX feature manifest; Qt Application Manager's package manifest was compared and is not adopted (its `id`, `version`, `categories`, `capabilities` and `intents` correspond to `name`, `version`, `category`, `needs` and the module's `tools`).

| Part | What it is | Where it runs | Manifest |
|---|---|---|---|
| Module | The presenter and the domain logic, a WASM module on Nina's plugin contract (nina-live `wasmplug/ABI.md`): tools, `/ui` routes, a tick, events | A plugin host process of its own, in a WASM interpreter. **Changed on 23 December, evening:** no interpreter, the lower part is a native node (§19.2, "The lower part is a native node"). | `module:` (exists) |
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
4. **One instance of a module's state.** In the car Nina does not load a plugin's module into her own process; she reaches its tools over MCP served by the plugin host. A plugin works with Nina stopped. (How Nina reaches the tools once the host is a C++ node is open, §19.2; the rule of one instance stays.)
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
| The plugin host | Nina's plugin runtime as a process of its own, one per plugin, interpreting the module with bounds from its first version. Built in nina-live (GPL-3.0) today; a separate process, so the licence does not reach the System UI **First form.** By the owner's decision of 23 December 2026 the lower part becomes a C++ Artheia node that runs the module in an interpreter library (§19.2); this row describes what runs until then. |
| What a plugin host may take | One host per plugin, so its memory is counted per plugin. Measured in the emulator image on 22 December 2026 with the radio (amd64, interpreted, by nina-controller): with the module built by Go the host settles at 88 MB, with the same module built by TinyGo at 23 MB (high-water mark 33 MB); the module itself is 2.6 MB against 256 KB. So: a module for the car is the small build (TinyGo for a Go module); `module.limits.memory_pages` is set from a measured day of use with half again as margin (the radio: 32 pages, 2 MiB); and a host for a plugin of the radio's size stays under **32 MB settled and 48 MB at its high-water mark**. A plugin that needs more says so in its listing and is accepted by a decision, not by default. The host runs with a Go memory limit (`GOMEMLIMIT=48MiB`) as a bound for a worse module. The numbers for aarch64 come with the board and replace these These figures are the Go host's; the C++ node is measured anew with the first plugin, and its bound is the supervisor's memory cap. |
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

Shown so far, once, in an emulator guest set up by hand (s-231e13df step 5): the System UI restarted while the radio played, the sound went on and the card showed it playing; the host killed while it played, muted within 0.3 s and the view said its state may be old. Not shown: the supervisor in the owner's role, which comes with the plugin's node (below).

**The lower part of a plugin is an Artheia node (owner's decisions of 23 December 2026).** Whatever runs under Theia's supervisor has to be in the supervisor's tree and in the network graph, and both are generated from the Artheia model. So a backend that IVX brings (a plugin's lower part, the audio service, the vehicle observer) is declared as a node, not started as a foreign program. The supervisor can run a program that is not a Theia node, but such a program is outside what the platform gives a node: the keep-alive and the watchdog (the supervisor would see it end, and not see it hang), the control of heap and memory, and the graveyard, where what a crashed process left is kept for the post-mortem. Read in Theia `e99e18e0`: the memory cap of a process is set by the supervisor before it starts the program (`mem_limit` in the manifest, an address-space limit), and the crash record is written by a library inside the crashing process and handed out by the supervisor (`GetTombstone`, the `tombstone_dir` of the tree).

| What the model gives a backend | From the language (`art-lang-grammar`, Artheia `82dbf93`) |
|---|---|
| Its place in the process tree | A `composition` is one process; a `cluster` is what is installed together; the supervisor's tree and `executor.json` are generated from them |
| Its address | `tipc type=… instance=…` on the node, fixed in the network graph of IVX's layer |
| Supervision | `reporting = true`: the supervisor's watchdog sees its heartbeat, and it can be started, stopped and restarted through the supervisor's control surface |
| Its interfaces | Ports of four kinds on two interface flavours: `server`/`client` on a `clientServer` interface (a call and its answer), `sender`/`receiver` on a `senderReceiver` interface (published data) |
| Its settings | `config` and `params`, kept by Theia's persistency |
| Its messages, their encoding and the transport | `message` and `enum`; the generator writes the `.proto`, the nanopb code, the node's skeleton and the routes |

The four points that were open on the morning of 23 December, as the owner decided them:

| Point | Decision |
|---|---|
| How the System UI reaches a node | Through Theia's application generator: the System UI is a composition of the layer and links the node library the generator writes for it, without the generated `main` (the spike's finding, below; the generator's separate library form `gen-fc-lib` is for "a standalone app that owns its own main and event loop" and takes every node of the layer): the generated node classes are linked into the System UI, which keeps Qt's event loop, and its nodes speak Theia's transport to the plugin's node. No gRPC, no socket of ours and no hand-written service file between a view and its presenter. The owner has used this form with Qt before |
| A plugin that is installed later | Plugins are ours, built in our build tree, not third-party code. Every plugin of a release is in the layer's model with its node and its address; only its installation is optional. Nothing is added to the graph on a running car. **Changed by the owner on the afternoon of the same day** ("A plugin added to a deployed runtime", below): a plugin built after the release joins a running IVI Core. Plugins stay ours, built in our tree |
| Who may speak | Addresses in the graph are static and the supervisor starts each program once, so there is no second owner in a running system. Where several instances of a node are wanted, the instance number of the address is counted up, as Theia does for a second stack |
| The plugin host's language | C++. The WebAssembly interpreter is a library, so the plugin's node is a C++ node that runs the module inside it. Only Nina is a Go program, because her agent loop is written in Go. The points about a Go node's memory bound and crash record therefore concern her alone, not a plugin. **Changed on 23 December, evening:** no interpreter, the lower part is a native node (§19.2, "The lower part is a native node"). |

**One plugin done properly, then the others follow it.** After it, a new plugin is a model in Artheia's language (its messages, its interfaces, its node and address) and a WebAssembly module; the node's skeleton, the messages, their encoding and the transport are generated, and the plugin's internal protocol is debugged by connecting Theia's debugger (`tdb`) to it, as for any node. What is hand-written once, for all plugins, is a common library in IVI Core, and where needed a small change to Artheia's generator:

| Part | What it is | Where |
|---|---|---|
| The model | The plugin's `package.art`: messages with their bounds, a `clientServer` interface for the view's calls (snapshot, action), a `senderReceiver` interface for its events, the node with its address, its composition | With IVX's contract profiles; the address is assigned in the layer's graph |
| The plugin's node | A generated C++ node whose handlers pass a call to the module and publish what the module emits. **Changed on 23 December, evening:** no interpreter, the lower part is a native node (§19.2, "The lower part is a native node"). The handlers hold the plugin's logic themselves | Generated, then written by the plugin's author |
| The common library, lower side | Loads the module into the interpreter under the manifest's limits (memory pages, call time), gives it the host functions it imports, restarts a faulted module without ending the process, and holds the audio client port. **Changed on 23 December, evening:** no interpreter, the lower part is a native node (§19.2, "The lower part is a native node"). What stays of it: the audio client port, the stamp of every state, the tools' interface | IVI Core |
| The common library, upper side | The generated node inside the System UI and the model object a view binds to: snapshot on attach, events above the snapshot, a mark when the state may be old. QML never sees a node or an address | IVI Core |
| The module | The same WebAssembly file that runs in Nina Live; its imports are the contract between module and host. **Changed on 23 December, evening:** no interpreter, the lower part is a native node (§19.2, "The lower part is a native node"). A car plugin carries no module | The plugin's own repository |

The three lifecycles above do not change: the supervisor starts, stops and restarts the plugin's node from the platform's record of what is installed and enabled; IVI Core attaches and detaches; L8 decides what is shown.

| Link | Transport |
|---|---|
| The System UI to a backend of ours (a view to its plugin's node, the volume control to the audio service) | Theia's transport, through nodes generated into the System UI |
| A backend to a backend, and to Theia's own services | Theia's transport, the ports of the model |
| IVX to a service AGL provides | gRPC where the service speaks it. For KUKSA's Databroker that is one client, the Vehicle Observer (IVX-VEH, VEH-P16); everything else of ours gets vehicle state from the observer's ports. AGL still speaks plain HTTP in places, and its demo applications share state through the Databroker; IVX copies neither |
| Nina to a plugin's tools | Open, below |

Open after these decisions, each a question of fact for the first plugin (s-1fe70fc0) or for the `theia` agent:

- **Which interpreter: answered, WAMR 2.4.6 in its fast interpreter** (step 1 of the first plugin's work package, ivx-hmi `proofs/wire` at `0591d9a`, host evidence only, 23 December 2026). No compiler, no executable memory, bounds checked in software so that it takes no signal handler from the crash record. It runs the shipped web radio module unchanged (the radio's own module tests pass against it), holds the page limit, and ends an endless loop from outside at its time limit (300 ms asked, 300.2 ms in the reviewer's own build). wasm3 was faster and a little smaller and is out, because nothing outside it can end a call. The radio's node holds 6.6 MB where the Go host held 23 MB settled and 33 MB at its peak; the Qt program with the generated node holds 28.6 MB.
- **What the spike showed about the form.** The view's node in a Qt program receives every message on a thread of the node and hands it to Qt by a queued call: 304 events for 300 actions in order and all on Qt's thread, and Qt's longest turn 10 to 15 ms with the plugin frozen for two seconds. The plugin killed and restarted by the supervisor: the view has the new state 10 to 35 ms after it notices the loss. The Qt program killed and started again: the node's revision goes on. A caller is not told that its peer died, so the view watches the plugin's address. An answer often overtakes its event, because they travel two ways; within one start the higher revision wins.
- **How the System UI's node gets its route.** The System UI is a composition in the layer's one assembled package. `gen-fc` on that package writes the view node's library with its peer in it; the Qt program links that library and leaves the generated `main` out. `gen-fc-lib` is not used for this: it puts every node of the layer into one library and knows no wire written elsewhere.
- **The memory cap is not usable as it stands.** The radio's node reserves 516 MB of address space for 6.6 MB of memory (the allocator's arenas and the threads' stacks), and the supervisor's limit counts address space. Step 2 measures the node with the arenas and stacks bounded; the aim is a limit within a small factor of what the node uses.
- **Not shown yet:** anything on a target or on aarch64, the real mpd and the real audio service, a tool call from Nina, a crash record of the Qt program, a hung handler (a node whose handler never returns still sends its heartbeat, so the supervisor's watchdog does not see it; the module's own time limit is what bounds a plugin's call).
- **The generated node inside a Qt process.** Answered by the `theia` agent from the code (23 December): a handler runs on the node's own thread and nothing hands it to another loop, so the common library posts each received message to Qt's thread as a queued call, in order. A program built from the library form works as a supervisor's child: it takes its address argument and sends the heartbeat. It does not install the crash handler that a generated main has; the System UI's main does that itself.
- **A plugin that is in the model and not installed.** Decided (design s-9cfbb379, 23 December): every plugin's child carries `run_on_start=false` in the supervisor's tree, also a plugin the image carries, so the tree is the image's and never depends on what is installed. One small node of ours, the plugin starter, is an ordinary child; at its start it reads the platform's record (the two plugin roots and `platform.yaml`, with IVI Core's reader) and asks the supervisor to start each plugin that is installed, enabled and known to the graph. The installer tells it after an install or a removal and starts nothing itself. The reason for the flag: a child that is to start and whose program is missing counts as crashing, and over the restart budget the whole supervisor goes down.
- **How the audio service knows which plugin called.** Answered: Theia's transport gives a handler nothing about its caller; the message header has no sender. So the request names its plugin in a field, which is a claim and not proof. That is accepted while every program on the transport is ours and started once by the supervisor (the owner's decisions above); it is recorded as the limit it is, to be closed if code that is not ours ever shares the transport.
- **Nina's way to a plugin's tools.** Decided in direction: one common `clientServer` interface on every plugin's node (the tools' names, one tool's description and schema from the manifest the node loaded, a call with its arguments and its result, each bounded; above a bound a call is refused, nothing is cut), and Nina's agent reaches it as a node of Theia's Go runtime, which is in Theia's main since 23 December. A tool and a view then speak to the same one instance of the module's state. What it changes in nina-car is written by nina-controller before any code.
- **Crash records on a target.** A node's crash record is written only when the supervisor's tree names a directory for it; nothing prunes that directory, and Theia sets no limit for core files. IVX's tree names the directory, and the image bounds both.
- **What a package holds.** A view library and a node program are built for one processor and one release of the layer; the module is not. (Since the evening of 23 December a car plugin has no module: all of a package is built for one processor and one release.) The marketplace's entry (§19.1) names the release of the layer a package belongs to, and the installer refuses a plugin the image's graph does not know. **Changed** by the scheme below: the installer refuses a plugin whose id is taken or whose libraries were built for another runtime; that the image's graph does not know it is no longer a reason.

**A plugin added to a deployed runtime (the owner's scheme of 23 December 2026, afternoon; accepted the same day after a prototype, s-b777d371).** The network graph is compiled from the model to guarantee that every address is unique; after that everything is the TIPC transport, which routes by itself and does not consult the graph. So a plugin that was built after the release can join a running system: its lower node and its view each speak only to peers whose addresses exist already or follow from the plugin's own number. A deployed IVI Core, and Nina with the experience layer and the Director, do not change when a plugin is added.

| Point | As accepted |
|---|---|
| Addresses | One TIPC type for the lower nodes of all plugins and one for IVI Core. The **instance is the plugin's id**, from the ledger. Inside IVI Core, instance 0 is the core and instance N is the view of plugin N ("the same address, different instances"). The ledger is ivx `manifests/addresses.yaml` (since `b9cc8ed`), held by a check in `scripts/ci host`: plugins 0xd0495301, IVI Core 0xd0495302, the audio service 0xd0495303, the plugin starter 0xd0495304, Nina's port 0xd0495305 (reserved); the radio is plugin 1. A number once given is never given again |
| IVI Core | One process with several actors: the core and one view actor for each loaded plugin. Theia's transport binds an address for each actor and hands a packet to the actor **it is addressed to**, then by message type. The originator does not decide: a receiver knows a sender only from a field in the message, which is a claim (the limit recorded above under "How the audio service knows which plugin called" holds here too) |
| How a plugin joins | The supervisor starts its node. The node calls `Attach` on the core with its name and id. The core learns from TIPC's name table that the address came, and later that it went. Both are what any Theia node may use; nothing is custom |
| The view's half | A plugin has a protocol of its own, so its view node is generated from the plugin's own model and arrives **in the plugin's view library**, beside its QML and model object. IVI Core loads the library when the plugin attaches and unloads it when the plugin's process is gone. The library does not contain Theia's runtime; it uses the runtime of the process. IVI Core takes the library's path from the platform's record of installed plugins, never from a peer |
| Not loaded, not delivered | With the view unloaded its address is withdrawn, and a sender is told that nothing was sent |
| A plugin and its other peers | A peer whose address it knows: a call or a cast to that address. Everyone who listens to a message type: Theia's process group, whose member list the supervisor keeps |
| There is a session | Each pair holds a TIPC connection that is accepted and can break. This is how a view learns within about 20 ms that its plugin died, and a plugin that IVI Core did |
| A view of QML and data only | May use one common message that carries the module's document as bytes, through a view actor IVI Core already has. It needs no library with a node; it gives up the model's types on that link. Allowed where the view brings no compiled code |

Shown on a host with Theia `9f76ff12` (M0's), by the `theia` agent, both steps rerun in part by the reviewer: two plugins known at build and three built afterwards (two with the common protocol, one with five messages and three interfaces of its own) against an IVI Core whose binary did not change and holds none of their names. A late plugin was attached about 60 ms after the supervisor started it. 4000 calls at once in both directions and, in the second step, 1000 typed events and 1000 typed calls beside 1000 calls each of two other plugins: none lost, none crossed. IVI Core killed: back after 40 to 250 ms, every plugin attached again without being restarted. A view library loaded and unloaded 200 times: threads, open files and memory flat. Not shown: Qt, a real module, arm64, a target, unloading while calls are in flight.

What the scheme needs before it is a product path, each found by the prototype:

| Need | Why | Where it is done |
|---|---|---|
| Withdrawing an address (unbind) | Without it an unloaded view's address stays bound, and the next packet for it ends IVI Core with signal 11 | Theia, s-c11893a0 |
| A library built for another runtime is refused at load | Built against a runtime whose node class has one field more, the library loaded "ok", the view was attached, and it never answered; no log said why. This is what an update of the image without the plugin would do in a car | Theia writes the runtime's stamp into the library and compares (s-c11893a0); the installer refuses on the same stamp |
| The load and unload functions and the library's build | 24 lines by hand in the prototype, the same lines the first plugin's spike writes by hand; they follow from the model | Artheia's generator, s-c11893a0 |
| A late child with its nodes and its environment, and what holds it when the supervisor restarts | The supervisor keeps a child started at run time in memory only, without its nodes; tracing by name does not find it | Theia, s-c11893a0; the plugin starter repeats the call in any case |
| An id that is taken | The address check refuses a duplicate only where one model imports both. A late plugin alone is accepted, and at run time TIPC lets the second process bind and splits the traffic without a word | The installer refuses an id the platform's record has; a node that finds its address published does not bind (Theia, s-c11893a0); IVI Core refuses a second `Attach` for an id that is attached and says so |
| A new plugin starts from a scaffold | The owner, 23 December: a new plugin is generated whole and then customised, as a new node is in Theia. One command makes the model, the lower node, the view node as a library with its load and unload stub, the handler files and the build of all of it; it builds and attaches with no edit. Nobody copies the stub by hand | The generic scaffold in Theia (s-c11893a0; `theia init --kind plugin --name N --id I --node-type T --view-type T`, run by the reviewer with the ledger's numbers on 23 December: built with no edit, loaded, one event, one call, unloaded, on a host; on Theia's branch, not yet on its main); IVX lays its own template over it (the common library, the QML); since the evening's correction there is no interpreter to add, so the scaffold is nearly the whole plugin |
| IVI Core as a host of view nodes | Found with the scaffold (s-c11893a0, step 2): the host must have a heartbeat of its own, because an unloaded node beats no more and the supervisor watches the process; a view node gets **no** handler limit, since the limit restarts the whole process, which here is the System UI (a view's handler only posts to Qt's thread); IVX's common library depends on the runtime's headers and never on the runtime, or the view library does not build | IVI Core and the common library, with the first native plugin (s-39be8681) |
| A caller that waits when its peer dies | On M0's Theia a plugin waiting in a call when IVI Core died waited its 10 s and did nothing else; a sender to an address nobody has stands still for 3 s | Theia's main since 23 December (`9e1e61a5`, merged on the owner's order after M0): a node that watches its peer gets its calls in flight ended at once. It reaches IVX when M1 moves the lock |
| Who may send | Anyone on the device can send to a view or bind a plugin's address. Accepted while every program on the transport is ours and started once | Recorded as the limit it is |

**The lower part is a native node, without an interpreter (the owner's correction of 23 December 2026, evening).** The interpreter was chosen so that a plugin's logic could fail and be recovered without the process ending. But each plugin is a process of its own under Theia's supervisor, and the supervisor restarts it in any case. So the condition falls: the lower part of a plugin is an ordinary Artheia node, generated from the plugin's model and then written by its author in the node's handlers. What is gained: no second conversion of every interface (the typed message at the C++ node, then the module's JSON inside the interpreter and back), one language and one debugger for a plugin's lower part, no interpreter in the image, and a scaffold (above) that is the whole plugin.

| What the interpreter gave | What gives it now |
|---|---|
| A fault in the plugin's logic does not end the process; the module is started again inside it | The process ends and the supervisor starts it again. The view learns of the loss within about 20 ms and of the return right after (prototype, s-b777d371); it reads the snapshot again and sees another `start`. State in memory is lost unless the plugin stored it, as it already was when the host crashed |
| A call that never returns is ended from outside at its time limit (300 ms asked, 300.2 ms measured) and the plugin goes on | Theia's watchdog (main since `9e1e61a5`): the heartbeat carries how long the current handler has run; with `handler_limit_ms` in the node's config the supervisor restarts the process. The plugin does not go on: it starts again |
| Memory bounded by the module's page limit | The supervisor's `mem_limit` for the process. It counts address space (the point "The memory cap is not usable as it stands" holds for any C++ node and is measured again without the interpreter) |
| Code that is not trusted cannot reach the system | Never the reason: plugins are ours and built in our tree (the owner's decision of the morning). A native plugin can do what any program of ours can; what it may do is held by review and by the process's own limits |
| One file runs in Nina Live and in the car | No longer. A car plugin's logic is native; Nina Live keeps her modules. Where both products have the same plugin (the radio), its logic exists twice, once as Nina Live's module and once as the car's node. **Decided by the owner the same evening: two sources.** Nina Live's module is not touched |

What this ends, and what stays:

- **Ends:** WAMR in the image and in ivx-hmi (the choice of interpreter above, the executable-stack work of ivx-hmi `64c1066` and meta-ivx `c94a7f1`), the module limits of the manifest (`module.limits`), the conversion of the module's JSON to the plugin's messages in the common library, and the row "The module is not changed" of the plugin's model. The measurements of the first plugin's spike that concern the interpreter are history; those about the generated node inside Qt, the restart times and the order of answers and events stand.
- **Stays:** the three lifecycles; one process for each plugin under a supervisor of the plugins' own; the plugin's own messages and interfaces; the stamp `{start, revision}` on every state; the common tools' interface through which Nina reaches a plugin, now answered by the node's own handlers (a tool's arguments and result remain JSON as bytes, because Nina's side speaks it); the audio client port; her rules in a plugin's package; everything of "A plugin added to a deployed runtime".
- **To be redone after the M0 pause:** the model of a plugin (s-9cfbb379) without the module, and the first plugin (s-1fe70fc0, s-8e88dea6) as a native node from Theia's scaffold.

**A plugin and Nina (the owner's direction of 23 December 2026, evening).** "C++ only, two sources for the radio. The only Go runtime is in [Nina] itself. And Nina can talk to other plugin through the API protocol directly." A plugin's lower part is C++: the presenter, the domain logic and its talk with the platform's services. Nina is the only Go program in the car. What a plugin brings for her, and how she reaches it:

| Part | What it is |
|---|---|
| Her way to a plugin | Directly, by the plugin's own protocol, on Theia's transport. No MCP between Nina and a car plugin, no HTTP and no socket of ours. This replaces "Nina's way to a plugin's tools" above, which had one common interface for all plugins |
| A Metis composition | The plugin's rules, which plug it into Nina's port. The calls of that port travel on Theia's transport as well |
| Its own system prompt | With its tool calling: the plugin says what the model is told about it |
| A delegate for each tool | In the plugin's node: each tool the model may call has its handler there. A tool and a view speak to the same one instance of the plugin's state |
| The Director | A plugin is wired to Nina's Director. In her code today the Director decides whether a deed goes ahead, for whom, or only after a yes; who has the floor is the dialogue's |

This is the next step of a plugin's integration: richer in interfaces, with the domain logic in the plugin and the machinery to bring that logic into Nina. Its form is specified from Nina Live's existing data flows by nina-controller (s-9421bfa0: every flow as it is today, its form on Theia's transport, what a scaffolded plugin contains for Nina, and the radio end to end). The radio is then written again as the first such plugin by ivx-plugin, from Theia's scaffold, with the wiring to the Director (s-39be8681). The specification was passed the same evening (s-9421bfa0, `steps/step1-spec.md`, by nina-controller from the code of Nina Live at the M0 commits; it is the source until it is moved into IVX-AI). What it fixes:

| Point | As specified |
|---|---|
| A tool | An operation of the plugin's own interface, typed, one request message and one handler each; the handler is the delegate. The view and Nina call the same operation, so there is one state by construction. There is no separate tools' interface and **no JSON on the wire**: the sentence above that a tool's arguments and result remain JSON as bytes no longer holds |
| A plugin built after Nina | Its package carries the compiled descriptors of its messages (`nina/messages.binpb`). Nina builds the typed request from them; the model's JSON becomes a typed message inside her process and a call that does not fit is refused there. Her program holds none of the plugin's names |
| Making itself known | The node calls `Attach` on Nina's node (a role of its own in the ledger) with its id, its start and the hash of its descriptors; she takes everything else from the platform's record, never from the peer, and refuses a node whose hash is not the installed package's. IVI Core compares the same hash for the view library |
| What happened later | On every new revision the node sends one small common event, "my state changed"; Nina then asks the plugin's state operation. She needs no event of a type she was built without, and a lost event costs only time |
| The prompt and the tools' words | Files in the package (`nina/prompt.md`, `nina/tools.yaml`). They follow what is installed, not what is running: a plugin that restarts changes nothing in her prompt. Her voice's prompt changes only when she sleeps, because changing it ends the conversation |
| The Metis composition | The plugin's rules, built and checked on the build machine and loaded into the running Nina from the record. Nothing of the port crosses the wire by itself: the plugin's typed state goes in as facts, the typed call goes out as the deed. Order of a deed: the Director, the plugin's rules on fresh readings, the delegate, then the outcome the delegate answered |
| A call whose outcome is unknown | Is never sent again. A plugin that died in the middle of a call is told to her voice as exactly that |

**No Director ran in the car when the specification was written** (read by the specification and checked by the reviewer in nina-car `4050b43`: her core is opened without a world, and she does not start on rules). Bringing one up is the largest piece of this work and is not the plugin's; it is tried first (s-9421bfa0, step 2). Open in the same step: whether that Director is the one IVX-EXP names as the single writer of L8's decisions. **Since the evening of 23 December one does:** nina-core `afe0d5d` and nina-car `847c04c`, on both mains. Every deed of a plugin is asked of it, and a car core with no Director open refuses every deed (tests of nina-controller, hosted checks green on the branch commits; not run by the reviewer).

**The two connections of a plugin, and the one shared package (the owner, 23 December 2026, night).** A plugin's model has two connections. One is to IVX with messages that every plugin shares: `Attach` and "my state changed", served by IVI Core and by Nina alike. One is to IVI Core with the plugin's own messages, for its view; Nina calls the same own operations at the plugin's address. The shared messages are one Artheia package, `system.ivx_plugin`, whose single source is `manifests/ivx_plugin.art` in ivx beside the address ledger (ivx `de5f510`). A model imports it (`import system.ivx_plugin.*`) and declares none of it: the wire knows a message by package and name, so a second declaration would never arrive. No repository keeps a copy, and nothing pins a commit of ivx for it: a build follows ivx's main ("there is nothing to pin, we are working on the main": the owner), and ivx's address check refuses a model whose `system.ivx_plugin` differs from the source by a byte. Nina's node is `system.nina_port.NinaAgent` at `0xd0495305`, instance 0. The runtime it needs is on Theia's and Artheia's main since the same night (theia `7b160e82`, artheia `56fad8d`). Being built, on main as parts pass: the radio as node and view (ivx-hmi), Nina's node and the typed calls (nina-core, nina-car).

**A plugin's prompt and rules are files on the disk (the owner, 23 December 2026, night: "Nina can load it from the disk, not from the wire").** What a plugin brings for Nina is the folder `nina/` of its installed package: `prompt.md` (its part of her system prompt, 2 KiB at most), `tools.yaml`, `readings.yaml`, `messages.binpb` and its compiled rules. It lies with the plugin, in `/usr/share/ivx/plugins/<name>/nina/` for a plugin of the image and in `/var/lib/ivx/plugins/<name>/nina/` for one installed later, under the same two-roots rule as IVI Core reads. Nina takes the folder from the platform's record of installed plugins, never from the peer: her prompt follows what is installed, not what is running, and a plugin that crashes and restarts changes neither prompt nor tools. Over the wire go typed state and typed calls, and of the files only the first 16 hex digits of the hash of `messages.binpb`, by which she notices that a running node and the installed files differ. State on 23 December 2026, late: **the real radio and the real Nina run together on the host.** `scripts/nina-radio` in ivx-hmi (main `6e041c4`) builds Nina's car core with her Director and runs it with Theia's supervisor, the audio service, IVI Core's host and the radio's process; the reviewer's own run passed its five checks (attach to both and the prompt part from the installed folder; "stop" while quiet refused by the radio's rules with no call; "play" judged, called, sent and confirmed by the radio's event; the radio killed and back; Nina killed and back). No language model, no real stream and no real mpd are in that run. **The same night it ran in the emulator's guest** (image `agl-ivi-demo-qt-ivx-emu-20261223194408`, ivx `4dd0e20`; ivx-image's runs in software emulation, read and not repeated by the reviewer): the radio as the supervisor's child in a group of its own with `on_limit: stop_group`, its view loaded by the image's System UI from `/usr/share/ivx/plugins/web-radio`, a real station through a real mpd with sound measured at the guest's sound card, play and stop pressed on the guest's screen, and Nina's car core as a unit of her own passing the same five checks, a radio that the supervisor has given up on ("not running", no promise) and an incomplete `nina/` (refused). Not shown: her voice through a language model, the emulator rig's cases (they need KVM), a board.

**The model of a plugin (design by revisor, s-9cfbb379, passed on 23 December 2026; models that parse and generate are on that subject).**

| Point | Decision |
|---|---|
| What is common | An imported package of messages and one interface: why there is no answer, the stamp of every state (`start`, `revision`), the tools' interface, the document a module reads. No common node: the language gives a node no way to inherit ports |
| What is a plugin's own | Its messages (the module's JSON, member for member), an interface for what its view reads, one for what it asks, one for its events, its node, its view's node. Port names are fixed and every name carries the plugin's prefix; a check on the build machine holds both |
| The module is not changed | The node turns the module's JSON into the plugin's messages by field name, once, in the common library; a member the message does not have, a wrong kind or a value over its bound is refused whole at the node and never reaches a view. **Changed on 23 December, evening:** no interpreter, the lower part is a native node (§19.2, "The lower part is a native node"). There is no module's JSON to convert: the handlers work with the plugin's messages |
| One request message for each operation | A call is dispatched by its request's type; two operations with one request type would share a handler in silence |
| An event only one plugin may get has a message type of its own | A sender's events go to everyone who joined that message type's group, whatever the connects say |
| A request fits 4 KiB | The runtime's limit for a call's request; an answer may be larger |
| How the layer is generated | From one package, assembled on the build machine from the plugins' own files, because Artheia writes no route between packages today (reproduced on Artheia `58d4583`: 0 routes as separate packages, all of them assembled). The plugins' files stay the source; the step goes when Artheia routes across packages. **To be reworked** under the scheme of the afternoon (below): a plugin's two nodes find each other by the plugin's id at run time and need no generated route, so a plugin builds against the common package alone. s-9cfbb379 takes this up after the M0 pause |
| Addresses | A range for plugin nodes and one for their view nodes under IVX's prefix, the instance always 0, one number for each plugin from a ledger that `ivx` keeps and a check that holds it. **Changed** by the scheme of the afternoon (below): one type for all plugin nodes and one for IVI Core, and the plugin's number from the ledger is the instance |
| Placement | One composition, so one process, for each plugin; a supervisor of their own for plugins, `one_for_one`, beside the services' and never inside it |
| A plugin that crashes at every start | Its child is `temporary`, and the plugin starter starts a crashed plugin again a few times with growing waits, then leaves it down and says so. This is a stopgap in a node of ours: in Theia today a supervisor that uses up its restart budget shuts the whole tree down, where OTP ends that supervisor and lets its parent decide. When Theia contains it, the child becomes `transient` with a budget and the starter's retries are deleted |

Two places carry JSON as bytes in a bounded field, both because the module defines it and is the same module as in Nina Live: a tool's arguments and result, and the document a module reads with `data_get` (the cabin's settlement, at most 8 KiB, whose shape is held by the car's contracts and tests on both ends). IVX defines no JSON of its own.

**The wire.** Decided by the owner on 22 December 2026: HTTP with a server-sent stream is not kept. It is a valid way to talk across languages, but every route, body shape and event form on it is a convention of ours that nothing checks, and we do not want that overhead. Both faults of the first target run came from exactly this: an event form that only one side knew, and a plugin host that was never found again once Qt had used up its six connections to it (s-231e13df step 5). The same holds for the audio port's JSON packets. Messages are **defined once, in Artheia's language** (`.art`), as IVX's contract profile already is (IVX-API-001); nobody writes a `.proto` by hand, and since both ends of every link of ours are now generated C++ on nanopb, the two ends cannot disagree and every bound is enforced on both.

Rules that follow from how the generator works (the `theia` agent's reading of Artheia `82dbf93`, 23 December 2026):

| Point | Rule for IVX |
|---|---|
| A field's number is its position in the message | A message only grows at its end. A removed field stays as `reserved`. Inserting or reordering is a new message |
| Nothing promises this across Artheia versions | The Artheia commit is pinned, the generated `.proto` is committed beside the model, and CI fails when a regeneration changes it or when a change breaks the wire |
| Field names are kept as written | No field is named like a keyword of C, C++, Go or QML (`class`, `switch`, `type`, `default`, …) or like a name a generator renames without a word (`id` becomes `id_proto` in Qt's classes); the check that guards the model refuses one |
| Bounds are in the `.options` file, which nanopb reads | Every repeated field and string has a stated bound in the model; a message that does not fit is refused at decoding, not cut. A string's bound counts its closing zero: 64 holds 63 bytes. nanopb encodes into fixed memory without allocating, which is the reason to use it on a head unit, with the bound a contract should state anyway. Speed is not the reason: the one comparison made so far (ivx-plugin, 23 December, one small message, on a loaded machine) had nanopb slower than the general library, at microseconds per message either way; it is to be measured on a quiet machine before anything is said about it |

Qt GRPC is in the image and, since 23 December, its generators are in the SDK (`sdk-20261223`; a Qt client and a nanopb program were shown to encode one message to the same bytes). It is kept for links to services that speak gRPC themselves; it is not used between the System UI and a backend of ours. Its licence as the image's manifest records it: commercial, or LGPL-3.0-only, or GPL-2.0-only.

Until the first plugin runs in this form, the radio stays on its first wire (the Go host, HTTP on a Unix socket, JSON packets to the audio service), and no further convention is built on it. The lifecycle ownership above holds on either.

### 19.3 Web cards: a plugin's view as HTML (owner's decision of 24 December 2026)

The owner, after a day of native ports of Nina Live's cards: "We start porting Nina Live, but we stop it halfway. We are in the prototype and purity is not a luxury we can afford. I propose to add web view to our system, and just move the Nina plugins as is on the web rendering. We are not rendering everything, we are rendering just particular views for plugin in HTML." And on the wire: "HTTP/JSON wires is permitted. We still have to stream it over tipc/theia, because otherwise we will do the big mess of ports and endpoints, and we have already addressing scheme working out." The plan below was accepted the same day, to be built without a measurement first, the weather as the first card ("it doesn't have proper graphic … we redesign weather plugin from Nina Live, render it html").

| Point | Rule |
|---|---|
| What stays native | The shell (top bar, plugin buttons, the Frame, dials, layout and focus), Nina's persona window, and the views built before this day (radio, climate, news, "What and why"). No further native port of a Live card is begun |
| A second kind of view | A plugin's view is a library (section 19.2) or `web`: a `web/` folder with the card's HTML and scripts. IVI Core shows it in a web view inside the native Frame, so the Frame's states, the Plugins card, the top-bar button, the dial's mark, expand and collapse are one for both kinds. The generator scaffolds either |
| The engine | Qt WebEngine, in the emulator image first. A web view for each card, one profile, one renderer process for all; if the engine will not share it, all web cards in one page. A page that dies is loaded again by IVI Core |
| Files | Served by IVI Core from the plugin's installed folder under a scheme of our own. They do not cross Theia |
| Network | A page has none: every request but its own scheme is refused. No process of ours listens on a port for a card |
| Data | IVI Core hands the page its plugin's state as JSON and takes its calls, and reaches the plugin's node by the ledger's address, instance = plugin id. A page reaches its own plugin's node and no other. A plugin with a typed model uses that model's state and operations as JSON. A card whose half lives with Nina and speaks Live's own routes uses two generic messages of the shared model (a call with its answer, an event; a path and a JSON body, bounded, in pieces when large) |
| What is given up | The JSON of a card is not checked when it is built: a card and its node that disagree are found when they run. This relaxes section 19.2's "no JSON, no HTTP" for web cards and for nothing else; it stays in force between our own processes otherwise |
| Not decided here | The bench boards (the Pi 4 has 4 GB and no screen to test on; the Radxa has 8 GB) and a product image. Licence is no question between the owner's own repositories (nina-kiosk's cards are Apache-2.0; what the car needs of nina-live becomes common Apache-2.0); it is one only for third parties' code, data and pictures |

**The order of the web cards (owner, 24 December 2026):** the weather first, which proves the view; then settings: "When web view is ready, first things we have to port is settings. Settings is quite complicated design, and it's owned by Nina as presenter. So the easy way is to borrow everything from Nina live panel. The endpoint conversion should be straightforward." Settings (20.9) is therefore Nina's own: a plugin that her node serves, its page Nina Live's settings page shown in the web view, reached by the Settings button of the top bar (20.3). It is the first card to use the two generic messages. The half of Live's panel that answers the page becomes the common part under Apache-2.0, used by the car and by Nina Live alike, Live under its GPL (owner, as holder of both: "settings is the common part on the Apache 2 and upgraded to GPL when it's used in Nina Live"). The same holds for what answers any later card.

**Nina's settings in the car: the road and what the page has (24 December 2026).** The page's calls are answered by the same handlers that answer them in Live: her panel's handler is called inside her process, and `PageCall {path, body}` is that call; nothing is written a second time and no HTTP of ours exists. The car's whole policy for the page is three lists in her settings node (plugin id 16): the paths a page may call (`/api/state`, `/api/do`, `/api/prefs`), the actions a car takes, and the parts of the settings' state a car sends; what is not listed is refused in words before her panel sees it, and no word of a room, a device or a home reaches the page because those parts are not sent. The car's page is meant to have, in Live's order: Setup reduced, Persona (who is here), Nina, Narration. As built on 24 December (nina-car `core/carcore/settingspage.go`) it has one card, Nina, with do not disturb and its times of day: the actions `dnd` and `dnd_spans`, the preferences `wake_word` and `noise_filter`, and of the state the settings' part alone; her look and her temperament are hidden because a car does not run her moods, and who is here, Narration's settings and a reduced Setup come when their code is the car's. Anything else is answered 404 "not in the car yet" and shown on the card's line. It has not: Plugins and a plugin's settings (the car's plugins are IVI Core's, section 20.9), Backups, the sound bubble (a room's notion), Models while the car has no task runner. **No key is typed in a car:** Setup shows whether her key is set and answers, and has no field; a key is placed by the owner's hand and passes through no program of ours. The only thing typed on the page is a time of day, and only when parked. **One Settings button, two kinds of card:** the button opens the settings place; Live's cards stand there first and the native Plugins card after them; Nina's settings have no button of their own in the top bar. How a person signs in to Google in a car is open with the owner (Live's way needs a browser on the same machine; Google's code-on-a-phone way allows neither Calendar nor Tasks).

**Her five settings cards (owner, 24 December 2026, later the same day).** "Add and route five settings cards from Nina": Plugins, Who is here today, Nina, Sound bubble, Her models, as Live's cards in the web view, no Qt port; this replaces the cuts recorded above (no bubble, no Models, no Plugins, her look hidden). "Google services - keep as settings card. Home Assistant and Prana - no need for car. Nina's own packages in the car, with install and uninstall off. But her default plugin like personality is updatable." So Live's Plugins card lists her own packages as the car has them; installing, uninstalling and adding a marketplace are off; updating her default plugins stays, by Live's own road. The cards are added to Nina Qt on the desktop first and move to the car after. A card or a row is shown only when her node names its action among those it takes, so nothing dead is drawn. The Sound bubble in a car carries her voice (a room of about 2.5 m); the music's level is the audio service's and not hers until that service offers it.

**A page that needs the net (owner, 24 December 2026).** "Somebody still need to write YouTube plugin port … we will use embedded YouTube and it needs external connection." The rule "a page has no network" keeps one exception, by name: a plugin lists in `plugin.yaml` (`hosts:`) the hosts its page must reach, and IVI Core lets that plugin's page reach those and nothing else, a frame of those hosts included; no other page gains anything by it. The Videos card (Live's, with YouTube's embedded player) is the first. Its sound goes out through the audio service as media.

**What the image is for (owner, the same day).** "The rig will be in the lab, so don't spend time on the small things. Our target to have image with IVI Core, IVI Experience and everything ready for testing. And also settings and plugin ports. We still need to sort out the first setup." Differences from Live below the level of "a person cannot use it" are listed and not worked now.

**The weather asks for no permission (owner, 24 December 2026).** "In the running car we need to send new area every time when we query weather. Make it automatically, don't ask user to send permission." The weather plugin had a setting, off at first, that a person had to switch on before the car's area went to the weather service, and a state "Off" on its card and in what Nina says. Both are removed. At every query the plugin takes the car's area as it is then (from the Vehicle Observer, as coarse as before: about 11 km wide) and sends it to the one weather service the plugin names. What remains are the states no person's switch mends: the car has no weather service, the car does not know where it is, the forecast is on its way or not reachable. A stand-in forecast is still said to be one.

A first estimate, given to the owner before the decision and not measured in the car: the engine about 150 to 250 MiB once; a card 5 to 12 MiB in a shared renderer, 1 to 3 MiB as an element of one page, 30 to 50 MiB with a renderer of its own. Live's whole page was measured at about 55 MiB in a desktop browser. The numbers of the first image with the engine replace these when they are there (subject ivx-web-cards).

**The address a page names to YouTube (owner, 24 December 2026).** YouTube's player refuses a page that names no address (its "Error 153"). The owner: "yes, localhost:8770 is fine for YouTube." So the System UI's unit sets `IVX_PAGES_ADDRESS=http://localhost:8770/`, the address Nina Live's own page has on a desktop. It names nobody and no place.

## 20. Cards: Home, the expanded card, the stack and settings (owner's direction of 23 December 2026)

**Status: proposed by ivx-controller from the owner's direction; to be read by the owner.** Lines marked **[owner]** are the owner's words of 23 December; lines marked **[choice]** are mine where neither those words nor Nina Live gave an answer. The description of Nina Live that this was made from is nina-controller's (subject s-1b002603, `steps/step1-live-cards.md`); what a plugin's three panels are is the plugin specification (subject s-249cf2bd).

**The rule of this section (owner, 23 December): Nina Live's design is taken as it is, and nothing is invented where Live has an answer.** "We are on the right path to the proper design, but we don't need to reinvent something when we can get Nina Live design mostly." The car's screen is Nina Live's wide layout turned round: her picture on one side, her pages on the other. Each place where the car departs from Live is in 20.11 with its reason; whatever is not listed there is Live's behaviour and Live's numbers.

### 20.1 Who does what

| Who | Decides | Does not decide |
|---|---|---|
| **IVI Core** (L7, with the System UI) | the layout: where each card is, its frame and head, the top bar, the place of the glyphs, the settings page; it reports what the person did and what is really on the screen | which card is in front, and for how long |
| **IVI Experience** (L8) | the focus: which cards are open, which one is in front, when a card goes back to its glyph, what the two encoders mean at this moment | where anything is drawn; what a plugin does |
| **Nina** (L6) | the attention: which plugin she and the person have before them, and why | the focus. She asks; Experience decides; she is told the result |
| **A plugin** | the content of its panels and its state, including whether something of its goes on | when it is shown. A plugin cannot ask to be shown |

**[owner]** "IVI Core does layout, IVI Experience decides where focus is, and Nina decides where attention is."

One record says what is open and what is in front. IVI Experience is its only writer; every change has a revision; IVI Core draws it, and Nina is told it. A request made against an old revision is refused with the record as it is. This is Nina Live's record of her screen with one change: in Nina Live any screen wrote it and the last write won.

### 20.2 Words

| Word | Meaning |
|---|---|
| card | a plugin's collapsed panel: its presentation of `kind: card`, on Home |
| expanded card | the same plugin's `kind: full` presentation, in the place of Home |
| open | a plugin whose expanded card is in the stack: in front, or docked |
| in front | the one open card that is drawn. At most one |
| docked | open and not in front: only its glyph shows. Nina Live's word |
| the stack | the open cards, the newest first; as many as have a glyph that fits (four) |
| glyph | a small button for an open card: the plugin's icon and one word |
| focus | which open card is in front, or Home. IVI Experience's |
| attention | Nina's ruling on what she and the person have before them. An input to focus, never the focus itself |
| close | the card leaves the stack and its glyph goes. **It stops nothing**: the radio plays on |

### 20.3 The screen (1280 by 400)

| Part | Size | What |
|---|---|---|
| Top bar | 910 by 64 with Nina's panel, 1280 by 64 without | **Home, fixed in the left corner and always on the screen; then the plugins' buttons in a row that scrolls sideways, whose last button is Settings; and the time at the right. Nothing else** **[owner, 24 December]**: no volume, no mute, no microphone. With Nina made small, also her bubble (below) |
| Cards' area | under the top bar: 910 by 336 with Nina's panel, 1280 by 336 without (890 by 326 and 1260 by 326 inside the margins) | Home, or the card in front over the whole of it, or settings. Nothing else **[owner]** |
| Nina's panel | 370 by 400 at the right, the full height | **Nina Live's face card, ported as it is** **[owner, 24 December]**, and nothing of the System UI on it. On her picture: at the top left her bubble (it pulses while she listens, grey while she sleeps), her name, her state in a word (asleep, awake …) and the flag with the number of surprises; at the top right `mic`, `voice` and the button that makes her small, and no other: home and the gear are not on her picture, there is no room for them, and both are in the top bar **[owner, 24 December, later the same day]**; below, her hint and the last turns. The glyphs on its left edge (20.7) |

The space that Home kept for navigation is gone in this iteration, with its slot and its tile: the cards take the whole of Home **[owner]**. How navigation is hosted beside the cards is worked out later. The fixed slots of today's Home (navigation, media, vehicle, three for context) and the `region:` word in `plugin.yaml` go.

**A button in the top bar has three looks:** not open, open (a mark under it), in front (filled). So the top bar alone always shows the stack, also when Nina's panel is hidden or she is not running.

**The row of buttons scrolls; nothing is cut and there is no "more"** **[owner]**. A button is a tab of Nina Live: the plugin's icon and a **short** title, one word where there is one ("Radio", not "Internet radio") **[owner, 24 December]**; `view.title` is at most 12 characters and the check refuses a longer one. **Home does not scroll** **[owner, 24 December: "home is always fixed in the left corner and only the plugins button scrollable, and last button in plugins button is the settings button"]**: it stands left of the row and is always there, which is the one difference from Nina Live's row, where Home is the first tab and scrolls with the rest. The plugins' buttons stand in the order of `view.order`. **Settings is the last button of the row**, as it is Live's last tab, with Live's sign; it scrolls with the plugins' buttons and opens settings (20.9). It has the three looks of any button.

**Nina made small** **[owner]**: her part of the screen is gone, the top bar and the cards' area are the full 1280, and the top bar gains, left of the time, her bubble as on her picture: it pulses while she listens and is grey while she sleeps. A tap brings her back. What it shows comes from her state as her side tells it, never from a guess (§5.1). Making her small is the one button on her picture that Nina Live does not have **[owner, 23 December: "we can add button to minimize her"]**.

**The volume is not on the screen** **[owner, 24 December: "zoom plus minus make no sense, same as mute"]**: it is the left dial's (§6.1), and in the emulator two stand-in keys. Not ported from her face card, with the reason: the QR and the phone button (pairing with Nina Pocket, not in the car) and the line to write to her (no keyboard for a driver).

### 20.4 Home

**Home is Nina Live's Home, ported** **[owner, 24 December: "the cards are scrollable, which is okay even on the screen we have, and not all cards need full width"]**. The source is nina-kiosk `ha-ui/www/nina` (`side.html`, `nina-pages.js`, `nina-domain-card.js`); the port's order with Live's numbers is s-1b002603 `steps/step3-port.md`.

- **One column that scrolls** under the top bar, gap 8; the window itself never scrolls.
- **A card is as high as its content**, not a cell. It takes the whole width, or **two share a row** at equal widths when both say `size: half` in `plugin.yaml`. A small card may be only its head.
- **A card's ground is a scene**, one of Nina's pictures, cut at the card's `focus` and darkened at the edges only; the widgets on it are transparent. `view.scene` and `view.focus` in `plugin.yaml`.
- On it: the icon in a round disc, the title, one line, and the controls in one row beneath. A tap on the head opens the expanded card (20.5).
- The order is the person's (settings, 20.9), then `view.order`. Fixed slots, `region:` and the space for navigation are gone **[owner]**; how navigation is hosted beside the cards is worked out later.
- An earlier text of this section had a grid of six or eight cells without scrolling. That was my invention and is withdrawn.

**The rows of Home (owner, 24 December 2026, afternoon).** "We need a bit adjustment for the collapsed cards on the home screen. 1. Weather - one liner on top. Move weather icon to row front. 2. Radio - half width - left column - reduce size. 3. Climate - right column - just numbers - driver/passenger seats. 4. Third row: Agenda/Timer. Both half width. 5. Fourth row: News / Video. 6. Other plugin small cards reachable by scrolling."

| Row | Left half | Right half |
|---|---|---|
| 1 | the weather's one line across the whole width, its icon at the front of the line | |
| 2 | Radio, smaller than before | Climate: numbers only, the driver's seat and the passenger's |
| 3 | Agenda | Timers |
| 4 | News | Videos |
| then | every other plugin's small card, two to a row, by scrolling | |

The order is one table in IVI Core's Home and not a number in each plugin; a plugin the table does not name comes after, by its number in the ledger. **A card that is not in the image leaves no hole (my ruling):** the cards keep this order and flow two to a row, so an image without Agenda and Videos shows Radio and Climate, then Timers and News, then the rest. Expanded cards and panels are not changed by this.

### 20.5 Opening, docking, closing

As Nina Live's wide layout does it; the third column says where the car differs.

| What happens | Result | Nina Live |
|---|---|---|
| Nina calls a tool of a plugin and it succeeds (20.6) | that plugin's expanded card comes up in the cards' area; the card that was up is docked | the same: the tool's page comes up, the card open before is docked |
| Her tool fails or is refused | nothing is shown; her words say why | the same |
| The person opens a plugin: its button in the top bar, a tap on its card's head, the left encoder pressed on Home | its expanded card comes up; the card that was up is docked | a tab, or a tap on the card's icon |
| The card that is up is not used for 90 s, or for 180 s when the person opened it | Home shows again; the card is docked | the same two numbers |
| Any use of the card: a touch, an encoder, the radio's volume by voice | its time starts anew | the same |
| Home in the top bar, or the home icon on her picture | Home shows; the card that was up is docked; nothing is closed | the same |
| A glyph | its card comes up | the same |
| Close: the cross in the expanded card's head, or the right encoder pressed **[owner]** | the card leaves the stack and Home shows; nothing comes forward. **Nothing of the plugin is stopped** | Live's cross also stops the radio: not taken (20.11) |
| The thing of a docked card ends | it leaves the stack by itself: when the radio is stopped (with Live's 15 s of grace while a station loads), ten minutes after an answer | the same |
| The plugin of an open card stops running | its card stays and says so in its head; when the plugin is removed or switched off it leaves the stack | the same |

**No plugin states a time, and no card has one of its own.** The two numbers are IVI Experience's, in one place. (Live's 8, 12 and 30 seconds belong to the card over her picture in its upright layout, which the car does not have.)

**What "its thing" is.** A plugin's state says whether something of its goes on (one field, `active`, in the shared stamp beside `link`): the radio while it plays, starts, waits or is paused by the car (what goes on again by itself keeps its card); stopped by the person or by Nina it is not. A docked card lives while `active` is true and leaves at once when it becomes false; a card whose plugin was never `active` while it was open (an answer, a forecast) leaves ten minutes after it was last up. This is Live's rule, said once for every plugin where Live has it per kind of card.

**Two expanded cards on the wide, low screen (owner, 24 December 2026, afternoon).** "Weather was designed for vertical screen. Now header takes quarter of screen. Remove Icon | Weather from header, only close cross on the right part. Squeeze weather calendar that it mostly on screen. 2. Radio - slight redesign in two columns - control on the left and station cards on the right." So an expanded card may be without a head of ours, keeping only the close cross at the right over its content; the weather is the first, and its days and graph are made to fit mostly within 400 high. The radio, open, has its controls in a left column and the stations' cards in a right one.

**The Agenda opens Live's page (owner, 24 December 2026).** "Calendar panel - is HTML rendering called from agenda icon. It's Google Calendar port, so we keep it like this. From agenda we have also task and her notes ... Basically agenda expanded card meets HTML. Everything should work, but backend." The calendar is not a plugin of its own in the shell: the Agenda's small card is on Home, and opened it is Live's own page, the calendar, her tasks and her notes. Until the Google plugin is ported each of them shows Live's own empty or not-signed-in state.

**The radio and the film, open: controls left, content right (owner, 24 December 2026, on the candidate image).** "Radio and video still have vertical design. We need to switch them to horizontal design, otherwise nothing is visible, especially on the video. ... we need possibility to expand video to the full home frame. We cannot do it to the full screen, and it's not really needed ... The controls should be on the left side and video or radio cards on the right." Both open cards have a narrow left column of controls and, to its right, the film or the stations' cards; no head of ours, only the cross. The film's expand button gives it the whole frame: the place of a panel, under the top bar and beside Nina's panel, which both stay.

### 20.6 Attention and focus

**In Nina Live her mind does not open cards.** She calls a tool; her core makes that tool's card and opens it; the last one wins and nothing is weighed. A failed or refused tool shows nothing. A plugin cannot ask to be shown. The car keeps exactly this and puts a wire where Live has one process:

- **Nina to IVI Experience: an attention claim**, sent by her core when a tool of a plugin was called and succeeded. Its own id and number, the plugin, the tool, the cause. It carries no time: how long a card stays up is IVI Experience's alone (20.5). The cause tells a person's request from her own idea (`asked`, `own`; her core knows which), so that her attention rules can read it later (revisor, s-9421bfa0 `steps/experience-director.md` §4). Which of a plugin's tools bring its card is declared beside the tool in `nina/tools.yaml` (`shows: full`, or `shows: none`), as Live declares it in `cards.json` under `tools`. A claim with a lower number than the one Experience holds for that id is ignored, and an ended claim does not come back.
- **How it decides** is IVI Experience's own: a linear-logic composition with an ontology of the user experience, separate from Nina's Director (owner, 24 December 2026; [IVX-EXP Foundation §6.2](../IVX-EXP/IVX_Experience_Foundation_v0.1.md#62-l8-is-a-composition-of-its-own-owners-decision-of-24-december-2026)). Until it is built, the C++ reference decides.
- **IVI Experience decides the focus**: it puts that plugin's card up and docks the one before, as Live does. Two things of the car come first, and only these: while a call has the screen, and while the person is in settings, the claimed card is docked to its glyph and not put up. What moving and parked change beyond that is IVX-EXP §9's and is not decided here.
- **IVI Experience to Nina: the record**, at every change: what is up and since when, what is docked. Her view draws the glyphs from it (20.7). In Live her panel keeps this record; here Experience does and her side is told.

**Not in Nina Live, and so not in this iteration:** her attention rules (`ontology/attention`: `named`, `touched`, `told`, `shown`, `rang`, with weights) exist in Live and are not connected to its screen. A timer that rings brings no card there. The claim carries a cause so that these rules can be connected later without another message; what they would be in the rules' terms is revisor's note (s-9421bfa0 `steps/experience-director.md`). Her voice can stop the radio and can ask for a plugin; it cannot close or show a card as such, as in Live.

**Without Nina** every card is opened by the person; nothing opens by itself.

The driving context (parked, moving, not known) is IVX-EXP §4 and §9's. IVI Experience reads it from Theia's State Management, which the Vehicle Observer tells (IVX-VEH §4); it is published on no port of ours a second time. In tests and in the emulator the observer's stand-in tells State Management and can be switched; when it says nothing, the state falls back and reads as not known. In this section it decides one thing: whether text can be typed in settings (20.9).

### 20.7 The glyphs at Nina's panel

**[owner]** "glyph for this card is appearing on the Nina image. It's like running stack of cards … we have already two glyphs on Nina side, and user can switch."

As in Nina Live:

- **A glyph stands for every open card, the one that is up too.** Live's own rule for her face beside her pages (`nina-card.js` `guestDock`: "Beside her pages a glyph always stays: what her pages show changes under it, and the glyph brings its page again"); only upright, where the card lies over her face, has the open card none. A card is open while its thing goes on, or for ten minutes after an answer. It is a button of 60 by 68 with an icon and one word under it ("radio", a timer's time left, an answer's title), 8 apart, the newest on top.
- They stand on the edge of her picture that faces the cards (in the car its left edge), from 22% of its height down. **Four fit in 400 pixels; Live shows five.** Older ones are not shown, as in Live.
- A plugin brings no glyph of its own: the icon is `view.icon`, the word comes from its state line or its title.
- **Her view draws them**, from the record (20.6), as her web view draws them from her panel's record today; a tap on a glyph comes back the same way and is a request to Experience like any other. Her view decides nothing. **To confirm with nina-controller:** that her Qt view draws them as her web view does, (Whether the card that is up keeps its glyph is answered from Live's code: it does.)
- When her panel is hidden, or she is not running, the top bar's buttons carry the same (20.3).
- A glyph is not a card. The rule of §5 and HMI-ADR-031 stands: no card is drawn over her face.

### 20.8 The encoders

**[owner]** "if right encoder rotated, it's move between cards, and right encoder press, it's close card, and left encoder press, it's expand card."

| Where | Right turned | Right pressed | Left pressed | Left turned |
|---|---|---|---|---|
| Home | a mark moves from card to card | the mark goes | the marked card is expanded | volume |
| A card in front | the next or the one before of the open cards comes in front; after the last comes Home **[choice]** | the card is closed | the card is docked, Home shows **[choice]** | volume |
| Settings | from card to card; inside a card, from control to control | out of the card; out of settings | into the card; the control is used | volume |

- These are bindings of the Context Binding Manager (§7): IVI Experience issues the descriptor for the context, IVI Core reads the physical event under it and sends a typed request (`Next`, `Previous`, `Close`, `Dock`, `Select`). The mark on Home is IVI Core's own, like a scroll position; which card is in front is never IVI Core's.
- This takes the right dial's turn away from the plugin itself (the radio's next station in §6.1's matrix) while cards are moved between. A plugin's own use of the dial comes back as a sub-mode of the dial's centre, §6; not in this iteration.
- The emulator has no dials: four keys stand in for the four events, and the screen says so.

### 20.9 Settings

**[owner]** "Nina settings have section for authentication and a plugin, and some Nina cards for character selection and sound … When plugin installed, plugin card added in the setting scrollable panel, and plugin configure button bring the user to this panel."

One page in the cards' area, one column that scrolls, opened by the gear on Nina's picture, as in Nina Live; while she is small or not running, by a press and hold on the Home button. It is not part of the stack and has no glyph; leaving it brings back what was there before.

| # | Card | Whose |
|---|---|---|
| 1 | Sign-in | Nina's (empty until accounts in a shared car are ruled) |
| 2 | Plugins: each installed plugin with its state, and **Configure** | the System UI's |
| 3 | Who is here: the choice of character | Nina's |
| 4 | Microphone, voice, sound | Nina's |
| 5 | Home: which cards show, and their order | the System UI's |
| 6… | one card for each installed plugin that has settings, in the order of the top bar | the plugin's `kind: settings` presentation |

- **A plugin's card comes in when the plugin is installed and goes when it is removed**, without a restart of anything.
- **Configure** is on the Plugins card's row and, as a gear, in the head of the plugin's expanded card. It opens settings at that plugin's card and outlines it for a moment.
- **Nina's own cards** (who is here, microphone and voice, and on Home her timers, agenda, routines and "What I am doing and why") are plugins to IVI Core like any other **[owner, 24 December]**: a view of the catalog that IVI Core loads, a node that her core serves, and for settings the plugin's `settings:`. There is no card handed over as data and no second way to draw.
- A plugin keeps its own settings (ruling on the plugin specification, 5.1). Nina cannot open or change settings by voice.
- Text can be typed only when the car is known to be parked; not known is not parked (IVX-EXP §4). Switches and choices work always.

### 20.10 The messages

Shared models in ivx `manifests/`, one source, imported (§19.2). IVI Experience gets a role of its own in the address ledger; today it runs in the System UI's process.

| From → to | Message | Carries |
|---|---|---|
| IVI Core → Experience | the registry | each plugin: eligible or why not, `active`, `link`, its presentations with `size` |
| IVI Core → Experience | a request | who (top bar, card, encoder, glyph, settings), what (`Select`, `Home`, `Next`, `Previous`, `Dock`, `Close`, `Settings`, `Persona`), which plugin, the revision it was made against |
| IVI Core → Experience | use | the person used the card in front: its time starts anew |
| IVI Core → Experience | feedback | a decision applied or failed, with the measured layout |
| Experience → IVI Core | a decision, then the record | what is in front, the stack in order with who opened each, Nina's panel shown or not, the bindings of the two dials; epoch and revision |
| Nina → Experience | an attention claim, and its end | 20.6: a tool of a plugin was called and succeeded |
| Experience → Nina | the record | 20.6; what her view draws the glyphs from |

Today's `Experience.h` in ivx-hmi already has registry, intent, decision, feedback and projection with epochs, and applies a decision only when IVI Core confirms it. This design adds the stack, the times, the claims and the bindings to it; it replaces nothing of it.

After a restart of IVI Experience the stack is empty and Home shows: nothing remembered becomes current by itself (IVX-EXP §4).

### 20.11 Where the car departs from Nina Live, and why

Everything not listed here is Live's behaviour and Live's numbers.

| # | In the car | In Nina Live | Why |
|---|---|---|---|
| 1 | Her picture at the right, the cards at the left | her picture at the left | the car's screen as it is accepted |
| 2 | A button for each plugin in the top bar, and the time at its right | a tab for each page; the clock on Home | the owner |
| 3 | Which cards show on Home, and in what order, can be set | every card, in a fixed order | the owner |
| 4 | Four glyphs | five | 400 pixels |
| 5 | One writer of the record, IVI Experience; a request names the revision it was made against | any screen writes, the last write wins; a write with `rev` is refused when stale | three parties in place of one process; Live's own safer form |
| 6 | The cross closes the card and stops nothing | the cross stops the radio | a press of an encoder closes; closing and stopping must be two things |
| 7 | The encoders: right turned moves between cards, right pressed closes, left pressed expands | no keys at all | the owner; no pointer while driving |
| 8 | A card the person opened is docked to a glyph like any other | Home's card opened large has no glyph and is lost on a reload | Live's own known fault |
| 9 | Text in settings only when the car is known to be parked; a settings card for which cards show on Home | no such thing | driving; the owner |
| 10 | Not there: the stage (videos, photos, the forecast large), the upright layout with a card over her picture | there | not for a driver; one layout |
| 11 | Nina's own cards (timers, agenda, routines, "What I am doing and why") and her settings cards are plugins to IVI Core: a view of the catalog that IVI Core loads, and a node that her core serves. One mechanism for every card | her own page draws them | the owner, 24 December: "Nina owns presenter, but IVI Core gets the views … we don't really need multiple data paths" |
| 12 | A card's warning line ("Stand-in: not a real forecast", "not this car's air") stands on the tiles' dark ground | Live's `.warn` is text straight on the scene | over a bright scene the line could not be read, and it is the line that says a value is not real |
| 13 | The dial's mark on a card is Live's outline for a pointed card (`.pointed`, 2 px in her accent) | Live has no dials; the outline marks the card its Configure button jumped to | one rule for both uses |
| 14 | The dials reach the System UI as messages on Theia from a source node, never through a window's keyboard | no dials | two windows of two processes share the screen; a dial works whichever was touched last |
| 15 | Her question before a deed is a card on her picture only while the car is parked or started; on the road, or with the car's state not known, the card is withdrawn and the question is spoken, and the same card comes back when the car stands | Live shows the card at any time | a driver is not asked to read and press; the car's state is read from State Management, and "not known" is taken as driving |
| 16 | The car's question card has two options, "Yes, this once" and "No". "Always for this" is left out, tapped and said | Live's card has the third option | a standing permission outlasts the trip and the person; every screen and every turn is the owner's today, so whoever reaches the glass would give it in the owner's name. It comes back when the owner has ruled whose role a touch carries |
| 17 | "What I am doing and why" (the card "What and why") shows her trace's own steps, each with the rule that concluded it in the rule's sentence and the number of its row in her log; no model tells it | Live's narration is told by a model | the owner, 24 December: "for debug traceability and accountability"; a step can be found in the log by its number |
| 18 | Home is fixed at the left of the top bar and does not scroll; Settings is the last button of the scrolling row | Home is the first tab and scrolls with the others; Settings is the last tab | the owner: Home always on the screen |
| 19 | On her picture: `mic`, `voice` and "make small" only | `mic`, `voice`, home, the gear (and Live has no "make small") | the owner: no room at 370 wide; Home and Settings are in the top bar |

**Of the encoders, two choices are mine and the owner may turn them:** the left encoder pressed on a card that is up docks it (the opposite of expanding, on the same control), and turning the right encoder past the last open card reaches Home. And one consequence: while the right dial moves between cards it does not tune the radio (§6.1's matrix); that comes back as a sub-mode of the dial.


### 20.11a The left pane: a second side window, the mirror of Nina's

**[owner, 24 December 2026, evening]** "It's first example when we can divide the screen in the 3 areas ... the basic my proposition is to mirror Nina's own screen on the left ... for dedicated application ... it can be also collapsible", for the film and the radio now and for navigation and Android Auto later; "this layout should be coordinated with IVI experience. So if user collapsed navigation and did something on the screen, when his deed is finished, the navigation are back. But with the video, it's different strategy. If user collapsed the video, he just wanted the sound but not video on the screen." The full-height panes with the top bar between them he has confirmed; the widths, the two kinds of occupant and the order of the steps are my proposal.

**What is there already.** Nina's panel is a process of its own with a Wayland window of its own; the System UI is agl-compositor's shell client and places that window by `agl_shell` (float, position) at the rectangle its layout manager gives, under the contract `ivx.persona/1` (place, applied). The left pane is the same thing on the other side.

**The rectangles** (1280 by 400). Both side panes have the full height; the top bar and Home are between them.

| Left pane | Nina | Pane | Top bar and Home | Nina's panel |
|---|---|---|---|---|
| none | open | | 910 | 370 |
| none | small | | 1280 | |
| open | open | 455 by 400 | 455 | 370 |
| open | small | 640 by 400 | 640 | |

With a pane open Home is one column of the compact cards it has already (they are about 440 wide today) and scrolls; a card opened stands in the middle. The occupant's own card is not on Home while it has the pane.

**Nothing is said on the screen about any of it.** No dialogue, no hint, no line of explanation: opening an application that asks for the pane puts it there; the small button in the pane's corner, the mirror of Nina's, folds it away while the application runs on, and its button in the top bar keeps the mark of an open one; a tap there brings it back; the cross ends it.

**Experience decides, the layout manager only measures.** Whose the pane is and whether it is folded are answers of the experience rules (L8), in the form the dials have; the layout manager turns three facts (a pane or none, folded or not, Nina open or small) into the rectangles above. One application has the pane at a time.

**What happens to a folded pane is the occupant's kind, said in its `plugin.yaml`:**

| Kind | Example | Folded by the person |
|---|---|---|
| `returns` | navigation, Android Auto | comes back by itself when what the person turned to is finished: the card they opened is closed, or Home has not been touched for some seconds; and at once when the occupant has something that cannot wait (a turn ahead) |
| `stays` | the film, the radio | stays folded until the person brings it back: they wanted the sound and not the picture. The sound goes on |

A fold that the system made (the film while the car moves) ends when its cause ends. What "finished" is in seconds and in scenes is the rules' to fix and to walk.

**Two kinds of occupant, one contract of rectangles.** (1) A presentation of a plugin drawn in the System UI's window, as a card is: the film and the radio first. (2) A window of another process, placed as Nina's is (`ivx.persona/1` generalized): navigation, Android Auto, and the film as its rehearsal. Not known yet: how agl-compositor sizes the window of an application that does not speak our contract (`set_app_split` knows one level of two windows; `set_app_scale`), and how large Android Auto's picture must be; both are tried before they are promised.


**The owner's answer and the behaviour, defined (24 December 2026, evening).** "Full-height panes with the top bar between them. ... to make user interface we need to introduce 2-finger swipes. So like swiping Nina now with 2 fingers, it's collapsing her, and swiping navigation with 2 fingers to the right is expanding full screen. The timing policy applies when user asks for some information like weather and Nina showed the weather card. The navigation screen collapsed back in its left container, but after some timing of focus shift from the weather card, the navigation expands again. ... behavior we need some mathematically defined, but better say logically defined for consistency and intuitive for human to use." The definition below is mine from those words; it is what the experience rules are written from and walked against.

*Sizes.* Each side pane stands on a ladder. Left pane: 0 folded, 1 in its container (the rectangles above), 2 full: it takes the middle too. Nina: 0 small, 1 open. The middle (top bar and Home) is what the two leave; at left 2 it is gone.

*Wanted and shown.* Each pane has the size the person **wants** and the size that is **shown**. Only the person changes what is wanted: by a gesture, a button, or a word to Nina. The system never does. The system may only hold the shown size under the wanted one, for a named cause, and while that cause lasts: `shown = min(wanted, what the causes allow)`. When the last cause ends, shown is wanted again, by itself.

*Causes.* (a) **Something else has the person's attention in the middle**: a card they opened, or one Nina showed in answer to them (the weather). It allows the left pane 1 at most. It ends when that card is closed, or when the attention has left it: nothing touched on it and nothing said about it for T seconds (T to be fixed in the walk; 10 to begin with). The card stays open underneath. (b) **A rule forbids the picture** (a film while the car moves): 0. (c) **The person's own "not now"**, below.

*The same for the film* **[owner, 24 December 2026]**: "we do the same timing strategy on the video. If video expanded and Nina showing the card, video temporarily [makes] space for the card, and after timer it's expanded back." Cause (a) is not navigation's alone: whatever has the left pane at 2 steps to 1 for a card in the middle and returns. At 1 a film is still shown, so it plays on. **A YouTube film that is folded away is paused, and goes on when it is brought back** **[owner, 24 December 2026: "I don't want to counter the YouTube policy ... it doesn't separate voice from the video"; and of this rule: "it's completely in line with our focus for audio moving from the video to the shown card or Nina dialogue. For the safety reason."]** Its picture and its sound are never apart: shown, it plays; not shown, it is silent and waits. That is also what the sound's own order asks when the person's attention goes to a card or to Nina. Its source's terms forbid sound from a player that is not shown and have no exception for a car (read at the source the same evening). The radio, a podcast and a film of the owner's own may be folded and keep their sound.

*The small player is in the collapsed card* **[owner, 24 December 2026, late]**: "Add small PiP for the player, and this way we don't break the YouTube rules but still can have music"; "you can put PiP in the collapsed card"; "inside Home's rows - YouTube in PiP is inside the collapsed card. We don't need new entities for this. It's the same like radio. Radio have play and stop button. YouTube video get the same design." So there is no further size of the pane and nothing new on the screen: the film's collapsed card on Home, in its row, is the radio's in its design (its sign, its line, one button: play and stop), and while a film is on it holds the small player (356 by 200; its source asks for 200 by 200 at least and that nothing lies over it). A film whose pane is folded away, or that was never given the pane, goes on there with its sound: it is shown. It is one player: the film does not begin anew between the pane and the card. **A cross closes a view; it does not stop what plays** (mine, from his "same like radio"): the radio plays on when its opened card is closed, and so does a film: closed by its cross, opened or in the pane, it goes on in its collapsed card on Home, which Home brings whole into view, and its one button there stops it; so does a word to Nina. In the pane the cross and the fold differ only in whose the pane is afterwards: folded, it is still the film's; by the cross it is nobody's. What follows from the source's rule, and was said to the owner before he chose: when that card is not on the screen (Home scrolled past it, a card opened over Home, the settings) the film is paused, and goes on when the card is seen again; Home brings the card whole into view when a film starts in it. **The hand wins over the film** (mine, 24 December, after it was seen in a guest that Home pulled itself back to a playing film and the upper rows could not be reached): the film plays only while its player is whole on the screen; when a person scrolls Home so that the player is cut, the film is paused and Home stays where the hand left it; scrolled whole again it goes on. Home moves by itself for a film at two moments only: when the film starts in its card, and when one comes Home (by a cross or the tab) while it plays. While the car is not parked the film is paused wherever it stands (cause b): a small moving picture is a moving picture; whether that is lifted for sound's sake is the owner's choice and is not assumed here. An earlier draft of this paragraph had a small size of the pane (356 wide) for it; that is withdrawn.

*The gesture.* Two fingers on a pane, swiped toward its own edge of the screen: one step smaller. Away from its edge: one step larger. The same on both sides: on Nina to the right makes her small; on the left pane to the right makes it larger, to the left smaller. One finger never changes the layout.

*What a step smaller means is the occupant's kind.* For `stays` (the film, the radio) it changes what is wanted: it stays so until the person changes it. For `returns` (navigation, Android Auto) a step from 2 to 1 changes what is wanted too, and stays; what comes back by itself is the fold by the corner's button, cause (c): a "not now" that ends as (a) does (20.11e, point 3). The cross ends the occupant in both.

*Voice first, swipes for the layout* **[owner, 24 December 2026]**: "our primary input is voice and not clicking on the interface, but we keep swipes for layout control. Swipes is much easier on user in moving car. And not dangerous if we keep some exception, like any swipe still keep navigation." So what a person wants done, they say; the layout they move with a swipe, which needs no aim; and **no swipe takes navigation off the screen**: while navigation has the left pane, a step smaller stops at its container (size 1). Folding it away entirely is not a swipe's to do.

*What always holds* (the rules are checked for these): (1) wanted changes only by the person; (2) every difference between shown and wanted has at least one living cause, and ends when the last of them ends; (3) the layout never changes under a finger that is down: a change waits until the screen is released; (4) after the person has changed a size, nothing automatic changes it for T seconds; a cause that forbids the picture (b) is the one exception to (3) and (4): it acts at once; (5) one cause moves one pane one way, never two things at once; (6) the way Home and the way to Nina are on the screen in every state: at left 2 as two small signs in the upper corners over the pane, Home's at the left and Nina's at the right; beside a YouTube film, which stands in the middle of the pane, in the free strip at each side and never over the player; (7) sound does not follow the layout, except where a source's own terms require it (a YouTube film that is not shown is paused); (8) navigation, while it has the pane, is never smaller than its container by a swipe.

*Settled after the first reading of these lines by the rules' author (24 December 2026; mine, to be walked).* Several causes may live at once (a card in the middle and a film forbidden while the car moves): shown is the least that any of them allows, and it is wanted again when the last has ended. A cause that forbids the picture does not wait for a finger to lift nor for T. **The film while the car is not parked** is cause (b): folded away and so paused, and back by itself, playing, when the car is parked again; it is not ended. **A step larger by the person while a card holds the pane at 1** ends cause (a) for that card: they have said where their attention is. **"Not now"** (c) is the corner's button on a `returns` view and nothing else (20.11e, point 3; before 26 December it was navigation's step from 2 to 1, which is now a wish like any other step and stays); it ends when the card the person turned to is closed, when nothing has been touched for T seconds, or at once for a turn that cannot wait. **A call** is a cause of the kind (a) without a timer: the left pane is 1 at most while it lasts, and what it had is shown again when the call ends. **What waits for T is only the way back.** A card that comes in answer to the person (their word to Nina, their touch) is their own doing, not the system's: the pane steps aside for it as soon as no finger is down, without waiting for T. A forbidden picture and a call act at once. So T guards one thing alone: a cause ending, the pane growing again over what the person was looking at. **A second application that asks for a taken pane** opens in the middle, and the first stays (20.11c, 26 December 2026; before that it replaced the first). Nothing takes the pane by itself.

### 20.11b One scheme for every window: a swipe moves a border

**[owner, 26 December 2026]** "The full fix should work on everything. For example, I swipe Nina to the right and she should minimize. Design generic scheme for ivi core", which controls the swipe and who gets which space. What follows is my design from those words. It keeps 20.11a's rules and says them once for all windows, so that none has a gesture of its own.

**Two borders.** The screen has at most three windows side by side: left, middle, right (Nina). Between them stand two borders: A, left of the middle, and B, right of it. The layout is where A and B stand, and nothing else.

| Left | Nina | Left window | Middle | Nina's window |
|---|---|---|---|---|
| 0 folded | open | | 910 | 370 |
| 0 folded | small | | 1280 | |
| 1 container | open | 455 | 455 | 370 |
| 1 container | small | 640 | 640 | |
| 2 full | open | 910 | | 370 |
| 2 full | small | 1280 | | |

**One rule for the hand: the border goes where the fingers go**, one step for one swipe.

| Two fingers on | Go right | Go left |
|---|---|---|
| the left window | A to the right: it is larger. At 2 it pushes B: Nina is small | the opposite, in the opposite order |
| the middle | B to the right: Nina is small | B to the left: Nina is open. If she is open already: nothing |
| Nina | B to the right: she is small | nothing: she is at her largest |
| Nina's sign, when she is small | nothing | B to the left: she is open |

**Tried on the Pi by the owner (26 December 2026, through the coordinator):** the swipe works, better than he expected; a swipe to the right on the Home panel makes Nina small, so Nina does not need a swipe of her own to be made small. What follows (mine): the row "Nina, go right" above is allowed and not required. Her panel need not recognise a swipe; if it does, it sends the same step and nothing else. The middle's swipe and her "make small" button are the two ways that must work.

The middle moves B alone; A is the left window's own, so that no swipe on Home folds a film or the radio. A left window that is folded away has no surface to swipe: its tab or a word brings it back.

A swipe and its opposite, on the same window, lead back to where it began. For that, a Nina who was pushed small by the left window is not small by the person's wish: being pushed is a cause in the sense of 20.11a, and ends when the left window gives the space back. A Nina whom the person made small stays small.

**One way in.** Two fingers, Ctrl with a drag of the mouse, the arrows, F8 and F9, a dial and a word to Nina all become the same message: `step(window, left | right)`. IVI Core alone takes it, asks the experience rules, and answers with the new layout. No source of a step knows sizes, and no window moves itself. Only the first two are recognised from movement; the others never play a finger.

**Whose word a step is.** Only the shell and the compositor recognise a swipe, and Nina's panel reports a step for HER window only, under `ivx.persona/1`. A window of any other program (a plugin's view or Android Auto) reports no step: for it the compositor recognises the swipe. A step sent by a process for a window that is not its own, or by any other process, changes nothing (checked by machine). The same holds for a program the product does not own, Android Auto included.

**The product's word, not the plugin's, for three things.** Which plugin is `on_full: fold`, `folded: returns`, or `parked only` is read from the product's own list of plugins, not from a manifest alone; a call is known from the platform's telephony or audio focus, never from a plugin's say; a picture the car may show while it moves is parked only unless the product says otherwise. A card comes up only as the answer of the person (their touch, their word, or Nina's answer to them), never by a plugin's tool unasked. When plugins of others come into the car, these become rights that are granted.

**One place recognises the swipe.** Both fingers go the same way, mostly sideways, far enough; two fingers that go apart or together are a map's zoom and belong to the window under them. What the fingers had touched is told that they are gone. A window of another process (Nina today, Android Auto later) receives its own touches, so the recognition is a small library that the shell and Nina's view both use, and hers reports the step under `ivx.persona/1`. For a program that cannot use the library the compositor must recognise it; that is built with the first such program.

**One place gives out space.** A function of the two borders gives the rectangles in the table. They never overlap and always fill the width. Each window is told its rectangle and its step; what it shows there is its own affair (its view by area). The strip of the arrows is part of the window's rectangle, where there are arrows.

**What is checked by machine, over all states and all steps:** the widths make 1280 and nothing overlaps; a step and its opposite return; every state can be reached and left by swipes, and by its tab for a left window that is folded; navigation is never under 1 by a swipe; Nina and Home can be reached in every state; nothing moves under a finger that is down; every source gives the same result for the same step.

### 20.11c A plugin gives a tip for its layout

**[owner, 26 December 2026]** "The plugin can give a tip which layout you want. For example, if user click on the collapsed icon on [the climate] plugin will ask to the full view, and it's only the tip, because with navigation on the left we cannot remove it. The same for YouTube video. It's asking first the small layout on left. If navigation is there, we give him the middle screen, and only after user swipe we can change the layout." The words and the table below are mine from that.

**Two tips.** A plugin says in its manifest where it would like to open. It is read once, when the person opens the plugin by a touch, a dial or a word to Nina. A plugin that says nothing has said `full`.

| Tip | What the plugin would like | Examples |
|---|---|---|
| `full` | all that is free beside Nina | climate, cabin, weather |
| `left` | the left window at its first step, with Home beside it | the film, navigation |

**IVI Core decides**, by what stands on the screen at that moment:

| Tip | Left window is free | Navigation (or Android Auto) is on the left | A film is on the left | The radio is on the left |
|---|---|---|---|---|
| `full` | the middle, 910 wide | the middle, 455 wide; navigation stays | the middle, 455 wide; the film stays | the middle, 910 wide; the radio is folded, plays on, and is back when the opened view is closed or no longer on top of the middle (20.11e, point 2) |
| `left` | the left window, 455 wide | the middle, 455 wide; navigation stays | the middle; but navigation itself takes the left, and the film moves to the middle and plays on | the same as with a film |

The widths are with Nina open; with her small they are 1280 and 640. If the left window stands at 2, it steps to 1 for what is opened, as 20.11a says of a card (cause a).

**A tip only opens.** It never closes what is there, never touches Nina, and has no force afterwards. It makes room in three cases only: a left window at 2 steps to 1; a film that moves from the left to the middle when navigation takes the left; and the radio folded for `full`, because nothing of it is lost while it is not seen. Both are causes in the sense of 20.11a. The first ends as cause (a) does there, by the owner's word of 24 December: navigation or a film that had the whole width takes it again when the opened view is closed, or when nothing on it has been touched and nothing said about it for T seconds. The second ends when the opened view is closed or is no longer on top of the middle: the person went Home, or turned to another view that is not `full` (20.11e, point 2). From then on only the person's step (20.11b) changes the layout: a film on the left swiped away gives the climate its 910; navigation is not swiped away, and there Nina made small gives both windows 640. What the plugin shows in the area it was given is its own affair: at 455 the climate shows its simple view. A plugin is not told that its tip was not followed; it is told its area, as always.

This replaces one sentence of 20.11a: a second application that asks for a taken pane no longer replaces the first. A film that a rule forbids (cause b) is not opened by a tip.

**A finger that is down.** Core waits for it whatever the cause: a word to Nina, navigation that opens, a film that ends. The two exceptions are those of 20.11a: a picture that is forbidden, and a call. A view must bear the change then too: the control under the finger keeps its last value and sends nothing new.

**Who is who, without a name in Core.** Navigation and Android Auto are the occupants that say `folded: returns`. The order among those that can stand on the left is declared as a priority: 20.11d. A left window gives way to `full` only if its manifest says so with `on_full: fold`; nothing is folded by inference. The radio says it. A new plugin that wants the left and says nothing of this is not folded. A picture that is shown parked only stays, as a film does. **The cases between the rows** (ivx-plugin's proposals from the review, taken as they were):

| Case | What happens |
|---|---|
| a film must move to the middle and a card is open there | the film comes up; the card is not closed, its sign is one tap away |
| a radio on the left, and `full` opens | folded (it says `on_full: fold`); a `full` at 910 then shows Climate at 910, not 455 |
| the left window is folded away, or its picture is forbidden | the left is free for a tip; its owner runs on, and its tab brings it back when the left is free |
| a second occupant that says `returns` | the first stays on the left, the second opens in the middle |
| the left becomes free while a film that asked for it stands in the middle | the film takes the left by itself, and Home is in the middle again: a view that waited for the seat has it when it is free (20.11e, point 1; before 26 December: nothing moved) |
| Nina opens a plugin because the person asked for it | the tip is read, as for a touch |
| a card comes up as the answer of her tool | it is no opening, and makes no room |

**What a test must be able to read** (ivx-plugin adds these to the journal line beside `layout`): the way-back time T in seconds; for a film that moves, its play position or a count of its starts; for the radio folded, whether it is still playing.

**What is checked by machine:** every row of the table, with Nina open and small; no opening removes a window or changes Nina; navigation is on the left after every opening while it runs; a manifest without a tip behaves as `full`; a film that moves to the middle does not begin anew.

### 20.11d Priorities: who keeps the left, and who gets the small Home

**[owner, 26 December 2026, after trying it in the car's screen]** "I open it navigation and give destination, the navigation goes. Then I ask it for the radio, and radio inhibits left part of screen where its navigation was. That's not correct. The radio is second priority and should inhibit small home screen. So there is the work for ivi experience and plugin to declare the priorities." And: "we need priorities on the cards, not to override the view completely. The navigation already was in the turn-by-turn collapsed form, not the full screen." The rule and the table below are mine from those words. They do not change the result that 20.11c's table already gives for this case (the middle; navigation stays); they say WHY, in one rule that a plugin declares and the experience rules decide, so that it holds for every pair and not only for the rows that were written.

**A plugin declares a priority for the left.** Beside its tip, a plugin that can stand in the left window says `priority` in its manifest: a small whole number, 1 is first. It is the product's word like the three rights of 20.11b: IVI Core reads it from the product's own list, and the manifest says what the plugin asks for. The experience rules (L8) decide by it; the layout manager still only measures.

| Priority | Who | Why |
|---|---|---|
| 1 | navigation, Android Auto | guidance: a turn ahead cannot wait for a card. Nobody is above it, so nothing ever takes its place |
| 2 | the radio **[owner: "the radio is second priority"]**; a film stands with it (mine, from 20.11c's table, where neither takes the left from the other) | a picture or a sound the person chose; nothing is lost when it stands elsewhere |
| none | every other plugin | it never has a claim on the left; with `left` and a free left window it may stand there, and gives it to anyone who has a priority |

**One rule.** *An opening never takes the left window from an occupant whose priority is the same or higher.* It is given the middle: the small Home beside the occupant, where its card stands opened. This holds at every size of the occupant: at its container (navigation in its turn-by-turn form) exactly as at full width. A tip `left` is then answered with the middle, as 20.11c says a tip is only a tip.

**One exception, and it is the occupant's own: `on_full: fold`.** The rule protects an occupant; an occupant may give that protection up for a full view, and only itself can: the product's list says `on_full: fold` for it (20.11b, 20.11c). Then an opening with the tip `full` folds it and takes the whole width beside Nina, whatever the opening's priority. The radio says it: Climate opened with the radio on the left stands at 910 (1280 with Nina small), the radio plays on, nothing of it is lost, and it is back on the left when Climate is closed or no longer on top of the middle (20.11e, point 2). This is no displacement in the rule's sense, because nothing was taken that the occupant had not offered. It holds for `full` only: a tip `left` never folds anyone. Navigation and Android Auto never say `on_full: fold`, and the product's list refuses it for priority 1; a film does not say it either, so a film stays and the full view gets the middle beside it (20.11c's table).

**A running navigation is never off the screen** **[owner, 26 December 2026, given to the coordinator]**: the turn card stays large; a small turn card makes no sense, since the driver cannot see it. A running navigation cannot be pushed out of the screen by any opening. Another card may reduce navigation to half the screen, but never remove it. What follows (mine): while it runs, navigation has two sizes and no third: the whole width, and its container, which is half of what Nina leaves (455 of 910 with her open, 640 of 1280 with her small). In its container it shows its large turn card; there is no smaller form of it, no strip and no line. An opening may bring it from the whole width to its container (cause a of 20.11a) and nothing brings it lower: it is never folded by an opening, never moved to the middle, never made a collapsed card on Home. Half is half of what Nina leaves, not of the whole screen (mine; confirmed by the owner on 26 December 2026, through the coordinator): the rectangles of 20.11a stay as they are. With 20.11b (no swipe takes navigation off) the only ways off the screen are the person's own (mine: his sentence speaks of an opening, not of the person's hand; confirmed by the owner the same day, through the coordinator): the small button in its corner, which is a "not now" (cause c of 20.11a) and no end, so navigation comes back by itself when what the person turned to is done, and at once when a turn cannot wait; its cross; or the end of the route.

**The other way round.** An opening with a higher priority and the tip `left` takes the left window. What stood there goes to the middle as its card and goes on: a film plays on and does not begin anew, the radio plays on. It is not ended, and its way back is one tap.

**Guidance begun by a word to Nina is an opening, not a card of her tool** (the coordinator's decision as the specification's master, 26 December 2026, from the owner's "I open it navigation and give destination, the navigation goes"). When the person asks Nina for a route and her tool begins guidance, navigation is opened as by a touch: its tip `left` and its priority 1 are read, and it takes the left window. 20.11c's row "a card comes up as the answer of her tool: it is no opening, and makes no room" is for a card that answers; guidance is no answer card, it is the application the person asked for (20.11c: "Nina opens a plugin because the person asked for it: the tip is read, as for a touch"). So with the radio on the left and "take me to ..." said to Nina: navigation on the left, the radio's card in the middle, playing on, as the table's second row.

**Not to override the view completely.** No opening replaces a whole view. One opening changes one area: either the middle gets a card, or the left gets a new occupant and the former one a card. The one opening that changes both is a full view over an occupant that said `on_full: fold`, and that occupant goes on unseen and returns. What was shown stays shown, or is one tap away. Nothing of this changes what the person wants (20.11a), touches Nina, or gives a plugin anything over the person's swipe beyond what 20.11b already says of navigation.

**The owner's case, as it must be.**

| Before | The person | After |
|---|---|---|
| navigation on the left at its container (turn-by-turn), Home in the middle | asks Nina for the radio, or taps its card | navigation exactly where and as it was; the radio's card opened in the middle (455 wide with Nina open, 640 with her small), and it plays |
| the radio on the left, Home in the middle | starts navigation, by a touch or by a word to Nina whose tool begins guidance | navigation on the left; the radio's card in the middle, playing on |
| navigation at full width (2) | asks for the radio | navigation steps to its container with its large turn card, for the opened card (cause a of 20.11a), and takes the width again when the card is closed or left alone for T seconds; the radio plays on in its collapsed card |
| navigation on the left, at any size | opens anything at all: `full`, `left`, a second guidance (Android Auto) | navigation is on the left afterwards, at its container at the least; the opening is in the middle |
| the radio on the left (it says `on_full: fold`) | opens Climate (`full`, no priority) | the radio is folded and plays on; Climate at 910 (1280 with Nina small); the radio is back on the left when Climate is closed or the person goes Home |
| a film on the left | opens Climate (`full`) | the film stays; Climate in the middle, 455 (640) |
| a film on the left | asks for the radio | the film stays; the radio's card in the middle (the same priority: who was first stays) |

**What was seen in the trial is a fault against this and against 20.11c** (the radio stood on the left in navigation's place). To be found by the implementers: whether the build still had the rule from before 26 December (a second application replaced the first), or the radio's opening by a word to Nina did not go the way of a tip.

**What is checked by machine, in addition:** while navigation runs, after every opening and every step it is on the left at its container or wider, and it shows the large turn card there; for every pair of an occupant and an opening, with Nina open and small and the occupant at each of its sizes: the occupant of the same or a higher priority is on the left afterwards, at the size it had or one step down for cause (a), and never ended; it is folded in one case only, a `full` opening over an occupant that says `on_full: fold`, and then it plays on and is on the left again when the full view is closed; the product's list with `on_full: fold` on a priority-1 occupant is refused; the opening is shown in the middle; an occupant that gave way plays on and has not begun anew; a manifest without a priority never displaces anyone.

### 20.11e The layout's algebra: one decision for every case

**[owner, 26 December 2026]** "I need algebraic model for layout manager. There will be lots of corner cases, but we need something solid built on the principle of IVI experience." What follows is mine from that. It takes no rule away from 20.11a to 20.11d: it says them as one decision, so that a case nobody wrote down has an answer, and the answer can be computed and checked. Where it said more than a table above, or something else, that is listed at the end; the owner has taken those points from the model, and the tables are changed to match.

**The idea.** The layout is not a machine with a case for each pair of applications. It is a function: *what is shown = Φ(the facts)*. The facts are of two kinds: the person's wishes (what they opened, what they turned to last, what size they asked for) and the world's causes (a call, the car moving, where the attention is). An event changes facts; Φ remembers nothing. Three small orders do all the deciding:

| Order | Over what | Who wins |
|---|---|---|
| the **ladder** | the sizes of a window | the least that any living cause allows, never more than the person wants |
| the **seat** | the views that ask for the left window | the higher priority; among equals, who was there first |
| the **desk** | everything else that is open, and Home | what the person turned to last |

The seat is kept by rank and by being first, the desk by being last. That one difference is why navigation stays where it is and a card comes up where the person looks.

**1. What a plugin says of itself** (the product's list, 20.11b), five words and no more:

| Word | Values | Read where |
|---|---|---|
| `reach` | `left`: it asks for the left window. `full`: all that is free beside Nina. `card`: an answer of Nina's tool, which asks for nothing | the tip of 20.11c; `card` is no manifest's to say |
| `priority` | 1, 2, none | 20.11d |
| `folded` | `returns`, `stays` | 20.11a |
| `on_full` | `fold`, or nothing | 20.11c, 20.11d |
| `parked only` | yes, no | 20.11a, cause (b) |

**2. The facts.**

| Whose | Fact | Changed by |
|---|---|---|
| the person's | for each open view: its **claim** (when it was opened, or brought back after being put away), when it was last **turned to in the middle** (never, for a view that went to the left window at its opening), when the person last **asked for it** (its opening, its tab), and the size **wanted** of the left window while it has it (1 at its opening; 2 is the whole of what Nina leaves; 3 is the whole screen, Nina pushed small) | opening, its tab, a step |
| | **put away**: a `stays` view the person folded | the corner's button, a step smaller from 1; its tab ends it |
| | **not now**: on a `returns` view | the corner's button; ended by quiet, by a turn that cannot wait, by its tab |
| | Nina wanted open or small | a step on her, on her sign, on the middle |
| | when **Home** was last turned to | Home |
| | **busy**: the person's attention is in the middle | any touch or word there, Home's button, an opening that lies in the middle; not by what goes to the left window or is asked of it. Ended by T seconds of quiet, by a step larger on the left, by the cross on the card that is on top |
| the world's | a **call**; the car **parked** or not (not known is not parked); a turn that **cannot wait** | the platform, never a plugin's say (20.11b) |

**3. The decision Φ**, in the experience layer's own order, constraints before preferences (IVX-EXP Orchestration §5.1):

1. **The gate.** A view whose picture is forbidden just now (`parked only` and the car not parked), or that is put away, is nowhere on the screen and asks for nothing. It is not ended.
2. **The seat.** Of the open views with `reach: left` that passed the gate, the left window is held by the greatest in the order *(priority, then the earlier claim)*. With none, the left window is not there.
3. **The desk.** Every other open view that passed the gate lies in the middle together with Home. On top, and shown, is what was turned to there last, if it lies there now; **when it does not (it has the left window now, or its picture is forbidden), Home is on top, not the card under it.** The others are one tap away.
4. **The ladder.** `left = min(wanted of the holder, every living cause's bound)`:

| Cause | Lives while | Bound |
|---|---|---|
| (a) attention in the middle | the person is busy there: with a card, or with Home | 1 |
| a call | it lasts | 1 |
| (c) "not now" | the fact is there | 0 |
| (d) the holder's own `on_full: fold` | a `full` view is on top of the desk, and was turned to after the person last asked for the holder | 0 |

   `Nina = min(wanted, 0 if left is 3, else 1)`: being pushed is a cause, not her wish (20.11b).
5. **The rectangles.** `W = 1280 - 370 × Nina`; the left window is `min(left, 2) × W / 2` wide, the middle has the rest. This step is all the layout manager does (20.11a: "Experience decides, the layout manager only measures").

Cause (b) of 20.11a, the forbidden picture, is the gate and not a bound: that is what "the left is free for a tip" (20.11c) means.

**4. The events.** Each changes its own facts and nothing else.

| Event | Whose | What it changes |
|---|---|---|
| open(p): a touch, a dial, a word, Nina on the person's request, guidance begun by her tool (20.11d) | the person's | p's claim is now, wanted is 1; if it lies in the middle its turned-to is now and the person is busy there. For a view that is open already it is its tab. **Refused while p's picture is forbidden** (a film while the car moves): nothing is opened that could show nothing |
| tab(p) | the person's | asked for now; a card's turned-to is now and the person is busy there; a view that was put away claims anew, from now; on the holder, while it is not shown, it ends its "not now" and its fold for a full view (it comes back beside that view). Refused on a holder that is on the screen, and while p's picture is forbidden |
| Home, by its button or a touch of it in the middle | the person's | Home's turned-to is now (the button); busy. A touch needs a middle to touch |
| the cross on p; p's own end (the route is driven, the film is over) | the person's; the application's | p's facts are gone. If p was on top of the desk, Home is turned to now and the attention it had ends with it (20.11a, cause a: "it ends when that card is closed") |
| a step larger on the left window | the person's | wanted + 1. If attention held it under the wish: the hold ends and wanted becomes one more than was shown. The person is no longer busy in the middle (20.11a: "they have said where their attention is"). Refused when it would show nothing: at 3, during a call |
| a step smaller on the left window | the person's | wanted becomes one less than is shown; from 1 a `stays` view is put away; refused from 1 for priority 1 (no swipe takes navigation off) |
| the corner's button | the person's | `stays`: put away. `returns`: "not now" |
| a step on Nina, her sign, the middle | the person's | Nina's wish. Her sign while the left window has pushed her small: that window's wish becomes 2, and she is there. Made small by the person: a wish for the whole screen becomes 2, since nobody is left to push. Refused when it would show nothing |
| T seconds of quiet | the clock | busy ends; "not now" ends |
| a turn cannot wait | the occupant, by the product's right | "not now" ends |
| a call begins, ends; the car parks, moves | the world | that fact, and nothing else |

A person's opening has two effects beyond its own facts, and they are the only ones: **what it takes the seat from comes up on the desk** (its turned-to is now: the film goes on, the radio's card is seen), and **whom the person puts on the seat stays before a view whose picture is forbidden at that moment** (that one's claim counts from then, so when it comes back it finds the seat taken and lies on the desk).

**5. The hold.** The screen follows Φ whenever no finger is down; a forbidden picture and a call do not wait for the finger (20.11a, 3 and 4). A growth that no event of the person caused waits T after the person's last change of a size. The hold delays; it never decides.

**6. The laws.** They follow from the form of Φ, and each is checked by walking every state the model can reach (below).

| # | Law | Says, of 20.11a to d |
|---|---|---|
| 1 | The three widths make 1280, none is negative | one place gives out space |
| 2 | Φ is a function of the facts: the same facts give the same screen, and two events of the world in either order give the same | every source gives the same result |
| 3 | Only a person's event changes a wish: what is open, what is wanted, what was turned to | wanted changes only by the person |
| 4 | **Nothing of the world leaves a trace**: a call that begins and ends, the car that moves and parks again, give back exactly the state before | a difference ends when its last cause ends |
| 5 | An opening takes the seat only from a lower priority; no other opening changes who has it | 20.11d's one rule |
| 6 | What gave up the seat to an opening is on top of the desk | the film plays on, not ended |
| 7 | While any view of priority 1 is open, one of them has the seat, and the left window is 1 at least, but for the person's own "not now" | a running navigation is never off the screen |
| 8 | A forbidden picture is neither on the seat nor on top of the desk, whatever its priority | constraints before preferences |
| 9 | A step and its opposite show what was shown before | a swipe and its opposite return |
| 10 | **As if it had never been**: a view opened and closed again, and the attention gone, leaves the screen as it would be without it | nothing is taken for good |
| 11 | Φ ends nothing: only the cross, or the application's own end, removes a view | no opening removes a window |

**7. The owner's case, computed.** The radio is on the left; the person asks Nina for a route.

| Step | Facts | Seat | Desk, top | Ladder | Screen |
|---|---|---|---|---|---|
| before | radio open (claim 1) | radio | Home | 1 | radio 455, Home 455, Nina 370 |
| "take me to ..." | navigation open (claim 2), busy | navigation: priority 1 over 2 | the radio, which gave up the seat | 1 (wanted 1; attention allows 1) | navigation 455, the radio's card 455, Nina 370; the radio plays on |
| ten seconds of quiet | busy has ended | navigation | the radio | 1 (wanted 1) | the same |
| the route is driven | navigation's facts are gone | the radio: its claim never went | Home | 1 | radio 455, Home 455, Nina 370: as before the route |

The other way round, navigation first and then the radio: the seat is navigation's by priority, the radio is the last turned to and so on top of the desk, the ladder is 1: navigation 455, the radio's card 455. With navigation at 2 the attention brings it to 1, and it is 2 again when the person is quiet for T or closes the card.

**8. Where the model says more than the tables, or something else.** **Decided by the owner on 26 December 2026, through the coordinator: all three are taken from the model.** The sentences of 20.11a, 20.11c and 20.11d that said otherwise are changed to match, each with a mark that points here.

| # | The model, which holds now | What the tables said before | Why |
|---|---|---|---|
| 1 | A view that waited on the desk for the seat takes it when it is free; one that gave it up has it again when the other is gone | 20.11c: "nothing moves: a tip is read at the opening only" | laws 4 and 10: a difference the system made ends with its cause. It is also the experience layer's rule for a claim that lost: it waits and wins when it is the best (IVX-EXP Foundation §6.1) |
| 2 | The radio folded for a full view is back when that view is no longer on top (the person went Home), not only when it is closed | 20.11d: "when Climate is closed" | the fold's reason is the full view on the screen; a view under Home needs no room |
| 3 | A step smaller on navigation from 2 to 1 is a wish like any other and stays; "not now" is the corner's button alone | 20.11a (mine, 24 December): the step from 2 to 1 is a "not now" and comes back | law 9 for wishes too: otherwise navigation once made large cannot be made small to stay. The owner's words of that day speak of navigation *collapsed*, which is the fold |

**What the product showed (26 December 2026, ivx-plugin's build to this model, read by me).** The product differed in seven places. Five are taken into the model, because the product was right by 20.11a's own words or by the laws; two the product changes. The model's files and the walk are changed with it. **Five decisions are mine, as the model's author (1, 2, 3, the first line of 4, and 5; 7 is no decision). The two that change what is seen on the screen are the owner's [owner, 26 December 2026, through the coordinator]: a film in the middle folds to its small card on Home when the car moves and is back on top when parked (4, second line); navigation put away by its corner's button comes back at once for a turn that cannot wait (6).**

| # | The product | Decision | Why |
|---|---|---|---|
| 1 | A card that is closed, or that leaves the middle, leaves Home there, not the card under it | **the model takes it**, as part of step 3 of Φ and of the cross | a card nobody asked for just now does not come up by itself. Said in Φ and not as a change at the event, so that law 4 still holds: when the car parks again, the card that went to the left is back on top |
| 2 | A touch of Home holds a large left window beside it for T seconds | **the model takes it**: cause (a) is attention in the middle, Home included | 20.11a already says it of `returns`: "Home has not been touched for some seconds". With it, "busy" is no longer set by what goes to the left window |
| 3 | The tab of a radio folded for a full view brings it back beside that view | **the model takes it**: the fold lasts until the person asks for the holder | what the person asks for outranks what the plugin offered |
| 4 | While the car moves a film is not opened | **the model takes it**: refused, for its tab too | an opening that shows nothing and a film that appears at the next parking are both surprises. How the refusal is told is not the layout's |
| 4 | ... and a film that lies in the middle stays there and says why | **the product changes** **[owner, 26 December 2026]**: it is folded to its collapsed card on Home, as the one on the left is, and is back on top when the car is parked | one rule for a forbidden picture wherever it lies (law 8); 20.11a: "nothing is said on the screen about any of it". Its collapsed card may say in its own line that it waits |
| 5 | With Nina pushed small, her sign opens her; and made small by the person, a whole-screen wish becomes 2 | **the model takes both** | her sign is the person's word about her; and with her small, 3 and 2 are the same picture, so a step smaller from 3 showed nothing |
| 6 | Nothing says yet that a turn cannot wait | **the product changes** **[owner, 26 December 2026]**: "not now" ends at once, when navigation can say it | 20.11a: at once, when the occupant has something that cannot wait |
| 7 | While navigation is folded by its corner's button, an opening goes to the middle, and navigation is back after T | **no difference**: the model has it so (the seat stays navigation's during "not now") | "not now" is a bound on the holder, not a free seat; any sentence above that reads otherwise is to be read by this one |

One answer of the tables below changes with point 1: a film that was on the left, folded by the car, and found the radio on the left at parking lies on Home as its collapsed card; it was never turned to in the middle.

Rows the tables did not have, as the model gives them:

| Case | Result |
|---|---|
| Climate stands full, then the person asks for the radio | the radio 455 on the left, Climate 455: the last asked is not hidden by its own fold |
| a film on the left, the car moves, the person asks for the radio, the car parks | the radio keeps the left; the film is back on the desk, on top if it was the last turned to there |
| a film on the left and the radio waiting, the car moves and parks, nobody touched anything | the radio has the left while the car moves; parked, the film has it again (law 4) |
| the film put away by the person, the radio opened, the film's tab | the radio stays (it is first now); the film comes up in the middle |
| navigation and the radio; Climate opened; the route ends | the radio has the seat again and is folded at once for Climate, which stands full: as if the route had never been |

**9. How it is built and checked.** The experience rules (L8) compute steps 1 to 4 of Φ and are the only writer of what is shown; each fact has one writer (the person's by IVI Core from the one message of 20.11b, the world's by the platform). The layout manager is step 5. Beside this section stands a small reference of Φ and the events that can be run ([layout-model/layout_model.py](layout-model/layout_model.py), about 150 lines, no product code), with a walk over every state it can reach ([check_model.py](layout-model/check_model.py)): every pair of applications, and eight casts of three applications (navigation, Android Auto, the radio, a film, a `left` view without priority, Climate, an answer card), walked whole after the changes of part 8 of 26 December: 4,238,104 states, no law broken (the last mend below touches only casts with a film, and the one of those among the eight was walked again after it). Two casts, navigation with the radio and a film, and the radio with a film and Climate, were walked in part and stopped without a broken law; they are not walked whole. **The owner tried the layout and accepted it as it is (26 December 2026): "It's good as it is"; the next changes come from the feedback of professional testers.** The walks found faults three times and the model was mended each time: a step larger that ended the attention's hold jumped two sizes; a card that leaves the middle, said as a change at the event, left the wrong card on top after the car parked again (law 4); and a navigation opened and closed while a film waited for parking left the film behind the radio for good (law 10), so the rule that the person's choice stays before a forbidden picture now moves only views of the opening's own priority, in the order they had. That is what the walk is for. The cases of 20.11c and 20.11d are rows of that check and all agree with the model. A test of the product asks the reference for the expected screen of any sequence of events, in place of a table that someone must keep.

**What the model does not say:** what Home shows and how it scrolls; the sound (20.11a, 7); what a view draws at a size; a guidance nobody asked for, which is the owner's question still.

### 20.12 Shown when

1. Two plugins on Home in the emulator's guest; each expanded by its top bar button, by a tap and by the left key; the top bar marks both.
2. One expanded, then the other: two glyphs on Nina's picture; a glyph, the right keys and the top bar each switch between them; close removes one and the other comes back.
3. "Nina, play some jazz" while the weather is up: the radio's card comes up and the weather is docked to a glyph; unused for 90 s, Home shows; the radio's glyph stays while it plays and goes when it is stopped; the weather's glyph goes ten minutes after it was last up.
4. A card the person opened and does not use goes back to Home after 180 s; a touch or an encoder on it starts the time anew.
5. A request of IVI Core made against an old revision is refused with the record as it is; a claim with an older number is ignored; a late answer of IVI Core changes nothing (the tests the reference implementation has today, extended).
6. Nina stopped: the cards open by hand, the top bar shows the stack, nothing opens by itself. Shown with a test plugin that has an unasked event (the counter with a timer that rings): with her running its card comes, with her stopped it does not.
7. A plugin installed while the System UI runs, by the car's installer into its own folder: its button, its card on Home, its settings card. The weather is the first plugin with a settings presentation (the person's yes).
8. On the host, with the counter under five names: a fifth card pushes out the one in front longest ago.
9. While a call has the screen (the rig's audio stand-in), a claim is docked.
10. With the driving context's stand-in at moving or not known, text cannot be typed in settings; at parked it can.

The cases themselves, each with its control, are claudia's (s-1b002603 `steps/step2-cases.md`). Line 3 is two things there, and rightly: the screen with her tool called as her voice calls it, and her real model's choice as a count of its own.
