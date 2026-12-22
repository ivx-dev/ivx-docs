# IVX Experience (L8) — Foundation and Engineering Integration v0.1

**Status:** foundational engineering direction and living prototype; not a replacement for the current design baseline.  
**Related:** [Experience Orchestration v0.2](IVX_Experience_Orchestration_v0.2.md), [Software Stack v0.4](../IVX-SW/IVX_Software_Stack_v0.4.md), [System UI Engineering Prototype](../IVX-HMI/IVX_System_UI_Engineering_Prototype_v0.1.md).  
**Initial implementation:** [ivx-hmi](https://github.com/ivx-dev/ivx-hmi); logical component identity `ivx-experience`. Repository, process and production ABI placement remain open.

## 1. Concept

IVX Experience is Layer 8 of the IVX software stack. It represents the current user experience as a coherent relationship among activities, attention, presentations and contextual controls. An activity is not an application or a window: navigation, playback, communication and agent tasks can coexist independently of which surface is visible.

L8 is an explicit architectural component, not a collection of launcher callbacks. It receives observations and intentions, determines admissible experience transitions and exposes a current experience projection. It does not render pixels, manage plugin processes or own functional service state.

The long-term direction is to express experience domain rules using Metis linear logic, composed through the Metis Director and shared ontology ports. Concrete domains upcast events and intentions into abstract semantic ports. The ontology supplies the common vocabulary and admissibility relationships; the Director executes composed logic. L8 remains the owner of the experience-domain definition even when its reasoning executes within the Director. Do not introduce a competing permanent imperative policy engine.

This is a proposed evolution of EXP v0.2, particularly EXP-P01/P05 and the existing L6 independence model. Nina is intended as a mandatory logical component. Track the presenter, Pi loop, Metis Director and Semantic World separately for supervision and health. Independent delivery remains subject to UCM compatibility and recovery policy. Production dependency, offline operation and failure policies require coordinated EXP/SW/AI review. The initial prototype uses a local deterministic implementation, not a claim that the target Metis integration is operational.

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
  D[Domain observations and intentions] -. Future ontology ports .-> M[Metis Director within Nina]
  N[Pi agentic loop and Semantic World] -. Semantic inputs .-> M
  X <-. Future experience domain composition .-> M
```

Arrows are logical contracts, not process topology. The target Director executes L8 domain rules; the diagram does not imply two simultaneous policy writers.

| Component | Ownership |
|---|---|
| L8 Experience | Activity identity, experience decisions, attention/presentation selection, contextual binding intent and experience projection |
| L7 System UI | Gesture interpretation, registry-driven launcher, layout, rendering, actual presentation/input acknowledgement |
| IVI Core | Discovery, trusted plugin loading, readiness, lifecycle, presentation descriptors and feature generations |
| AGL | Native surface composition, positioning and actual window focus |
| Nina / Metis | Agentic proposals, semantic reasoning and future composed execution of experience rules |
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
| Decision implementation | Replace the local reference logic with an adapter to the Metis Director; preserve one authoritative decision writer and observable contract |
| Ontology ports | Map concrete typed events, intentions and results into shared abstract vocabulary; define provenance, scope, freshness and downcast bindings |
| Activity model | Concurrent activity lifecycles, interruption, restoration and user intent |
| Attention | Admissibility, bounded claims, visual/input resource arbitration and human-factors constraints |
| Contextual controls | Stable instrument identities, semantic bindings, gesture fencing and applied feedback |
| Audio and capture | Semantic coordination with authoritative audio/capture owners; no direct L8 grants |
| Semantic World | Freshness-qualified beliefs and context, distinct from confirmed service observations and authorization |
| Plugin composition | Admitted domain rules and ontology bindings; verify compatibility and prevent competing resource owners |
| Failure and recovery | Director/LLM/Core/service failure distinctions, bounded reconciliation, epoch handoff and approved degraded behavior |

The exact ontology, port signatures, linear resources, rule precedence, audio/activity focus policy and runtime integration are intentionally deferred. When introducing Metis, run the same selection contract tests against the new implementation; compare observable decisions and acknowledgements, then switch ownership explicitly. Never silently fall back to an imperative engine for actions requiring unavailable semantic authorization.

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

### 22 December 2026 — Merged host reference

[Host CI](https://github.com/ivx-dev/ivx-hmi/actions/runs/50916858342) passed at [d551f13](https://github.com/ivx-dev/ivx-hmi/commit/d551f133a9ace85b040466fd5fb167d3925da552), merged unchanged in [75d179e](https://github.com/ivx-dev/ivx-hmi/commit/75d179e9b1d2de25859dc1b431cc8794e77c584a). Run `scripts/bazel test --lockfile_mode=error //experience:reference_test //tests/system-ui:system_ui_test` in that checkout.

- The [reference](https://github.com/ivx-dev/ivx-hmi/blob/d551f133a9ace85b040466fd5fb167d3925da552/experience/Reference.cpp) assigns a stable process-local epoch per instance. Registry input and projection revisions advance independently. A fresh process can reuse an epoch. Test process restart within the same boot before relying on the epoch across IPC.
- The [host](https://github.com/ivx-dev/ivx-hmi/blob/d551f133a9ace85b040466fd5fb167d3925da552/system-ui/PresentationHost.cpp) checks decision currency across reentrant calls. Home requires confirmation. An absent observation cannot confirm Home. Measured layout must accompany the observed presentation.
- L8-P06 and L8-P07 remain OPEN (see §7). Preserve one policy writer when porting to Metis. The [proposed fault model](../../architecture/IVX_Practice_Review_v0.1.md#fault-model-for-decision-5) separates presenter loss from loss of semantic authority. This run exercised neither a live Director nor an AGL compositor.

### Audio integration companion — 22 December 2026

The next executable increment is specified in [IVX-AUD §19](../IVX-AUD/IVX_Audio_Architecture_v0.1.md#19-l8-experience-integration--initial-executable-increment). Wire typed activity context and confirmed audio observations to the existing L8 reference and System UI; functional clients request leases directly from AUD. Visual selection is independent of audio focus. Preserve applied control binding fences, independent revisions and native audio recovery. Future Metis composition is an extension seam, not a second writer. AUD-EXP-P01–P08 are NOT_RUN; no audio implementation evidence is implied.
