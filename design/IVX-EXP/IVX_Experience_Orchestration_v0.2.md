# IVX — Experience Orchestration Architecture

| Document control | Value |
|---|---|
| Identifier | **IVX-EXP-001** |
| Version | **0.2 — 20 December 2026** |
| Status | **Consolidated proposal for design review**; founded on accepted IVX-HMI principles; detailed policies and IPC unvalidated |
| Parent | [IVX-SYS-001 v0.6](../../system/IVX-SYS-001/) and [IVX-SW-001 v0.4](../IVX-SW/IVX_Software_Stack_v0.4.md) |
| Related | [HMI v0.2](../IVX-HMI/IVX_HMI_Architecture_v0.2.md), [AI v0.1](../IVX-AI/IVX_Intelligence_Architecture_v0.1.md), [AUD v0.1](../IVX-AUD/IVX_Audio_Architecture_v0.1.md), [PLT v0.1](../IVX-PLT/IVX_Platform_and_Deployment_v0.1.md), [CON v0.1](../IVX-CON/IVX_Connectivity_v0.1.md), [VEH v0.1](../IVX-VEH/IVX_Vehicle_Integration_v0.1.md) |
| Implementation | `ivx-experience` for L8 coordination, policy and the logical Context Binding Manager; `ivx-hmi` for presentation/input enforcement; domain services for execution |
| Hardware | Dragon Q6A product prototype; Raspberry Pi 4 development and contract testing |
| Scope | Activity, attention, temporary presentation, contextual physical input, multimodal continuity and failure restoration |

## 1. Product intent and design authority

IVX is a **persistent, voice-first, agent-centric experience** with complementary touch, rotary and visual interaction. “Voice-first” does not mean “agent-dependent”: native navigation, radio, media, calling, settings, audio and their physical controls must survive Nina being absent. Nina is a separately evolvable L6 reasoning subsystem; IVX L8 Experience Orchestration makes **deterministic** decisions about the user's *current interaction*, without impersonating Nina or becoming a second autonomous agent.

An experience is the coherent relationship among a user activity, the currently eligible surface, input bindings, presentation requests, interruptions and feedback. Experience Orchestration manages that relationship. It **does not** infer user intent from speech, perform navigation/radio/vehicle business logic, authorize privileged capabilities, own microphone capture, arbitrate PCM focus or assert a domain change before the owning service confirms it.

The following are **established parent directions**, not new approvals: L8 separated from L6 and L7; Nina-independent native fallback; dynamic physical control binding; synchronized multimodal feedback; Nina's persona as her native view in its own independently minimizable window, supervised and placed by L7 (HMI-ADR-030/031, superseding the earlier WebView direction); native QML cards; separate on-demand external web content; existing AGL compositor; separate audio focus, microphone capture and FSTTM floor; live vehicle read-only; independent cluster composition. Everything marked “proposed” below requires owner review, contract selection and tests.

**Normative wording:** SHALL is a proposed design requirement for implementation review; MUST NOT marks an invariant already established in the parent designs or necessary to preserve an established trust boundary. Example field names, policy order, wire schemas, timing values and process grouping are not approved implementations.

## 2. Experience principles and invariants

| ID | Invariant |
|---|---|
| EXP-P01 | Experience policy SHALL be deterministic and observable, and SHALL keep native controls functional without network or vehicle feed and when Nina's presenter, LLM or Pi loop is lost. Nina is a mandatory installed component (HMI-ADR-031); this principle is about losing her capabilities, not about leaving her out. The L8 decision writer is to be a linear-logic composition of L8's own, separate from Nina's Director (owner, 24 December 2026; [Foundation §6.2](IVX_Experience_Foundation_v0.1.md#62-l8-is-a-composition-of-its-own-owners-decision-of-24-december-2026)); it is a local deterministic inference engine with no LLM or network dependency, and it is supervised so that losing Nina's LLM or Pi loop cannot take it down. A Director crash is an L8 crash and is handled by the L8-crash rule of §4, not by a separate product mode. |
| EXP-P02 | L8 SHALL coordinate attention and activity, but SHALL NOT grant domain authorization, audio focus, microphone capture or safety-critical display authority. |
| EXP-P03 | A user-visible state change SHALL be derived from authoritative domain results, never from Nina intention or a sent command alone. |
| EXP-P04 | Voice, touch and rotary SHALL converge through a common semantic activity/selection identity; each modality keeps its own input ownership. |
| EXP-P05 | Nina's internal semantic core, Metis and Pi agentic loop remain opaque; only Nina's external contract is consumed. |
| EXP-P06 | Foreground application changes SHALL not silently redirect an active rotary gesture to a different capability. |
| EXP-P07 | Temporary agent-driven binding/presentation SHALL require an eligible foreground interaction and a bounded lifetime; background tasks cannot seize controls. |
| EXP-P08 | Every resource claim SHALL be scoped by authenticated owner, session/epoch, revision and expiry or explicit completion. |
| EXP-P09 | Human cancellation, correction, explicit lock, manual pause and source selection SHALL be preserved; stale assistant work cannot undo them. |
| EXP-P10 | Call handling, privacy and verified unknown driving state SHALL apply policy constraints before preference priorities. |
| EXP-P11 | Persona minimization SHALL NOT end Nina runtime, cancel its tasks or change microphone permissions. |
| EXP-P12 | Web presentation SHALL remain separate from semantic action authorization; untrusted pages receive no privileged service bridge. |
| EXP-P13 | Main display, dial face/RGB, audio and cards SHALL distinguish pending, confirmed, denied, expired and unavailable. |
| EXP-P14 | Lost sessions, revoked rights, profile changes and restart SHALL invalidate temporary claims before returning to normal input. |
| EXP-P15 | Optional cluster guidance is supplementary; the receiving cluster retains final composition and removal authority. |
| EXP-P16 | Q6A and Pi 4 SHALL share the logical contracts; target-dependent capabilities and performance are independently recorded. |

## 3. Logical decomposition, owners and trust boundaries

```mermaid
flowchart TB
  U[Driver or passenger: voice, touch, rotary]
  UI[L7 IVX-HMI: QML shell, persona view, cards, input routing]
  PER[Peripheral service: physical events and face/RGB transport]
  N[L6 Nina: semantic core, Metis, Pi loop, memory, FSTTM]
  X[L8 IVX Experience: Activity Manager, Attention Policy, Presentation Manager, Context Binding Manager]
  A[L5 Audio authority: focus and capture]
  S[L5 Native service owners: phone, media, radio, navigation, settings]
  V[L3 Vehicle observations and read-only capability gateway]
  C[L4/L5 Projection receiver and session]
  U --> UI
  U --> N
  U --> PER
  PER <--> UI
  UI <--> X
  N <--> X
  UI --> S
  N --> S
  X <-->|trusted state and offers| S
  X <-->|trusted call and receiver state| C
  X <-->|capture and focus state only| A
  V --> X
  X -->|authorized presentation and binding decisions| UI
```

Arrows are **logical exchanges**, not deployment, IPC or process-per-box prescriptions. Theia/AGL/systemd supervision is assigned by [IVX-PLT](../IVX-PLT/IVX_Platform_and_Deployment_v0.1.md). Experience can comprise several logical modules in one process. Its durable data model, if any, must not become a replica authoritative over domain services.

| Component | Owner | Responsibility | Explicit exclusion |
|---|---|---|---|
| Activity Manager | L8 / `ivx-experience` | Foreground and resumed activity, nested temporary activities, return path | Does not run native apps or alter their internal state |
| Attention Policy | L8 | Allowed surface, interruption eligibility, driving-context restrictions, prioritization | Cannot override audio/capture authority or receiver requirements |
| Presentation Manager | L8 | Admit/queue/reject/dismiss structured cards, notifications and temporary surfaces | Does not render QML or arbitrary HTML |
| Context Binding Manager (CBM) | L8 | Map stable left/right physical controls to contextual semantic capabilities and feedback descriptors | No raw encoder decoding, HAL duplication or vehicle write |
| Experience Session/State Coordinator | L8 | Epoch/revision, snapshots, owner/session invalidation, bounded reconciliation | Does not persist private Nina memory or service truth |
| Persona and cards host | L7 / `ivx-hmi` | Nina's native persona view (hosted), native cards, independent content WebView, gestures, ack of applied layout/binding | No policy-authoritative grants or AI reasoning |
| Peripheral service | L0/L2/PLT assignment | Enumerate devices, raw touch/detents, face/RGB transport, session and sequence | No fixed climate/audio semantics or automatic command retries |
| Nina | L6 | Conversational context, agentic actions, task intent and semantic presentation offers | Does not bypass domain service authorization |
| Domain service owners | L5/L3 | Actual capability discovery, permissions, state, requests, correlation, final effects | L8 cannot claim their operation succeeded |
| IVX-AUD | L5 | Exclusive capture, playback focus/ducking, device routes and acoustic enforcement | L8 cannot grant microphone access |
| Projection/Phone | L4/L5 | Phone/receiver session and call state, approved viewports, call command route | L8 cannot invent receiver modes |
| Platform lifecycle | IVX-PLT and Theia | One supervisor per process, update hold, service restart and compatible package/data recovery | L8 is not another process supervisor |

## 4. Authoritative state model and terminology

A design implementation SHALL distinguish the following:

| Term | Proposed meaning |
|---|---|
| `experienceEpoch` | A new non-reused generation on L8 startup or invalidation of the current service session. Old acks and grants are ignored. |
| `experienceRevision` | Orders L8's projection publications within an epoch; it is not a domain state revision and it does not identify a decision. A decision is fenced by its own decision ID, and a binding by its binding revision (the reference implementation and the API v0.1 profile already work this way). |
| `profileSession` | Current authenticated occupant/profile scope; a change revokes transient claims and sensitive presentation. |
| `activityId` / `activityRevision` | Logical activity (navigation, radio, call, task, settings, etc.) and its lifetime/version. |
| `sourceSession` / `sourceRevision` | Session and revision from the authoritative phone, service, peripheral, projection or Nina source. |
| `foregroundActivity` | Current activity chosen by policy and verified as presentable; not merely the last app that emitted an event. |
| `attentionClaim` | A bounded, policy-reviewed request for visual/input attention, including priority class and interruption rules. |
| `presentationId` | Instance of a typed, data-only card, notification, activity overlay or content offer with expiry and owner. |
| `bindingRevision` | Revision of a dial's semantic capability, target, submode and signifiers; bound to an L8 epoch and device session. |
| `userIntentRevision` | Revision from the owning service or accepted user interaction marking a manual pause, mute, source change or correction. |
| `domainStateRevision` | Revision/version of confirmed value supplied by an authoritative domain service; unrelated to binding revision. |
| `lease` | Bounded claim for L8 presentation/binding only; does not substitute for audio, capture or domain grants. |
| `drivingContext` | Trusted, freshness-qualified motion/gear/attention inputs. Unknown is **not** parked. |

L8's **state** is a reconciled projection of inputs, not an independent persistent “truth” database. It may keep activity references and non-sensitive preferences, but no cached signal becomes current after restart. Persisted preferences can propose a new state only after owner/profile/service revalidation.

### 4.1 Proposed minimal state machine

```mermaid
stateDiagram-v2
  [*] --> Starting
  Starting --> ConservativeNative: native shell available
  Starting --> Active: eligible snapshots reconciled
  ConservativeNative --> Active: policy and services ready
  Active --> Interrupted: eligible interruption
  Interrupted --> Active: current state revalidated
  Active --> Quiescing: update / suspend / profile switch
  Interrupted --> Quiescing: update / suspend / profile switch
  Quiescing --> Starting: new epoch / resume
  Active --> Active: optional capability lost or restored
  Interrupted --> Interrupted: optional loss with interruption still eligible
  Interrupted --> Active: interruption owner lost and native state valid
  Interrupted --> Degraded: required policy input lost
  Degraded --> Quiescing: update / suspend / profile switch
  ConservativeNative --> Quiescing: update / suspend / profile switch
  Interrupted --> ConservativeNative: unrecoverable presentation
  Active --> Degraded: required policy input lost
  Degraded --> ConservativeNative: conservative policy
```

Classify dependencies per activity. On Nina or optional provider loss revoke only that session’s offers, pending confirmations, surfaces and bindings. Preserve eligible native activity, manual intent and unrelated leases. If the foreground owner disappears, recompute an eligible native activity. Keep a valid call interruption. A replacement provider needs a fresh authenticated session, catalogue and snapshot. Never restore an expired claim.

A missing required policy input puts L8 in Degraded while it fences dependent actions. ConservativeNative is the restricted policy available while L8 rebuilds required state. Return to Active only after reconciliation. If L8 itself disappears, L7 invalidates that epoch and exposes only preapproved local native controls. A new L8 epoch takes over after snapshot reconciliation and an applied handoff. Never run two policy writers.

### 4.2 Activities and ownership

Activities are application or conversation **references** with bounded lifetimes. Example kinds: `HOME`, `NAVIGATION`, `RADIO`, `MEDIA`, `PHONE_CALL`, `CLIMATE`, `SETTINGS`, `PROJECTION`, `NINA_TASK`, `TEMPORARY_CHOICE`. These are logical names for policy review, not a hardcoded exhaustive enum. Each activity has source owner/session, profile scope, eligibility, last confirmed navigation state, preemption class and restoration reference. Its visual surface may be native QML, permitted projection, native card or eligible WebView; **surface and activity are different objects**.

The stack is a bounded navigation history, **not an unbounded modal stack**. Dismissing a temporary activity does not blindly pop to a removed app. Recheck source alive, profile, context, allowable surfaces and active call before selecting the most recent *eligible* activity; otherwise go to the native home/default.

## 5. Deterministic arbitration: constraints before preferences

### 5.1 Two-stage evaluation

1. **Eligibility gate:** validate authenticated source identity, session, freshness, target capability, active user/profile, safety/distraction restrictions, projection receiver-permitted geometry, consent/privacy, expiry and resource availability. Deny or defer on insufficient evidence. No priority can bypass a failed gate.
2. **Preference resolver:** rank competing eligible attention claims using an explicit deterministic policy. Proposed ordered classes: active call-related interaction; explicit user-selected/locked current activity; ongoing direct manipulation (for its already-valid input target); fresh user-requested voice task; foreground native activity; routine notification; background task/default. This is **presentation/input ranking**, not call audio priority or a permission hierarchy.

Constraints can preempt user preference where explicitly required (e.g. hiding distracting detail in motion, revoking an unsafe/stale capability, or showing appropriate incoming-call indication), while a ringing event alone does **not** silently rebind a locked or moving dial. Voice and rotary input ownership are evaluated separately. Resolve equal rank as follows.

1. At a reducer tick freeze a bounded snapshot of eligible claims through the recorded per-source cursors, including still-live claims. Record the clock, policy revision, incumbent, source sessions, cursors and accepted IDs. Later arrivals join the next tick. Revocation and expiry always fence application immediately.
2. Within each authenticated source session apply contiguous events in sequence. Ignore duplicates, suspend a gapped source until resynchronized and discard superseded sessions. Keep the latest version per claim. On overflow invalidate the affected stream and request a snapshot. Reserve capacity for cancellation and revocation.
3. Sort by policy class, then prefer the eligible incumbent activity, then the lowest stable registered source ID and lowest stable claim ID in canonical byte order. The registry admits one active session per source. Never compare producer counters across sources. Recheck eligibility before applying the winner.
4. For identical input cuts and initial state, permutations preserving source causality must select the same winner. Different cuts may produce different intermediate winners. Compare each against its own eligible set and forbidden effects. Replay the recorded cuts exactly.

For example, without an incumbent, equally ranked sources A at sequence 90 and B at sequence 2 select A regardless of delivery order. If A resets before application, discard its old claim and recompute. A restarted producer cannot inherit an old grant.

### 5.2 Policy matrix (initial proposal)

| Situation | L8 decision | Owner of actual enforcement |
|---|---|---|
| Driver explicitly opens radio | Radio activity eligible, right dial tune; preserve left master volume by default | L7 activity/surface, CBM; radio and audio own values |
| Nina requests “show destinations” from active task | Admit a temporary native QML choice if permitted; card can expand within allowed attention budget | L8 presentation; L7 render |
| Unsolicited background Nina task requests right dial | Deny physical remapping; may queue lower-cost notification if allowed | L8 CBM/attention |
| User is rotating right dial when navigation takes foreground | Preserve existing binding until gesture boundary if still eligible; otherwise invalidate and reject affected events; never apply old rotation to zoom | L8 CBM + L7/peripheral |
| Incoming call during voice conversation | Present permitted call affordance; invalidate competing interaction claim when required; **do not** allocate capture | L8 visual; Phone/IVX-AUD capture |
| User manually pauses music, then interruption ends | Do not issue automatic resume; current service user intent dominates | Audio/media service |
| Projection viewport denied by receiver | Offer a verified permitted fullscreen mode with native return, or report blocked; do not invent split layout | Projection receiver + L8/L7 |
| Vehicle speed unknown or stale | Apply conservative restricted visual presentation; do not infer parked | IVX-VEH observation + L8 policy |
| Persona minimized | Keep Nina's semantic task/context alive, reveal native content as eligible | L7 persona; L8 panel policy |
| L8 offline | L7 presents conservative native shell and safe local controls only; no stale temporary grants | L7 fallback and domain service authorization |

### 5.3 Fairness, coalescing and interruption

Use admission classes rather than one arbitrary global priority integer. Important call state can interrupt compatible speech/card presentations; lower-priority notices can be queued **only while fresh** and within a bounded queue. Newer status updates may coalesce by owner/activity/type, not by text similarity. Repeated low-value notifications require per-source rate limits. Enforce at most one active blocking confirmation for the same interaction context. Cancel an obsolete confirmation when service target, selected contact, amount, route, profile or capability revision changes.

An interruption carries reason, origin, affected surfaces/controls, resume eligibility and expiry. Resumption is **conditional** on current state and user intent; never replay a stale spoken response or automatically execute a deferred command. L8 can suspend presentation; cancellation of a Nina task belongs to Nina, and stop/pause behavior in a service belongs to that service.

## 6. Activity and presentation lifecycle

### 6.1 Activity state transitions

Proposed activity states: `CREATED → ELIGIBLE → FOREGROUND ↔ SUSPENDED → COMPLETED/CANCELED/EXPIRED`, with `UNAVAILABLE` on service loss. Only the authoritative source can declare a domain task completed; L8 can declare its **presentation** canceled. A newly eligible activity is not automatically foreground unless policy selects it.

Activity transitions SHALL publish `experienceEpoch`, `experienceRevision`, prior/new activity IDs, reason, profile scope and effective attention policy. HMI acks the *applied* surface/layout revision (or an explicit failure). If L7 fails to acknowledge, L8 does not assume the requested layout is visible; it may retry a reconciled snapshot, choose a conservative fallback or expire the offer.

### 6.2 Typed presentation admission

A proposed `PresentationRequest` contains source identity (authenticated transport), schema version, request ID, activity/session ID, type, content and semantic action IDs, provenance, priority class, allowed modalities, expiry, anticipated distraction cost and preferred surface. The **source-provided priority is advisory**; policy maps a registered request type to allowed classes. Content and URLs are data and cannot grant authority or supply executable QML/JavaScript.

Admission result: `ACCEPTED` (eligible and chosen), `QUEUED`, `DEFERRED`, `REJECTED` (with reason), `EXPIRED`, `SUPERSEDED`. `ACCEPTED` describes **presentation eligibility**, not success of a business action. L8 issues a `PresentationDecision` to L7; L7 replies `APPLIED`, `UNSUPPORTED`, `FAILED` or `DISMISSED` for the specified epoch/revision. Cards are activity scoped, bounded, and destroyed on revoked scope.

For confirmation, return a typed `InteractionResult` with `presentationId`, selected semantic option ID, current activity/owner session, rendering revision, modality and user confirmation status. The registered activity resolves the action via the relevant domain service, which checks authorization and domain-state revision. A card cannot directly invoke a random method name or reuse an expired confirmation.

### 6.2a Cards: the stack, the focus and attention claims (23 December 2026)

What L8 decides for plugins' cards is written in one place, [IVX-HMI §20](../IVX-HMI/IVX_HMI_Architecture_v0.2.md), and it is Nina Live's behaviour: which cards are open and which is up, the two times after which an unused card goes back to its glyph and Home shows (90 s, 180 s when the person opened it), that a claim made when a tool of Nina's succeeded puts its card up and docks the one before, and the bindings of the two dials in the contexts Home, card and settings. L8 is the only writer of that record; L7 lays it out and confirms; Nina asks and is told. The gate of §5.1 stands before all of it; of the ranking of §5.1 this iteration uses only that a call and the person's settings come before a claim.

### 6.3 Persona and web placement

Default presentation includes a persistent logically active Nina persona in a user-minimizable area, and a native primary activity surface. Layout allocation is **dynamic**, not a hardcoded permanent pixel split across the 1280 × 400 Waveshare display. Nina's persona is her native Qt Quick view over typed gRPC `panel.v1` (HMI-ADR-030, 2026-12-21). QML provides preferred typed cards, and external content uses a separate isolated on-demand WebView. The persona shader's GPU budget, and the content WebView's integration, performance, licensing and sandbox process behavior, require validation. A persona view crash does not terminate Nina, and external web content cannot reach Nina's interfaces. Listening and speaking indicators are verified against actual capture/focus state rather than persona animation alone.

For CarPlay/Android Auto, never promise an embedded projection viewport until that receiver permits it. Fullscreen fallback needs an approved native return, and may hide/minimize persona **without killing the underlying Nina runtime**. Projection input, touch transforms and video lifecycle remain the receiver/L7 responsibilities.

## 7. Context Binding Manager: physical controls without semantic firmware

USB in these traces denotes a candidate device session. [DEV §04](../IVX-DEV/) retains transport selection pending bench evidence. The ordering and feedback rules apply to any selected link.

The two 1.28-inch ESP32 dial displays are peripherals, **not** Wayland displays. The host peripheral service reports stable physical IDs (`left`, `right`) plus discovered input capabilities, USB session, detents/touch gestures and ordered events; it renders requested face/RGB descriptors. Selected Elecrow center touch versus a mechanical push switch must be verified on purchased hardware; do not assume Godwit's button hardware applies unchanged. No producer of raw detents knows “volume”, “driver temperature”, “radio frequency” or “zoom”.

### 7.1 Default and contextual proposals

| Foreground context | Left | Right | Constraint |
|---|---|---|---|
| Home | Master volume | Available comfort readout/interaction | Only supported vehicle capabilities |
| Navigation | Master volume | Zoom | Actual navigation capability |
| Radio | Master volume | Tune/preset | Regional step and current radio service |
| Media | Master volume | Track/browse | No unapproved silent skip |
| Climate | Driver climate | Passenger climate | Both may be **read-only** on live vehicle |
| Phone | Call volume | Eligible call/contact control | No unintended dial-out |
| Settings | Master volume | Selection/adjustment | Confirmation for privileged changes |
| Nina activity | Master volume normally | User-requested temporary task control | Bound, visible, revocable |
| Projection | Master volume normally | Receiver-supported input only | Receiver capability and viewport permissions |
| Ambient lighting (future) | Master volume normally | Brightness/colour if approved | Not an implied present vehicle feature |

This **HMI v0.2 matrix** supersedes fixed comfort-left/audio-right defaults in the earlier Software Stack illustration and fixed-role research fixture; preserve both as historical examples only. When both dials are used for climate, provide an accessible route back to volume. Each dial's center touch may cycle supported submodes in the **same displayed order** as the main UI. For climate: temperature, fan, airflow, seat/zone *where present*. Do not display unsupported modes as available or imply actual vehicle control before approved actuation exists.

### 7.2 Proposed binding descriptor and lifecycle

A `BindingDescriptor` SHALL contain stable control ID, peripheral session, L8 epoch, binding revision, source activity/session and owner, semantic capability and target, active submode and allowed ordered submodes, typed range/step or enum, confirmed service value/revision, available/unavailable status, icon/label/unit, RGB pattern, priority class, expiry and restoration policy. **Only approved renderer tokens** are allowed for visual/RGB descriptors; raw HTML/code cannot be a dial face.

Proposed binding lifecycle:

```mermaid
stateDiagram-v2
  [*] --> Unbound
  Unbound --> Offered: valid context and capability
  Offered --> Applying: send descriptor and new revision
  Applying --> Active: verified face and input cut
  Applying --> Unbound: failure or timeout
  Active --> GestureHeld: physical gesture begins
  GestureHeld --> Active: gesture completes, same binding
  GestureHeld --> Invalidated: authority lost or expired
  Active --> Invalidated: authority lost
  Applying --> Invalidated: authority lost
  Active --> Suspended: eligible higher-priority context
  Active --> Expired: task end or TTL
  Suspended --> Offered: revalidate previous/default
  Expired --> Offered: revalidate previous/default
  Invalidated --> Offered: revalidate safe fallback
```

The `APPLIED` acknowledgement is a logical **host/HMI confirmation of an established device and face/input synchronization barrier**; hardware firmware features needed to prove that barrier are still open. Never treat “USB write succeeded” as sufficient evidence of a switched dial face. If a hardware ack is unavailable, the host must demonstrate an equivalent flush/quiesce/feedback barrier. **Until proven, stop accepting affected input during remapping.**

### 7.3 Event acceptance and race handling

1. Peripheral service validates physical ID, current USB session, sequence and input type, rejects duplicated/out-of-order frames, and forwards a *raw* event. Hardware need not include a binding revision.
2. L7/host associates the event with the **currently active acknowledged binding** and gesture lifetime, under an atomic barrier. If the event arrived while the binding was unconfirmed, it is rejected or explicitly quarantined; it is **never retroactively assigned** to a different capability.
3. For an active gesture, the existing target remains latched until completion or a declared idle boundary. L7 answers an offer that arrives during a gesture `DEFERRED` at once. L8 owns the timeout for applying an offer and a bound on how long a gesture may hold a deferred one; when either passes, L8 withdraws the offer (`BindingWithdrawn`) and decides again. The threshold is a proposed device-specific measured setting; no arbitrary fixed millisecond constant is approved. A capability becoming invalid immediately cancels the gesture rather than applying a stale event.
4. L8 has already selected the semantic target in the applied descriptor. L7 alone constructs the local `BoundInteraction` and submits one typed operation per accepted input or bounded group: one request in flight per service, with the turns that arrive meanwhile summed per control into the next one. A transport adapter forwards that same request ID. Neither L8 nor the adapter submits a second command. A card selection instead returns to its registered initiator, which alone may submit.
5. The authoritative service validates bounds, authorization, deduplication, user intent and current revision. On confirmation, service state drives face, RGB, main UI and Nina context. On rejection/unconfirmed outcome, show truthful feedback; do not synthesize success.
6. On device reconnect, L8 restart, profile switch or service loss, invalidate affected bindings and quarantine old input. Nina death revokes only Nina-dependent bindings. For each replacement, establish a fresh authorized revision and applied boundary before enabling input. The service independently checks the current grant and rejects delayed operations from withdrawn revisions. L8 sends that grant to the service itself when a binding is applied, and its withdrawal when the binding is replaced or revoked; the caller never carries it.
7. Binding revision selects meaning. State revision guards the effect. L7 consumes fresh authoritative state independently of the face generation. After confirmed tuning at revision 30 the next gesture uses 30 even if binding 41 remains valid. Never rewrite a submitted request. On uncertainty suspend dependent input, query by request ID and refresh the snapshot. Reject stale or expired gestures without replay. Follow [API §§6–7](../IVX-API/) for capacity, retention and rejection of evicted IDs.

**Absolute and relative updates:** Domain services own whether a detent is interpreted as incremental volume/tune/zoom or absolute target, including concurrent adjustment resolution. Coalesce only events whose final semantic result is demonstrably preserved; never blindly replay relative detents after a timeout/restart. Manual correction wins against older pending Nina outcomes.

### 7.4 Temporary Nina binding lease

Nina may propose `TemporaryBindingOffer` linked to an **active, user-initiated** conversation/task, explicit control ID or allowed choice, supported semantic capability, target, owner session, permitted modes and bounded TTL. L8 validates current user interaction, non-disruptive foreground state, existing explicit lock, capability and privacy/driving policy before granting. L8 returns granted/deferred/denied with reason, epoch and expiry; Nina itself receives no raw device control authority.

Revoke on task completion, cancellation, timeout, Nina loss, new manual lock, incompatible call context, profile switch, removed capability or L8 epoch change. After expiry use the **most recent eligible native** binding, not a recorded old control value. Background task offers can become cards/notifications where eligible but cannot quietly seize physical controls.

## 8. Multimodal semantic continuity and user authority

Each task or activity uses an opaque `activityId` and stable semantic option/action IDs that are independent of whether the user spoke, touched a QML card or rotated a dial. A single selection should yield one logical interaction result; receiver replay/gesture duplication must not execute it twice. The rendering modality and gesture remain useful audit metadata but not a different action permission.

**Continuity is conditional, not magical.** Nina preserves permitted conversation/task intent; L8 retains eligible activity/selection references; native services expose authoritative state; L7 reflects it. An “undo” is another typed, authorized request evaluated against the current state and available compensating operation, not a reversal of historical messages.

Manual pause, mute, source changes, cancellations and explicit selections are first-class **service-owned** user intent. L8 may alter presentation, never override those decisions by reissuing stale suggestions. If audio is ducked due to Nina TTS, the master-volume UI still shows the user's underlying configured level, not the transient graph attenuation. Feedback may use short speech where permitted; do not speak on every detent.

## 9. Attention policy, driving context and accessibility

L8 consumes **trusted, freshness-qualified observations**, not direct raw FlexRay traffic. The existing gateway feeds KUKSA/VSS through IVX-VEH. Read grants, VSS mapping and signal freshness remain IVX-VEH work. Define a conservative policy state `DRIVING_UNKNOWN`: stale/missing speed or gear never means stationary, and a sender cannot self-declare `PARKED`. Driving-related UI restriction thresholds, regulatory review and occupant roles are **open** and require product approval. L8 is a distraction mitigation system, not an independently certified driving safety mechanism.

**Where the car's state comes from (decision of 22 December 2026).** The owner's decision: the car's state is a state of the platform's State Management (Theia `sm`). The machine's own lifecycle (off, starting, running, degraded, update, shutdown) does not say whether the car stands or moves, so it is not used for that. IVX needs three states of the car there, and one conservative reading for everything else. How State Management carries them is settled between the owner and Theia's maintainer: they are states of the machine itself, added to `SmState` beside the six lifecycle states, not a node or a function group of their own (merged in Theia main `e99e18e`, 22 December 2026; the names are final):

| `SmState` | Word | The car's state for IVX |
|---|---|---|
| 6 | `PARKED` | `parked` |
| 7 | `READY` | `started` |
| 8 | `DRIVING` | `driving` |
| 2 | `RUNNING` | `state_unknown`: the machine is up and nothing stands by the car's state |
| 0, 1, 3, 4, 5 | `OFF`, `STARTING`, `DEGRADED`, `UPDATE`, `SHUTDOWN` | `state_unknown` |

What that gives a consumer. The vehicle observer of IVX-VEH tells State Management what it observes on every change and at least once a second; after 3 s without an observation State Management falls back to `RUNNING`. A reader asks for the state at its start and after a reconnect (`StateMgmtCtl.GetState`) and then follows the state broadcast. The broadcast carries the state and the time of its last change and no sequence number, so a reader cannot see a missed message in it: the read at start and reconnect, and the reader's own freshness time, are what keep a late or cut-off reader from holding an old value. State Management's lifecycle is started by the supervisor, which is the platform's Execution Management (the owner's answer): it tells State Management of the boot when that service first beats, and of the completed start when every boot component is alive. That had been lost in Theia and is restored on a branch not yet merged (`fix/supervisor-boots-sm`, `cd1f5b4`); until it is in the image State Management reports `OFF`. With it, a component the manifest marks as reporting that does not beat within 30 s leaves the machine `DEGRADED`, and `DEGRADED` is `state_unknown`: one silent component in the manifest keeps the car's state unknown for good, so the manifest is checked for it. The four values and their meaning below do not depend on it:

| Value | Meaning | Set from |
|---|---|---|
| `parked` | Standing and secured | The vehicle observations of IVX-VEH (gear or parking lock, speed zero, fresh) |
| `started` | Occupied and ready to drive, not moving | The same, with the drive ready |
| `driving` | Moving, or able to move at once | Speed above zero or a drive gear engaged |
| `state_unknown` | None of the above can be stood by: a stale or missing observation, any machine lifecycle state other than running, the mode not present | Behaves as `driving` everywhere |

L8's driving context, Nina's rules (the `car` family in her director and in the cabin domain) and the audio service read these four values and no other. A consumer maps the source's word to them in one table of its own and never reads the absence of a value. On the bench and in the emulator the value may come from a fixture, which is named as one in the configuration and in the log. The observer in IVX-VEH that sets the state from the vehicle's observations is open work, and the image does not yet carry the merged Theia; until both are there every consumer reads `state_unknown`.

Presentation modes should be categorized by interaction burden: ambient status, glanceable feedback, brief choice, detailed reading, interactive web/keyboard. Restrict or defer high-burden content where current policy requires. Preserve independent physical radio/call/volume access, subject to service eligibility, even while reducing visual load. No RGB pattern substitutes for safety-critical warnings or mandatory cluster telltales.

Accessibility requirements: textual/iconic feedback for color, large touch targets on round screens, predictable mode order, spoken alternatives where feasible, subdued LED brightness/day-night settings and non-flashing cues. Distinguish invalid source state, pending operation, confirmed state and failure in all modalities. Measure eye-off-road impact rather than asserting it is safe.

## 10. Resource coordination with Audio, Phone and Projection

L8 **observes** IVX-AUD capture/focus and L5 Phone/Projection states to decide visual and input attention. It does not allocate audio, pause another app's stream or directly open a mic. Nina's FSTTM floor remains L6 and cannot authorize capture. Actual IVX-AUD focus/capture grants, current mixer state and call audio routes determine whether Nina may speak or listen.

The following example distinguishes ownership:

```mermaid
sequenceDiagram
  participant P as Phone/Projection
  participant A as IVX-AUD
  participant E as L8 Experience
  participant H as L7 HMI
  participant N as Nina
  P->>A: First credible ring, revoke both assistants and pending grants
  P->>E: Current ringing call, session and revision
  E->>H: Eligible call presentation decision
  A-->>P: Capture revocation enforced
  H-->>E: Surface applied for current epoch
  P->>A: On answer request exclusive call capture
  P-->>E: Current call state
  P-->>E: Call ended / rejected
  E->>H: Restore current eligible activity
  Note over A,N: Each assistant needs fresh activation and authorization
  N->>A: Fresh eligible activation and capture request
```

If ringing arrives via both CarPlay/Android Auto and HFP, L5 Phone correlates one logical call and chooses one action/audio route. L8 displays one eligible call surface, not duplicate notifications. A USB disconnect during a call causes projection input removal and native return; L5 Phone/IVX-AUD decide whether verified HFP audio survives. At first credible ring AUD revokes active and pending conversational capture for Nina and the projected assistant. Call capture waits for confirmed answer and verified backend release. After decline, missed call or hang-up both assistants need fresh activation and authorization. Passive wake follows separate policy. Nina speech resumes only when current focus, presentation policy and user intent permit. A manually paused player stays paused.

The common Projection Service owns receiver negotiations, video, input and acceptable viewport; L8 selects only **offered approved modes**, L7 applies geometry/transforms. A receiver unsupported or absent is reported unavailable, not substituted with a general browser mirror. Both CarPlay and Android Auto remain mandatory product requirements but unqualified until licensed/approved receiver evidence exists.

### 10.1 A call: the ring, the press, and Nina (25 December 2026)

What a person does with a call, and what Nina does while there is one. Each line says where it comes from. Lines 3
and 8 carry the owner's own sentences. The other lines were given to this section's writer as decided, by the
architecture's ruling of the same day; the owner's words for them are not in this section, and where a line is the
ruling's own addition it says so. Line 8 changes IVX-AUD's contract; the change is written out below the table.
Nothing here is built; the cases EXP-T47 to EXP-T50 are planned and not run.

**Decided.**

| # | What holds | From |
|---|---|---|
| 1 | **A ring mutes her voice.** If she is speaking, she stops; she does not finish the sentence and does not speak over the ring. | decided, 25 December 2026 |
| 2 | **A press of a dial accepts the call.** Either dial. The ring takes the dial from whoever holds it (a card, a plugin's view, Nina's temporary binding of 7.4) and gives it back when the ring is over; no input is replayed to the former holder. | decided, 25 December 2026; either dial, and taken and given back: the ruling's addition |
| 3 | **While a call is on, Nina does not listen: not for her name either.** There is no "Nina, hang up". The microphone is the call's, and nobody's call is heard by her. The passive wake of IVX-AUD is off for as long as the call is. | the owner, 25 December 2026: "Nina does not listen during a call" |
| 4 | **A call is ended on the screen and by a press.** | decided, 25 December 2026 |
| 5 | **After the call she has the microphone back and is asleep until her name.** Nothing said during the call reaches her afterwards; she needs a fresh activation, as section 10 says for both assistants. | decided, 25 December 2026 |
| 6 | **A question of hers that was open when it rang stays open and is shown again** after the call, unanswered: nothing said or pressed during the call answers it. | decided, 25 December 2026 |
| 7 | **Refusing a call is no gesture of a dial:** there is no long press for it. A call is refused by a word to her (line 8) or on the screen. | the architecture's ruling, 25 December 2026 |
| 8 | **While it rings, a call's commands beyond the accepting press are spoken to Nina:** her name and a word of the call: answer, reject (decline). Her voice has no turn while it rings (line 1): the call's answer or its end is the acknowledgement. | the owner, 25 December 2026: "Voice commands to Nina while the phone rings - OK. Something like reject the car is valid command for Nino to handle." (dictated: "car" and "Nino" are read as "call" and "Nina", and that reading has been said back to him) |

**What line 8 changes in IVX-AUD's contract (the architecture's ruling of 25 December 2026, on a fact from her
core's keeper).** In this car nobody but Nina hears her name: she has one capture route with one purpose at a time,
and it is she who finds her name in it. So the audio service cannot give a grant "after her name"; a first form of
this paragraph said that, and it is taken back. What holds:

1. **A second purpose, `CallWord`, beside `Wake`.** A grant is always the answer to an asking.
2. **At the first credible ring** the service ends her `Wake` route with the reason `Ringing`. With that reason she
   may ask for `CallWord` and for nothing else, and she asks at once.
3. **The `CallWord` grant covers the whole ring.** On it she is asleep, as on `Wake`: she listens for her name, and
   her voice has no turn while it rings.
4. **After her name** her core gives her model the call's two deeds, answer and reject, and no other. Her rules
   refuse anything else without a sentence.
5. **When the call is answered or the ring ends** the service ends the `CallWord` route. She waits for the one event
   that the call is over, then asks for `Wake` again. In between line 3 holds: while a call is on she does not
   listen.
6. The ledger of who hears says `CallWord` in its own column. The projected assistant has no such purpose.

The names `CallWord` and `Ringing` are the proposal of her core's keeper; they stand until the audio service's maker
says otherwise.

**What is promised of other speech while it rings.** Without her name: no turn, no row, no answer, as at any other
time she is asleep. After her name, words that are no word of the call leave one row that says so and not the
words, and nothing is done. And plainly: during the ring the cabin's sound goes where it goes whenever she is
asleep and listening for her name: no more and no less. A first form of this section promised that such speech is
"dropped unheard and unlogged"; she cannot keep that promise, and it is taken back.

**The condition.** While it rings the ring's own sound is in the room. Without the echo canceller (M4's work) a
word to her can only be said in the ring's pauses. The same contract is written in
[IVX-AUD §9](../IVX-AUD/IVX_Audio_Architecture_v0.1.md#9-capture-policy-and-privacy), and VAL-IT07 and VAL-IT09
are changed to it. Not built.

## 11. Vehicle, privacy and secondary-display boundaries

Vehicle speed, cabin temperature and other eligible readings arrive as scoped, time-bounded IVX-VEH observations. Read-only integration stays read-only even when a QML climate card or Nina task appears. A request to change HVAC is refused with zero dispatch until a future specifically approved capability exists. Simulation is explicitly identified and separated from live endpoints. An expired vehicle reading invalidates driving-context dependent policy and agent-visible state.

L8 can reference **optional supplementary** remote navigation guidance, but cannot compose the independent cluster or control mandatory speedometer/telltale positions. The receiver is authoritative for timeout/removal after link loss, app crash or update.

All claims are profile scoped. A driver/profile/vehicle change invalidates activity-scoped sensitive cards, Nina context projection, granted bindings and pending confirmations. Experience SHALL NOT store raw speech, private contacts, messages, external browsing content or full vehicle trace merely to implement continuity. Privacy consent, personal memory retention and local/cloud policies belong to IVX-SEC/AI; L8 enforces their resulting policy decisions. The external content WebView is not a trusted activity source for arbitrary operation requests.

## 12. Public logical interfaces and consistency contract

The names below are **candidate logical contracts** to feed [IVX-API](../IVX-API/); choose D-Bus, existing Perotheia/Theia typed ports, local calls or another transport only after examining running services and ownership. Do not invent a new systemwide bus on the strength of this document.

| Contract | Producer → consumer | Semantics |
|---|---|---|
| `ExperienceSnapshot` | L8 → L7 / registered clients | Current epoch/revision, foreground activity, eligible surfaces, active bindings, pending presentations and policy mode |
| `ActivityOffer` / `ActivityEvent` | Native app/Nina → L8 | Register current source/session, request focus or report completion; no automatic grant |
| `AttentionDecision` | L8 → L7 | Allowed layout, input focus, overlay/notification rules, associated revision; requires ack |
| `PresentationRequest` / `PresentationDecision` | Nina/app ↔ L8 | Typed offers and accepted/queued/rejected decisions; not a domain action |
| `PresentationApplied` / `InteractionResult` | L7 → L8 / owner | Render applied/failure, typed choice and user cancellation with session and action identity |
| `BindingOffer` / `BindingDecision` | Nina/activity ↔ L8 | Proposal and bounded grant, denial, expiry/revocation reason |
| `BindingDescriptor` / `BindingApplied` | L8 ↔ L7/peripheral host | Semantic control and signifiers; only an acknowledged generation accepts input |
| `RawPeripheralEvent` | PLT peripheral → L7 | Ordered physical input beyond the acknowledged cut |
| `BoundInteraction` → typed operation | L7 local interpretation → domain service | One submission under the active L8 decision with device session, ordered input, request ID and expected state revision |
| `DomainSnapshot` / `DomainOutcome` | Service → L8/L7/Nina | Actual capability, confirmed value, revision and result; L8 is never an execution authority |
| `ServiceHealth` / `SessionInvalidated` | PLT/services → L8 | Loss, restart, permission revocation and reevaluation |
| `CaptureState` / `FocusState` | AUD → L8/HMI | Observed policy state only; no capture grant inferred |
| `VehicleContextProjection` | VEH → L8 | Authorized trusted, quality/freshness-bearing driving context |
| `ReceiverOffer` / `CallState` | CON/Phone → L8 | Actual receiver modes and current logical call state |

### 12.1 Common fields and ordering

Proposed common envelope fields: `schemaVersion`, authenticated principal from IPC, `originService`, `sourceSession`, `requestId` or `eventId`, `activityId` where applicable, `profileSession`, `experienceEpoch` and `experienceRevision` on L8 decisions, source-specific revision/sequence, optional monotonic expiry, `correlationId`, `reason` and capability version. **Not all fields appear on every message**; don't require L8 revision on a raw producer event before L8 has processed it.

On subscription/reconnection, the client first establishes event delivery and buffers, then reads an **atomic current snapshot** that names the last event it includes, then applies only the contiguous later events for that epoch ([API §3](../IVX-API/IVX_Service_and_Interface_Contracts_v0.1.md#3-discovery-and-compatibility)). A snapshot requested before the stream is established can miss an event, and a stream event can arrive before a unary reply. If a sequence gap, unexpected schema or unknown epoch appears, pause interpretation and refetch a snapshot. All transient expiries should use the receiving host's monotonic clock or a verified clock conversion; never compare unsynchronized cross-host monotonic values. Define payload ceilings, backpressure, bounded queues and idempotent cancellation. Reject expired, duplicated and stale messages explicitly. If a peer can't ack a critical transition, switch to restricted fallback, not an optimistic state.

### 12.2 Example decision (illustrative, not final schema)

```json
{
  "schemaVersion": 1,
  "experienceEpoch": "exp-boot-18",
  "experienceRevision": 124,
  "activityId": "radio-session-7",
  "decision": "BIND_CONTROL",
  "controlId": "right",
  "deviceSession": "usb-right-5",
  "bindingRevision": 46,
  "capability": "radio.tuneStep",
  "target": "foreground-fm",
  "submode": "frequency",
  "visual": {"iconToken": "radio", "label": "FM frequency", "unit": "MHz"},
  "feedbackState": "PENDING_APPLY",
  "reason": "FOREGROUND_ACTIVITY",
  "requiresAppliedAck": true
}
```

No URL, arbitrary QML, raw command or client-declared authorization is accepted as a binding target. The `radio.tuneStep` operation remains owned by the radio service; frequency shown as successful comes from its confirmed state.

## 13. Failure and degradation contract

| Trigger | L8 / L7 recovery | Mandatory invariant |
|---|---|---|
| Nina process crash or degraded | Revoke Nina-owned offers/bindings/cards, retain native activity; show honest persona state | Native controls never depend on Nina |
| Persona view crash | Restart the view and its `panel.v1` session; keep Nina runtime and native QML available | Renderer != intelligence |
| External WebView crash | Dismiss only its web activity; revoke associated presentation lease | No privileged bridge |
| L8 crash | L7 enters preapproved conservative native mode, invalidates all agentic/temporary claims, resumes only after fresh epoch snapshot | No stale binding or dual policy authority |
| L7 shell crash | Platform supervisor restarts its assigned process; L8 invalidates L7 applied state and denies unacknowledged input | No blind visual/input grant |
| Dial USB loss/reconnect | New peripheral session, discard relative deltas, re-discover and apply current binding after barrier | No wrong-target detent |
| Capability/service loss | Invalidate dependent controls/cards, display unavailable; no service operation replay | No inferred success |
| Voice audio/capture loss | Reflect actual audio grant state; Nina may continue non-audio task if eligible | Persona animation cannot imply mic capture |
| Incoming call/projection loss | Reevaluate call view, receiver and input; capture remains AUD-owned | No silent mic restoration |
| Vehicle observation stale or revoked | Invalidate affected context; conservative unknown driving policy | Unknown != parked |
| Profile/user switch | Clear scoped cards, bindings, sensitive content and grants; revalidate persisted references | No cross-profile leakage |
| Suspend/resume | Quiesce admissions, revoke transient grants, reinitialize epoch/sessions, fetch fresh state | No replay of input or commands |
| Package OTA or process restart | Theia quiesce/health/recovery, one supervisor per process, compatible data and new sessions | No A/B or base OS rollback assumed |
| Invalid policy config | Reject config atomically, keep last validated policy if compatible or conservative fallback | No unreviewed privilege expansion |
| Event flood/backpressure | Bounded queues, coalesce eligible statuses, reject stale input, retain cancellation/call invalidation path | No unbounded memory or outdated action |

Startup must not require Nina, internet, car projection or vehicle data to display usable native shell. On recovery L8 asks for current service snapshots, not old actions. This document does not assert fault tolerance has been measured, hardware recovery works or a production distraction policy has been certified.

## 14. Runtime deployment and determinism

Implementation candidates: one `ivx-experience` service with internal deterministic policy and CBM modules; optional in-process adapters selected by actual AGL/Perotheia IPC. A separate process is justified only by isolation, privilege, lifecycle or demonstrated latency needs. Reuse existing HAL and AGL layout/compositor. L7 must never become a second persistent arbitrary Experience engine, though it needs a tightly specified static fallback when L8 is absent.

IVX-PLT records one active supervisor and assigned restart owner for the service, health/readiness endpoints, dependencies, update hold and cleanup. Theia owns deployed package transactions including versioned schema migration and recovery, **not** base OS rollback. The L8 state needed for volatile policy can generally be reconstructed; if user layout preferences are persisted, persist only validated versioned preferences, never prior mic, projection, physical binding or vehicle grants. Explicitly document timebases, event-loop concurrency, thread-safe snapshots, power loss and upgrade compatibility.

**Design target independence:** Pi 4 and Q6A must pass the same contract tests. Their graphics/USB/latency/inference capabilities can differ. This is soft real-time infotainment, never hard-real-time automotive safety control.

## 15. Work packages and code ownership

Suggested `ivx-experience` structure (proposal): `contracts/`, `activity/`, `policy/`, `presentation/`, `bindings/`, `reconciliation/`, `adapters/{hmi,nina,audio,phone,vehicle,services}/`, `simulator/`, `tests/{unit,contract,scenario,fault}/`, `docs/`. Avoid duplicating native service domain logic. The external contract is coordinated with IVX-API and IVX-SEC; implementation language is deliberately open.

| WP | Deliverable | Owner / dependency | Exit evidence |
|---|---|---|---|
| EXP-WP01 | Policy inventory and normalized event model | EXP + SW/HMI/AI/AUD/CON | Sources, precedence, stale/unknown treatment documented |
| EXP-WP02 | Activity registry and lifecycle reducer | EXP | Deterministic state transition and restoration tests |
| EXP-WP03 | Attention evaluator and interruption queue | EXP + HMI + privacy | Admission, deny/defer, expiration and fairness tests |
| EXP-WP04 | Structured presentation manager | EXP + HMI + AI | Card apply/dismiss/confirm races and stale rejection |
| EXP-WP05 | Context Binding Manager | EXP + HMI | Dynamic matrix, leases, active gesture stability |
| EXP-WP06 | Peripheral synchronization contract | HMI + PLT + DEV | Physical identity/session, applied ack or proven barrier |
| EXP-WP07 | Native domain capability adapter | EXP + INF + API | Typed snapshots, unavailable/denied, confirmed-state feedback |
| EXP-WP08 | Nina integration adapter | EXP + AI | Temporary task offers, independent persona and failure cleanup |
| EXP-WP09 | Audio/phone/projection coordination | EXP + AUD + CON | Call interruption, receiver modes, no mic ownership overlap |
| EXP-WP10 | Vehicle driving-context projection | EXP + VEH + SEC | Fresh/invalid/missing states, restrictive unknown branch |
| EXP-WP11 | Recovery, versioning and policy configuration | EXP + PLT + API | New epoch, no replay, invalid policy fallback, OTA hold |
| EXP-WP12 | QML/peripheral multimodal feedback | HMI + DEV | Main, dial face/RGB and agent context converge |
| EXP-WP13 | Simulator and recorded scenario harness | EXP + VAL | Event order permutations, fault injection, reproducible traces |
| EXP-WP14 | Board and human-factors qualification | PLT + HMI + DEV + VAL | Pi/Q6A contract reports, measured latency/distraction feedback |

Start **WP01–03 and WP13** using simulated authoritative services; build HMI/CBM contract tests in parallel. Do not wait for live vehicle actuation or CarPlay receiver certification to prove deterministic orchestration, but distinguish simulator success from product receiver acceptance.

## 16. Planned acceptance scenarios

These are **unexecuted proposed tests**. Each run must identify revision, configuration, target/simulator, event trace, expected decision and measured observation. Test ID `EXP-Txx` is stable for traceability; thresholds for gesture idle, input-to-feedback, queue size, retries, recovery, memory and visual attention are TBD by measurement and design review.

| Test | Stimulus | Pass expectation |
|---|---|---|
| EXP-T01 | Start L8 with Nina stopped | Usable native radio/media/phone HMI; no Nina-owned grants |
| EXP-T02 | Activity switches radio → navigation | Right binding changes tune → zoom only after synchronized signifiers |
| EXP-T03 | Foreground changes during continuous rotation | All accepted detents go to latched valid old binding or are rejected; never zoom by mistake |
| EXP-T04 | Binding invalidates during gesture | Stop accepting old events immediately; no reassignment |
| EXP-T05 | Dial descriptor ack missing | Input paused; no optimistic activation |
| EXP-T06 | Delayed old-device event after new USB session | Dropped; zero domain operation |
| EXP-T07 | Duplicate/out-of-order encoder sequence | Deduplicated/rejected, one intended effect |
| EXP-T08 | Center touch cycles supported climate modes | Same visible order as UI, unsupported modes absent |
| EXP-T09 | Climate read-only live source | No writes; pending adjustment never displayed as applied |
| EXP-T10 | Explicit user locks right dial to media | Background Nina offer cannot seize it |
| EXP-T11 | User-initiated Nina task requests right dial | Temporary visible grant, bounded expiry and valid restoration |
| EXP-T12 | Nina crashes during temporary binding or unrelated native gesture | Native policy stays active. Withdraw dependent grants, reject delayed commands, confirm one new effect after fresh native application. Preserve unrelated input. |
| EXP-T13 | User cancels temporary activity | Stale card/binding removed; restore current eligible activity |
| EXP-T14 | Previous activity terminated while modal active | Safe native fallback, not invalid return target |
| EXP-T15 | Choice selected via voice, touch or rotary | Same semantic `choiceId`; one action admission. For a question an agent asked, the one admission is the agent's own answer: L8 carries a hand's pick to it and records what the agent says was chosen (ruling of 25 December 2026) |
| EXP-T16 | Expired/foreign-profile card selected | Rejected; zero service execution |
| EXP-T17 | Native service denies a requested operation | No false success; confirmed value remains |
| EXP-T18 | Service accepts request but never confirms effect | Pending/unconfirmed, no fabricated state |
| EXP-T19 | Manual volume correction races with Nina | Current domain revision wins |
| EXP-T20 | Manual music pause then notification/call ends | Music stays paused |
| EXP-T21 | Ring during either assistant’s active or pending capture | One eligible call view, both grants fenced, no call capture during ringing. See VAL-IT07/09. |
| EXP-T22 | HFP and projection emit same ring | One logical call view, no duplicate answer or dial command |
| EXP-T23 | Call ends, is missed or declined | Neither assistant regains capture without fresh activation and authorization |
| EXP-T24 | USB projection disconnect during call | Native return; only verified surviving HFP call path retained |
| EXP-T25 | Receiver rejects split viewport | Permitted fullscreen + native return, or explicit blocked result |
| EXP-T26 | Minimize and restore Nina persona | Agent/task continuity; no mic grant change |
| EXP-T27 | Persona view crashes | Native shell/cards and Nina runtime independent |
| EXP-T28 | External WebView tries native bridge | Denied |
| EXP-T29 | Lost/stale vehicle speed or gear | Conservative driving-context presentation; never parked assumption |
| EXP-T30 | Gateway disconnect | Dependent context expires; native media and calling remain |
| EXP-T31 | Optional cluster guidance lost | Independent cluster continues; receiver clears stale guidance |
| EXP-T32 | L8 restart mid-card or gesture | New epoch, snapshot reconciliation, no stale card/input |
| EXP-T33 | L7 crash/restart | Applied claims invalid; no blind input before new ack. Since 25 December 2026 (the reviewer's ruling): L7 and L8 are one process in ivx-hmi by the design's decision, so the case is shown for L8's half (`//experience:screen_lost_test`) and is not applicable as written while that holds |
| EXP-T34 | Background notice flood | Bounded, coalesced or expired queue; cancellation/call path responsive |
| EXP-T35 | Policy with unknown priority/class | Config rejected; reviewed fallback remains |
| EXP-T36 | Profile switch with personal card and Nina task | No cross-profile action, display or memory leakage |
| EXP-T37 | Suspend/resume during pending domain request | No command replay; current service snapshot used |
| EXP-T38 | OTA quiescence/restart | Owners drain, grants revoked, compatible schema and new sessions |
| EXP-T39 | Q6A and Pi4 run same contract suite | Same logical decisions, separate availability/performance evidence |
| EXP-T40 | Vehicle comfort simulator enabled | Simulation explicitly labeled; zero live outbound vehicle writes |
| EXP-T41 | Voice/TTS interrupts navigation guidance | Current AUD focus and user intent govern speech, not L8 priority number |
| EXP-T42 | Equal-rank A/90 and B/2, permuted delivery, duplicate, session reset and different cuts | Same cut selects A without incumbent, B if B is eligible incumbent. Reset fences old A. Different cuts obey §5.1 and replay their recorded winners. |
| EXP-T43 | Presentation is accepted but HMI never renders | L8 sees missing ack, expires/recovers; no assumed user confirmation |
| EXP-T44 | Service state changes externally while card is open | Current revision invalidates stale confirmation |
| EXP-T45 | Explicit user changes activity during queued agent card | Obsolete card canceled/deferred; no forced foreground takeover |
| EXP-T46 | RGB disabled or indistinguishable color | Icon, units, labels and native state remain comprehensible |
| EXP-T47 | A ring while Nina speaks; then a press of either dial, the dial held by a card, by a plugin's view and by Nina's temporary binding in turn | Her voice stops at the ring and is not resumed over it. The press accepts the call. The dial's former holder gets it back when the ring is over, with no input replayed (10.1, lines 1 and 2) |
| EXP-T48 | Her name spoken during a call, alone and followed by a command | Nothing: no capture, no wake, no reply, no card; the call's audio reaches no assistant. The call is ended on the screen and by a press (10.1, lines 3 and 4) |
| EXP-T49 | A call ends while a question of Nina's was open when it rang; words that would answer it were spoken during the call | She has the microphone back and is asleep until her name. The question is shown again, still open and unanswered (10.1, lines 5 and 6) |
| EXP-T50 | A ring while Nina holds `Wake`. Then, while it rings: her name alone; her name and a word of the call (answer, reject); her name and anything else; speech without her name; the ring's own sound and the caller's name read out, with no one speaking; a long press of a dial. Then the call answered, and in another run the ring ending unanswered | The service ends `Wake` with the reason `Ringing`; she asks for `CallWord` and for nothing else, and the one grant covers the whole ring. The word of the call is carried out and she says nothing. Her name and anything else: nothing is done, no sentence, and one row that says so and not the words. Without her name: no turn, no row, no answer. The long press refuses nothing. The projected assistant has no route. When the call is answered or the ring ends the service ends the route; she asks for `Wake` only after the one event that the call is over (10.1, lines 3, 7 and 8). Without the echo canceller a word is said in the ring's pauses |

### 16.1 Required evidence tiers

- **Contract/simulation:** policy reducer, event generator, recorded input log and expected deterministic output (including deliberate reordering); no live hardware claim.
- **Integration/desktop:** QML layout, persona view separation and mocked domain services; still not evidence of Q6A GPU fitness (persona shader, content WebEngine) or licensed projection behavior.
- **Board bench:** Pi 4 and Q6A separately, real Elecrow controls and USB, measured sync/focus/latency, display readability, crash/restart and acoustic interactions.
- **Phone/receiver:** per-device approved CarPlay and Android Auto sessions, HFP routing, overlays/viewport and certified constraints; simulator cannot pass receiver acceptance.
- **Vehicle read-only:** authorized actual gateway/KUKSA observations only; never use live actuation as a test shortcut.
- **Human factors/privacy:** assess driving distraction, interaction load, touch target/LED brightness and consent handling; this is not a safety certification claim.

## 17. Architecture decision register

| ADR | Decision | Status |
|---|---|---|
| EXP-ADR-001 | Deterministic L8 separate from L6 Nina and L7 HMI | Established by SW/HMI/AI |
| EXP-ADR-002 | Nina remains an independent agentic black box | Established by HMI/AI |
| EXP-ADR-003 | L8 never owns domain execution/capture/audio authority | Established boundary |
| EXP-ADR-004 | Logical Activity Manager and bounded restoration history | Proposed detail |
| EXP-ADR-005 | Constraints evaluated before ranked attention preferences | Proposed detail |
| EXP-ADR-006 | One authoritative Experience writer per active epoch | Proposed detail |
| EXP-ADR-007 | Snapshot-before-delta and revision-based synchronization | Proposed detail |
| EXP-ADR-008 | Dynamic context binding replaces fixed dial roles | Established HMI v0.2 |
| EXP-ADR-009 | Atomic binding apply barrier; no input during uncertainty | Proposed detail |
| EXP-ADR-010 | Active gesture latching unless invalidated | Established direction; timing open |
| EXP-ADR-011 | Background Nina cannot seize rotary controls | Established direction |
| EXP-ADR-012 | Temporary Nina offers are bounded and revocable | Established direction; lease schema proposed |
| EXP-ADR-013 | Native QML cards, Nina's native persona view and isolated content WebView | Established HMI v0.2; persona corrected by HMI-ADR-030 (2026-12-21) |
| EXP-ADR-014 | Dynamic persona minimization without agent lifecycle coupling | Established HMI v0.2 |
| EXP-ADR-015 | Driving UNKNOWN uses conservative visual policy | Established direction; thresholds open |
| EXP-ADR-016 | No stale restoration or command replay after loss | Established direction |
| EXP-ADR-017 | L7 conservative local fallback only during L8 outage | Proposed detail |
| EXP-ADR-018 | One logical call presentation; capture remains IVX-AUD-owned | Established CON/AUD boundary |
| EXP-ADR-019 | Simulated/live vehicle contexts remain isolated | Established VEH boundary |
| EXP-ADR-020 | No assumption of exact process topology or IPC until inventory | Proposed implementation strategy |
| EXP-ADR-021 | Privacy-minimized volatile experience state | Proposed detail |
| EXP-ADR-022 | While a call is on Nina does not listen, not for her name either; a ring mutes her voice; a press of a dial accepts; ending on the screen and by a press (10.1) | Decided, 25 December 2026; not listening during a call is the owner's own sentence |
| EXP-ADR-023 | While it rings, a call's commands beyond the accepting press are spoken to Nina: a second capture purpose `CallWord` beside `Wake`, asked for by her when the service ends `Wake` with the reason `Ringing`, for the whole ring; after her name the call's two deeds and no other (10.1, line 8; IVX-AUD §9) | Decided by the owner, 25 December 2026 (that the commands are spoken to her); the contract by the architecture's ruling of the same day; not built |

## 18. Open decisions and qualification gates

| Item | Owner | Evidence required before freezing implementation |
|---|---|---|
| Exact shared IPC, schema and authentication | IVX-API / PLT / EXP | Existing AGL, Theia and Nina interfaces; versioned compatibility |
| Process placement and single supervisor | IVX-PLT / EXP | Deployment inventory, crash/update behavior |
| Dial center touch, detent framing, RGB and ack support | IVX-DEV / PLT / HMI | Exact Elecrow hardware, firmware protocol and bench evidence |
| Gesture idle boundary, applying barrier and latency budget | IVX-HMI / EXP / VAL | Recorded hardware traces, missed/doubled detents, UI sync |
| Foreground and call attention policy, human-factors criteria | IVX-HMI / EXP / SEC | Explicit distraction policy and appropriate regulatory review |
| L8 activity data restoration/persistence | IVX-EXP / AI / SEC | Ownership map, profile consent, migration/restart tests |
| Nina adapter endpoints, task lifetime and presentation schema | IVX-AI / EXP | Pinned Nina/Metis/Pi runtime interface audit |
| Approved media/nav/phone capabilities | IVX-INF / API | Actual provider APIs, exact result semantics and revisions |
| Driving context thresholds and trusted signals | IVX-VEH / EXP | Live KUKSA mapping, unit/quality/freshness and failure tests |
| Audio focus and capture timing | IVX-AUD / EXP | Measured graph enforcement and interruption traces |
| The call's word while it rings (10.1, line 8): the purpose `CallWord`, the reason `Ringing` | IVX-AUD / AI / EXP / VAL | The audio service's maker takes the two names or gives others; her wake word on the target does not take the ring or the caller's name read out for her name; with M4's echo canceller, a word said over the ring |
| CarPlay and Android Auto permissible layouts | IVX-CON / HMI | Receiver agreements, certifications and target tests |
| Persona view GPU/memory budget; content WebView availability and isolation | IVX-HMI / PLT / SEC | Persona shader on target GPU and software fallback; WebView module/license, GPU/memory tests and sandbox constraints |
| Perotheia package recovery | IVX-PLT / EXP | Signed package and schema migration power-loss evidence |
| Optional cluster transport and expiry | IVX-HMI / CON / VEH | Receiving cluster timeout/removal agreement |

No parameter value or empirical performance target is silently selected by this revision. The **next review** should approve the state transition reducer and policy precedence, agree minimum API envelopes with IVX-API, and nominate concrete owners for the hardware-specific input barrier and human-factors test.

## 19. Cross-document traceability and revision record

| Authority | Relevant clauses / tests | EXP consequence |
|---|---|---|
| [IVX-SW-001 v0.4](../IVX-SW/IVX_Software_Stack_v0.4.md) | §§2, 4–8, 10/T1–T7 | L8 independence, native continuity, projection/vehicle/focus boundaries |
| [IVX-HMI-001 v0.2](../IVX-HMI/IVX_HMI_Architecture_v0.2.md) | §§2–10, HMI-T01–31 | Voice-first multimodality, hybrid persona/cards/web, CBM and synchronized dials |
| [IVX-AI-001 v0.1](../IVX-AI/IVX_Intelligence_Architecture_v0.1.md) | §§4–11, AI-T01–28 | Nina black-box contracts, task continuity, action authority and privacy |
| [IVX-AUD-001 v0.1](../IVX-AUD/IVX_Audio_Architecture_v0.1.md) | §§3–10, 12–16 | Audio/capture lease authority, call/barge-in, user pause |
| [IVX-PLT-001 v0.1](../IVX-PLT/IVX_Platform_and_Deployment_v0.1.md) | §§4–7 | Stable physical control identity, one supervisor, restart and OTA |
| [IVX-CON-001 v0.1](../IVX-CON/IVX_Connectivity_v0.1.md) | §§3, 5–7 | One phone/call, receiver offers, projection fallback and revoke |
| [IVX-VEH-001 v0.1](../IVX-VEH/IVX_Vehicle_Integration_v0.1.md) | §§4–9 | Quality-bearing vehicle context, read-only operation and cluster independence |
| [Interface register](../../architecture/interfaces/) | Rotary; Nina; domain; lifecycle | EXP specializations of the IVX-API common contract |
| [Architecture decisions](../../architecture/decisions/) | HMI/AI/AUD/VEH registers | Distinguish inherited decisions from proposed EXP details |
| [Validation register](../../validation/) | SW T1–T7 and detailed subsystem cases | EXP-T01–50 are planned additive tests |

**Revision 0.2** reconciles binding and service ownership, causal arbitration, optional capability loss and capture with SW v0.4 and API v0.1. The fixed-role research example remains historical.

**Revision 0.1:** Establishes detailed deterministic L8 ownership, state, policy, activity, presentation, CBM, cross-modal continuity, recovery and acceptance contracts. It does not claim code, formal safety compliance, platform boot, receiver approval, working OTA or completed tests.
