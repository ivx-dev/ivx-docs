# IVX architecture checked against practice v0.1: an AI agent on board

**Date:** 22 December 2026.
**Docs baseline:** `main` at 6aaf6c3. The open PR #14 (`design/nina-native-persona`) was taken into account; nothing it already fixes is repeated here.
**Status:** findings and recommendations, not new normative decisions. Decisions the owner has already taken are marked as decided.

## Why this review

Between 9 and 22 December 2026 the following were built and run:

- the System UI (L7);
- a first executable L8;
- IVI Core with generated feature plugins;
- an own AGL amd64 image under QEMU, with RPM packaging, Mender, Theia, KUKSA and Godwit dials;
- Nina in the launcher as a mandatory component in her own window.

This review reads every current design document against that experience. The question is what having an AI agent on board an infotainment system means in practice, and where the architecture says something else, says nothing, or is confirmed.

## What was built: the evidence base

| Area | What exists | Where |
|---|---|---|
| Image and update | AGL 22.0.1 `agl-ivi-demo-qt` with an IVX overlay, under QEMU:<br>• RPM packaging, Theia RPMs (TIPC, etcd), Mender client with theia-release/app/swp and `rpm` update modules, development PKI;<br>• a side-package RPM installed through Mender;<br>• 1280×400@60 pinned from the kernel command line to a screenshot test; ivx-shell replaces the demo homescreen;<br>• nina-core 0.7.1 installed. | meta-ivx-emu, ivx-emu/emu (local, not yet published) |
| Vehicle signals | VSS 6.0-agl (1291 leaves) published into KUKSA Databroker 0.7.1 by path (v2 API), with a host console and an in-guest socket for tests. | ivx-flexgw-sim, `emu/ivxemu/vehicle.py` |
| Dials | Two Godwit 240×240 dials over hidraw, both ways: ring, text and face out; turn, press and release in. | `emu/ivxemu/godwit.py`, `tests/test_dials.py` |
| L7, L8, IVI Core | • System UI (L7) with a registry-driven launcher and Home cards.<br>• L8 reference: Qt-free, single decision writer, epoch/decision/generation fencing, acknowledgement of measured geometry.<br>• IVI Core: Qt plugin `.so` plus one backend process per feature, generated from Artheia. | ivx-hmi #2 (merged), #3 |
| Nina component | Contract `ivx.persona/1`:<br>• the System UI starts her with L8 from a manifest;<br>• it supervises her (restart backoff 0.25–4 s, a truthful "Nina is restarting…" in her region);<br>• it places her own window over 370×336 at (910,64);<br>• it acknowledges persona decisions only when her window reports `applied`. | ivx-hmi #4 (`system-ui/PersonaComponent.h`) |
| Nina's view | `nina-car --ivx-control`: her native Qt Quick view (presenter only, typed gRPC `panel.v1`), frameless, app_id `ivx-nina`. | nina-kiosk `qt/` a0ffdda |
| Host demo | The System UI with the real `nina-car` (fake panel) in a nested 1280×400 X display:<br>• placed at exactly 370×336+910+64;<br>• minimize unmaps her window with the same pid, and the mic restores her;<br>• after a kill, the fallback shows and a new process comes back in place; the Radio presentation is untouched;<br>• killed while minimized, she comes back hidden. | this review (screenshots not committed) |
| Transport measurement | Over QtGrpc/HTTP2 a server-stream event arrives before its unary reply in about 45% of rounds (150/150 delivered, through QEMU NAT). | `ivx-qml-grpc-check` |

Two user decisions shape this review:

- **21 Dec 2026:** the persona is Nina's native Qt view, not a WebView. This is PR #14.
- **22 Dec 2026:**
  - Nina is both updatable like a plugin (through Mender) and a separate window placed by the layout manager.
  - She is mandatory and loaded with L8, not discovered by IVI Core; with no plugin marketplace yet, she is integrated as a component.
  - No cards over her face; every card is a separate plugin loaded by IVI Core.

## Summary: ten cross-cutting results

Each row names the findings it groups; the finding IDs are in the registers below.

| # | Result | Severity | Findings |
|---|---|---|---|
| X1 | **Nina on board is two deployables and a component, not one "system plugin".**<br>• nina-core: an image RPM, a systemd user service, the `panel.v1` server.<br>• the persona view: `nina-car`, its own process and window, supervised and placed by the System UI under `ivx.persona/1`.<br>The documents call her optional/external, "hosted" internal content, or a plugin containing the Pi loop and Metis. None says who supervises which part. | blocker | HMI-R01, R03, R04, R05; AI-R01, R02, R20; PLT-R05, R06; EXP-R05, R12, R19 |
| X2 | **The image cannot yet run the view against its own core.**<br>• nina-core 0.7.1 in the image has no `panel.v1` gRPC server (built without `-tags grpc`).<br>• No recipe installs `nina-car`.<br>• meta-ivx still installs the old WebEngine kiosk `ivx-nina-kiosk`. | blocker | AI-R03, R04; HMI-R06 |
| X3 | **Window placement under AGL is unsolved.**<br>• Only one client can bind `agl_shell`; today ivx-shell does, at v4, and activates every app full-screen.<br>• Placing a persona window beside an application needs float/position (agl_shell v6/v9) or split (v11), and a decision on who the shell client is.<br>• A client cannot see its own position under Wayland, so the `applied` line is a self-report; the acknowledgement must come from the compositor/shell side.<br>This blocks UI-P06..P09 and L8-P06. | blocker | HMI-R02; PLT-R03, R04; EXP-R08; SEC-R07 |
| X4 | **There is a second presentation writer.**<br>• Nina's core keeps a revisioned screen record (`panel.v1` SetScreen: guests, open guest, stage), writable by any of her screens.<br>• It shows cards, pages and stage media (video, photos) inside her region, outside L8 and outside any driving gate.<br>• The car view at 6d6b49b still drew her tools' cards over her face. | blocker | EXP-R01, R02, R09; AI-R08, R09; HMI-R07, R08; PLT-R16; API-R05; SEC-R10 |
| X5 | **Microphone authority is not enforced.**<br>• nina-core opens capture itself (`parec`/`arecord` in `internal/audio/capture.go`) and changes the graph (`pactl move-source-output`, `module-echo-cancel`, `set-default-sink`): a second AEC and a second graph writer.<br>• Any panel client can set mic, wake-word and noise prefs.<br>• The car view leaves out "senses" only by a build flag, and the persona process inherits the System UI's environment and PipeWire socket.<br>• Lip sync and speaker direction have no defined source on board. | blocker | AUD-R01, R02, R03; AI-R06, R07; EXP-R10; HMI-R13; SEC-R09 |
| X6 | **What is updatable, and what keeps it compatible, is undefined.**<br>• PLT-003 seeds one complete group and puts UCM in charge, but practice and the user's decision have Nina and plugins updated on their own through Mender.<br>• The Mender `rpm` path bypasses UCM, has no artifact verify key, and reports no rollback; the Theia modules flip `current` before any UCM hand-off.<br>• Contracts that gate compatibility live outside Artheia: `ivx.persona/1`, `panel.v1`, the backend handshake, and a whole-model contract hash with no major/minor.<br>• Qt plugin ABI ties every plugin and the view to the base's exact Qt.<br>• An endless restart never reaches a rollback. | major | PLT-R01, R02, R07, R08, R09, R10, R11, R14; API-R01, R04; AI-R11; SEC-R03 |
| X7 | **There are two Qt builds.**<br>• ivx-hmi's hermetic Bazel build (Qt 6.12.0 installer SDK, no qtgrpc/qtimageformats) cannot be deployed and cannot build Nina's view.<br>• The image needs a BitBake/CMake build against AGL's Qt.<br>• The host demo needed her own Qt build and a library path; an inherited `LD_LIBRARY_PATH` would load the wrong Qt into her process. | major | HMI-R10; PLT-R13; IMP-R02; VAL-R02 |
| X8 | **Practice found invariants the specs lack:**<br>• open the stream, then read state, then replay (G3);<br>• sinks may re-enter `submit`; L7 rechecks currency after every Core/QML call; execution runs from the event loop;<br>• list models update in place (a model reset sent clicks to the wrong launcher button);<br>• acknowledge measured geometry only;<br>• epochs must not repeat after a restart. | major | EXP-R06, R07, R13, R14; API-R06; AI-R16; HMI-R18; PLT-R15 |
| X9 | **Vehicle write paths and development credentials ship in the image.**<br>• AGL's own HVAC and audiomixer services own 6 actuators.<br>• KUKSA v1 Set stores targets independently of v2 providers.<br>• The broker trusts KUKSA's public development JWT key.<br>• The simulator token has `actuate` scope and runs as root.<br>• The demo vehicle echoes every actuator by default (target-echo is not evidence).<br>• Nina's fake demo says "Done: 22 degrees". | blocker for the read-only premise | VEH-R01..R06; HMI-R16, R17; SEC-R04, R05; AI-R14; VAL-R03 |
| X10 | **Evidence tiers and status are out of date.**<br>• No tier exists for the AGL QEMU image, the only place agl-shell placement can be qualified.<br>• Roadmap, inventory, layer tables and repo locations predate the work.<br>• No record entries exist for d551f13 (L8 fencing, re-entrancy) or the persona component. | major | VAL-R01, R04, R05; IMP-R01, R03..R06; PLT-R17, R18; EXP-R17, R18; HMI-R19 |

## Decisions for the owner

These cannot be settled by the documents' authors alone. The first recommendation is the reviewer's.

1. **Nina's screen record in the car (X4).**
   - *Recommended:* in the car build her record covers her face and conversation only. Stage and guest pages are off until an L8 adapter admits them as offers.
   - Alternative: L8 becomes a writer of her record.
2. **The agl-shell client (X3).**
   - *Recommended:* the System UI binds `agl_shell` itself (v9+) and replaces ivx-shell, so the layout owner is also the placer.
   - Alternative: ivx-shell places windows on the System UI's request.
3. **Microphone in the car profile (X5).**
   - *Recommended:* nina-core takes a capture stream granted by IVX-AUD and opens no device itself. One AEC owner. The persona process gets no PipeWire capture access.
4. **Nina's update unit and recovery (X6).**
   - *Recommended:* the Nina component (nina-core + `nina-car` + manifest) is one Mender side-package set, admitted through a compatibility record (`panel.v1`, `ivx.persona/1`, base Qt). A restart budget turns a crash loop into a Mender rollback.
   - PLT-003 names side packages as a delivery class instead of "one complete group".
5. **What "mandatory" means (X1).**
   - *Recommended:* always installed, started and supervised, but never a gate on L8 or native controls. Any experience rule run by Metis inside Nina has a deterministic L8 fallback. EXP-Foundation L13/L15 currently place L8 rules in Nina's Director.
6. **Display link:** HDMI or DSI for the panel (PLT-R19). The emulator already assumes DSI-1 for the board.
7. **Licence:** nina-core is declared GPL-3.0-only. In a signed, locked OTA image, GPLv3 installation-information terms apply (PLT-R21, AI-R19).

## Findings registers

Each finding uses these fields:

- **Severity:** blocker, major or minor.
- **Type:**
  - **C:** contradicted by practice;
  - **G:** gap, not covered;
  - **O:** outdated;
  - **R:** risk.
- **Kind of correction:**
  - **record:** an engineering-record update, made directly on main;
  - **PR:** a foundational design change;
  - **decision:** needs the owner, listed above.

Line numbers refer to `main` at 6aaf6c3.

### HMI and native infotainment (IVX-HMI v0.2, System UI prototype v0.1, IVX-INF v0.1)

| ID | Sev | T | Where | Finding and recommendation | Kind |
|---|---|---|---|---|---|
| HMI-R01 | blocker | C | Prototype §6 L138 | **Finding:** "Embedded QML cards, full presentations and Nina are internal content, not independent Wayland windows". Nina is now a separate Wayland client (N4).<br>**Recommendation:** add HMI-ADR-031: the persona is a mandatory component in its own process and window, contract `ivx.persona/1`. The System UI owns geometry, visibility and the 64 px header; the compositor places her by app_id. | PR (decided) |
| HMI-R02 | major | G | Prototype §6 L138-140 | **Finding:** only set_background, ready and activate are listed; the pinned agl-shell is v11.<br>**Recommendation:** add float/position/split to the investigation; add UI-P10 (persona placed by app_id through expand, minimize and projection). | record + decision 2 |
| HMI-R03 | major | C | Prototype §1 L11 | **Finding:** "Nina … mandatory system plugin (including its Pi agentic loop, Metis…)".<br>**Recommendation:** name both deployables, nina-core and the persona component, with their compatibility via `panel.v1` and `ivx.persona/1`. | record (decided) |
| HMI-R04 | major | G | HMI §4 L88-90; Prototype §3 L101-109 | **Finding:** supervision owners are incomplete.<br>**Recommendation:** add System UI → persona view, Core → feature backends, platform → Core process and nina-core. A System UI crash ends L7, L8 and Core and orphans the persona. | record |
| HMI-R05 | major | G | Prototype §4 L117-126 | **Finding:** there is no persona contract row.<br>**Recommendation:** add the `ivx.persona/1` row and the prototype failure policy; add tests for a restart during a pending decision and for a stale `applied`. | record |
| HMI-R06 | major | R | Prototype record | **Finding:** host tests used the reference `ivx-persona` fixture. The real `nina-car` now speaks the contract (a0ffdda) and passed the host demo, but is not in the image. | record |
| HMI-R07 | major | C | HMI §5 L96, §13 L273/288; INF §5 L182 | **Finding:** "Nina presence … contextual cards"; an `IVX.Intelligence` card template.<br>**Recommendation:** cards are IVI Core plugins (N5); Nina sends typed card data only; the persona region shows face and conversation. | PR (decided) |
| HMI-R08 | major | G | HMI §5.2 L122 | **Finding:** "Nina may request presentation" does not cover her own revisioned screen record (X4). | decision 1 |
| HMI-R09 | major | G | HMI §6.1 L148, §7.2 L219 | **Finding:** the car view expects the dial as Tab/Backtab/Return key events. Focus belongs to the compositor, and no dial code exists in ivx-hmi.<br>**Recommendation:** L7 translates the dial into typed `panel.v1` selections, or grants focus under an applied binding. | PR |
| HMI-R10 | major | G | Prototype §1 L9; HMI §13 L288 | **Finding:** two Qt builds (X7).<br>**Recommendation:** add a compatibility contract (same Qt minor, same module set), a target build in CI, and persona tests in the QEMU tier. | record + decision |
| HMI-R11 | major | R | Prototype §1 L11; HMI §12 L267 | **Finding:** the persona's independent update and UCM authority are not reconciled with PLT-003 (X6). | decision 4 |
| HMI-R12 | minor | O | Prototype §2 L33, wireframes | **Finding:** the header belongs to the System UI, not Nina. Her view is 370×336 at (910,64). | record |
| HMI-R13 | minor | G | HMI §5.1 L104 | **Finding:** lip-sync level and speaker direction must reach the view through `panel.v1` from the core or IVX-AUD; the view never captures audio. | PR (small) |
| HMI-R14 | minor | O | HMI §12, §17 L392; INF §1 L16 | **Finding:** gRPC/protobuf and QtGrpc are selected for the Nina panel and AGL services; qtimageformats was added. | record |
| HMI-R15 | minor | O | INF §5 L184 | **Finding:** "persona and on-demand content WebViews" should read "persona view and content WebView". | record (add to #14) |
| HMI-R16 | major | R | INF-01 L20, §2 L55, §4.5 L163, INF-T13 | **Finding:** AGL already owns 6 actuators, and KUKSA v1 Set is a second path (X9). | PR (with VEH) |
| HMI-R17 | minor | G | INF §3.2 L85 | **Finding:** a restarting provider meets its own stale claim; it must retry, and this is not an ownership dispute. | record |
| HMI-R18 | minor | G | Prototype §8 | **Finding:** add "update registry models in place, never reset during interaction". | record |
| HMI-R19 | minor | O | Prototype L165, L186 | **Finding:** PR status and "Nina's panel is a placeholder" are out of date. The persona component is in #4. | record |

### Experience, L8 (IVX-EXP Orchestration v0.2, Foundation v0.1, architecture/ interfaces and diagrams)

| ID | Sev | T | Where | Finding and recommendation | Kind |
|---|---|---|---|---|---|
| EXP-R01 | blocker | C | ORCH L79, L506 (EXP-ADR-006); FND L48 | **Finding:** "one authoritative writer". Nina's SetScreen record writes guests, open guest and stage in her region without L8 (X4). | decision 1 |
| EXP-R02 | major | G | ORCH L193-197, L336-337; IFR L18 | **Finding:** `panel.v1` carries no request ID, activity, priority, expiry or admission result. `Do(Action{action,arg})` is a free-text method name, and a card's `Act` calls the plugin directly.<br>**Recommendation:** add a mapping table `panel.v1` → EXP contracts with the gaps marked; the Nina adapter (WP08) owns the translation. | record + PR |
| EXP-R03 | major | O | ORCH L63, L333-337; IFR L14/L18; DGR L13 | **Finding:** no Nina↔L8 contract exists.<br>**Recommendation:** add as-built rows for `panel.v1`, `ivx.persona/1` and the C++ L8 contract; redraw the diagram with the persona placement path. | record |
| EXP-R04 | major | G | FND L72; ORCH L40, L382 | **Finding:** persona availability is not an L8 input. A decision made while she is down is acknowledged as plain Applied.<br>**Recommendation:** feed none/starting/ready/restarting to L8 and acknowledge "degraded"; specify upstream `ivx.persona/1` lines (status, request restore) as intents. | PR + code |
| EXP-R05 | major | R | FND L13, L15 vs ORCH L28 | **Finding:** if L8 rules run in Nina's Director, every Nina crash (she was killed twice in tests) is an L8 outage. | decision 5 |
| EXP-R06 | major | C | ORCH L352 | **Finding:** "snapshot first, then deltas" does not hold on split stream/unary transports (G3).<br>**Recommendation:** specify the client protocol; add a per-epoch sequence or snapshot cursor; ask `panel.v1` for one. | PR |
| EXP-R07 | major | G | FND L96 | **Finding:** the re-entrancy invariants (X8) are missing; make them normative for any Metis adapter. | record |
| EXP-R08 | major | G | FND L96; ORCH L189 | **Finding:** the persona acknowledgement is a self-report, and its rectangle is not compared with what was sent. The L8 External path is a stub.<br>**Recommendation:** require compositor evidence per app_id. | PR (X3) |
| EXP-R09 | major | R | ORCH L283-285 (P08) | **Finding:** stage video, photos and guest pages in her window are not gated by driving context.<br>**Recommendation:** add an EXP-T case "Nina opens a video while driving state is unknown". | decision 1 |
| EXP-R10 | major | G | ORCH L29, L38, L201, L291 | **Finding:** the capture prefs are writable through `panel.v1`, and `Status.hearing` is Nina's own belief (X5).<br>**Recommendation:** take the indicators from AUD. | decision 3 |
| EXP-R11 | major | G/O | ORCH L209, L222, L230-263 | **Finding:** the dial hardware is Godwit over hidraw (emulator evidence), and there is no binding code.<br>**Recommendation:** add a "focus-navigation binding" kind for the persona window. | record + PR |
| EXP-R12 | minor | R | ORCH L88, L404 | **Finding:** L7 supervises the persona view; its package must not install another launcher for `ivx-nina`.<br>**Recommendation:** split ORCH L382 into core crash, view crash and session loss. | record |
| EXP-R13 | minor | R | ORCH L96 | **Finding:** the epoch is an in-process counter that restarts at 1, while Nina's epoch is her start time in Unix ms.<br>**Recommendation:** make the epoch unique per boot. | code + record |
| EXP-R14 | minor | O | ORCH L97; FND L69-70 | **Finding:** as built, the decision ID is the ordering, and intents carry the epoch only.<br>**Recommendation:** define `experienceRevision` accordingly. | record |
| EXP-R15 | minor | G | ORCH L31, L142 | **Finding:** activities are `activity:<feature>` only; Nina's tasks share no activity identity. | record + decision |
| EXP-R16 | minor | R | ORCH L155-160, L230, §12.2 | **Finding:** arbitration ticks, the 17-field binding descriptor and 46 tests are specified, none built.<br>**Recommendation:** add an as-built section and mark the unbuilt parts deferred. | record |
| EXP-R17 | minor | G | ORCH L486-491 | **Finding:** add an "emulated target (AGL QEMU)" evidence tier, and note that the host persona tests used a fixture. | record |
| EXP-R18 | minor | O | EXR L154; FND L132-135 | **Finding:** record entries are missing for d551f13 and the persona component. | record |
| EXP-R19 | minor | O | ORCH L20 | **Finding:** "independently minimizable WebView" is left untouched by #14, and "hosted" is ambiguous; she runs in a separate process and window, placed by L7. | record (add to #14) |
| EXP-R20 | minor | C | ORCH L201 | **Finding:** the prototype has two fixed layout states (constants 1280/64/370), with measured acknowledgement; "dynamic" remains a target. | record |

### Intelligence and Nina (IVX-AI v0.1, research/nina, research/agl)

| ID | Sev | T | Where | Finding and recommendation | Kind |
|---|---|---|---|---|---|
| AI-R01 | major | C | components.md L51; models/README L11; AI-P03 L27 | **Finding:** nina-core is an image package (meta-ivx `IMAGE_INSTALL`), not an optional external dependency. | record + decision 5 |
| AI-R02 | major | G | AI §6; L227; WP05 L235 | **Finding:** no process/window model is given; "ivx-hmi owns web persona hosting and cards" is wrong.<br>**Recommendation:** cite `ivx.persona/1`. | PR (decided) |
| AI-R03 | major | R | PR #14 §6 | **Finding:** the view the documents assume is not deployed: no `nina-car` recipe, and `ivx-nina-kiosk` (WebEngine, wants the removed homescreen) is still installed. | record |
| AI-R04 | major | C | research/nina L22, L34 | **Finding:** the image's nina-core 0.7.1 pins fsttm-live 20261215 and has no `panel.v1` server; G3 was measured against a host build of `panel/grpc`.<br>**Recommendation:** pin a release built with `-tags grpc`. | record + action |
| AI-R05 | major | G | AI L92; research/nina L72 | **Finding:** the view authenticates with a static bearer token from env or argv, over h2c TCP or a unix socket.<br>**Recommendation:** in the car, unix socket only, with peer-credential check. | PR |
| AI-R06 | major | C | AI-P09 L33, §8 L188, L58, L88 | **Finding:** nina-core opens capture through PipeWire's pulse server itself, with no lease (X5). | decision 3 |
| AI-R07 | minor | G | AUD L210; AI §6 L168 | **Finding:** the car exclusion of "senses" is required by design, but no replacement source for lip sync or direction is defined. | PR (small) |
| AI-R08 | major | C | models/README L22; research/nina L7; AI §4.2, ADR-005 | **Finding:** cards are IVI Core plugins (N5); `ui_card` and guest cards are not rendered in the car; there is no typed path for choice/confirm cards. | PR (decided) |
| AI-R09 | major | R | AI §6 L168, L139 | **Finding:** two revisioned writers (X4), and stage video bypasses AI-T13. | decision 1 |
| AI-R10 | major | G | AI L79, L206, L212 | **Finding:** no health signal reaches L7/L8 when the core dies; the core is `Restart=on-failure` with no readiness.<br>**Recommendation:** map `Status.mind`/`ears` to NinaHealth. | PR (small) |
| AI-R11 | major | C | AI L223, ADR-015; integration L32; PLT-003 L53 | **Finding:** update path and activation are undefined (X6); the persona contract checks no version. | decision 4 |
| AI-R12 | major | G | models/nina L42 | **Finding:** no car profile exists: the image runs her desktop config (home map, radar, her own MPD as a second media player). | PR + decision |
| AI-R13 | major | G | AI §10 L202 | **Finding:** she runs per Linux account with keys in the home directory; occupant profile, account and Nina home are not mapped, and there is no key-provisioning path. | decision |
| AI-R14 | major | R | ADR-010 L292, L194 | **Finding:** AI-T11 must deny Nina's token on both v1 Set and v2 actuation (X9). | record + test |
| AI-R15 | minor | O | research/nina L7, L34, L46, L73 | **Finding:** `panel.v1` is typed gRPC with no maps; persona facts, CardView and audio are still HTTP only. | record |
| AI-R16 | minor | G | AI §4 L90 | **Finding:** add the stream/state/replay rule (G3). | record |
| AI-R17 | minor | O | AI §15 L302, L306 | **Finding:** the source audit, view ctests and the QML probe on the emulator exist. | record |
| AI-R18 | minor | O | integration.md L22, L27, L50-69 | **Finding:** Theia and Mender are in the factory base, TIPC is in the kernel, and the real layers are meta-ivx and meta-ivx-emu. | record |
| AI-R19 | minor | G | integration.md L38-44 | **Finding:** no licensing row exists for nina-core (GPL-3.0-only, bundled onnxruntime and sherpa-onnx). | decision 7 |
| AI-R20 | major | G | AI-P06 L30, ADR-003 L285; FND L15/L28 | **Finding:** what "mandatory" means. | decision 5 |

### Platform, software stack, system (IVX-SW v0.4, IVX-PLT 001/002/003, SYS v0.6, DEV v0.3, README)

| ID | Sev | T | Where | Finding and recommendation | Kind |
|---|---|---|---|---|---|
| PLT-R01 | blocker | C | PLT-003 L37, L51, L53 | **Finding:** "one compatible group" contradicts the independent Nina and plugin updates.<br>**Recommendation:** add a table of update units (delivery route, restart owner, recovery set). | decision 4 |
| PLT-R02 | major | G | PLT-003 L98; PLT-COM-07 L23 | **Finding:** compatibility-relevant contracts live outside Artheia.<br>**Recommendation:** list each with its owner, version and mismatch rule. | PR |
| PLT-R03 | blocker | G | SW L102; PLT-001 L115; PLT-003 L33 | **Finding:** ivx-shell binds agl_shell v4 and activates every app full-screen; the single agl_shell client cannot place the persona. | decision 2 |
| PLT-R04 | major | R | PLT-002 L70; PLT-001 L121 | **Finding:** placement must be confirmed by the shell or compositor, not echoed by the client. | PR |
| PLT-R05 | major | C | PLT-002 L56-62 | **Finding:** the process table misses the as-built topology: L8 and Core inside the System UI, backends as Core children, the view as a System UI child, nina-core as a user service. | record |
| PLT-R06 | major | C | SW L66-74; PLT-001 L112-117; PLT-003 L57 | **Finding:** the System UI launches Nina from manifest `exec`/`env` and restarts her forever.<br>**Recommendation:** name the owner, take `exec`/`env` out of the updatable payload, and add a restart budget. | PR |
| PLT-R07 | major | G | PLT-003 L123-127 | **Finding:** there is no update-hold interface for the in-process supervisors; a Mender install races the restart loop. | PR |
| PLT-R08 | major | C | PLT-003 L50 | **Finding:** the Theia supervisor lives inside the switched tree (`/opt/theia` = `releases/…`). | PR |
| PLT-R09 | major | C | PLT-001 L129; PLT-003 L119 | **Finding:** theia-swp flips `current` itself; the UCM state script is not installed and would run after the flip; `theia-app` overlays the live release. | PR |
| PLT-R10 | major | G | PLT-003 | **Finding:** add "side package" (Mender `rpm` module, no rollback) as a delivery class. | record |
| PLT-R11 | major | C | PLT-003 L100, L88 | **Finding:** Theia RPM scriptlets run `setcap` and `useradd`; nina-core is repackaged with `SKIP_FILEDEPS`. | decision |
| PLT-R12 | major | C | PLT-003 L86, L96 | **Finding:** the Theia supervisor does not start without a device certificate, so UCM and recovery are absent before provisioning. | PR |
| PLT-R13 | major | C | PLT-002 L88 | **Finding:** two Qt builds (X7).<br>**Recommendation:** build ivx-hmi against the AGL SDK sysroot (as Theia does) and add a target CI job. | PR |
| PLT-R14 | major | R | PLT-003 L48 | **Finding:** a base Qt bump invalidates every plugin and the view; publish them as a matched set. | record |
| PLT-R15 | major | O | PLT-COM-03 L19, L32, L72 | **Finding:** QtGrpc is selected, and the client ordering rule applies (G3). | record |
| PLT-R16 | major | G | PLT-002 L70 | **Finding:** SetScreen vs L8 (X4). | decision 1 |
| PLT-R17 | major | O | SW L32-43; SYS L59-70 | **Finding:** the layer table should read L6 Agentic intelligence, L7 HMI & IVI Core, L8 IVX Experience, L9 incl. Nina as a mandatory component; Mender sits next to UCM. | PR (decided by owner's stack) |
| PLT-R18 | major | C | SW L140; README L17; PLT-001 L10 | **Finding:** L8 lives in `ivx-hmi/experience`; AI is nina-live plus nina-kiosk `qt/`; the platform work is in meta-ivx-emu and emu; there is no ivx-platform. | record + decision |
| PLT-R19 | major | C | SW L102; SYS L40; DEV L212 | **Finding:** HDMI vs DSI-1. | decision 6 |
| PLT-R20 | minor | O | SW L109-110, L122; DEV L213; PLT-003 L47 | **Finding:** the dials are USB HID over hidraw (still to confirm on the Elecrow firmware); the kernel needs HIDRAW, UHID and TIPC. | record |
| PLT-R21 | minor | R | PLT-001 L82 | **Finding:** GPL-3.0 nina-core in a locked OTA image. | decision 7 |

### Security, audio, connectivity (IVX-SEC v0.1, IVX-AUD v0.1, IVX-CON v0.1)

| ID | Sev | T | Where | Finding and recommendation | Kind |
|---|---|---|---|---|---|
| AUD-R01 | blocker | C | AUD L41/56, L61, L76, L216; SEC L17/29 | **Finding:** nina-core captures and rewires the graph itself (X5); a second AEC.<br>**Recommendation:** add a test where nina-core's `pactl`/`arecord` is denied. | decision 3 |
| AUD-R02 | major | G | AUD L210; SEC-T13 L195 | **Finding:** the persona process holds no capture permission, enforced by PipeWire/WirePlumber client policy or a separate uid, not only by a build flag.<br>**Recommendation:** add a package check: no `senses`, no `parec`. | record + PR |
| AUD-R03 | major | G | AUD L150, L210; SEC L119 | **Finding:** the header mic glyph only restores the panel; `captureGranted()` is hard-coded false.<br>**Recommendation:** either a non-mic glyph, or a glyph whose state follows AUD's capture snapshot; decide whether a tap is a fresh activation sent to AUD. | decision |
| AUD-R04 | minor | O | AUD L173 | **Finding:** the lease IPC candidate is gRPC on a unix socket with SO_PEERCRED. | record |
| SEC-R01 | major | C | #14 SEC §7, SEC-T10 | **Finding:** "authenticated local channel", but the token is optional, static, in env or argv, over h2c.<br>**Recommendation:** in the car, unix socket in a 0700 directory, peer credentials or a 0600 token file, refuse to start without auth, no TCP or web panel. | PR |
| SEC-R02 | major | G | SEC §7-8 | **Finding:** the component manifest accepts any path, a relative `exec` and any `env` (including `LD_PRELOAD`, `QT_PLUGIN_PATH`) on the full System UI environment, with no signature.<br>**Recommendation:** root-owned read-only manifest, absolute `exec` in a read-only prefix, env allowlist (`NINA_*`) on a minimal base, her own uid. The host demo needed a library path override for exactly this reason. | PR |
| SEC-R03 | major (release) | C | SEC-P11 L35, L149, SEC-T21 L203; CON L111 | **Finding:** no `ArtifactVerifyKey`, `rpm -U` without signature enforcement, the public docker.mender.io certificate, and a path that bypasses UCM. | decision 4 |
| SEC-R04 | major | R | SEC-WP02 L168, SEC-T23 L205 | **Finding:** development artefacts in the image: the KUKSA dev key, the simulator token (`read provide actuate`, to 2030, root), the dev fleet CA, the console token.<br>**Recommendation:** add an image QA check. | record |
| SEC-R05 | major | C | SEC L147, SEC-T16 L198 | **Finding:** enforcement must cover v1 Set and v2 actuation; AGL actuator providers must not reach a live bus; change the demo line "Done: 22 degrees". | PR (with VEH) |
| SEC-R06 | major | C | SEC L141, L70 | **Finding:** the dials are identified by Espressif's generic VID:PID plus a product string; there is no hidraw udev restriction, and UHID lets any process fake a HID device.<br>**Recommendation:** identity = port path + serial + allowlist; no UHID in a car image. | record + BSP |
| SEC-R07 | major | G | SEC §7; CON L122 | **Finding:** app_id is self-claimed; dial input reaches her through Wayland keyboard focus.<br>**Recommendation:** bind the persona surface to the supervised pid; only L7/L8 move focus; minimizing removes focus. | PR |
| SEC-R08 | minor | O | SEC L89 | **Finding:** gRPC is deployed (`panel.v1`, KUKSA v2, AGL services, Theia com over mTLS). | record |
| SEC-R09 | minor | O | SEC L48, SEC-WP04 L170 | **Finding:** the threat is "Nina core or persona view opens the mic", not "WebView accesses ALSA". | record |
| SEC-R10 | minor | R | SEC-P01 L25, L68, SEC-T11 L193 | **Finding:** `Do` and `SetScreen` are untyped and unbound; closing a guest card stops the radio. | decision 1 |
| SEC-R11 | minor | G | SEC L79, L232 | **Finding:** no provisioning lifecycle is defined for the device CA (holder, issuance, rotation, revocation). | record |
| CON-R01 | major | G | CON §4 L106-111 | **Finding:** Nina's core serves `/api/audio` (a remote phone mic over WebSocket), guest QR tickets and a `panel.v1` TCP listener.<br>**Recommendation:** in the car, unix socket only; guest and remote audio off unless CON and AUD admit them. | PR |
| CON-R02 | minor | R | CON L110; SEC-T17 | **Finding:** the simulator's optional `0.0.0.0:4014` listener is unauthenticated; dev-only, forbidden by image QA. | record |

### Contracts, vehicle, validation, roadmap (IVX-API v0.1, IVX-VEH v0.1, IVX-VAL v0.2, IVX-IMP v0.2, validation/)

| ID | Sev | T | Where | Finding and recommendation | Kind |
|---|---|---|---|---|---|
| API-R01 | major | C | API §3 L67, L74 | **Finding:** the generated contract check is a SHA-256 of the whole model, required to match exactly at discovery and in the backend handshake. Any additive change breaks every feature, and there is no major/minor negotiation. | PR |
| API-R02 | major | G | API §5 L106-110, API-T04 | **Finding:** only the Radio Snapshot route is generated; snapshot-then-delta is unexercised; the manifest `ui` block is an unregistered contract; Navigation and Vehicle have no route. | record + model work |
| API-R03 | major | G | API §8 L186 | **Finding:** the real L7↔L8 contract is the C++ in `Experience.h` (generation, measured layout); align the names, and decide on an Artheia model before Metis replaces the reference. | PR |
| API-R04 | major | G | API-01 L20, §2 | **Finding:** `ivx.persona/1` and the backend line protocol are outside §8. | PR |
| API-R05 | major | G | API §8 L187 | **Finding:** the Nina boundary is gRPC `panel.v1`; no gRPC binding is listed, and IMP L138 says not to choose gRPC by default. | PR + decision 1 |
| API-R06 | major | G | API-T04 L222, §9 | **Finding:** API-T04 and VAL-IT28 must run on every deployed binding, with seeded stream/unary reordering (G3). | record |
| VEH-R01 | blocker | C | VEH L71, P02 L26, T11/T12 | **Finding:** AGL services own 6 actuators; v1 Set stores targets without v2 providers.<br>**Recommendation:** list, remove or deny them; zero-dispatch tests on both APIs. | PR |
| VEH-R02 | major | G | VEH L71 | **Finding:** v2 claims are exclusive with stale-claim retry; sensors are not exclusive, so two providers can publish `Vehicle.Speed`.<br>**Recommendation:** path-scoped `provide` grants. | record + test |
| VEH-R03 | major | R | VEH-T02 L223, §4 L77 | **Finding:** a gateway that repeats frames with fresh timestamps hides a frozen sensor; the mapper must carry source validity. | PR |
| VEH-R04 | major | C | VEH L73 | **Finding:** the emulator injects at the VSS seam above the mapper; split SITL into VSS-seam and gateway-format injection. | record |
| VEH-R05 | major | R | VEH-P10 L34, §9 L195, T13 | **Finding:** KUKSA datapoints carry no provenance; simulation identity must be a deployment property. | PR |
| VEH-R06 | major | R | VEH §9 L197 | **Finding:** the dev artefacts (X9) are listed in VAL-IT29/SEC-T23 as a release-blocking check. | record |
| VEH-R07 | minor | G | VEH §4.2 L116 | **Finding:** steering-wheel switches as latest-value VSS sensors can lose a short press; edge-preserving delivery is needed. | decision |
| VAL-R01 | major | G | VAL §3 L62-73 | **Finding:** add a virtual-target tier (AGL QEMU): compositor, packaging, broker and OTA, but not GPU, panel, timing or RF. | PR |
| VAL-R02 | major | G | VAL V2 L66 | **Finding:** non-claims of the host tier: offscreen software rendering, no qtgrpc, no RHI face shader. | record |
| VAL-R03 | major | C | VAL §4.2 L102, L108 | **Finding:** the emulator vehicle echoes by default; evidence runs use `echo=false` and the stand-in's target/actuate reports as the write counter. | record |
| VAL-R04 | major | G | VAL §5 | **Finding:** add VAL-IT36 (persona component lifecycle) and VAL-IT37 (stream/unary reordering over QtGrpc); name the emulator control protocol as the stimulus driver. | record |
| VAL-R05 | minor | O | VAL §1 L17, §12 L344; validation/README L5 | **Finding:** the VEH range is T01-T25; the UI-P/L8-P IDs and host run records are missing. | record |
| IMP-R01 | major | O | IMP §2 L28-37, §6 L212, IMP-R11 | **Finding:** the repo inventory is outdated (ivx-hmi builds and has CI); meta-ivx-emu and emu are local only. | record + decision |
| IMP-R02 | major | C | M0-AC02 L187 | **Finding:** "no second application build" vs two Qt builds (X7). | PR |
| IMP-R03 | major | O | M1 L171, WP04 L334, §2 L44 | **Finding:** per-criterion status is missing; L8 is in ivx-hmi, not ivx-experience. | record + decision |
| IMP-R04 | major | O | §4/§5, §9 L380, IMP-R08 | **Finding:** no emulator milestone exists, and "offline-inspected reference" is outdated: the image boots in QEMU. | PR |
| IMP-R05 | major | O | M3 L175, WP15 L344, IMP-R05 L406 | **Finding:** rewrite around the persona component (decided); Nina's IPC is known. | record (decided) |
| IMP-R06 | minor | G | §10 L400-415, §9 L374 | **Finding:** missing risks: two Qt builds, G3, AGL actuators and v1, the dev key; Mender is not named. | record |

## Confirmed by practice

| ID | Statement in the docs | Evidence |
|---|---|---|
| C1 | IVI Core plugin model: a trusted Qt plugin plus one Core-owned backend process per feature, with a handshake; lifecycle with generations (Prototype §5, §4). | ivx-hmi #2/#3 |
| C2 | L8 is a single deterministic decision writer, fenced by epoch, decision and generation; late or foreign acknowledgements are ignored; acknowledgement only on measured geometry and the actual presentation (ORCH L506, L189; FND §3-5; API-03/06). | `Reference.cpp`, `PresentationHost.cpp`, L8-P01..P07 |
| C3 | Minimizing hides Nina but keeps her running; the mic icon restores the panel and grants no capture (AI-P12, EXP-P11, CON L59/L125, SEC-P05). | UI-P04/L8-P05; host demo with the real `nina-car` (same pid) |
| C4 | A Nina crash does not disable native controls; the fallback is honest (EXP-P01, AI-P06, SEC §7). | NINA-P02; host demo (Radio untouched while she restarted) |
| C5 | Nina stays opaque: a presenter-only view over a typed `panel.v1`, no IVX fork, a bounded line protocol for the window (EXP-P05, AI-P03, ADR-016). | nina-kiosk `qt/`, `ivx.persona/1` |
| C6 | VSS is the canonical model; only the mapper changes per platform; staleness is computed by the consumer (VEH §4 L69, L77). | 1291 leaves from `ListMetadata`; `test_gateway_loss` |
| C7 | Snapshot after subscribing, with a buffered suffix, is required (API §3 L68; INF §3.1 L73). | G3: the one "lost event" came from violating it |
| C8 | 1280×400 and the asymmetric layout; no A/B root filesystem; RPM packaging (SYS, PLT-001 L80/L129). | pinned display chain; `ivx-emu-mender.inc` |
| C9 | Metis and the Pi loop live inside Nina's core (AI ADR-002). | `go version -m bin/nina`: pi, metis-runtime, semantic-world |

## Disposition

- **Record items:** made directly on `main` by the owners of each document. This file is the reference.
- **Corrections already decided by the owner** (N4, N5, the layer stack):
  - HMI-R01, R03, R07;
  - AI-R02, R08;
  - EXP-R19;
  - IMP-R05;
  - PLT-R17.

  These go to PR #14, which already carries the related persona correction.
- **Decisions 1–7:** wait for the owner. Each decided item then becomes its own PR in the affected families.
- **Next implementation steps that would close the most findings:**
  1. a nina-core release with `panel.v1` gRPC and a `nina-car` recipe in the image, replacing `ivx-nina-kiosk`;
  2. the agl-shell client decision and a persona placement test in QEMU (UI-P06..P10);
  3. a car profile for Nina (unix socket, no capture of her own, no stage or guests);
  4. the image QA check for development artefacts.


## Architecture review — second iteration instructions (22 December 2026)

**Disposition:** accept the report as engineering findings, not as automatic amendments to the normative architecture. Preserve the original findings and evidence; revise recommendations and classify each as observed fact, architecture gap, proposed change, or owner decision. This section is the review handoff to the implementation/documentation agent.

### New owner direction: Nina product and ontology split

The owner reports a new upstream restructuring: common reusable parts in nina-core, with derived nina-car (Apache-2.0) and nina-live (GPL) products, and a similar split of common and product-specific ontology. IVX owns and controls nina-car and can integrate the automotive agent on its own side. Treat this as the new product direction, not yet verified source, licensing or deployment evidence. Do not confuse the nina-car product repository with the previously named nina-car presenter executable. Establish exact repository URLs, revisions, dependency graph, licenses (including shared core and transitive dependencies), build outputs, ontology ownership and release boundaries before updating inventory. Apache-2.0 on a derived repository alone does not establish that the combined distribution is free of GPL obligations. Reassess decision 7 against the actual split; do not close licensing until verified.

The automotive product should own its car profile, automotive ontology and domain composition, integration adapters and release policy. Reuse common agent/runtime components where appropriate; do not assume the desktop product's screen, capture, guest or media policies are required in IVX. Retain the logical mandatory Nina component, with explicit runtime and deployment views. The split does not by itself determine process topology or require a fork of shared runtime code.

### Review disposition by cross-cutting finding

| Finding | Disposition for second iteration |
|---|---|
| X1 | Accept runtime findings; revise conclusion. Logical component, processes, repositories and update units are distinct. Re-evaluate the reported two-deployable topology against the new product split. |
| X2 | Accept integration gap; verify new car build, panel server and recipes; remove obsolete kiosk from target composition when replacement is proven. |
| X3 | Accept. Prefer System UI as sole logical shell/layout owner with native AGL compositor; verify pinned protocol and actual placement/focus acknowledgement. Do not assume v9 or v11 alone suffices. |
| X4 | Accept. Car persona owns face/conversation only; other content offered through L8 and registered presentations. Do not make L8 a second writer of the desktop screen record. Distinguish internal persona state from experience authority. |
| X5 | Accept. IVX-AUD owns capture grants, graph and AEC; car agent consumes authorized stream, presenter has no capture capability. Verify enforcement and indicators. |
| X6 | Revise. Independent delivery is compatible with a compatible installed composition. Mender delivers; UCM retains admission, activation and recovery authority. No bypass or unconditional rollback from a crash loop. Define quiescence, compatibility, bounded restart and health evidence. |
| X7 | Refine. Host and target builds are legitimate; preserve common source/contracts, qualify target ABI/module compatibility and reproducible target build. Same Qt minor alone is insufficient. |
| X8 | Accept invariants, not every implementation prescription. Session epochs distinguish incarnations even within a boot; gesture identity must survive model changes; recheck currency across reentrant boundaries; acknowledge actual application. Subscribe/snapshot/replay needs a consistent server cursor or equivalent guarantee. |
| X9 | Accept as release blocker. Read-only premise unchanged; isolate simulator actuators, deny unauthorized v1/v2 write paths and remove development credentials from release images. Target echo is not evidence of physical effect. |
| X10 | Accept. Add AGL QEMU virtual-target tier, exact evidence revisions and limitations; do not equate host, virtual-target and physical qualification. |

### Owner decisions — proposed disposition, except explicit new product direction above

1. Restrict car persona presentation to face/conversation and associated interactions; other content offered through L8. Define typed action/confirmation contracts; no direct desktop screen-policy bypass.
2. Prefer System UI as sole AGL shell client, subject to pinned protocol investigation and QEMU evidence. Native compositor remains authoritative for placement and focus.
3. Retain IVX-AUD as sole audio/capture authority. Enforce least privilege for both core and presenter; no independent device acquisition or graph mutation.
4. Support independently deliverable Nina releases under UCM-compatible composition and transaction authority. Specify package compatibility and recovery sets; do not promote the current development RPM path to production.
5. Retain mandatory Nina and the Metis-based L8 direction. **Reject a general permanent deterministic fallback for every Metis rule.** Distinguish persona failure, LLM outage, Pi loop failure, Director failure and complete agent runtime failure. Specify bounded degraded/recovery behavior, preserve revocation and reconciliation, fail closed for decisions requiring unavailable semantic authority. Current reference L8 is the initial implementation, not evidence that future semantic L8 operates normally without its Director. One authoritative decision writer.
6. Defer HDMI/DSI selection until actual board/panel evidence.
7. Reopen licensing assessment against the owner-reported core/car/live and ontology split. Verify licenses and distribution obligations; do not assume old nina-live GPL status applies unchanged to the car product or that the new split resolves every obligation.

### Second iteration deliverables

- Revise this report's summary, finding registers, owner decisions and disposition consistently with the above; retain finding IDs and historical evidence, mark superseded assumptions rather than silently deleting them.
- Verify new Nina and ontology repository topology, pinned revisions, licenses and actual integration artifacts. Separate as-built from target design and from unpublished or unverified evidence.
- Consolidate normative changes into coherent work packages: automotive Nina/ontology integration; L8 and presentation contracts; native AGL; audio/security; update compatibility; vehicle read-only enforcement; validation and inventory. Avoid one PR per finding. Preserve existing baseline invariants until explicitly revised.
- Prioritize release blockers (capture authority, unauthorized vehicle writes, update admission), then target deployment and compositor qualification. Record host/QEMU/board evidence separately. Update engineering records only with reproducible evidence.
- Return a revised report and proposed affected-document list for owner review before broad normative edits. No implementation or production qualification is implied by this review.

