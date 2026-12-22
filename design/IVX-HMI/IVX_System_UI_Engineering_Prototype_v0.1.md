# IVX System UI — Engineering Prototype v0.1

**Status:** implementation-oriented living prototype; not a production specification or validation result.  
**Implementation:** [ivx-hmi](https://github.com/ivx-dev/ivx-hmi), building on [PR #2](https://github.com/ivx-dev/ivx-hmi/pull/2).  
**Traceability:** [HMI v0.2](IVX_HMI_Architecture_v0.2.md), HMI-WP03/WP10, HMI-T26–28; [Experience](../IVX-EXP/), [Platform](../IVX-PLT/), [Connectivity](../IVX-CON/), [Implementation roadmap](../IVX-IMP/). Related: the [UX architecture draft](IVX_UX_Architecture_v0.3-draft.md) and the [Qt Interface Framework exploration](IVX_Qt_Interface_Framework_Exploration_v0.1.md).

> **22 December engineering update.** The [current integration record](#22-december-2026--host-and-persona-boundary) supersedes the original system-plugin, WebView and embedded-persona assumptions in §§1–6. The embedded panel describes the host fixture only. Nina's presenter is a mandatory native component in its own supervised window (merged in ivx-hmi #4). The number of update units remains open.

## 1. Purpose and scope

Build the persistent native Qt Quick System UI, not a standalone launcher or replacement compositor. The prototype establishes the visual shell and contracts between launcher, IVI Core, L8 and AGL by executable iteration. Use Bazel and existing pinned Qt tooling. Begin with stub feature backends and a Nina presentation fixture; preserve existing generator and Core tests. No real receiver, microphone, LLM or vehicle dependency is required for the first slice.

Nina is one mandatory logical component, not an optional voice accessory and not a feature plugin discovered by IVI Core. Her persona component is her native view in its own window, started with L8 and supervised by the System UI (HMI-ADR-031). Her agent (the Pi agentic loop, Metis and Semantic World; the `panel.v1` server) is supervised by the platform. How many artifacts she is delivered as, and which of them update together, is open ([practice review X1](../../architecture/IVX_Practice_Review_v0.1.md#ten-cross-cutting-findings)). This is a proposed evolution of the existing baseline's native-independence wording, not an amendment to it. Minimizing Nina never stops her runtime. Mandatory installation does not imply mandatory cloud availability or permission to bypass policy during failure. Production dependency/degraded-operation decisions remain with the owning architecture; UCM retains deployment authority.

## 2. Visual reference and mockups

![Original IVX cockpit concept](../../assets/ivx-cockpit-concept-v0.6.png)

Preserve the asymmetric original layout, not a left sidebar or a full-width bar above expanded Nina. Reference display: 1280 × 400 logical pixels. The following orthographic wireframes are implementation guides; exact dimensions, typography and theme tokens are provisional. The original image governs visual character; the minimized state is a new agreed behavior.

### A — Home, Nina expanded

```text
+---------------------------------------------------------+----------------------+
| Home | Nav | Media | Phone | Vehicle | 13:33 | Status   | Nina          [ — ]  |
+------------------+-------------------+------------------+                      |
|                  | Media             | Vehicle          | Persona visualization|
| Navigation       | artwork / controls| range / state    |                      |
| map + maneuver   +------------+------+-----+------------+ Conversation         |
|                  | Appointment| Coffee stop| Activity   | Suggested actions    |
| ETA / distance   |            |            |            |                      |
+------------------+------------+------------+------------+----------------------+
```

Nina occupies the entire right region. Its 64 px header (her name and the minimize control) is drawn by the System UI; her own window covers the 370×336 below it. Top bar belongs only to the main region. Navigation spans both dashboard rows; media and vehicle occupy the upper right; three contextual cards occupy the lower right. Cards are supplied by registered features, not hardcoded functional implementations in the shell.

### B — Home, Nina minimized

```text
+--------------------------------------------------------------------------------+
| Home | Navigation | Media | Phone | Vehicle |      13:33 | Status | [Nina mic] |
+------------------------+--------------------------+----------------------------+
|                        | Media                    | Vehicle                    |
| Navigation             | artwork / controls       | range / state              |
| map + maneuver         +-----------------+--------+-------+--------------------+
|                        | Appointment     | Coffee stop    | Activity           |
| ETA / distance         |                 |                |                    |
+------------------------+-----------------+----------------+--------------------+
```

No persistent right rail remains. Both top bar and application surface expand. Pressing the upper-right Nina mic icon restores the persona panel; it does not by itself grant microphone capture. Preserve conversation and activity across the transition.

### C — Full native application, Nina expanded

```text
+---------------------------------------------------------+----------------------+
| Home | [Navigation] | Media | Phone | 13:33 | Status    | Nina          [ — ]  |
+---------------------------------------------------------+                      |
|                                                         | Persona              |
|       Full native navigation map / plugin QML           |                      |
|       replaces dashboard cards                          | Conversation         |
|                                                         |                      |
+---------------------------------------------------------+----------------------+
```

### D — Independent projection, Nina minimized

```text
+--------------------------------------------------------------------------------+
| Home | Nav | Media | Phone | [Projection] |       13:33 | Status | [Nina mic]   |
+--------------------------------------------------------------------------------+
|                                                                                |
|            CarPlay OR Android Auto independent Wayland surface                 |
|            (receiver fixture initially; no real receiver claim)                |
|                                                                                |
+--------------------------------------------------------------------------------+
```

Projection also needs expanded-Nina geometry, subject to receiver-approved viewport constraints. If dynamic resize is unsupported, report the limitation and qualify an approved alternative; do not silently crop, distort or cover the shell. Home returns to the dashboard. Native full presentations and projection are distinct hosting modes, not separate launcher implementations.

### Initial geometry fixture

Use a root RowLayout: main ColumnLayout (TopBar + ApplicationSurface) and optional full-height PersonaPanel. Example expanded geometry with no outer margins: main width 910, Nina width 370, top bar height 64, application rect (0,64,910,336). Minimized: main width 1280, application rect (0,64,1280,336), mic button inside top bar. These numbers are suggested test fixtures, not fixed design requirements. Actual geometry comes from the rendered layout and is shared with the AGL adapter. Home uses a responsive asymmetric grid; navigation spans two rows. Avoid absolute pixel positioning of individual controls. The persona panel reserves the region for Nina's native Qt Quick view (HMI §5.1, HMI-ADR-030). Her view is a separate window that the System UI places over the area below its header (370×336 at (910,64) in the expanded fixture); one process cannot embed another's Wayland surface, so the panel itself only shows the fallback text while her window is absent. Native QML cards and the separate on-demand content WebView follow HMI §5.1. Use a placeholder first, never privileged external web content.

## 3. Logical decomposition

```mermaid
flowchart TD
  U[User input] --> L[Launcher and shell controls]
  L --> E[L8 presentation policy]
  E --> H[System UI layout and presentation host]
  C[IVI Core registry and lifecycle] --> L
  C --> H
  E --> C
  H --> Q[Embedded Qt Quick content]
  H --> A[AGL shell adapter]
  Q --> W[System UI Wayland surface]
  A --> G[Native AGL compositor]
  W --> G
  P[Independent app or projection surface] --> G
```

| Owner | Responsibility |
|---|---|
| System UI / L7 | Persistent shell, launcher, layout manager, presentation host, status, input interpretation, applied layout acknowledgement |
| IVI Core | Generic registry, plugin lifecycle, feature APIs and host-owned UX projections |
| L8 | Activity, attention, contextual controls and presentation selection; not raw gesture interpretation |
| Feature | Declares available presentations and supplies QML or approved external surface identity |
| AGL shell adapter | Translates selected layout into supported surface role, activation and geometry requests |
| AGL compositor | Final surface composition, positioning, window focus and input routing |
| Platform / UCM | Supervision of Core and independent functional daemons; verified deployment |

The launcher is a persistent subsystem of System UI. Home is a shell-owned entry; other buttons derive from Core's validated registry. Nina is a special persistent presentation, not an ordinary foreground app. The layout manager owns QML geometry, not attention policy. The presentation host creates/destroys QML instances and coordinates external surfaces; it does not own service state.

## 4. Provisional launcher and presentation contracts

Implement the smallest typed contract needed by the prototype; names below are illustrative, not frozen ABI or new functional IDL. Use stable IDs, not translated labels or array indexes. Artheia remains authoritative for functional contracts.

| Contract | Minimum information / behavior |
|---|---|
| Application descriptor | feature ID, display name, icon reference, launcher visibility/order, availability and reason, mandatory/optional classification, presentation IDs |
| Presentation descriptor | stable ID, owning feature, kind (card/full/external; the persona is not a Core presentation), approved QML component reference or external app ID, supported region/size constraints, readiness |
| Registry snapshot | revision, feature generations, validated descriptors; change notification; reject duplicates and stale registrations |
| Layout descriptor | revision, Nina expanded/minimized, main/top bar/application/persona rectangles, selected presentation IDs and region constraints |
| Selection request | request ID, origin, selected feature/presentation, current activity/layout generation; selection is not authorization for domain effects |
| Activation result | correlated request ID, feature generation, readiness or failure reason; distinguish loaded, ready, visible and active |
| Applied presentation | decision ID, layout revision, feature generation and actual region; report failures rather than claiming success. The input binding acknowledgement is not implemented yet (the reference L8 has no control bindings) |
| Shell lifecycle | initializing, ready, degraded, stopping; initial Home layout, mandatory feature readiness, fallback and restart reconciliation |

Registry exposes a Qt model suitable for QML binding. A launcher button submits selection through the experience boundary; it never calls QPluginLoader or starts a process. For M0 use a deterministic L8 fixture behind the same boundary, explicitly labelled as a fixture. Keep actual L8 policy and existing dial binding/acknowledgement semantics intact. Do not invent a second policy engine.

Selection sequence: user selects Radio → L7 interprets gesture → typed selection request → L8 selects presentation → Core ensures feature readiness → host attaches QML → shell acknowledges applied presentation. For external windows, wait for compositor/surface readiness before acknowledging. A newer decision or removed feature invalidates an older pending activation. Failure returns to a valid Home/previous presentation; no stale input, action or mic grant replay.

## 5. Process and lifecycle model

Target hierarchy (not all implemented in M0): platform supervisor manages IVI Core; Core loads trusted native app .so through QPluginLoader and owns its associated isolated backend process. Backend hosts presentation adaptation, future WASM and Metis LLP/RPC bridge. App/backend share a logical activation/deactivation transaction; functional daemon is independently installed and supervised by Theia or systemd, one owner per process. Radio playback may survive closing Radio UI. A native in-process app crash can terminate Core; do not claim isolation from QPluginLoader. Shell/Core process co-location is acceptable for initial trusted prototype, subject to review. Backend stubs are sufficient now. Actual child-process cleanup, restart and production admission remain separate qualification tasks.

## 6. Native AGL integration

Keep AGL as the only Wayland compositor. Initial approach: one persistent Qt Quick shell surface, registered using the supported AGL shell protocol. Embedded QML cards and full presentations are internal content, not independent Wayland windows. Nina is the exception (HMI-ADR-031): her view is a separate Wayland client, started and supervised by the System UI under `ivx.persona/1` and placed over the persona region. Its app_id comes from her component manifest (`ivx-nina` is the test fixture's). The System UI owns that region's geometry, visibility and header. A persona decision is acknowledged as applied only when her window reports the size and visibility that were asked for. A Wayland client cannot see its own global position, so under Wayland she reports no position (`nopos`) and the position is the requested one, not an observed one. Under AGL the compositor positions her window by app_id; which client binds `agl_shell` is open. External applications (including projection) supply separate surfaces over the application region; the top bar and Nina must remain accessible. The shell adapter requests roles, activation and geometry; the compositor owns actual placement/focus. The `agl-shell.xml` in the AGL 22.0.1 SDK declares `agl_shell` version 11: `set_background`, `set_panel`, `ready` and `activate_app` (v1), `app_state` events (v3), `set_activate_region` (v4), `deactivate_app` (v5), `set_app_float` and `set_app_normal` (v6), `set_app_fullscreen` (v7), `set_app_output` (v8), `set_app_position` (v9), `set_app_scale` (v10) and `set_app_split` (v11). It has no event that reports a window's geometry: `app_state` reports started, terminated, activated and deactivated only. Check each request against the compositor implementation in the image before relying on it. Reference: https://docs.automotivelinux.org/ and https://github.com/ivx-dev/ivx-hmi.

`set_activate_region` takes effect only before `ready`, and it disables `set_panel`; it cannot resize the application area when Nina is minimized or restored. The candidates for moving and resizing a second window after start are `set_app_float` (which also gives the initial position and, for an app that floats itself, must precede its first surface commit), then `set_app_position` and `set_app_scale`, all of which act on floating windows only. Demonstrate the expanded and minimized transitions with them on the compositor. Because the protocol reports no geometry back, placement evidence for UI-P08 and UI-P10 has to come from outside it (a compositor screenshot or debug output). A compositor change that would close the gap is drafted (an `app_geometry` event in `agl_shell` version 12, written with the nina-car work; not compiled). The order decided on 22 December 2026: `nopos` stays the working contract; the patch is first carried in meta-ivx, built and tested in the emulator as part of UI-P08; only a tested patch is offered to AGL, by the owner, who signs it off. Until then document the blocker before changing compositor code. No replacement compositor. For projection, qualify receiver viewport, touch mapping, focus, audio and microphone ownership separately; fixture surfaces do not establish CarPlay/Android Auto support. Projection and Nina microphone grants are independent, revocable and never restored by merely changing layout.

## 7. Implementation increments and evidence

| ID | Increment / acceptance | Status |
|---|---|---|
| UI-P01 | Host Qt shell at 1280×400; compare screenshot to A; original asymmetry, no left rail | PASS for measured geometry (host SITL, record 2026-12-21). Screenshots are saved for a person to look at; no test compares them |
| UI-P02 | Registry-driven buttons for two independently generated plugins; add/remove entry without shell source edits; reject duplicate identity | PASS (host SITL, record 2026-12-21) |
| UI-P03 | Home cards and full native presentation switch; preserve shell and Nina; unavailable plugin fallback | PASS (host SITL, record 2026-12-21) |
| UI-P04 | Minimize/restore Nina; compare A/B screenshots; bar and content expand, top-right mic restores panel, no mic grant or agent restart | PASS for layout (host SITL, record 2026-12-21). Mic grant and agent restart NOT_RUN: the fixture has no capture path and no agent, and `captureGranted` is a constant `false` |
| UI-P05 | Delayed readiness, stale activation, backend failure and removal while active; no stale presentation or input binding | PASS for presentation (host SITL, record 2026-12-21). Input binding NOT_RUN: there are no bindings yet |
| UI-P06 | Native AGL Wayland shell startup and Home; record actual protocol/version and compositor logs | NOT_RUN |
| UI-P07 | Independent test Wayland client; activate/deactivate, correct region, focus/touch and Home return | NOT_RUN |
| UI-P08 | Resize independent fixture through both Nina states; verify actual geometry and input mapping, no shell overlap | NOT_RUN |
| UI-P09 | Projection fixtures for CarPlay/Android Auto; validate selection, unavailable fallback and mic separation; real receiver qualification separate | NOT_RUN |

P01–P05 may run in host SITL; P06–P09 require actual AGL compositor (QEMU acceptable for initial evidence). Offscreen tests cannot qualify Wayland behavior. Preserve existing Core/generator regression tests. Record screenshot artifacts, commands, exact commits, environment, protocol versions, expected/observed results, logs and limitations. No board qualification is implied.

## 8. Living engineering record

Update this document alongside implementation PRs. Record date, experiment ID, code/document revisions, command, environment, result (PASS/FAIL/BLOCKED/NOT_RUN), evidence links, limitations and next action. Refine descriptors from working code, with migration notes; do not silently change agreed layout or architecture. Escalate conflicts to owning HMI/EXP/PLT/CON/AI design rather than declaring a new baseline.

Initial entry (2026-12-21): agreed visual states and provisional contract recorded; no build, rendering, protocol or receiver tests performed for this document. Open: actual Core API, process placement, pinned AGL geometry support, persona view integration, production mandatory-Nina failure policy and receiver-approved viewports.

Entry 2026-12-21, UI-P01–P05 in host SITL.
- **Revision:** [ivx-hmi #3](https://github.com/ivx-dev/ivx-hmi/pull/3), initial commit `12441af` on `0e0ba2f`. This entry records the pre-merge run. See the 22 December follow-up for the merged revision.
- **Environment:** GCC 15.3.0 (AGL 22.0.1 SDK), Qt 6.12.0, offscreen with Qt Quick's software renderer.
- **Commands:**
  - `scripts/bazel test --lockfile_mode=error //...`: 6/6 PASS.
  - `--runs_per_test=10` for `//tests/system-ui:system_ui_test` and `//tests/lifecycle:lifecycle_test`: 10/10 PASS each.
  - `scripts/ci host`: exit 0. `reports/system-ui/*.png` holds the screenshots.
- **What was observed** (gestures are mouse clicks on the real items):
  - Geometry is measured from the items. Expanded: application (0,64,910,336), top bar (0,0,910,64), Nina (910,0,370,400). Minimized: application (0,64,1280,336), with the mic at the top right.
  - Launcher buttons come from Core for two generated plugins (radio, receiver). A third plugin is added and removed at run time with no shell edit, and a duplicate identity is refused.
  - The Radio card sits in the media slot. L7 attaches the full presentation while the decision is still L8's pending one, and L8 marks it applied only after L7's measured feedback (state C). Home brings the card back and stops nothing.
  - Unknown and disabled targets are denied and the reason is shown.
  - Delayed readiness: the selection stays pending, and Home or a newer selection fences it without attaching. A backend crash, a QML failure after readiness, and removal while active all reconcile to Home, and the other feature is unharmed.
  - The mic restores the panel only. `captureGranted` is a constant `false` in this fixture, so this shows the layout path, not a capture decision.
- **How the descriptors work in code:**
  - A feature's manifest carries a `ui` block: name, icon, order, launcher, mandatory, and presentations with kind `full`/`card` and a card region (navigation | media | vehicle | context). Discovery checks it as part of the identity.
  - Core gained `present(id, kind)` and feature generations (new at discovery and on failure).
  - The launcher reaches full presentations only through L8 intents. Which card goes in which Home slot, and starting a card's backend, is decided by L7 in this slice; L8 denies card targets.
- **Limitations:**
  - Offscreen only; no Wayland qualification.
  - Navigation, Vehicle and the context slots show "no feature", because Radio is the only Snapshot route in the contract, so mockup parity is partial.
  - Nina's panel is a placeholder.
- **Next:** UI-P06–P08 under the AGL compositor in QEMU (the ivx-emu image). Then the Nina panel: per the user's decision of 2026-12-21, it is Nina's native Qt view (now built from the `nina-car` repository, whose Qt sources descend from nina-kiosk `qt/`) adapted to 370×336 below the System UI's header, not a WebView.
- **Bench display (22 December 2026):** the Raspberry Pi 4 drives an HP L2208w over HDMI at 1680×1050 (the stock AGL `weston.ini` rotates that output by 90°, which the IVX image removes). Until the 1280×400 panel and the Radxa board arrive, the product screen is a 1280×400 slice of that monitor: the System UI, as the shell's background client, draws its scene at a fixed origin and leaves the rest black, and the activation region lies inside the slice. No display mode is changed. Geometry on the bench is slice coordinates plus the origin; on the real panel the origin is zero. Not yet run on the board.

### 22 December 2026 — Host and persona boundary

[Host CI](https://github.com/ivx-dev/ivx-hmi/actions/runs/50916858342) passed at [d551f13](https://github.com/ivx-dev/ivx-hmi/commit/d551f133a9ace85b040466fd5fb167d3925da552). The tree merged unchanged in [#3](https://github.com/ivx-dev/ivx-hmi/commit/75d179e9b1d2de25859dc1b431cc8794e77c584a). Reproduce with `scripts/ci host`. The [host scenarios](https://github.com/ivx-dev/ivx-hmi/blob/d551f133a9ace85b040466fd5fb167d3925da552/tests/system-ui/main.cpp) cover reentrant replacement and measured layout, including a 376 px application height after resizing to 1280×440. UI-P01–05 stay scoped to the offscreen host.

[ivx-hmi #4](https://github.com/ivx-dev/ivx-hmi/pull/4) supervises the presenter through `ivx.persona/1` ([PersonaComponent](https://github.com/ivx-dev/ivx-hmi/blob/59cf576977eef497a29e5e073fc7ff8f8277eed8/system-ui/PersonaComponent.h)). [Host CI passed](https://github.com/ivx-dev/ivx-hmi/actions/runs/51024149556) at `f1dac02` with a fixture presenter; `59cf576` added `nopos` for a Wayland presenter (size and visibility checked, position requested only), and the branch merged to main as `b95941d` on 22 December. While the presenter is down, the host acknowledges a persona decision on the layout alone; L8 cannot yet tell that from a visible persona (EXP-R04). The readiness timeout, placement watchdog, reply validation and restart delay are host mechanisms. The [automotive build](../../research/nina/automotive-split.md) stages `nina-car --ivx-control` separately. The intended expanded window occupies (910,64,370,336) below the System UI header. Keep cards in IVI Core. A missing presenter should be visible as unavailable even if the remaining layout succeeds. The presenter side of the contract is on nina-car `main` at `4f0bdd0` (22 December 2026): `nopos` under Wayland, tested against a headless compositor in its CI, and reconnection to a core that restarts on the same socket. No IVX repository pins nina-car yet; that pin comes with the image work.

UI-P06–09 remain NOT_RUN here. For the proposed UI-P10, verify the supervised surface through expansion, minimize, restart and projection under the pinned AGL compositor. Record actual visibility, geometry, focus and input destination independently of the child reply. See [practice review X3 and X8](../../architecture/IVX_Practice_Review_v0.1.md#ten-cross-cutting-findings).

### L8 implementation companion

Use [IVX Experience Foundation v0.1](../IVX-EXP/IVX_Experience_Foundation_v0.1.md) for the initial separately testable L8 component and selection/acknowledgement contract. The deterministic L8 fixture described above is the initial reference implementation behind that boundary, not policy embedded in the launcher. Future Metis composition replaces its decision implementation without introducing a second writer.
