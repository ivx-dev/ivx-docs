# IVX Experience (L8) — Foundation and Engineering Integration v0.1

**Status:** foundational engineering direction and living prototype; not a replacement for the current design baseline.  
**Related:** [Experience Orchestration v0.2](IVX_Experience_Orchestration_v0.2.md), [Software Stack v0.4](../IVX-SW/IVX_Software_Stack_v0.4.md), [System UI Engineering Prototype](../IVX-HMI/IVX_System_UI_Engineering_Prototype_v0.1.md).  
**Initial implementation:** [ivx-hmi](https://github.com/ivx-dev/ivx-hmi); logical component identity `ivx-experience`. Repository, process and production ABI placement remain open.

## 1. Concept

IVX Experience is Layer 8 of the IVX software stack. It represents the current user experience as a coherent relationship among activities, attention, presentations and contextual controls. An activity is not an application or a window: navigation, playback, communication and agent tasks can coexist independently of which surface is visible.

L8 is an explicit architectural component, not a collection of launcher callbacks. It receives observations and intentions, determines admissible experience transitions and exposes a current experience projection. It does not render pixels, manage plugin processes or own functional service state.

The direction is to write the experience domain's rules in Metis linear logic, as **a composition of L8's own** (owner's decision of 24 December 2026, §6.2). It has its own ontology of the user experience, its own built image certified with the car, and it runs on the IVX side. It is not part of Nina's Director and no decision of L8 passes through it. Its inputs arrive as plain facts from its host: the car's state, requests to show a card, audio focus, a person's touch, a plugin attaching or leaving. Nina is one more requester among them, and she is told the result through her port. L8 remains the owner and the only writer of the experience-domain decision. Do not introduce a second permanent policy engine beside it.

This replaces the earlier direction of this section (rules "composed through the Metis Director" of Nina, and the owner's ruling of 22 December read that way), which the owner withdrew on 24 December: "Sorry for previous ruling, I didn't realize its role in the car." Nina stays a mandatory installed component (HMI-ADR-031); the experience logic no longer depends on her process at all, so losing her presenter, model, Pi loop, Director or the network leaves L8 deciding as before. The initial prototype uses a local deterministic implementation in C++ (the reference, §3), not a claim that the composition is operational.

## 2. Component boundaries

```mermaid
flowchart TD
  U[User interaction] --> H[L7 System UI and launcher]
  H -->|Typed selection intent| X[L8 IVX Experience]
  C[IVI Core registry and lifecycle] -->|Readiness and descriptors| X
  X -->|Experience decision| H
  H -->|Prepare and present| C
  H -->|Applied or failed acknowledgement| X
  H --> A[AGL shell adapter and native compositor]
  D[Car state, card requests, audio focus, touch] -. Facts from the host .-> R[Experience composition: linear-logic rules of L8]
  X <-. Decides by .-> R
  N[Nina: her Director, model and port] -. A request like any plugin's .-> X
  X -. The record, as a reading on her port .-> N
```

Arrows are logical contracts, not process topology. The experience composition is L8's own rule engine and the only writer of the screen and focus record; Nina's Director judges her own deeds and writes nothing of the screen. The two exchange messages only.

| Component | Ownership |
|---|---|
| L8 Experience | Activity identity, experience decisions, attention/presentation selection, contextual binding intent and experience projection |
| L7 System UI | Gesture interpretation, registry-driven launcher, layout, rendering, actual presentation/input acknowledgement |
| IVI Core | Discovery, trusted plugin loading, readiness, lifecycle, presentation descriptors and feature generations |
| AGL | Native surface composition, positioning and actual window focus |
| Nina | What she does and says: her own deeds, judged by her own Director as in Nina Live. Toward L8 she is a requester (a card she wants shown, an attention claim) and a reader of the record. She executes no experience rule |
| Experience composition (Metis runtime, IVX side) | The execution of L8's rules: admission in the car's state, who is in front, what becomes of what was displaced, who holds the sound |
| Domain services | Actual functional state, authorization and execution outcomes; audio/capture authority stays with IVX-AUD |

## 3. First implementation: minimal L8

Create a separately identifiable build target and testable component in the existing HMI workspace (suggested name `ivx-experience`). It may be linked into the same host process as Core and System UI initially. Do not require a new daemon, transport or Metis runtime for this increment. Keep Qt Quick, QML, QPluginLoader and Wayland details outside the decision implementation.

Implement a small deterministic reference implementation behind the experience interface. This is the first executable L8, not merely a mock launcher and not the final policy engine. It owns the desired experience state and publishes correlated decisions. Only one decision producer is active at a time.

Initial behavior:

- Start at Home, with Nina expanded (prototype default). Home is a shell-owned presentation.
- Accept explicit selection of a registered eligible presentation by stable identity. Request preparation through L7/Core; commit the applied presentation only after matching acknowledgement. Readiness may be pending; data availability is distinct from lifecycle readiness.
- Home returns to dashboard without automatically stopping unrelated activities or services.
- Accept Nina minimize/restore as a layout intent independent of selected application. Minimization never stops Nina or grants/revokes capture by itself. Restore icon does not grant capture.
- Reject unknown, disabled, failed or removed targets; retain a valid applied presentation or select Home. If a target is registered but not ready, allow preparation and await result.
- On newer selection, removal, failure or generation change, fence older pending decisions; ignore late acknowledgements and reconcile actual shell state. Do not replay old commands.
- Use explicit selection order for this prototype only. No automatic call preemption, audio focus arbitration, dial remapping, autonomous actions or production ontology policies are introduced.

Activity identity and presentation identity remain separate even if the first slice has a simple one-to-one mapping for native selections. An independent projection fixture uses the same selection contract as embedded QML.

## 4. Minimal logical contract

The following names describe semantics, not fixed C++ signatures, wire schemas or a new functional IDL. Reuse existing Core descriptors and Artheia contracts where applicable. Keep the interface asynchronous in semantics even if the first implementation is in-process.

| Exchange | Minimum semantics |
|---|---|
| Registry input | Registry revision; stable feature/presentation IDs; generation; eligibility/readiness and reason; hosting kind |
| Experience intent | Unique request ID, origin, target presentation or Home, or Nina visibility intent; current experience epoch/revision and relevant source scope |
| Experience decision | Decision ID, originating request, session epoch, target identity/generation, desired persona visibility, desired presentation mode; pending/denied reason where applicable |
| Application feedback | Decision ID, session epoch, feature generation, applied/failed outcome and actual presentation identity/layout revision |
| Experience projection | Current epoch/revision, desired and applied presentation, pending decision, activity reference, desired/applied persona state, degraded/readiness status |
| Invalidation | Feature/session removal, changed generation, expiry or restart; fence affected pending decisions and bindings |

L7 calculates actual geometry, selects the approved QML component or external app ID from Core, and acknowledges the applied result. L8 does not carry pixel rectangles or load executable paths. The launcher highlights confirmed selection, may indicate pending selection, and does not present an unacknowledged decision as applied.

For future contextual controls preserve the existing EXP binding identity, generation and applied feedback barrier. Do not implement speculative control mappings now. Functional actions remain distinct from presentation selection and require their own authorized service path.

## 5. Launcher integration

```mermaid
sequenceDiagram
  participant L as L7 Launcher
  participant X as L8 Experience
  participant C as IVI Core
  participant H as Presentation Host
  L->>X: Select registered presentation
  X->>H: Correlated desired presentation
  H->>C: Ensure feature readiness
  C-->>H: Ready or failed
  H->>H: Attach QML or activate external surface
  H-->>X: Applied or failed with decision identity
  X-->>L: Updated experience projection
```

Core registry changes feed both launcher discovery and L8 eligibility. QML buttons submit intents rather than directly changing the application loader or starting a process. The host checks that the decision is still current before attachment; if a superseded operation completes, reconcile and remove its stale presentation. External surfaces require actual compositor readiness before applied acknowledgement. Preserve the existing System UI mockups, including full-width minimized Nina layout.

## 6. Extension points

These are architectural seams, not requests to implement empty subsystems or freeze APIs prematurely.

| Extension | Future direction |
|---|---|
| Decision implementation | Replace the local reference logic with L8's own linear-logic composition (§6.2), hosted on the IVX side; preserve one authoritative decision writer and observable contract |
| Ontology ports | Map concrete typed events, intentions and results into shared abstract vocabulary; define provenance, scope, freshness and downcast bindings |
| Activity model | Concurrent activity lifecycles, interruption, restoration and user intent |
| Attention | Admissibility, bounded claims, visual/input resource arbitration and human-factors constraints |
| Contextual controls | Stable instrument identities, semantic bindings, gesture fencing and applied feedback |
| Audio and capture | Semantic coordination with authoritative audio/capture owners; no direct L8 grants |
| Semantic World | Freshness-qualified beliefs and context, distinct from confirmed service observations and authorization |
| Plugin composition | Admitted domain rules and ontology bindings; verify compatibility and prevent competing resource owners |
| Failure and recovery | Composition host/Core/service failure distinctions (Nina's Director, model and loop are no longer on L8's path), bounded reconciliation, epoch handoff and approved degraded behavior |

The exact ontology, port signatures, linear resources, rule precedence, audio/activity focus policy and runtime integration are intentionally deferred. When introducing the composition, run the same selection contract tests against the new implementation; compare observable decisions and acknowledgements, then switch ownership explicitly. Never silently fall back to an imperative engine for actions requiring unavailable semantic authorization.

### 6.1 From selection order to claims (ruling of 22 December 2026)

The reference decides by explicit selection order (§3). The attention reducer of IVX-EXP Orchestration §5.1 now lives beside it (ivx-hmi `experience/attention/`, moved from ivx-experience) and the two are not yet connected. This section fixes what connecting them means; it is the next L8 increment, not part of M0.

**A request for attention is a claim.** L8 builds the claim; a sender never states its own rank.

| Field | Where it comes from |
|---|---|
| Source | A stable number per registered origin (the launcher, Nina, telephony, each plugin), fixed by the registry's configuration and never by load order |
| Claim ID | Stable within its source. The launcher has one claim, the person's current selection: a newer selection is a new version of it, so two explicit selections never compete and today's behaviour is kept |
| Activity | The stable number of the activity the claim asks to present |
| Rank | Assigned by L8 from the kind of request of the authenticated source: a person's selection is `Explicit`; the classes are those of Orchestration §5.1 |
| Expiry | On an injected monotonic clock that counts through suspend. The applied explicit selection does not expire. Every other claim has an expiry |
| Eligible | The gate's result: registered, enabled, not failed, permitted by the constraints in force, and not yielded (below) |

**A person's selection yields a higher claim; it is not refused by it.** When the person selects something while a higher-ranked claim is presented (an incoming call's screen), L8 marks that claim, at that version, as yielded: it is no longer eligible for the main presentation, and its activity goes on (the call continues). It does not come back at the next tick. A new version from its source (another call) is a new claim and may take the presentation again. Rank alone therefore never defeats an explicit selection.

**A constraint does refuse.** A constraint is part of the gate, not a rank (a required view while reversing, a restriction while driving). An explicit selection that a constraint forbids is answered at once with a denial that names the constraint, and the presentation does not change.

**Any other requester can lose, and is told.** A claim that is eligible and does not win is deferred: its requester receives a decision that says so and names the activity presented. It stays in the cut and wins when it is the best claim, until its expiry. At expiry the requester is told it expired. A claim is never applied after its expiry.

**Before the cut:** one session per source, events applied in sequence within a session, a superseded session's claims dropped (the reference already fences generations; claims are fenced the same way). The cut, the clock value, the incumbent and the winner are recorded so that a decision can be replayed.

**Tests that come with it:** the existing reference and System UI scenarios unchanged; a requester deferred behind an explicit selection, then expiring unapplied; a call taking the presentation from an explicit selection, the person selecting something else, and the call not returning until a new call; a constraint denying an explicit selection; the winner's feature removed and the cut recomputed; the same cut in every delivery order giving the same winner.


### 6.2 L8 is a composition of its own (owner's decision of 24 December 2026)

The owner, to revisor, who works the car's ontology, and confirmed to the controller with the order to change this documentation: "On IVI Experience L8: this part is not innate to Nina. We use linear logic to simplify rather complicated interworking of parts. So first we do the simple implementation in linear logic, connect it to the Nina port just in case to inform Nina what's happening, but as for me it's completely separate composition which automates experience part. No need to go through director on Nina. Sorry for previous ruling, I didn't realize its role in the car. So basically we need kind of ontology on the user experience, and we do the ruling through linear logic, and we get the input from the car states, requests for visualizing the cards, audio focus, and whatever is entering there."

**Why it is the simpler cut** (revisor's reading, accepted):

| Point | What it settles |
|---|---|
| Its own image | Nina's Director is opened from her personality's image. Experience rules placed there would ship inside an installable character and go down with her dialogue. A composition of L8's own has its own image, certified with the car |
| Loss of Nina | The experience logic must survive losing the model, the Pi loop or the network (22 December). A composition that never touches Nina's process has that without further work |
| Ownership | L8 owns the experience-domain definition (§1). An ontology of its own is that ownership made concrete |
| The language fits | What is in front and who holds the sound are each one resource: one holder at a time, handed over and given back. A rule consumes the focus from one thing and gives it to another, so two things cannot be in front at once |

**The one risk and its discipline: each fact has one writer.** Two engines must be told the same car (what sounds, what is open, the car's state). So:

- The experience composition is the only writer of the screen and focus record (HMI §20.1, §20.10).
- Nina's requests enter it as inputs like any other plugin's, with no path of their own. She never decides the screen.
- Nina is told the result through her port, as a reading. This is more than a courtesy: her rules already read what is in front of the person and what plays, which is how "pause it" or "close that" finds its target. The feed is built properly from the start.
- L8 decides what is in front and what sounds. Nina decides what she does and says.

**The ontology, small:**

| Part | Holds |
|---|---|
| Things that ask for attention | a card, an audio source, Nina's panel, an alert |
| Places | in front, docked, Home |
| Audio states | playing, lowered, paused |
| The car's states | parked, started, driving (and not known, taken as driving) |
| Inputs, each a plain fact from the host | the car's state; a request to show a card; an audio focus request or change; a person's touch (open, dismiss, Home); a plugin attaching or leaving |
| State | what is in front, what is docked, who holds audio focus, whether Nina's panel shows |
| Conclusions | put up, dock, withdraw, grant or lower the sound, return to Home; one event to Nina's port |
| Class tables | kinds of claim and their rank (a person's request over a plugin's own idea, urgent over plain); which kinds are withheld while driving |

Priorities come from an explicit table and never from weights, so the same input always gives the same screen. The claim rules of §6.1 stand as written and become rules of this composition.

**Order of work:**

1. Port what exists. `Reference.cpp` decides three things today: which presentation is selected, Home, and whether Nina's panel shows. Exactly those are written as rules and held equal to the C++ on recorded cases, before ownership moves (§6, L8-P07).
2. The cards: the claim and the record of HMI §20.10 are the composition's input and output.
3. Audio focus, which the audio service reports today (IVX-AUD §19). The audio service keeps its own authority and enforcement.
4. The reading on Nina's port.

**Where it lives:** in ivx-hmi beside `experience/`, not in Nina's ontology repository. revisor writes the ontology, the rules and their traces; the IVX side hosts the engine.

**Open:** how the rule engine (a C library) is embedded in the Experience class or beside it, as a node with its own address in the ledger (HMI §20.10) or linked in; this is an IVX decision, not yet taken. Whether any ranking would lean on the runtime's weighted choice: it must not (the table above). Nothing here is built yet.

## 7. Engineering acceptance

| ID | Evidence required | Status |
|---|---|---|
| L8-P01 | Independently build/test L8; initial Home and explicit selection without Qt Quick or feature-specific policy | PASS (record 2026-12-21) |
| L8-P02 | Launcher uses L8 for two registered feature identities and Home; no direct loader selection path | PASS (host SITL) |
| L8-P03 | Pending, applied and failed selection distinguished; delayed readiness and stale acknowledgement tests | PASS (host SITL) |
| L8-P04 | Removal/failure and rapid selection reconcile to valid presentation; no stale input/action replay | PASS (host SITL) |
| L8-P05 | Nina minimize/restore independent of active presentation; no runtime stop or capture grant | PASS (host SITL) |
| L8-P06 | Same contract for embedded and external fixture presentations; actual AGL evidence tracked in UI-P06–09 | OPEN (contract accepts `external`; no compositor yet) |
| L8-P07 | Decision implementation replaceable through the boundary; no policy duplicated in QML or Core | OPEN. No policy is duplicated in QML or Core, but the boundary is not yet replaceable as tested: `submit()` returns its decision synchronously and the host polls `projection()`, and the contract test constructs `Reference` directly and compares its English reason strings, so it cannot run against a Director adapter |

Coding agents should inspect current Core APIs, implement the smallest compatible typed boundary, add Bazel targets and regression tests, integrate with the System UI prototype, and record exact revisions, commands and observed results. Do not expand the current lifecycle PR solely to implement this new increment. Do not claim real Metis, projection or board qualification from host tests.

## 8. Open engineering record

Initial entry, 2026-12-21: foundational direction and prototype contract recorded. No code, tests or Metis port implementation performed. Decisions still open: concrete API naming, process placement, ontology vocabulary and composition, mandatory Nina failure semantics, focus policy, timing and production qualification. Reconcile the future semantic execution model with EXP v0.2 and parent designs through explicit review; do not silently supersede their existing invariants.

Entry 2026-12-21, the first executable L8.
- **Revision:** [ivx-hmi #3](https://github.com/ivx-dev/ivx-hmi/pull/3), initial commit `12441af` on `0e0ba2f`. This entry records the pre-merge run. See the 22 December follow-up for the merged revision.
- **Code:**
  - `experience/` is the Bazel target `//experience:experience`, with no Qt dependency. `Experience.h` holds the §4 contract as plain C++ values: registry input, intent, decision, feedback and projection. `Reference.{h,cpp}` is the deterministic reference implementation, the single decision writer.
  - It runs linked into the System UI host process; no daemon, transport or Metis.
- **Commands:**
  - `scripts/bazel test //experience:reference_test`: PASS. It covers Home at start, denials, pending until a matching acknowledgement, foreign and late acknowledgements ignored, fencing by a newer selection, failure keeping the applied presentation, generation-change fencing, removal selecting Home, failed targets denied, and persona intents independent of the presentation.
  - `//tests/system-ui:system_ui_test`: PASS, 10/10 runs. It covers L8-P02–P05 through the real launcher (see the System UI prototype §8).
- **Behavior as built:**
  - L7 executes a decision only while it is still L8's pending decision, and acknowledges it with the decision ID and the feature generation.
  - Core generations change at discovery and on failure.
  - Activity identity is `activity:<feature>`, one-to-one with native selections. Activities end when their feature is removed, fails, is disabled or changes generation, never on Home.
- **Limitations:**
  - Denial reasons use feature IDs, not display names.
  - The `external` kind is accepted by L8, but L7 acknowledges it as failed until the compositor work (UI-P07).
  - No Metis adapter yet; the contract tests are meant to run against it before ownership switches.

### 24 December 2026 — L8 as its own composition

The owner withdrew the direction "experience rules run in Nina's Director" and decided a separate linear-logic composition for L8 (§6.2; §1, §2 and §6 changed with it). No code changed: the reference stays the only decision writer. L8-P07's "replaceable through the boundary" now means replaceable by that composition. The same change is recorded in UX Architecture §5.2, Orchestration EXP-P01, IVX-AUD §19 and the Practice Review's decision 5.

### 22 December 2026 — Merged host reference

[Host CI](https://github.com/ivx-dev/ivx-hmi/actions/runs/50916858342) passed at [d551f13](https://github.com/ivx-dev/ivx-hmi/commit/d551f133a9ace85b040466fd5fb167d3925da552), merged unchanged in [75d179e](https://github.com/ivx-dev/ivx-hmi/commit/75d179e9b1d2de25859dc1b431cc8794e77c584a). Run `scripts/bazel test --lockfile_mode=error //experience:reference_test //tests/system-ui:system_ui_test` in that checkout.

- The [reference](https://github.com/ivx-dev/ivx-hmi/blob/d551f133a9ace85b040466fd5fb167d3925da552/experience/Reference.cpp) assigns a stable process-local epoch per instance. Registry input and projection revisions advance independently. A fresh process can reuse an epoch. Test process restart within the same boot before relying on the epoch across IPC.
- The [host](https://github.com/ivx-dev/ivx-hmi/blob/d551f133a9ace85b040466fd5fb167d3925da552/system-ui/PresentationHost.cpp) checks decision currency across reentrant calls. Home requires confirmation. An absent observation cannot confirm Home. Measured layout must accompany the observed presentation.
- L8-P06 and L8-P07 remain OPEN (see §7). Preserve one policy writer when porting to Metis. The [proposed fault model](../../architecture/IVX_Practice_Review_v0.1.md#fault-model-for-decision-5) separates presenter loss from loss of semantic authority. This run exercised neither a live Director nor an AGL compositor.

### Audio integration companion — 22 December 2026

The next executable increment is specified in [IVX-AUD §19](../IVX-AUD/IVX_Audio_Architecture_v0.1.md#19-l8-experience-integration--initial-executable-increment). Wire typed activity context and confirmed audio observations to the existing L8 reference and System UI; functional clients request leases directly from AUD. Visual selection is independent of audio focus. Preserve applied control binding fences, independent revisions and native audio recovery. Future Metis composition is an extension seam, not a second writer. AUD-EXP-P01–P08 are NOT_RUN; no audio implementation evidence is implied.
