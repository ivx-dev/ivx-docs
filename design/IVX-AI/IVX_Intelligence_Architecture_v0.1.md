# IVX — Intelligence Architecture

| Document control | Value |
|---|---|
| Identifier | IVX-AI-001 |
| Version | 0.1 |
| Status | Preliminary design; Nina integration contract proposed for review |
| Parent | [IVX-SW-001 v0.4](../IVX-SW/IVX_Software_Stack_v0.4.md) §§1–2, 5, 7–10; IVX-SYS-001 v0.6 |
| Related | [IVX-HMI-001 v0.2](../IVX-HMI/IVX_HMI_Architecture_v0.2.md), [IVX-AUD-001 v0.1](../IVX-AUD/IVX_Audio_Architecture_v0.1.md), [IVX-VEH-001 v0.1](../IVX-VEH/IVX_Vehicle_Integration_v0.1.md), IVX-CON, IVX-PLT |
| Intended implementation boundary | `ivx-experience` for L8 coordination/adapters, Nina's own repositories for agent internals; `ivx-hmi` for rendering |
| Targets | Q6A product prototype; Pi 4 development/validation |

## 1. Purpose, product identity and non-goals

IVX is built around a **persistent, voice-first, multimodal agentic experience**. Nina is not a chatbot attached to an application; conversation, tasks, personal context and continuity are first-class. At the same time, IVX is not dependent on Nina for essential native infotainment: music, radio, calling, navigation shell, volume and physical input must remain available when the agent fails.

The agent's internal semantic core, **Metis** rules, **Pi agentic framework core loop**, memory and orchestration are Nina's implementation details. IVX integrates Nina as an **independent black-box runtime** through a versioned external contract. The Pi core loop can help discern/choose actions; IVX does not claim that every request follows one deterministic Metis-only path. Nina may evolve without forcing IVX to adopt her internal execution topology.

L6 intelligence and L8 experience are separate. L6 interprets, remembers, reasons and requests. L8 decides interaction activity, attention and permitted presentation independently of Nina. L7 HMI implements native QML cards, hosts Nina's native persona view and provides independent on-demand web content. L5/L3 domain services retain final authority over calls, audio, navigation and vehicle actions. This document does not specify a new Nina reasoning engine, inference model or conversational framework.

## 2. Foundational principles

| ID | Requirement |
|---|---|
| AI-P01 | Nina SHALL be the primary intelligent interface, with native controls remaining viable independently. |
| AI-P02 | Preserve continuity across voice, touch, rotary and application changes using semantic identifiers and confirmed state. |
| AI-P03 | Treat Nina as a separately deployed and evolvable runtime; minimize invasive refactoring. |
| AI-P04 | Nina intent/admission SHALL never substitute for service authorization or actual execution evidence. |
| AI-P05 | Observation, action request, receipt and confirmed effect SHALL be distinct. |
| AI-P06 | L8 Experience policy SHALL function when L6 Nina is stopped or degraded. |
| AI-P07 | Agentic presentation SHALL be a constrained semantic request, not executable QML/HTML or a raw system command. |
| AI-P08 | Privacy, user/vehicle identity, consent, retention, deletion and local/cloud boundaries SHALL be explicit. |
| AI-P09 | Microphone access, playback focus and FSTTM floor SHALL remain separately authorized resources. |
| AI-P10 | Restored tasks SHALL be revalidated and SHALL NOT replay previously dispatched actions blindly. |
| AI-P11 | Unsupported/unavailable services SHALL produce honest, recoverable outcomes, never fabricated success. |
| AI-P12 | Nina persona presence SHALL be independently user-minimizable without stopping the agent. |
| AI-P13 | Nina-originated physical control requests SHALL be temporary, revocable and subject to context binding policy. |
| AI-P14 | No assistant may command raw vehicle buses or safety-critical actuation through IVX. |
| AI-P15 | Context freshness and provenance SHALL be retained when moving through semantic abstractions. |
| AI-P16 | Agent-driven proactive behavior SHALL be bounded by user intent, distraction policy and capability grants. |

## 3. Layer ownership and diagram

```mermaid
flowchart TB
  USER[User: voice / touch / rotary] --> HMI[L7 HMI: QML / persona view / content WebView / input]
  USER --> VOICE[Nina voice adapter]
  VOICE --> NINA[L6 Nina runtime: semantic core / Metis / Pi loop / memory / FSTTM]
  NINA --> BRIDGE[Nina–IVX typed integration adapter]
  BRIDGE --> EXP[L8 Experience: activities / attention / CBM]
  EXP --> HMI
  BRIDGE --> DOM[L5 domain service APIs]
  HMI --> DOM
  DOM --> RESULT[Authoritative state / result]
  RESULT --> BRIDGE
  RESULT --> HMI
  VEH[L3 authorized vehicle observations] --> BRIDGE
  AUDIO[L5 audio focus / capture service] <--> VOICE
```

The diagram is logical; voice can enter through Nina while touch/rotary selections enter through L7. Neither must traverse a particular runtime language or process. The adapter may share a process with existing integration code if the ownership and failure model remains clear. Do **not** put a second agent inside Experience Orchestration.

| Owner | Owns | Does not own |
|---|---|---|
| Nina / L6 | Conversation, interpretation, semantic world, user memory, tasks, FSTTM floor, internal Metis/Pi reasoning | UI compositor, audio focus, actual phone/vehicle authorization |
| IVX Experience / L8 | Activity continuity, attention policy, presentation eligibility, contextual input binding and temporary grants | General-purpose agent reasoning, L5 domain business logic |
| IVX HMI / L7 | Persona panel hosting Nina's native view, native QML cards, content WebView, selection events, input and layout enforcement | Arbitrary execution of card-supplied commands |
| Audio / L5 | Playback focus, microphone capture, device routing and confirmed graph policy | Conversational reasoning or floor |
| Infotainment / L5 | Calls, media, navigation, settings and service-state authorization | Nina's memory |
| Vehicle / L3 | Authorized telemetry and a deny-by-default operation gateway | Direct agent access to FlexRay |
| Platform / L2/L1 | Process supervision, package updates, security and IPC | Duplicate agent/restart owner |

## 4. Nina external integration contract

The API must be **semantic, typed, authenticated and versioned**. Proposed interfaces (names illustrative) are:

| Interface | Direction and function |
|---|---|
| `NinaHealth` | Nina → IVX: readiness, degraded/offline, conversation capabilities, session revision |
| `NinaContext` | IVX → Nina: scoped observations and service snapshots with provenance and expiry |
| `CapabilityCatalog` | Services → Nina: permitted operation names, resource targets, argument schemas and scope |
| `ActionRequest` | Nina → authoritative service: named operation with typed parameters, request ID, deadline and expected revision |
| `ActionOutcome` | Service → Nina: denied, admitted, dispatched, accepted/acknowledged, confirmed, unconfirmed, canceled and timed-out with evidence |
| `PresentationRequest` | Nina → L8/L7: semantic card/web/presence request with policy attributes |
| `InteractionResult` | L7 → Nina: user selection/confirm/cancel/expand; modality-independent meaning |
| `TaskLifecycle` | Nina ↔ IVX: task ID, progress, expiry, suspension and revalidation on restart |
| `PersonaState` | Nina → persona host: visible expression/state without implying microphone grants |
| `ConversationAudio` | Nina ↔ IVX-AUD: distinct capture, playback focus and cancel/revoke events |

Follow [API §6](../IVX-API/) for recovery. Reserve outcome capacity before dispatch or return busy. Retain the scoped request ID and outcome through request validity plus the negotiated reconciliation window. After uncertainty, look up the outcome and refresh dependent state independently. A missing or evicted record never authorizes replay. Preserve the terminal outcome even when a later observation changes the display.

Transport is deliberately open: existing Nina IPC, Perotheia message interfaces or a local adapter may be reused after inspection. Avoid a new protocol façade if the actual ports already satisfy the contract. Authenticate the caller from the transport, not from caller-written JSON. Use explicit schema/version negotiation and unknown-message behavior. Retries are allowed only for read-only/idempotent operations or a service-proven deduplicated request ID.

### 4.0 What Nina's cabin world reads, and what IVX does not give yet (22 December 2026)

Nina's rules for the cabin and for how she asks while driving read a world of three port sets, each a contract with no command in it (nina-narratives `interfaces/car/`: `car_state`, `car_signals`, `car_cabin`; merged since, with more contracts beside them, 2 January 2027). Every reading has a named unknown or is withdrawn, and unknown always concludes less. The table is what those ports need from IVX and what she does until it exists; it is the input to the next contract profile (IVX-API-001 v0.3) for the vehicle and the audio slices.

| Needed from IVX | Owner | Until it exists |
|---|---|---|
| The car's state, readable at start and after a reconnect | Platform State Management (merged in Theia; not yet in the image), set by the vehicle observer of IVX-VEH (open) | `state_unknown`: she starts nothing of her own and asks by voice only |
| The vehicle projection's fields: logical signal, the area or position it covers, value and unit, kind (observed, never a target), quality, validity on the receiver's clock, vehicle session, provenance (live or simulated) | IVX-VEH | Every level is unsensed and every seat not known |
| What a reading may be used for: to reason on, to say | IVX-VEH with IVX-SEC | An adapter tells a reading that may not be disclosed as unknown |
| Seat occupancy per position, as an observation | IVX-VEH (candidate in §4.2) | Nobody is present to her rules: nothing is concluded for any seat |
| Readbacks for what the vehicle keeps: that it is there and which way it can still move; by zone where the car has zones | IVX-VEH | No referral about the air; a request is answered that she cannot help with it here |
| The audio service's own state: what plays in which area, at what level | IVX-AUD | She has no idea of her own of "quieter"; a request is still answered |
| The seat a spoken turn came from | IVX-AUD (capture) | She asks whose place is meant |
| The capability catalog as a contract: whether she may use a thing in this context now | IVX-AI with IVX-SEC and L8 | Nothing is concluded about any thing |
| A change of vehicle session or profile, told | IVX-PLT and IVX-VEH | Every reconnect is treated as a change: stays and wishes are lost |
| A place for her outcomes: L8's decision for a card she proposes, the note to the owner's seat | IVX-EXP | She says it if speech is granted, otherwise it is logged and dropped; nothing is dispatched in any case |
| Her speech's level and a speaker's direction for her view | IVX-AUD, over `panel.v1` | The view runs without them and says so in its log |
| Configuration that changes at run time (the seat table, the thresholds) | Platform persistency | A change is not seen until restart; with no configuration every seat is a guest's |
| Where a lost provider of a port set is recorded | Platform health | The port set reads unknown and her own log says so |

Not asked for, on purpose: speed and gear (the car's state has its own authority), and any write.

### 4.0.1 Her rules speak of her ontology, and the car comes in through ports (2 January 2027)

Nina stays a black box for IVX. This section is for those who write a plugin or a signal's table, because it says where a concrete thing may be named. The rule,
its measure and what is still owed are in nina-narratives [`ontology/GENERALITY.md`](https://github.com/nina-ai-dev/nina-narratives/blob/main/ontology/GENERALITY.md).

**A rule of hers names only what her ontology has:** classes, deeds, qualities, levels, places, roles. No rule names a plugin, a signal, a fault's code or a maker. What is
concrete comes in by one of three ports:

| Port | What comes in | Who writes it |
|---|---|---|
| The dictionaries | a word from outside becomes a class of hers | her vocabulary, and a plugin's `port.llp` |
| A plugin's skills | its tools become deeds on classes, its reports and sensors become readings she knows | the plugin's `port.llp` |
| Her semantic world | a signal becomes a level, a state or something going on, at a place | a table under nina-narratives `ontology/fields/`, never code of its own |

So a new plugin or a new signal brings rows, and no rule. [`ontology/generality.py`](https://github.com/nina-ai-dev/nina-narratives/blob/main/ontology/generality.py) checks it in nina-narratives' own checks: a unit with a vocabulary of its own, or an
input that nothing tells and that is not in the ledger, fails.

**What is still owed:** one unit still has words of its own, the ten manoeuvres of driving. And more than half of what the car's rules read is told by nothing yet: of 76 inputs, 34 are told (GENERALITY.md, 2 January 2027). A rule whose inputs nothing tells passes its scenes and does not work in a car.

**One gate for warnings.** Whatever warns in the car, a fault, a door, a hazard, goes through one unit, [`policy/concern`](https://github.com/nina-ai-dev/nina-narratives/blob/main/ontology/policy/concern/concern.llp) ([`cdb5305`](https://github.com/nina-ai-dev/nina-narratives/commit/cdb5305)). It decides that a warning is said once, when it
may be said, and again only when it is worse or is back after it was gone. A source says what it is about, how bad it is and when a first word is right; the words stay the source's.
How she calls a driver who is falling asleep is not one of these warnings.

**Routines by rules.** A routine is a list of steps that a person approved. Which steps it may carry out with nobody asked, and what it may read out, are rows over her classes in `policy/unwatched` ([`4e71662`](https://github.com/nina-ai-dev/nina-narratives/commit/4e71662)), not a
list in her program; what no row names is refused.

### 4.1 Proposed action request and outcome

```json
{
  "requestId": "conversation-17/action-3",
  "conversationId": "conversation-17",
  "capability": "media.adjustVolume",
  "target": "foreground-media",
  "arguments": {"relativeSteps": -1},
  "expectedStateRevision": 29,
  "deadlineMonotonicNs": 9000000000
}
```

The service, not Nina, resolves actual resource ownership, mode, permissions, bounds and current revision. An admitted request is not a confirmed change. The service publishes `CONFIRMED` only from backend-correlated state. A timeout or crash yields `UNCONFIRMED` if no proof exists; do not replay automatically.

### 4.2 Structured presentation request

```json
{
  "schemaVersion": 1,
  "requestId": "presentation-8",
  "source": "nina",
  "kind": "choice",
  "activityId": "find-dinner",
  "title": "Choose a destination",
  "options": [
    {"id": "choice-a", "label": "Restaurant A"},
    {"id": "choice-b", "label": "Restaurant B"}
  ],
  "expiry": "activity-end",
  "actions": ["select", "cancel"]
}
```

The HMI chooses a native QML component and renders *data*, not arbitrary model-supplied code. Action identifiers are validated against a registered activity and current session. A visually selected option is not a permission grant for navigation, calling, purchasing or vehicle operation. On stale revision, dismissal or profile switch, reject the action. External URLs are constrained to the on-demand content WebView with navigation/security rules.

## 5. Persistent experience and state model

Distinguish four categories:

| State | Owner and persistence |
|---|---|
| Nina personal memory | L6; only under explicit profile/retention policy |
| Task and conversation intent | Nina; replay-safe journal or existing Nina mechanisms to be inspected |
| Activity, presentation and dial binding | L8; transient, reconstructed from current context; never restore stale grants |
| Authoritative service state | L5/L3; queried/subscribed and revalidated after recovery |

“Persistent” does not mean always recording or always opening the microphone. Nina presence may remain visible as a minimized indicator while agent runtime continues. When resuming an incomplete task, ask/reconfirm where needed, inspect current service state and user/profile ownership, and never assume previously authorized actions remain authorized.

### 5.1 Example: navigation task resumed after a vehicle restart

User requests navigation to a destination and Nina saves a permitted task reference. After restart, L8 shows native navigation independently. Nina may propose “Continue navigation?” using a QML card, after checking profile, navigation session and destination validity. A stale card or old voice confirmation must not automatically start an unrelated route.

### 5.2 Example: volume adjustment and manual correction

User says “a little quieter”. Nina emits one typed relative operation against the currently selected media and its expected revision. The media/audio service validates, applies, and returns confirmed gain. The user turns the physical dial while Nina is speaking. The new authoritative service revision wins; Nina updates the dialogue and must not overwrite the manual change with an earlier guessed value. Manual pause likewise remains authoritative.

### 5.3 Example: vehicle observation and comfort request

Nina receives a fresh grant-scoped cabin temperature reading, associated only with the vehicle context. This is measured state, not HVAC authorization. User says “I'm cold”; Nina may infer a desired comfort change, but the real vehicle capability gateway is read-only. It must return unavailable with zero vehicle dispatch. Simulation can demonstrate an adjustment, clearly tagged as simulated.

### 5.4 Example: multimodal option selection

Nina requests a list of destinations. HMI renders QML cards and may temporarily assign the right rotary dial to selection. Voice, touch and rotation yield a common semantic `choiceId`; L8 controls the binding lifetime, HMI validates binding revision, and Nina receives the selected item. An action still requires domain authorization. Minimized persona does not change this flow.

## 6. Persona, native cards and content WebView

The accepted [HMI v0.2](../IVX-HMI/IVX_HMI_Architecture_v0.2.md) uses:

1. **Nina persona view**: Nina's native Qt Quick view (nina-kiosk `qt/`), a client of her core over typed gRPC `panel.v1` that only presents. It is persistently available and independently minimizable, and it keeps running while hidden. Corrected 2026-12-21 from the earlier WebView reuse (AI-ADR-017).
2. **Native Qt/QML cards**: choices, confirmations, expanding details, navigation/task progress and most agent-facing interaction, governed by L8.
3. **Primary-panel content WebView**: separate on-demand web resources; isolate untrusted content from Nina's interfaces.

Nina sends semantic presentation intent. L8 determines whether, when and where to show it. L7 renders and returns typed interaction results. Web content never receives broad privileged JS access to Nina or vehicle APIs. Persona visual availability does not prove listening; actual microphone indicators must derive from IVX-AUD capture state. If the persona view crashes or loses `panel.v1`, show degraded presence while keeping runtime and native UI operational.

Initial Nina refactor investigation: decouple the persona view from agent runtime lifecycle (her Qt view already starts or attaches to her core over `panel.v1`), support host resize/minimize/restore, expose semantic presentation and selection events, integrate capability discovery and correlated outcomes. Avoid redesigning semantic core/Metis/Pi for automotive use unless a concrete contract gap is identified.

## 7. Experience Orchestration and Context Binding Manager

L8 is the deterministic, **Nina-independent** experience service. It owns active activity, layout permission, interruption policy, temporary presentation and physical input bindings. L8 is not an alternate task-reasoning engine; it does not interpret speech. The proposed Context Binding Manager (CBM) selects semantic operations for left/right ESP32 controls based on current foreground activity, explicit user selection and eligible Nina tasks. HMI and peripheral service enforce physical identity, event sequence and feedback.

Binding changes must be visible, stable during an active gesture and revised atomically. A background agent cannot silently seize a dial. A Nina-requested temporary binding has an explicit task, expiry, ownership and fallback. Clear it on task completion, cancellation, Nina death, vehicle/profile switch or policy invalidation. The native fallback is selected through current HMI state, not an old serialized binding.

L8 may use driving context from valid vehicle observations; unknown or stale motion/gear data must use a conservative presentation branch, not assume parked. Attention rules cannot grant domain or capture authority.

## 8. Voice, focus, conversational floor and capture

Three independent resources:

- Nina/FSTTM: who speaks or listens conversationally.
- IVX-AUD: playback focus, ducking, routing and microphone capture.
- IVX-HMI/L8: visible panel, card and input attention.

Wake detection may operate only under privacy and audio capture policy. For the demo deployment the owner's decision of 22 December 2026 is that Nina's wake spotting and listening run in the cloud as nina-car has them (her FSTTM and speech recognition decide when she is addressed), that she may pick up words not meant for her around a wake, and that this is acceptable; a production deployment uses a paid live service whose terms keep the sound private. The capture is still IVX-AUD's to grant, and its record says what it is granted for. FSTTM floor does not confer microphone access. ASR, TTS, barge-in and follow-up are coordinated through IVX-AUD's leases and confirmed events. On the first credible ring AUD revokes active and pending conversational capture for Nina and the projected assistant and fences late grants. Exclusive call capture requires confirmed answer and verified backend release. After decline, missed call or hang-up each assistant needs fresh user activation and new authorization. Passive wake follows separate privacy and capture policy. Nina TTS can resume only when focus, user intent and presentation policy still allow. Manual pause is authoritative. Avoid competing capture between Nina, phone assistant and call. Preserve AEC playback reference and do not claim acoustic performance until tested.

## 9. Capability and service policy

Capabilities must declare versioned name, argument schema, object/zone, permissions, preconditions, interaction cost, result and expiry. Examples of native permitted operations: select media source, tune radio, set volume, answer/reject/hang up an authorized call, start navigation with validated destination, adjust application settings. Bluetooth contacts and messages require profile-specific permissions; CarPlay/Android Auto are distinct receiver-backed experiences, not free-form phone mirroring. Projection assistant control is governed by receiver-supported capabilities.

Vehicle operations are a different trust domain: live integration begins read-only. No capability permits raw VSS mutation or FlexRay commands. A typed simulated comfort operation is not a real vehicle authority. Services recheck the *current* permission and state before any effect. Tool responses are data, not privileged instructions; untrusted text cannot inject new capabilities or change audio policy.

### 9.1 User confirmation and autonomy

Proposed confirmation categories for design review: informational read; reversible local low-impact action; sensitive personal-data action; external communication or cost; vehicle actuation (currently unavailable). The assistant may suggest and prepare steps, but cannot infer a blanket grant from conversational friendliness or an existing card. Bound proactive activity by per-task permission, rate limits, privacy and interruption cost. A future autonomous action policy requires explicit owner approval, not free-form LLM discretion.

## 10. Identity, memory, privacy and offline modes

Separate vehicle identity, occupant/user profile, Nina account/persona, paired phone and service identity. Do not assume the driver is the only person speaking. Scope permissions and saved facts to a profile and, where relevant, vehicle. Profile switch revokes observations, ephemeral grants, cards, mic sessions and pending confirmations, then loads only authorized persistent context.

**Who is speaking, by seat (owner's decision of 24 December 2026).** "The driver is owner, the right side passenger is visitor, the back rear side are guests. So we have rather directed mic in the head unit. We always know that it's driver or right side passenger, and if not, it's a guest. Even fallback if it's not fully defined, it's right passenger or rear passenger."

| Where the turn is heard from | The role it carries to her Director |
|---|---|
| The driver's seat | owner |
| The right seat (the front passenger's) | member |
| The rear | guest |
| Not determined | guest: never the owner |

The owner's last word on it, the same day, after two readings of "visitor": "owner, member, guest == driver, right seat, rear/undetermined". The three roles are those of her table as shipped, as in Nina Live.

The direction comes from the head unit's directional microphone through the audio service (IVX-AUD), which states it with each captured turn; nothing else decides it and her model does not guess it. Her core takes it as the seat a turn came from and gives the seat's role to every deed and every yes of that turn. Her model is told which seat spoke, so that "warmer" with no zone named is the speaker's own zone. Nothing new of rules comes with this: the three roles and what each may ask are her Director's, as in Nina Live. Until this is wired, every turn is the owner's (the state on 24 December); in the emulator, which has no such microphone, a stand-in says the seat and says the driver's unless it is told otherwise. A touch on the screen is not covered by this and stays the owner's.

**One account in the car (owner's decision of 24 December 2026).** Asked whose account a shared car carries for calendar and tasks: "its logged account. Multi-account is future work, we will not do it." The car has the one account that is logged in in Nina's settings; the calendar, the tasks and the agenda show that account's, whoever sits in the car. Nothing is built for several accounts or for switching by seat.

Proposed policy inventory: microphone capture indicator and consent; local versus cloud ASR/LLM/TTS options; logging/transcription opt-in; memory categories and retention; deletion/export; connected phone contacts/messages scopes; location history; diagnostics without raw conversation; encryption at rest/in transit; account logout; offline behavior. Specific defaults, retention durations and actual Nina storage mechanics require a separate privacy decision and source inspection. Do not claim cloud-free operation or persistence without evidence.

Offline capabilities are independently classified: on-device Nina features supported by actual compute/software, network-backed features unavailable, native radio/media and relevant local navigation remain independent. Pi 4 may use CPU or permitted remote inference; Q6A accelerator access is unverified. When Nina is down, L8 and native controls work; a visible persona may display unavailable but cannot pretend to listen.

## 11. Failure, restart, update and recovery

| Failure | Required behavior |
|---|---|
| Nina runtime crash | L8 keeps policy and native apps; revoke temporary bindings, cards and audio grants |
| Persona view crash | Agent and QML functionality survive; restart the view and rebuild its `panel.v1` session |
| L8 crash | HMI enforces conservative native layout/binding fallback; no stale grants |
| Audio capture failure | Revoke/indicate unavailable; never claim active listening |
| Network loss | Mark remote tasks unavailable; preserve eligible local services |
| KUKSA source loss | Invalidate Nina vehicle observations; no fabricated state |
| Profile change | Clear transient authority and isolate memory/context |
| Task action times out | Unconfirmed outcome, no blind replay |
| Theia update or restart | Quiesce, revoke transient grants, migrate only compatible persisted data and revalidate after boot |
| Projection disconnect | Remove associated session and capture claims; preserve native interaction |

Assign exactly one supervisor to each process in IVX-PLT, with Perotheia owning deployed package lifecycle. Update signing, activation, schema migration and recovery are specified in Software Stack §3.1, not reimplemented in Nina.

## 12. Implementation decomposition

Suggested project ownership: Nina's existing repositories implement agent internals; `ivx-experience` implements L8 orchestration and the Nina adapter contract (subject to repo planning); `ivx-hmi` owns the persona component's supervision and placement (`ivx.persona/1`) and the card plugins, while Nina's own view (nina-kiosk `qt/`, `nina-car`) renders her persona; `ivx-vehicle`, `ivx-audio` and native service repos own authoritative domain capabilities. Do not put an IVX-specific fork of Nina inside the HMI.

| WP | Deliverable | Acceptance evidence |
|---|---|---|
| AI-WP01 | Pin and inspect Nina interfaces | Actual Nina/Metis/Pi/deed/port lifecycles; inventory reuse vs required changes |
| AI-WP02 | External Nina–IVX contract | Typed schemas, authenticated identity, compatibility and cancellation |
| AI-WP03 | Capability registry and service adapter | Denied, unavailable, stale revision, idempotency tests |
| AI-WP04 | Semantic presentation and results | Schema validation; common voice/touch/rotary choice |
| AI-WP05 | Persona component integration | Native view `nina-car` in its own window under `ivx.persona/1`; independent minimize/crash/restart; no cards over her face |
| AI-WP06 | L8 Experience Orchestrator | Nina-offline, attention, activity and conservative fallback |
| AI-WP07 | Context Binding Manager | Temporary bindings, revocation, reconnect and gesture stability |
| AI-WP08 | Audio/FSTTM integration | Capture preemption, TTS cancellation, manual pause tests |
| AI-WP09 | Scoped vehicle context | Measured vs target, freshness, cross-vehicle isolation |
| AI-WP10 | Persistent task and profile contract | Resume/revalidation, profile switching, privacy/deletion test plan |
| AI-WP11 | Offline/local/cloud capability reporting | Target-specific availability with no false promises |
| AI-WP12 | System failure and update integration | Nina crash, L8 crash, persona view or WebView crash, service timeout, OTA |

## 13. Acceptance scenarios

All tests are **planned**; none are claimed complete.

| ID | Scenario | Expected behavior |
|---|---|---|
| AI-T01 | Nina unavailable | Native media/phone/radio/HMI and L8 continue |
| AI-T02 | User minimizes persona | Conversation/task state continues |
| AI-T03 | Persona view crashes | Nina runtime and native QML survive |
| AI-T04 | Choice card selected by voice/touch/rotary | Same semantic result; service authority unchanged |
| AI-T05 | Card expires or session changes | Action rejected |
| AI-T06 | Nina action denied | Explicit denial, no false success |
| AI-T07 | Backend receipt without effect | UNCONFIRMED until correlated state |
| AI-T08 | Manual media adjustment races with Nina | Current authoritative revision wins |
| AI-T09 | Task resumes after restart | Revalidate; no duplicate external operation |
| AI-T10 | User/profile switch | No memory, vehicle or contact leakage |
| AI-T11 | Live vehicle comfort write request | Denied; zero outbound writes |
| AI-T12 | Vehicle reading expires | Nina withdraws or marks unavailable |
| AI-T13 | Unknown driving state | Conservative presentation policy |
| AI-T14 | Ring with active or pending capture by either assistant | Both fenced immediately. FSTTM cannot regrant. Call waits for answer and verified release. |
| AI-T15 | Call ends, is missed or rejected | Both assistants require fresh activation and authorization |
| AI-T16 | Nina speech interrupted by guidance | Re-evaluate current focus and user intent |
| AI-T17 | User manually pauses music | Automatic resume does not override pause |
| AI-T18 | Nina crash during temporary rotary binding | Binding revoked and native fallback |
| AI-T19 | Experience crash | Safe default activity and input mapping |
| AI-T20 | Network unavailable | Honest offline capability status |
| AI-T21 | Q6A/Pi 4 differing inference availability | Same capability contract, different results |
| AI-T22 | Untrusted web/model text suggests operation | No capability injection |
| AI-T23 | Invalid/cross-profile presentation result | Rejected |
| AI-T24 | Agent/adapter update changes internal reasoning | External contract remains backward-compatible or explicitly negotiated |
| AI-T25 | Privacy mute | No capture even if Nina requests listening |
| AI-T26 | Both projection assistant and Nina request capture | Single authorized capture owner |
| AI-T27 | Timeout, reconnect and lookup after eviction | Refresh state without reissuing the action or treating later state as the historical outcome |
| AI-T28 | Theia package migration changes stored task schema | Compatible recovery or explicit blocked state |

## 14. Architecture decisions

| ADR | Decision | Status |
|---|---|---|
| AI-ADR-001 | Nina is the primary agentic intelligence subsystem | Agreed |
| AI-ADR-002 | Nina is integrated as a black box, with Metis and Pi loop internal | Agreed |
| AI-ADR-003 | L8 Experience is Nina-independent | Agreed |
| AI-ADR-004 | Native service authorization independent of intelligence | Agreed |
| AI-ADR-005 | Semantic presentation → native QML cards | Agreed direction |
| AI-ADR-006 | Existing Nina persona in a minimizable WebView | Superseded by AI-ADR-017 (2026-12-21) |
| AI-ADR-007 | Primary panel also supports separate on-demand WebView | Agreed |
| AI-ADR-008 | Audio focus, mic capture and conversational floor distinct | Agreed |
| AI-ADR-009 | Agent temporary dial bindings require CBM policy | Agreed direction |
| AI-ADR-010 | Scoped vehicle observations; live vehicle read-only | Agreed |
| AI-ADR-011 | Persistent context restored only after revalidation | Proposed detailed contract |
| AI-ADR-012 | Typed capability and outcome contracts | Proposed detailed contract |
| AI-ADR-013 | Privacy/retention/local-cloud policy explicitly required | Proposed detailed contract |
| AI-ADR-014 | No arbitrary executable cards or web bridge privileges | Agreed direction |
| AI-ADR-015 | Perotheia package lifecycle separate from Nina | Agreed |
| AI-ADR-016 | No dedicated automotive fork of Nina by default | Proposed implementation strategy |
| AI-ADR-017 | Minimizable Nina persona rendered by her native Qt Quick view over typed gRPC `panel.v1` (HMI-ADR-030) | Agreed (2026-12-21) |

## 15. Open items and traceability

Open: exact pinned Nina runtime/API/port revision, Pi core-loop integration and event semantics, Metis/deed admission evidence, current persistence journal, concrete IPC and its peer authentication, memory retention/local-cloud policy, offline inference capability, per-profile binding, microphone indicators, session recovery and service-specific idempotency. These require inspection of Nina and existing platform code before implementing or freezing schemas.

**Software Stack anchors:** [SW §2](../IVX-SW/IVX_Software_Stack_v0.4.md) distinguishes L6 Nina, L8 Experience, L7 HMI and L5/L3 domain services; §5 requires native fallback, common semantic operations and privacy design; §7 distinguishes audio focus and FSTTM; §8 is vehicle read-only; §9 assigns AI integration; §10/T5 is assistant acceptance. [HMI v0.2](../IVX-HMI/IVX_HMI_Architecture_v0.2.md) settles the native persona view, native cards, one content WebView and dynamic rotary binding. [AUD v0.1](../IVX-AUD/IVX_Audio_Architecture_v0.1.md) governs capture/audio focus rather than AI.

**Status of research:** No pinned Nina/Pi source audit or execution test was conducted for this document. The [IVX-PLT research PR](https://github.com/ivx-dev/ivx-docs/pull/2) explores an illustrative Nina/Metis/Perotheia bridge but remains a draft review, not a production binding contract.

**Amendment · 2 January 2027:** §4.0.1, her rules and the ports, the gate for warnings, routines.

**Revision 0.1:** Establishes the external intelligence/experience boundaries, practical interface contracts and validation decomposition without mandating Nina internals or claiming existing implementations.
