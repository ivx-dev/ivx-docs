# IVX — Implementation Roadmap

| Document control | Value |
|---|---|
| Identifier | **IVX-IMP-001** |
| Version | **0.2 · 20 December 2026** |
| Status | **Practical delivery plan for review** — not a claim that code, CI or hardware integrations are working |
| Priority | **Medium** as a document; **P0** for its initial repository and verification bootstrap |
| Governing authority | [System Concept v0.6](../../system/IVX-SYS-001/), [Software Stack v0.4](../IVX-SW/IVX_Software_Stack_v0.4.md) |
| Engineering inputs | [Platform v0.1](../IVX-PLT/IVX_Platform_and_Deployment_v0.1.md), [Experience v0.2](../IVX-EXP/IVX_Experience_Orchestration_v0.2.md), [HMI v0.2](../IVX-HMI/IVX_HMI_Architecture_v0.2.md), [Audio v0.1](../IVX-AUD/IVX_Audio_Architecture_v0.1.md), [Intelligence v0.1](../IVX-AI/IVX_Intelligence_Architecture_v0.1.md), [Connectivity v0.1](../IVX-CON/IVX_Connectivity_v0.1.md), [Vehicle v0.1](../IVX-VEH/IVX_Vehicle_Integration_v0.1.md) |
| Proposed coordination | `ivx` integrates the mains and records the commits of each run (until 23 December 2026 it pinned them; third-party sources stay pinned); `ivx-docs` holds approved contracts; code and image owners remain in their respective repositories |
| Targets | Raspberry Pi 4 development/reference; Radxa Dragon Q6A (QCS6490, 8 GB) product prototype; desktop/host deterministic simulation |
| Revision character | Proposed sequencing, ownership, repository layout, CI gates, exit criteria and risk register |

## 1. Executive implementation choice

**Build a demonstrably correct native experience first, not an all-at-once automotive distribution.** Parallelize two work streams from day one:

1. **Host-executable vertical slice:** deterministic L8 Experience policy + Qt/QML shell + simulated typed native services + rotary interaction. It proves activity continuity, gesture safety, optimistic/pending/confirmed distinctions, independent native operation when Nina is stopped, and a policy-driven persona/card boundary. It can run without AGL, Q6A firmware, smartphone projection or live vehicle signals.
2. **Platform qualification:** pin AGL UCB and BSP/layers, boot Raspberry Pi 4, obtain the **existing HAL** implementation, qualify graphics/USB/audio and assess Q6A firmware/provider constraints. Gradually package the already-proven services into the board image with a single declared lifecycle owner per process.

Only then expand the common service backbone to real FM radio, media, Bluetooth calls, Nina integration, read-only vehicle observations, licensed projection and package-based updates. This is a risk-reduction sequence, **not** a waiver of mandatory CarPlay/Android Auto product requirements.

**Implementation non-negotiables:** IVX is Linux/AGL, not Android; L8 runs without L6 Nina; L7 Qt Quick/QML renders while L8 arbitrates; Nina retains its general-purpose semantic/Metis/Pi loop and task memory outside L8; audio capture and focus belong exclusively to IVX-AUD; authoritative domain services own effects; live vehicle access begins read-only downstream of the existing FlexRay gateway and KUKSA/VSS (since 25 December 2026, the owner: a plugin that owns a signal domain reads and sets that domain by its own connection to the Databroker, one owner for each domain, on the simulator and the lab rig; no live vehicle is connected); the independent instrument cluster owns mandatory displays; Perotheia/Theia is AUTOSAR-inspired with no formal conformance assumption; Mender delivers artifacts and Theia UCM admits, activates and recovers **package** transactions (IVX-PLT-003); no A/B root filesystem replacement is assumed. This roadmap does not authorize vehicle writes, develop a new HAL or fabricate CarPlay receivers.

## 2. Verified GitHub snapshot versus intended system

**Evidence checked 22 December 2026** (this replaces the 20 December snapshot, which described the repositories before the M0 work landed): the `ivx-dev` organization's default-branch trees and workflow runs. Nine repositories exist. Every one of them has a `host.yml` workflow: `ivx-dev/.github` holds the shared reusable workflow and the others call it by commit, which GitHub requires, on push to `main`. The exact source set is the lock in ivx [`manifests/sources.lock.json`](https://github.com/ivx-dev/ivx/blob/main/manifests/sources.lock.json). Nina's persona presenter is built outside the organization, in [nina-ai-dev/nina-car](https://github.com/nina-ai-dev/nina-car). No IVX image build or board boot of an IVX image is part of this inventory.

| Repo | Existence observed | Current source state | Proposed responsibility and first substantive commit |
|---|---|---|---|
| [ivx](https://github.com/ivx-dev/ivx) | **Exists** | Source lock and manifests, schemas, bootstrap and CI scripts, native SITL, the G0 ledger (`integration/g0.md`) | Version-locked integration manifest, bootstrap command, CI integration matrix, release metadata; first commit = manifest schema and reproducible host checkout |
| [ivx-docs](https://github.com/ivx-dev/ivx-docs) | **Exists** | Versioned architecture documents; source of authority | Reviewable ADRs, interface schemas, requirement-to-test traceability; first improvement = baseline consistency and contract register |
| [meta-ivx](https://github.com/ivx-dev/meta-ivx) | **Exists** | Layer configuration and release metadata; no IVX recipes yet (no Nina recipe) | AGL downstream recipes, image/package groups, local session integration, common OEQA; first commit = pin-aware layer skeleton and parse check |
| [meta-ivx-bsp](https://github.com/ivx-dev/meta-ivx-bsp) | **Exists** | Layer configuration and target descriptions | Pi 4/Q6A machine-specific recipes, overlays, firmware/machine configuration and board tests; first commit = explicit target matrix and checked machine overrides |
| [ivx-device](https://github.com/ivx-dev/ivx-device) | **Exists** | Prototype BOM and checks | Versioned BOM, physical wiring, panel, power, mic, SDR and dials; first commit = known-vs-unverified hardware manifest |
| [ivx-hmi](https://github.com/ivx-dev/ivx-hmi) | **Exists** | System UI, IVI Core, the L8 reference (`experience/`), the feature generator and the Radio feature package, persona supervision (`ivx.persona/1`), host tests under Bazel | Qt/QML shell, native cards, activity surfaces, placement and supervision of Nina's separately windowed persona, the content WebView host and input feedback |
| [ivx-experience](https://github.com/ivx-dev/ivx-experience) | **Archived** 22 December 2026 | Held the M0 attention-claim preference reducer (EXP §5.1) with a host simulator and stress tests | Moved to ivx-hmi `experience/attention/` at `cb8b186`, byte-equal to ivx-experience `881b437` except for how the simulator finds the library; the ivx source lock pins ivx-hmi since `db9c46e` |
| [ivx-toolchain](https://github.com/ivx-dev/ivx-toolchain) | **Exists** | The pinned C++ toolchain as a Bazel module (GCC 15.3.0, glibc 2.43, matching AGL 22.0.1) | Toolchain and SDK launchers shared by ivx and ivx-hmi |
| [ivx-dev/.github](https://github.com/ivx-dev/.github) | **Exists** | Org profile and the shared reusable `host.yml` workflow | Shared CI **reusable workflow templates**, issue/PR templates, contribution guidance; first commit = reusable lint/contract workflows (opted into by callers) |

**L8 lives in ivx-hmi (decided 22 December 2026).** It is a small component with many interfaces into the HMI, so it stays beside it as the plain C++ package `//experience` (no Qt), which keeps it separately buildable and testable. The preference reducer for attention claims moved there on 22 December 2026 (`experience/attention/`); the `ivx-experience` repository is archived and G0 and G1 evidence binds to ivx-hmi. "ivx-experience" remains the name of the logical component in the design documents.

**Planned repositories, not observed** (do not link to a non-existent remote as though created):

| Proposed repo | First owned deliverable | When to create, not before |
|---|---|---|
| `ivx-platform` | Existing-HAL adaptation, peripheral session, lifecycle/health/deployment contract tests | After obtaining HAL maintainer and revision; fake adapter may be developed earlier without claiming HAL compatibility |
| `ivx-infotainment` | L5 native media/radio/navigation/phone/settings domain interfaces and providers | After establishing initial cross-repo service contract; can start with in-memory fakes in `ivx` integration tests |
| `ivx-audio` | Audio lease/focus/capture policy and PipeWire/WirePlumber adapters | Once policy contract has owner and fake backend test harness |
| `ivx-connectivity` | Bluetooth sessions, phone policy, common projection service and segregated vendor receivers | Once session/version semantics approved; receiver assets gated by license |
| `ivx-vehicle` | KUKSA/VSS read-only observation, scope/freshness, zero-dispatch capability gateway | After deployed VSS catalog and gateway ownership verified |
| `ivx-firmware` | Exact Elecrow ESP32 rotary firmware and host-face protocol | After identifying purchased hardware/transport; Godwit is a reference, not a deployed IVX firmware tree |

Nina/Metis/Pi and Perotheia/Theia upstream repositories are **external dependencies**, not new `ivx-dev` repos or automatic forks. Their actual source revisions, licensing and authorized integration methods need verification. A separate `ivx-nina` fork or `meta-perotheia` layer is **not** presumed. If topology changes, record an ADR, dependency owner and migration.

## 3. Proposed workspace and per-repository layouts

Maintain **multi-repo source ownership** with `ivx` as a small integration record and orchestration entry point (third-party entries are pins; entries of our own repositories follow their `main`, moved by `scripts/lock-mains`, the owner's decision in force since 23 December 2026); do not make `ivx` a monolithic shadow copy of the others. A workspace checkout may look like:

```text
ivx-workspace/                           # developer checkout, not a new repo
├── ivx/                                 # existing: manifest, bootstrap, release locks
│   ├── manifests/{dev,ci,pi4,q6a,release}.yaml
│   ├── schemas/manifest.schema.json
│   ├── scripts/{bootstrap,doctor,run-host-tests,build-image}
│   ├── integration/{scenarios,fixtures,expected}
│   ├── release/{bill-of-materials,attestations}
│   └── .github/workflows/
├── ivx-docs/                            # existing: stable IDs, ADRs and specifications
├── meta-ivx/                             # existing: common AGL/OE layer
│   ├── conf/layer.conf
│   ├── recipes-core/{images,packagegroups,systemd}/
│   ├── recipes-ivx/{hmi,experience,infotainment,audio,connectivity,vehicle}/
│   ├── recipes-connectivity/
│   ├── lib/oeqa/
│   └── .github/workflows/
├── meta-ivx-bsp/                         # existing: per-machine and firmware metadata
│   ├── conf/{layer.conf,machine,include}/
│   ├── recipes-kernel/
│   ├── recipes-bsp/
│   └── lib/oeqa/
├── ivx-device/                           # existing: mechanical and electrical evidence
│   ├── bom/ ├── wiring/ ├── assemblies/ └── validation/
├── ivx-hmi/                              # existing: Qt/QML presentation
│   ├── src/{shell,activities,components,persona,webcontent,dials}/
│   ├── qml/ ├── assets/ ├── tests/ └── cmake/
├── ivx-experience/                       # superseded: L8 is ivx-hmi `experience/`
│   ├── contracts/ ├── src/{activity,attention,bindings,presentation}/
│   ├── tests/{unit,contract,scenario,fault}/ └── simulator/
├── ivx-platform/                         # proposed: bounded host platform adapters
│   ├── contracts/ ├── src/{hal-adapters,peripherals,lifecycle,health}/
│   ├── deployment/ └── tests/
├── ivx-infotainment/                     # proposed: L5 domain owners
│   ├── contracts/ ├── src/{media,radio,navigation,phone,settings}/
│   ├── adapters/ └── tests/
├── ivx-audio/                            # proposed: focus/capture authority
├── ivx-connectivity/                     # proposed: phone/projection transports
├── ivx-vehicle/                          # proposed: read-only observation boundary
└── ivx-firmware/                         # proposed: ESP32 control/display firmware
```

All example directory names are **suggested**, not existing paths. Avoid nested Git repositories as implicit dependencies: `ivx` records remote URLs and full commit SHAs (pins for third-party sources, the commits of the mains for our own repositories), bootstrap materializes separate checkouts, and CI verifies the manifest against an explicit schema. Each implementation repo is independently testable, licensable and releasable. The image layer consumes tagged immutable source artifacts, not arbitrary developer worktrees.

### 3.1 Manifest contract (proposed)

Each manifest entry has `name`, `remote`, `sha`, `role`, optional `license_evidence`, `compatibility`, `target` and `source_kind`. A `sha` is an immutable full hash. Upstream AGL release, BSP layer, Qt, Theia and Nina revisions require their **own** explicit lock entries and legal/technical reviews. (The proposal of a temporary candidate lock in PR CI is withdrawn: there are no pull requests, 25 December 2026.)

```yaml
# ILLUSTRATIVE only. No SHA values fabricated; unresolved entries fail release validation.
formatVersion: 1
manifestId: host-development
targets: [linux-host]
repositories:
  - name: ivx-docs
    remote: https://github.com/ivx-dev/ivx-docs.git
    sha: "<verified-full-commit-sha-required>"
    role: documentation
  - name: ivx-hmi
    remote: https://github.com/ivx-dev/ivx-hmi.git
    sha: "<verified-full-commit-sha-required>"
    role: application
# Product image locks must additionally pin AGL, meta-ivx, BSP, toolchain,
# approved external Nina/Theia and licensed components.
```

**Release input rule:** no unresolved placeholder is allowed in a promoted integration manifest; the above sample is specification text only.

### 3.2 Boundaries that must not drift

| Interface between repositories | Final authority | First fake | Later real adapter |
|---|---|---|---|
| L7↔L8 presentation, activity, CBM | EXP state/policy; HMI applied ack | In-memory event/reducer | Versioned IPC, actual QML and Elecrow input |
| Nina↔L8 and domain services | Nina retains tasks; EXP presentation; L5 service executes | Deterministic Nina scripted emitter | Actual Nina external port, **no invented AI internals** |
| HMI↔L5 native capabilities | L5 service controls state/permissions | Fake radio/media/navigator | PipeWire/media, SDR, GNSS/map provider |
| AUD↔Phone/Projection | AUD focus/capture; Phone logical call | Scripted incoming call, fake audio routes | BlueZ/HFP and approved receiver |
| PLT↔peripherals | Existing HAL authoritative; HMI/EXP bind meaning | Fake physical detents/ack | Discovered actual HAL, Elecrow USB/firmware |
| VEH↔KUKSA | Trusted observation and authorized read | Synthetic gateway feed through production mapper, pinned VSS and KUKSA before M4 | Existing FlexRay gateway, mapper and authorized KUKSA |
| Theia↔deployed services | Theia package acceptance, one supervisor per child | Fake health/transaction journal | Actual AGL/Perotheia, power-loss validated |

Use [IVX-EXP §12](../IVX-EXP/IVX_Experience_Orchestration_v0.2.md#12-public-logical-interfaces-and-consistency-contract) and [IVX-AI §4](../IVX-AI/IVX_Intelligence_Architecture_v0.1.md#4-nina-external-integration-contract) as domain specializations of [API v0.1](../IVX-API/) and [SEC v0.1](../IVX-SEC/). Qualify the deployed transport and authenticated identity binding separately. Do not select gRPC, D-Bus or Theia messaging just because a document example uses JSON.

KUKSA/VSS remains required for vehicle-platform independence. The generic M0 gRPC smoke does not qualify the vehicle mapper; the vehicle SITL work package shall exercise the actual KUKSA path before M4. Verify static deployment JSON and typed PER mutable configuration (etcd backend) during platform inventory; apply PLT-002 durability/revision/outage tests, separate from live signals.

## 4. Dependency graph and critical paths

```mermaid
flowchart TD
  A["M0: CI, docs contracts, manifest and host simulator"] --> B["M1: HMI + L8 native vertical slice"]
  A --> P["P1: Pi4 reference boot and existing HAL inventory"]
  A --> Q["P2: Q6A BSP and firmware qualification"]
  B --> C["M2: native services, navigation, settings and audio"]
  B --> D["M3: Nina external adapter and task/card integration"]
  P -. bench evidence .-> C
  Q -. bench evidence .-> C
  C --> E["M4: Bluetooth phone/HFP and audio routing"]
  E --> F["M5: licensed CarPlay + Android Auto receiver validation"]
  C --> V["M4: read-only KUKSA and actual peripheral integration"]
  P --> G["M5: Theia package transaction prototype"]
  Q --> H["M6: Q6A integrated image and hardware readiness"]
  F --> H
  V --> H
  G --> H
  D --> H
```

The graph is a **proposed** dependency map, not calendar scheduling. Receiver licensing/integration and Q6A firmware are independent external blockers, so their procurement and eligibility investigation starts during M0 even though product acceptance is later. The order can advance host/simulator work while hardware/provider access is blocked; it cannot reclassify those blockers as passed.

## 5. Milestone plan and evidence gates

| Milestone | Workstream and tangible deliverable | Dependencies | Exit gate (no “done” without evidence) |
|---|---|---|---|
| **M0 — Engineering foundation** | Pin source inventory and docs; create minimal toolchain/format rules, manifest validator, shared contracts scaffold, host simulator runner, CI; record hardware inventory | Candidate source lock, API v0.1 and SEC v0.1 | CI on every push to `main` of each initial code owner runs the build and the quick tests in about five minutes, the long suites run periodically; two clean checkouts of one commit of `ivx` build from the same commits and give the same traces (third-party sources are pinned, our own repositories are taken at `main`, and `manifests/sources.lock.json` records which commits a run used); simulated golden trace reproducible; all M0-AC01–07 below PASS. (Wording of 25 December 2026; it replaces "runs lint/build/unit; pinned checkout produces identical dependency SHAs", under which the candidate of 23 December was shown.) |
| **M1 — Usable desktop cockpit** | Qt/QML shell, L8 reducer/activity manager, fake radio/volume/settings, fake dial + face ack, persona placeholder independent of Nina; one scripted card. Volume is the left dial and the voice, and the screen is a port of Nina Live (the owner; no volume on the screen). Added 22 December 2026: `webradio`, the first complete feature (service, mpd backend, Qt view plugin, focus from the audio service), ported from nina-live's internet radio as the first plugin of the plugin model (IVX-HMI v0.2 §19 as it stands since 23 to 25 December: a native node, a Qt view or a web card in the shared web view, a system part, one `plugin.yaml`; plugins live in the common shell and heavy ones are Qt in their own repositories. The row first read "WASM module": the owner dropped the interpreter on 23 December); system tests on the emulator image | M0 | HMI-T02–04 and EXP-T01–07, T15–18, T32–33 pass in host test tiers; native still usable with agent absent. Read since 25 December 2026 (ivx-controller): the HOST tiers are the gate, each item by a recorded run of a test that names its id; native use with the agent absent is shown on the image; what a guest of the candidate image shows of each item is recorded beside it in the ledger and does not hold the gate, and an image status of NOT_RUN names the milestone that owes it |
| **P1 — Pi platform reference** | Boot and measure the Pi 4 AGL Vimba reference candidate, panel/touch/USB/audio/unit inventory; select compositing/launcher policy; collect existing HAL source | Physical Pi4 and image | Pi portion of SW T1 and PLT-T01–03 documented; no unsupported blanket Q6A claim |
| **P2 — Q6A metadata/bring-up** | Independently verify Radxa/Qualcomm layer ownership, firmware/license and graphics kernel+DTB; minimal image, then Qt panel/USB | BSP and vendor evidence | `bitbake -p` and controlled build; boot log and 1280×400 panel/touch test and Q6A portion of SW T1 and PLT-T01–03 before passing G2 |
| **M2 — Native domains and audio** | Service-owned media/radio/volume, audio focus/capture fake→PipeWire, RTL-SDR FM bench, navigation, settings, notifications and read-only climate. **Overtaken in part by the owner's decisions (noted 25 December 2026; the gate is unchanged until he decides the re-cut below):** the climate is no longer read-only (his Climate plugin sets ten signals of its domain by its own connection to the Databroker and replaces the built-in one); navigation, Climate, Cabin, the onboard debugger and the car manual are plugins in their own repositories; Settings is Nina Live's page in the web view; no receiver is here, the lab rig with FlexRay comes next and before any vehicle | M1, platform audio discovery | Native FM/volume independent of Nina; INF-WP04/07, AUD lease tests and HMI-T10/12/25; no double duck, no mistaken confirmed state |
| **M3 — Nina integration** | Nina's persona component (her native view `nina-car`, built from nina-ai-dev/nina-car `qt/`, a `panel.v1` client) in its own window, started with L8 and placed by the System UI under `ivx.persona/1` (host supervision merged in ivx-hmi #4); card plugins in IVI Core instead of cards over her face; semantic `PresentationRequest`/`ActionOutcome` adapters, task suspend/resume and ephemeral dial offers | M1, Nina actual source/API audit | Nina stopped/crashed tests; denied/uncertain operations correct; no unauthorized persona or WebView bridge; external conversation loop preserved |
| **M4 — Phone and read-only vehicle** | Bluetooth pair/HFP/call policy and duplex path; actual read-only KUKSA observation/freshness; ESP32 real firmware and binding sync. **2 January 2027:** built in large part and tested on a host; no phone, no dial and no vehicle yet; "read-only" is overtaken [(below)](#where-m4-m5-and-m6-stand-on-2-january-2027) | M2; HAL + phone + gateway evidence | SW T3/T7, CON-T01–04/07, VEH no-write tests; EXP call/gesture/failure cases on bench |
| **M5 — Projection and packages** | Separate approved CarPlay and Android Auto receiver evaluation; Theia process/OTA experimental service, journaled signed package recovery. **2 January 2027:** CarPlay is not in this release; Android Auto is built, for the laboratory only; updates are reported to work in the emulator, no power was cut on a board yet [(below)](#where-m4-m5-and-m6-stand-on-2-january-2027) | CON vendor access, PLT/Theia target constraints | SW T4/T6. Each receiver independently passed; test both reversible and irreversible migrations with power cuts; one restart owner |
| **M6 — Product prototype decision** | Integrate Q6A image and native+Nina+phone+vehicle ecosystem; platform latency, audio acoustics, security/privacy, licensing, hardware evidence | M0–M5, P1/P2 and G0–G5 evidence, product dependencies resolved | Full SW T1–T7 and subsystem acceptance matrix, per-board reports, zero P0 architectural defects, signed reproducible release candidate. **The owner, 25 December 2026:** the board is the Raspberry Pi 4; no vehicle evidence; the decision rests on a named subset of the test ids; the candidate is signed with the ground station's key ([IVX-VAL-002 §8](../IVX-VAL/IVX_Test_Pyramid_and_Traceability_v0.1.md)). **2 January 2027:** open; none of the forty gate cases has passed as a whole [(below)](#where-m4-m5-and-m6-stand-on-2-january-2027) |

**One image (the owner, 24 December 2026; noted 25 December 2026).** What runs in the emulator is what the unit carries to the lab rig. A milestone is shown on that image; board and receiver qualification belong to P1, P2 and later and are not conditions of M1 to M3.

**The owner's adaptation of the milestones (25 December 2026, decided).** His words: "Practically, when we integrate all plugins which we have defined, we are on M2 already. And Nina integration is already done, and it's confirmed by plugin installation, so we are M3 — Nina integration." Read so (ivx-controller; his to correct):

| Milestone | What it is now | Where it stands on 25 December 2026 |
|---|---|---|
| **M2** | The plugins that are defined, integrated: each installed in the one image as a plugin of the common shell (a collapsed card, an expanded view that is simple at a third and full from two thirds, Nina's tools where it has them), and shown there by a recorded run. The set: what the image carries today (web radio, weather, news, videos, agenda, timers, Settings as Nina Live's page) and the five in work, each in a repository of its own: Climate (in place of the built-in `hvac`), Cabin, Navigation, the Onboard Debugger, the Car Manual. The rest of the vehicle catalogue (IVX-VEH-002) follows and does not hold M2 | Not reached: the Car Manual and the Onboard Debugger are in a trial image on the lab's machine; Climate, Cabin and Navigation are in no image yet |
| **M3** | Nina integration. Shown by the plugins' installation: her persona window beside the shell, her plugins installed and served in the image, the cockpit usable with her stopped | Reached, by the owner's word. The evidence is gathered against this table's M3 gate in the ledger (ivx `integration/g3.md`); what of that gate has no recorded run is listed there and not claimed |

**M3's deliverables in today's terms (26 December 2026, ivx-controller).** Three items of the M3 row were written before the product became plugins in a common shell. What stands for them now, and the tests that then stand for their rows in ivx `integration/g3.md`:

| Row as written | What took its place | What shows it |
|---|---|---|
| `PresentationRequest` (Nina asks for a surface) | Nina's screen tools (show, size, fold, now) ask the shell for a plugin's own view; the shell places it by the layout's rules and priorities ([IVX-HMI 20.11a–e](../IVX-HMI/IVX_HMI_Architecture_v0.2.md) and its model, `layout-model/`). She supplies no content, no QML and no URL: what is shown is the plugin's own view. Her request is advisory, as EXP §193 asks: a request the rules refuse is refused, and she is told | the shell's layout tests on the host against the model; her screen tools in the 45-question count on the rig |
| `ActionOutcome` (what became of a deed) | Every plugin operation answers with a typed reason (ok, no such, invalid, refused) and, per setting, a phase that ends only by what the service or vehicle reports (asked, confirmed, refused, not seen after its wait, overtaken by a hand). Nina says the outcome from that answer, never from her request | EXP-T17 (the service denies) and EXP-T18 (accepted and never confirmed), host; the refused fan in claudia's rehearsal, rig |
| Task suspend and resume | Presentation is suspended by the shell and resumed only when allowed: a view pushed aside or forbidden (a film while driving) keeps its place and returns when it may, with no input replayed (20.11e, law 10). Her voice stops at a ring and is not resumed over it; a lent dial goes back to its former holder with no input replayed (EXP-T47, EXP-T12). Cancelling a task of hers stays hers (EXP §181) | the layout model's walk and the shell's tests, host; EXP-T12 and T47, host. In a guest: not run, since the owner stopped layout testing until real testers report (26 December 2026) |
| No unauthorized persona or WebView bridge | Defined in IVX-SEC-001 §7: a closed list of what a web card may reach; everything else is unauthorized | SEC-T09a: a probe page on the host (ivx-hmi) and four checks in a guest (claudia) |

What the M2 row above demanded before (the audio service, the native FM service, notices, capture, settings' store) keeps its recorded results in ivx `integration/g2.md` and is no longer what M2 waits for; a receiver and the boards belong to P1, P2 and the lab's rig. How M2 is reached, plugin by plugin, is planned in the [Plugin Integration Plan](IVX_Plugin_Integration_Plan_v0.1.md). The paragraph below is the proposal that preceded his word and is kept as the record of it.

**Proposed re-cut of M2 (25 December 2026, not decided).** The owner has re-cut several of M2's deliverables into plugins since this table was written. What M2 then demands is his decision; until he makes it the M2 row above and its gate stand as written. The proposal, from a reading of M2's readiness on 25 December 2026, is to replace the M2 row by the first row below and to add the second:

| Milestone | Workstream and tangible deliverable | Dependencies | Exit gate |
|---|---|---|---|
| **M2 — Audio and native services in the shell** | The audio service (`ivx-audiod`) owns focus, ducking, pausing and the user's volume, from the simulated backend to PipeWire on the image; the web radio as the first service-owned source, with a real player; the FM service with a stand-in tuner, its receiver's port left open; the microphone's leases, from the policy to the graph, behind a switch that is off; notices as a service; settings as Nina Live's own page in the web view, over the profile store | M1; the audio inventory of the image (IVX-AUD §14.1) | On the image, which is one for the emulator and the unit: the radio and the volume work with Nina stopped; one prompt lowers the player once and no second writer lowers it further; a pause made by hand is kept through an interruption and before one (HMI-T12, S04 by rig case E12); PipeWire, WirePlumber and the audio service restart and the radio that was playing returns (AUD-T24 to T26). On the host: AUD-T01 to T07, T12 to T15, T27 and T33; HMI-T10 at a real service and its view; HMI-T25 at one plugin with Nina; INF-T14 at the store, INF-T15, and VAL-IT34 without its profile switch; the capture service and Nina's core once together in a guest. No state is shown as confirmed that its service has not confirmed (EXP-T17, T18, S05). Every id with a recorded run that names it. A call's role, the receiver and a board are not part of this gate |
| **MV — Vehicle management and navigation plugins** | Each a Qt plugin in its own repository with a simple and a full view (IVX-VEH-002): Climate first, which reads and sets its signal domain by its own connection to the Databroker; Cabin; Navigation (offline OpenStreetMap, Germany and Romania, routing in the plugin); the Onboard Debugger; the Car Manual; a GPX drive simulator as the source of the position | M1 (the plugin model); M2 (prompts through the audio service); IVX-VEH-002 | One owner for each signal domain, checked when the image is built; INF-T13 as rewritten for an owning plugin (no write outside its domain, none without its token, the simulator labelled) at Climate; HMI-T25 at Climate; INF-T08, INF-T09 and VAL-IT33 at the navigation plugin with its coverage recorded; each plugin pictured in both views; the built-in `hvac` and `plugins/navigation` removed from ivx-hmi |

What would move, under the same proposal:

| From M2 | To | Why |
|---|---|---|
| RTL-SDR FM bench, INF-T07's receiver half, IMP-WP11's "RTL-SDR proof", FM's view | P1 / the lab rig | No receiver here; the rig comes next |
| Navigation (INF-WP04, INF-T08/09, VAL-IT33) | MV | Owner, 25 December: ivx-nav-plugin |
| "Read-only climate" (INF-T13, VAL-IT13's simulated part) | MV, with INF-T13 rewritten | Owner, 25 December: the owning plugin sets its domain |
| Local and phone media (INF-WP05, INF-T10) | M4 | Needs storage and a phone; M2's media is the web radio |
| Call cases of capture and focus (AUD-T16 to T19, a call role, the "call" of S04) | M4 | No phone and no call role before it |
| Profile-switch halves (VAL-IT34's "during profile switch", INF-T14 at a plugin in the image) | M4, with S07 | `IVX_PROFILES` is off until the owner's word |
| The notices' presenter and screen | M3 | A screen Live does not have; it arrives with Nina's questions |
| V3 and V4 tiers of VAL-IT33 and VAL-IT34 | P1, P2 / the lab rig | One image; no emulator-versus-product gate now |

Also proposed with it and not applied: M2's gate is G3 in this roadmap and in VAL while the ledger's file is named for G2; VAL-G3 would read "the audio service on the image, the web radio and the FM service's stand-in half, INF-T14/15 and VAL-IT34 at V1"; S04's integrated rerun would be named as rig case E12.

**M1 closed (the owner, 25 December 2026).** "M1's carried list - approved. move topics and close M1." The disposition and the carried rows are in [baselines/M1.md](../../baselines/M1.md): the dial rules on the image's L8 go to M2, the choices on a screen to M3, the phone to M4.

**M3 closed (the owner, 26 December 2026).** "Drop Raspberry Pi test, we cannot wait. So you finish M3, close it, and you go directly M4 and M5." What M3 delivered, what was not shown, and what is carried are in [baselines/M3.md](../../baselines/M3.md). M4 and M5 start together.

### Where M4, M5 and M6 stand on 2 January 2027

All three are open. The table says what is there; the gates above are not changed by it. Each criterion with its evidence, or "none yet", is in
[the evidence of M4, M5 and M6](../../validation/gates-M4-M6.md); the boards are in [Pi 4](../../validation/boards/pi4.md),
[Q6A](../../validation/boards/q6a.md) and [emulator](../../validation/boards/emulator.md). "Tested on a host" means tests on a computer with stand-ins, and no more.

**M4, phone and vehicle**

| | What | Commit |
|---|---|---|
| Tested on a host, in a hosted run | Capture of her microphone ends at a ring; a call's mute in the car | [ivx-hmi `44f5e1f`](https://github.com/ivx-dev/ivx-hmi/commit/44f5e1f), green since in [ivx-hmi `5a54b51`](https://github.com/ivx-dev/ivx-hmi/commit/5a54b51) |
| | The library of a plugin that reads and sets its branch of the vehicle, against a simulated car | [ivx-hmi `5a54b51`](https://github.com/ivx-dev/ivx-hmi/commit/5a54b51), `//vehicle/link` |
| | The vehicle's faults: told by the diagnostics plugin, known to her rules | [ivx-diagnostics-plugin `4aec83d`](https://github.com/ivx-dev/ivx-diagnostics-plugin/commit/4aec83d), [nina-car `5a62f4c`](https://github.com/ivx-dev/nina-car/commit/5a62f4c) |
| Built, with tests and no hosted run | The phone plugin: calls, pairing while parked, contacts in memory only, Nina's four tools | [ivx-phone-plugin `4374dc0`](https://github.com/ivx-dev/ivx-phone-plugin/commit/4374dc0), [ivx-phone-plugin `a70c352`](https://github.com/ivx-dev/ivx-phone-plugin/commit/a70c352) |
| | The image's part: who may speak to Bluetooth's services, the echo canceller in a call | [meta-ivx `3ae41e0`](https://github.com/ivx-dev/meta-ivx/commit/3ae41e0), [meta-ivx `d08138a`](https://github.com/ivx-dev/meta-ivx/commit/d08138a) |
| Built, not tried on hardware | The two dials on USB: reader, messages, firmware 0.2.0. The firmware was not compiled for the board yet | [ivx-hmi `784e1f6`](https://github.com/ivx-dev/ivx-hmi/commit/784e1f6), [ivx-hmi `3259ad1`](https://github.com/ivx-dev/ivx-hmi/commit/3259ad1), [ivx `5264af0`](https://github.com/ivx-dev/ivx/commit/5264af0), [meta-ivx-bsp `6137c7c`](https://github.com/ivx-dev/meta-ivx-bsp/commit/6137c7c) |
| | A call's route on a real Bluetooth card | [ivx-hmi `16a2ce8`](https://github.com/ivx-dev/ivx-hmi/commit/16a2ce8) |
| | The cabin's radar sensor, a prototype that came after this row was written; not joined to the vehicle's signals | [ivx-hmi `5c7a281`](https://github.com/ivx-dev/ivx-hmi/commit/5c7a281) |
| Not built | Media from the phone; messages (MAP); a ring that comes to the front by itself; an observer of a real vehicle; a real gateway | – |
| Changed | "Read-only": a plugin that owns a branch of the vehicle's signals sets it (25 December); the gateway allows or refuses | [IVX-VEH-002](../IVX-VEH/) |
| Moved | Every test with a phone, a dial or a guest: M6 (27 December). A real vehicle: not for M6 (25 December) | [queue](../../baselines/M6-queue.md) |

**M5, Android Auto and packages**

| | What | Commit |
|---|---|---|
| Built, with tests and no hosted run | Android Auto as a plugin of its own, GPL-3.0: engine, bridge, manager, view; sound by the audio service's leases | [ivx-android-auto-plugin `7510c46`](https://github.com/ivx-dev/ivx-android-auto-plugin/commit/7510c46), [ivx-android-auto-plugin `617e82c`](https://github.com/ivx-dev/ivx-android-auto-plugin/commit/617e82c), [ivx-android-auto-plugin `e6da942`](https://github.com/ivx-dev/ivx-android-auto-plugin/commit/e6da942) |
| | Updates as signed bundles that can go back, and the update that a person starts ([IVX-PLT-UPD](../IVX-PLT/IVX_User_Triggered_Update_v0.1.md)) | [theia `e01c1fa8`](https://github.com/perotheia/theia/commit/e01c1fa8), [meta-ivx-emu `4a318ec`](https://github.com/ivx-dev/meta-ivx-emu/commit/4a318ec), [meta-ivx-emu `8f2011e`](https://github.com/ivx-dev/meta-ivx-emu/commit/8f2011e) |
| | Plugins and maps from the depot on the fleet's own ground station, in place of a public listing ([IVX-PLT-REL](../IVX-PLT/IVX_Plugin_Release_v0.1.md)) | [meta-ivx-emu `be746d0`](https://github.com/ivx-dev/meta-ivx-emu/commit/be746d0), [meta-ivx-emu `0c77d25`](https://github.com/ivx-dev/meta-ivx-emu/commit/0c77d25), [meta-ivx-emu `b3b0257`](https://github.com/ivx-dev/meta-ivx-emu/commit/b3b0257) |
| Seen once, no public record | A real phone by cable on the laboratory's Pi 4, 27 December: maps and videos. The person's update in the emulator, 27 December | – |
| Not built | Wireless Android Auto; the platform's package journal as S08 asks for it; a migration that cannot be undone, and so its test | – |
| Not tried | A power cut on a board (on a host it is, in 21 cases of the updater's tests); an unsigned artifact on an image | – |
| Limited | Android Auto: the laboratory only, with the owner's phone and a key that he lays on the unit. No key is in a repository or an image | [IVX-PRJ §9](../IVX-PRJ/IVX_Smartphone_Projection_v0.1.md) |
| **Struck** | **CarPlay: not in this release** (the owner, 2 January 2027; "only android auto", 25 December) | – |

**M6, the prototype decision**

| | What | Commit |
|---|---|---|
| Tested on a host, in a hosted run | Rules over her ontology, one gate for every warning, routines decided by rules ([IVX-AI §4.0.1](../IVX-AI/IVX_Intelligence_Architecture_v0.1.md#401-her-rules-speak-of-her-ontology-and-the-car-comes-in-through-ports-2-january-2027)) | [nina-narratives `1705073`](https://github.com/nina-ai-dev/nina-narratives/commit/1705073), [nina-car `0f21547`](https://github.com/ivx-dev/nina-car/commit/0f21547) |
| | The page of routines | [ivx-hmi `8a199ff`](https://github.com/ivx-dev/ivx-hmi/commit/8a199ff) |
| | One check on GitHub, called by seven plugin repositories ([IVX-PLT-REL §3.1](../IVX-PLT/IVX_Plugin_Release_v0.1.md)) | [ivx-hmi `5a54b51`](https://github.com/ivx-dev/ivx-hmi/commit/5a54b51) |
| | The short part of each test level 0 and 1 on every push; the rules' certification in parallel jobs | [nina-narratives `2d0593e`](https://github.com/nina-ai-dev/nina-narratives/commit/2d0593e), [ivx-testing `20f8852`](https://github.com/ivx-dev/ivx-testing/commit/20f8852) |
| Runs on the Pi 4 | The cockpit, Nina and the plugins; load and temperature measured once | [Pi 4](../../validation/boards/pi4.md) |
| Built, not tried | A first kernel and a bare card image for the Q6A; the board is not here | [Q6A](../../validation/boards/q6a.md) |
| Not done | Any of the forty gate cases as a whole; a frozen candidate, signed and built twice alike; the release campaign of [IVX-VAL-002 §4.3](../IVX-VAL/IVX_Test_Pyramid_and_Deployment_v0.2.md); the review of the security model; figures for delay and acoustics | – |
| Moved here | The security tests in the guest and in the car (26 December); the test campaigns of M4 and M5 (27 December) | [queue](../../baselines/M6-queue.md) |

**M6's board is the Raspberry Pi 4**, by the owner's decision of 25 December. Where gate G6 in §7.2 and in IVX-VAL §9 still asks for a signed Q6A candidate, it is read as the Pi 4's.
VAL-IT26, the one of the forty that needs the Q6A, is judged with the Q6A's own release and not for M6: thirty-nine cases are left.

**EXP-T33 in M1's gate (25 December 2026, the reviewer's ruling).** L7 and L8 are one process in ivx-hmi by the design's decision, so "L7 crashes" has no separate case to run. L8's half passes (ivx-hmi `//experience:screen_lost_test`). The row of the G1 ledger reads "not applicable as written", with this sentence; it does not hold G1 open.

### 5.0 M0 mandatory acceptance criteria — SITL-first

These criteria are mandatory for G0 in addition to the existing VAL-G0 requirements. They supersede any conflicting implementation-tooling suggestions in this roadmap. M0 establishes an executable engineering foundation, not a finished cockpit. M1 remains the usable desktop cockpit milestone.

| ID | Mandatory criterion | Required acceptance evidence |
|---|---|---|
| M0-AC01 | Production application and cockpit implementation uses C++ and native Qt Quick/QML. No PyQt, PySide or Python cockpit prototype as a substitute. Python is permitted for Artheia, tooling, fixtures and test orchestration, on the build machine only: nothing Python is in an image or runs in a guest or on a board. | Build and launch a minimal native C++/QML host smoke application; review dependency graph and source ownership. |
| M0-AC02 | Bazel/Bzlmod is the primary application build and test entry point. Pin Bazel, toolchains, dependencies and generator inputs. Qt-specific CMake integration is permitted only behind a documented Bazel entry point; no independently maintained second application build. BitBake remains responsible for AGL images. | Clean locked checkout builds and tests via Bazel in CI; record exact commands, versions and artifact hashes. |
| M0-AC03 | Artheia .art models from the reviewed IVX-API baseline are the interface source of truth. Generate and compile typed interfaces through the build; do not hand-create competing schemas or silently alter the contract. | Validate models, generate types, compile producer and consumer, run compatibility and negative contract tests; record model and generated descriptor hashes. |
| M0-AC04 | Integrate the pinned Theia runtime as a Bazel module and demonstrate a real host runtime path between typed components. Verify the actual upstream rig/generator API at the pinned revision rather than assuming documentation examples work. | Build and execute a minimal typed request/result path using Theia; record runtime revision and configuration. An in-process fake alone does not satisfy this criterion. Preserve local typed runtime evidence; additionally one Theia supervisor with two independently restartable children SHALL exchange generated RemoteCodec/Protobuf over actual AF_TIPC per PLT-COM-T01. Report remote NOT_RUN/BLOCKED separately; no local fallback. |
| M0-AC05 | SITL is the first executable integration target. Use the same production L8 policy, native QML components and typed service boundaries intended for physical targets. Simulate external hardware, providers and Nina through explicit adapters; no separate cockpit policy or direct UI-to-fake-state shortcuts. | Headless deterministic scenario and minimal interactive native smoke path exercise shared production targets; demonstrate one dial-to-radio request and authoritative result with fake hardware/provider. |
| M0-AC06 | Every implementation task has a bounded owner, prerequisites, design/contract reference, deliverables, executable positive and negative acceptance tests, non-goals and evidence tier. | Reviewable task and commit records and CI evidence linked from the G0 ledger (ivx [`integration/g0.md`](https://github.com/ivx-dev/ivx/blob/main/integration/g0.md)); the eight original S01–S08 traces retained in CI, and S01, S02, S05 and S06 rerun through the integrated host path. S03, S04, S07 and S08 need owners that M0 does not build (call and capture, audio focus, profile identity, the package journal). Their integrated reruns are gate items of M4, M2, M4 and M5; the G0 ledger lists them NOT_RUN with that milestone, and they do not hold G0 open (decided 22 December 2026). |
| M0-AC07 | Reproducible integration and explicit gate status. Existing source-lock, bootstrap, shared CI and hardware inventory obligations remain. | Independent clean checkout reproduces dependency SHAs and normalized golden traces; report each criterion as PASS, FAIL, BLOCKED or NOT_RUN with evidence. No hardware, production IPC security or receiver qualification inferred from host success. |

**Execution order:** (1) IMP-WP01/02: pinned Bazel workspace and CI; (2) IMP-WP03: Artheia generation and contract checks; (3) IMP-WP04/17: Theia runtime smoke and shared L8 SITL path; (4) IMP-WP05/06: minimal native Qt/QML smoke and dial binding integration; (5) rerun S01, S02, S05 and S06 through the integrated path, keep the eight original traces green, and publish G0 evidence. Hardware inventory and platform investigation may proceed in parallel. Do not start a standalone graphical cockpit prototype before the build/contract/runtime foundation is demonstrated.

The Godwit [simulator guide](https://github.com/trailcurrentoss/TrailCurrentGodwit/blob/main/hmi/docs/simulator.md) is a reference for desktop interaction and simulated inputs, not an authority for IVX architecture, build tooling or control policy. Full cockpit layout, native application surfaces and broader interactive scenarios belong to M1. If an upstream dependency prevents a mandatory M0 criterion from passing, record the blocker and stop the affected workstream rather than silently substituting another stack.

M0 additionally requires [PLT-COM-T01–T07](../IVX-PLT/IVX_Communication_and_Process_Deployment_v0.1.md#6-build-deployment-and-m0-acceptance): native TIPC, simulated AGL gRPC adapter, native Qt smoke with fake presenter, exclusive lifecycle ownership, dependency audit and PER durability fault test. T01 demonstrates typed read/response and asynchronous event delivery; T02 is connectivity-only (typed read/response, timeout, disconnect and reconnect). Domain behavior remains in owning subsystem specifications; AC05 and existing golden scenarios remain unchanged. Actual Nina integration and board qualification remain separate evidence gates.

### 5.1 What we can start immediately

- Implement and test deterministic EXP activity/presentation/binding reducer with **fake** services and fixed scenario traces: [EXP-WP01–05, WP13; EXP-T01–46](../IVX-EXP/IVX_Experience_Orchestration_v0.2.md#15-work-packages-and-code-ownership).
- Create the QML shell/activity cards and fake dial host-feedback path without depending on full Nina, SDR, CarPlay or AGL build.
- Define minimal versioned envelope: authenticated source identity, service session/epoch, request/event ID, expiration, source revision, interaction result, current snapshot and ordering.
- Bootstrap independent GitHub Actions for documentation schema, host unit tests and eventual cross-repo integration.
- Start parallel acquisition of Pi4 reference hardware, existing HAL maintainer/revision, Q6A firmware/BSP, actual Nina IPC and separate projection receiver/licensing evidence.

**Do not postpone provider access, firmware rights, physical wiring or legal review until the “projection milestone.”** Their evidence, not just code, controls project feasibility.

## 6. CI design — merge consistency on every push

**Inventory rechecked 22 December 2026.** ivx-docs has three workflows (radio model, service profile, validation register). Each implementation repository calls the shared `host.yml` from `ivx-dev/.github` at a pinned commit and runs it on push to `main`; ivx also has an image preflight workflow and ivx-experience a nightly stress run. Open: any CI on a target image or board (required-check settings are no longer sought: without pull requests there are none, 25 December 2026). A host run cannot qualify board boot or audio.

The following implementation workflows are proposals. Pin reusable workflows and local callers to reviewed revisions with minimum permissions. Keep credentials and signing keys out of untrusted runs.

**Amended 25 December 2026 (the owner's decisions of 22 to 24 December):** work is committed straight to `main`, without pull requests, and closing M0 does not change that. Nothing blocks a push. The run on a push is a merge-consistency check of about five minutes; the long suites run periodically or by hand; a red `main` is mended at once by whoever broke or first saw it. Where the tables below say "PR", read "push to `main`"; where they say "merge gate" or "merge-blocking", read "mended at once when red". The classes of evidence stay as they are.

### 6.1 Checks on a push to `main` (written as PR checks and a merge gate; see the amendment above)

| CI class | Trigger / scope | Required evidence |
|---|---|---|
| **Docs/contract** | PR touching `ivx-docs`, `contracts/` or APIs | Markdown/YAML/JSON schema validity, link/path resolution within repo, ADR/ID uniqueness, schema compatibility and breaking-change declaration |
| **Static source** | Every implementation PR | Formatter, lint, warnings policy, C/C++/QML/firmware static checks appropriate to language; no compiler warnings silently ignored |
| **Dependency trust** | Every PR with dependencies/build metadata | Pin integrity, license inventory, vulnerability review (with reviewed suppressions and expiry), generated-code reproducibility and provenance |
| **Host unit** | Every implementation PR | Deterministic reducer state tests, service state machines, protocol serialization, input sequence/expiry, mock backend errors |
| **Contract** | Every changed external service interface | Producer and consumer fixtures; compatibility against last pinned release and new candidate; unknown-field/unknown-version handling |
| **Integration simulation** | Relevant app/service PRs and manifest candidate | Boot fake service graph, replay acceptance traces with event reordering, failure injection, independent Nina-off tests |
| **Image metadata** | Changes to `meta-ivx`, `meta-ivx-bsp` or pinned layers | BitBake parse/layer checks, dependency/provider collision, license/manifest output; image build when eligible runners available |
| **Native UI** | HMI PR | QML load/layout tests, resource isolation, input mapping, screenshot/golden checks with controlled fonts/device scale |
| **Security** | Auth/profile/IPC/network/deployment changes | Negative permission tests, fuzz/sanitizer runs where feasible, secret scan, SAST/SBOM, restricted bridge tests |
| **Release integration** | Pinned manifest PR and promotion | Exact-source checkout, targeted builds, contract suite, artifact hashes, package license/binary manifests, signed release candidate after approval |

**Gate distinction:** host policy simulator and parse checks run on every push from M0 (not merge-blocking: see the amendment above). Hardware, OTA and approved receiver tests initially appear as **required milestone evidence with an explicit BLOCKED state** rather than a misleading successful CI tick. Before M6 product release, all declared mandatory hardware/phone/receiver tests must pass in their proper tier, not be waived because runners are unavailable.

### 6.2 Workflow and runner architecture

Proposed local callers (the committed ones are each repository's `host.yml`, on push to `main` and on a schedule; no `pr.yml` exists): `.github/workflows/pr.yml` (format, unit and contracts), `integration.yml` (manifest-triggered compatibility), `nightly.yml` (extended simulation, sanitizers, fuzz corpus and SBOM) and `release.yml` (tagged protected environment; manual approval for signing and promotion). Version reuse contracts from `ivx-dev/.github/.github/workflows/` **after implementation**, pinning referenced revision rather than tracking mutable main. Restrict default `GITHUB_TOKEN` to `contents: read`, `pull-requests: read` and minimal write permissions for the exact publication step.

Runner tiers:

| Tier | Infrastructure | Tests | Caution |
|---|---|---|---|
| H0 · hosted Linux | Standard GitHub Actions; no privileged device access | Docs, host CMake/Qt where installable, unit, pure policy, fixture validation, schema compatibility | Cannot prove AGL board, actual USB sync, RF or receiver certification |
| H1 · containerized build | Pinned container and toolchain cache, long-running controlled worker | Yocto parse, SDK compile, QML smoke, packaging metadata, selected cross-build | Don't assume hosted disk/RAM suffice for full AGL image |
| H2 · trusted self-hosted builder | Isolated runner with persistent Yocto downloads/sstate and controlled caches | Complete Pi/Q6A images, SBOM, reproducibility comparison, signed immutable artifact candidate | Pin runner image and trust boundaries; do not expose signer to arbitrary PR |
| H3 · lab hardware runners | Managed Pi4/Q6A bench with USB relay, serial console, programmable power, audio loopback and exact devices | Cold boot, touch/panel, SDR, Elecrow dials, microphone/call, suspend, fault injection, power-loss OTA | Physical results require timestamps, operator safety and board identifiers |
| H4 · licensed phone/receiver lab | Approved receiver implementations, tracked phone/OS combinations and legal entitlements | CarPlay and Android Auto independently, HFP routing, viewport, double-duck, disconnect | Proprietary artifacts never uploaded to public CI |

**Artifact policy:** PRs upload only sanitized test reports and short-lived binaries where licensing permits; releases retain SHA256 digest, build provenance, manifest, image/package and firmware identifiers, SPDX/CycloneDX SBOM, license obligations, test report and approval record. No private Nina conversation, phone contacts, raw recordings, credentials or firmware secrets in logs. Review retention and artifact access.

### 6.3 Sample minimal caller workflow (the original proposal; the committed callers are each repository's `host.yml`)

```yaml
name: pr
on:
  pull_request:
permissions:
  contents: read
jobs:
  host:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@<PIN_REVIEWED_FULL_COMMIT_SHA>
      - name: Run repository-owned verification
        run: ./scripts/ci/host-check.sh
```

Every repository must actually supply and locally test the called script before enabling the gate. The placeholder SHA is **deliberate**; do not commit an unresolved digest as runnable CI. Adopt repository-specific dependencies and allowed tool versions explicitly, not hardcoded across all languages. This document does not falsely claim CI has run.

## 7. Test pyramid and traceability strategy

Tests are specified by **contract and evidence tier**, not just by test runner. Each test record carries the stable design ID, the commit of each of our repositories, the lock of the third-party sources, target/board revision, firmware/image hash, prerequisite capabilities, stimulus, observed transitions, timestamps, redacted logs, result **PASS/FAIL/BLOCKED/NOT_RUN**, and reviewer. `NOT_RUN` cannot be counted as pass. Simulator tests must carry `simulation=true`, and read-only vehicle vs synthetic VSS sources require separate credentials and provenance.

**Corrections of 25 December 2026** (the text brought into line with the owner's decisions; no gate's demand is changed). Until this date the record named "repo commit SHA, integration lock SHA": our own repositories are no longer pinned to each other (the owner, 24 December 2026), so a run names one commit per repository, and the lock that remains is that of the third-party sources. Work goes straight to `main` without pull requests, so no pull request carries the review: the reviewer of a record is whoever files its row in the gate's ledger (`ivx/integration/g0.md` and after), and the gate's disposition is [VAL §9](../IVX-VAL/)'s. "Every push" in the table below means the short merge-consistency run of §6, about five minutes; what does not fit there runs nightly or by hand before a gate, and a tier with no recorded run is NOT_RUN. The table has no row for **the image in the emulator**: that is [IVX-VAL](../IVX-VAL/IVX_Integration_and_Validation_Strategy_v0.2.md#3-verification-environments-and-runner-model)'s tier V2i, between the desktop tier and the boards, and since there is one image for the emulator and the unit (the owner, 24 December 2026) what a milestone shows is shown there; "Platform qualification" stays the boards' row. What exists at each tier today, counted from records, and what M6 needs of it, is in [IVX-VAL-002 · Test Pyramid and Traceability, as found](../IVX-VAL/IVX_Test_Pyramid_and_Traceability_v0.1.md).

| Tier | What it proves | Examples and original acceptance families |
|---|---|---|
| **Unit (every push)** | State transitions and bounded components | EXP event reducer, attention ordering, epoch/revision, CBM gesture latch; AUD focus leases; VEH freshness mapper; CON session state |
| **Component contract (every push)** | Producer/consumer agreement and denial | No stale `InteractionResult`, service `ActionOutcome` confirmed vs unconfirmed, audio capture denied, vehicle zero-dispatch |
| **Deterministic integration (every push or periodic)** | Event ordering and process interactions with fakes | EXP-T02–07, T10–18, T21–23, T32–35; HMI-T03–09, HMI-T15–17; AI-Txx of related scenarios |
| **Property/fuzz/negative (periodic)** | Fail-closed under malformed and adversarial inputs | Duplicate/out-of-order USB event, session collision, expired auth, web bridge injection, unknown schema, lost ack, race after manual correction |
| **Desktop HMI (every push or periodic)** | Render and layout behavior under controlled environment | 1280×400 QML, card expand/dismiss, persona crash, web isolation; **not** receiver/board approval |
| **Platform qualification (nightly/lab)** | Actual board and image integration | PLT-T01–09, SW T1–T2, panel/touch transform, SDR FM, AEC measurement, PipeWire/WirePlumber, reconnect and suspend |
| **Phone and receiver (licensed lab)** | Real profile and vendor-permitted projection | CON-T01–10, distinct tests for each receiver that is built (Android Auto first), authorized viewport and call handoff |
| **Vehicle read-only (simulator + bench)** | Trust and freshness behavior | VEH-Txx, SW T7, live gateway mapping; no write, independent cluster |
| **OTA recovery (isolated lab)** | Authenticated update and data survivability | SW T6, PLT-T06–07, invalid signed set, power cuts during activation and migration |
| **End-to-end release** | Integrated product candidate readiness | SW T1–T7, EXP-T01–46 relevant tiers, traceable blockers and per-target evidence |

Automate **contract outcome**, not merely invocation. For example, “radio tune request sent” is not a pass unless backend confirmed frequency; “audio focus requested” is not a pass unless measured route/attenuation agrees; “webview opened” is not a pass unless untrusted bridge access is denied. A simulated companion image cannot close an actual CarPlay certification blocker (no certification statement is made now; until 25 December 2026 this read "a matter of M5": M5 is Android Auto only by the owner's adaptation of that day, see §5).

### 7.1 Golden scenario traces (first executable artifacts)

Store an ordered canonical fixture in `ivx/integration/scenarios/` and expected semantic decisions in `expected/`; each owning service repository also has smaller unit fixtures. Start with:

| Trace | Inputs | Non-negotiable assertion | Document |
|---|---|---|---|
| S01 · Input switching | right dial tune; foreground switches to nav mid-gesture | No detent is retargeted to zoom until gesture boundary + acknowledged binding | [EXP §7](../IVX-EXP/IVX_Experience_Orchestration_v0.2.md#7-context-binding-manager-physical-controls-without-semantic-firmware), EXP-T02–07 |
| S02 · Nina fails | Task card and temporary binding, Nina dies | Remove dependent grants. Confirm a fresh native FM operation and preserve unrelated native input. | VAL-IT31/35, API-T07 |
| S03 · Call preempts capture | Both assistants independently, active and pending, duplicate ring and delayed release | Fence both on first credible ring. No call capture before verified release and answer. No automatic reactivation. | VAL-IT07/09, SEC-T14 |
| S04 · Manual pause | media manually paused before navigation and call | No unsolicited resume | AUD, EXP-T20 |
| S05 · Denial vs confirmation | Nina volume request, async ack, out-of-order actual state | No false `CONFIRMED`, current manual revision wins | AI §4, EXP-T17–19 |
| S06 · Vehicle stale | valid cabin sample → expired → gateway outage | Unavailable/unknown not parked; zero live write | VEH, EXP-T29–30 |
| S07 · Profile change | cards, contacts, pending confirmation and rotary lease | All old-profile privileges/frames rejected | AI §10, EXP-T36 |
| S08 · Package recover | interrupt activation/migration | V1 model restores compatible package/data or isolates failed forward recovery. Field tests remain separate | SW §3.1, PLT §6, PLT-003 §5 |

For a trace, compare **semantic normalized events** (and correlation IDs) rather than fragile render frames alone. Randomized event scheduling should produce identical decisions given identical causal order and policy version; where independent events commute, compare permitted partial-order outcomes instead of naively expecting one global order. Record seeded permutations to reproduce failures. Require explicit evidence for user gesture “begin/end” semantics and audio capture close before applying real physical claims.

**Where the traces stand (25 December 2026, from the runs; a statement, not a new demand).** The fixtures are `ivx/integration/scenarios/m0.json` and `expected/m0.json`. All eight replay on the host model on every push (tier V1). S01, S02, S05 and S06 also run through the integrated host path (`ivx/sitl/native`); S03 and S07 are owed by M4 and S08 by M5. S04's integrated run is counted by the emulator rig's case E12, a real player and the audio service in the image (ivx-controller's ruling of this day); its document column's EXP-T20 has no test of its own, and the ledger files E12 under HMI-T12. The eighth legacy fixture is `08-service-restart`, a queued event across a service restart: it is not the package recovery this table names S08, which no run shows yet. A recorded run with seeded permutations of the event order is not established. The traces' state, their digests and the scenarios the product has gained since (plugins, Nina's deeds, the microphone, updates, a played drive) are in [IVX-VAL-002 §5](../IVX-VAL/IVX_Test_Pyramid_and_Traceability_v0.1.md#5-the-golden-scenarios).

### 7.2 Release acceptance gates (proposed)

- **Gate G0:** third-party sources pinned, our own repositories recorded by commit for each run; tests labeled by evidence tier; compile and unit/contract checks reproducible. (Until 25 December 2026 this read "All repos pinned".)
- **Gate G1:** Native HMI, fake services and L8 operate without Nina, with no wrong-capability input.
- **Gate G2:** Actual board capabilities documented; Pi4 and Q6A use common API and each independently passed PLT-T01–03 and SW T1, as VAL-G2 defines (audio, PLT-T05, is not part of G2). The emulator's image is the unit's image (the owner, 24 December 2026): PLT-OTA-T01–02 are run on it per board when the boards are on the rig (§9.1).
- **Gate G3 · M2** requires FM and media provider effects, measured audio policy and native coverage below.
- **Gate G4 · M3 and M4** requires independent Nina isolation and recovery evidence plus verified phone, physical controls, read-only KUKSA and cluster isolation. Apply the split in [VAL §9](../IVX-VAL/).
- **Gate G5:** The Android Auto receiver has licensing/technical evidence (the owner, 25 December 2026: "only android auto"; before: both projection receivers); Theia signed package update and recovery proven with power cuts. Require PLT-OTA-T03–07 before field OTA (§9.1).
- **Gate G6 · M6** requires G0–G5 evidence and a signed Q6A candidate with complete privacy, security and hardware acceptance, zero unresolved P0 and no unaccepted P1 blocker.

Use [VAL §9](../IVX-VAL/) as the gate authority. G0 maps to M0, G1 to M1, G2 to P1 and P2 together and G5 to M5. Record status per build, target and tier. M2 development can start with fakes while both board reports are pending.

| Native work in M2 | G3 evidence | Later integration |
|---|---|---|
| INF-WP04 navigation | INF-T08/09 and VAL-IT33. Test actual basic guidance, offline limits, loss of fix and stale prompts. | M4 independent cluster, M6 approved map data and provider rights |
| INF-WP07 settings and notices | INF-T14/15 and VAL-IT34. Fail a save and switch profiles. | M4 revoked phone data and stale notices |
| INF-WP07 climate | INF-T13, labelled simulation and unavailable controls with zero live writes | M4 VAL-IT13 with actual read-only source |

A gate can be **blocked** by inaccessible vendor assets or a missing HAL revision. Never downgrade a mandatory product capability to optional solely for passing a test.

## 8. Coding-agent work packages and commit discipline

Each implementation task must include **one accountable repository and smallest independently reviewable seam**, a linked design/ADR section, interface revision, prerequisite fakes, concrete commands to run, positive and negative tests, expected evidence and declared non-goals. Do not assign multiple coding agents overlapping ownership of the same API or let each invent a different message envelope.

| Package | Owner repo | First outcome | Required dependency / test |
|---|---|---|---|
| IMP-WP01 | `ivx` | Manifest schema, lock validation, `doctor`/bootstrap stub with test | Independent repo SHA checks and clean checkout |
| IMP-WP02 | `ivx-dev/.github` | Reusable docs/host verification and PR template | Sample caller passes; pin action sources |
| IMP-WP03 | `ivx-docs` | Maintain reviewed API/SEC baseline and bind implementation evidence to versions | API-T01–10 and SEC-T01–28 mapped to owners. Verify trust, limits, compatibility and transport per candidate. |
| IMP-WP04 | ivx-hmi `experience/` (§2 on L8) | Deterministic activity/attention reducer, fake event source | EXP-WP01–03/13, scenario S01/S02 |
| IMP-WP05 | `ivx-hmi` | Minimal Qt/QML native shell and cards with fake service states | Host QML smoke, no Nina dependency |
| IMP-WP06 | ivx-hmi `experience/` and System UI, tested separately | Binding descriptor and applied-ack barrier, fake dials | No wrong-target gesture, lost-ack test |
| IMP-WP07 | `ivx-device` | Hardware revision/BOM and physical interface register | Identified 7.9-inch panel, Elecrow, microphone, SDR, power |
| IMP-WP08 | `meta-ivx` | Common layer and image parsing with pinned AGL baseline | BitBake layer graph and package/license inventory |
| IMP-WP09 | `meta-ivx-bsp` | Pi/Q6A machine experiment split and firmware audit | Pi reference boot; Q6A provider conflict resolved |
| IMP-WP10 | `ivx-platform` (create when HAL source known) | Adapter and supervisor/health test harness | PLT-T02–05; never duplicate existing HAL |
| IMP-WP11 | `ivx-infotainment` (create) | Native audio/media/radio capability API and fake/real separation | SW T2, denied/unconfirmed results, RTL-SDR proof |
| IMP-WP12 | `ivx-audio` (create) | Independent focus/capture policy, fake→PipeWire/WirePlumber | AUD-Txx; call capture interruption and manual pause |
| IMP-WP13 | `ivx-connectivity` (create) | Phone session model and simulated receiver, gated real adapters | CON-T01–04 first; distinct T05/T06 vendor evidence later |
| IMP-WP14 | `ivx-vehicle` (create) | Scoped read-only VSS adapter and no-write gateway; pre-M4 production mapper/real broker SITL | ivx-vehicle owns VEH-T23–25 evidence, pinned gateway/mapping/catalogue/broker/API, zero dispatch and stale provenance; prerequisite to M4 |
| IMP-WP15 | `ivx-hmi` (System UI) + nina-ai-dev/nina-car + the L8 owner | Nina semantic adapter; persona component supervision and placement in the System UI (`ivx.persona/1`) | EXP-T11–18, HMI-T26–31, AI task persistence |
| IMP-WP16 | `ivx-platform` / `meta-ivx` | Theia supervisor experiment and signed package journal | PLT-T05–07 with power cut and compatible migration |
| IMP-WP17 | `ivx` | Integration harness, pinned cross-repo build and evidence index | S01–S08, release gate dossier |
| IMP-WP18 | `ivx` with subsystem owners | Q6A integrated candidate and licensing/validation report | SW T1–T7, CON projection independently, G6 |

**Task record (written as a PR contract template; there are no pull requests):** `Design reference`, `Owner/repo`, `One bounded change`, `API/schema impact`, `Positive tests`, `Negative/failure tests`, `Evidence tier (host/bench/board/receiver)`, `Hardware or external blocker`, `Backward compatibility`, `Revert strategy`. Avoid a single change that simultaneously introduces a new IPC, Qt renderer, audio policy and firmware.

### 8.1 Initial backlog in implementable order

| Order | Issue title / deliverable | Exit definition |
|---|---|---|
| 01 | `[ivx] Validate and pin repository integration manifest` | One CLI verifies exact SHAs and rejects missing/mutable placeholders |
| 02 | `[docs] Pin API profile and SEC constraints for host tests` | Two independent fixture producers/consumers agree on schema and denial |
| 03 | `[CI] Add host lint/unit/contract checks` | GitHub Actions workflow actually runs on a push to `main`; archived logs |
| 04 | `[experience] Reducer + activity state machine` | Pure deterministic seeded scenario tests, startup without Nina |
| 05 | `[hmi] Qt shell + fake service surfaces` | Native radio/volume/control surface on host |
| 06 | `[experience/hmi] Binding barrier and gesture race` | No old/new binding mix during acknowledgment loss |
| 07 | `[platform] Inventory existing HAL and AGL units` | Revision, license, endpoints, process owners, runbook |
| 08 | `[bsp] Pi reference image boot and report` | Reproducible serial boot, panel and touch evidence |
| 09 | `[bsp] Q6A vendor firmware/layer evidence` | Unambiguous provider and permission record or explicit blocked result |
| 10 | `[audio+infotainment] Service-owned volume/media and independent focus` | Fake→real provider tested with manual pause and capture denial |
| 11 | `[nina] Discover upstream external ports and establish adapter` | No direct Nina internal-state coupling; task/card continuity tests |
| 12 | `[connectivity] Phone session/HFP provider qualification` | One call owner, duplex, grant revocation |
| 13 | `[vehicle] KUKSA provider/mapper, VSS and read-only observer SITL` | Synthetic gateway → mapper → real KUKSA → Artheia/TIPC observer; no writes, correct scope, unit/type mapping, expired sensor invalidation and restart recovery; before M4 |
| 14 | `[release] Reproducible image/package and power-loss suite` | Complete run dossier and explicit blocked vendor features |

Owners should convert these into GitHub issues **only after choosing repo ownership and acceptance contracts**; this roadmap creates no issues and promises no dates.

## 9. Packaging, OTA, security and supply-chain guardrails

**Build versus deployment:** Yocto builds initial board image and packages through `meta-ivx`; machine configuration stays in `meta-ivx-bsp`. Mender delivers the artifacts. Theia UCM, if integrated and qualified, owns signed **package-set activation**, quiescence, health acceptance, journaled recovery and compatible data version migration. Systemd/AGL application manager/Theia each supervise only assigned processes. The release manifest must distinguish initial OS image, application package set, firmware payload and persistent schema; a package updater does not magically recover an unbootable kernel or bootloader.

**Signed release gating:** isolate build/test runners from signing permissions. On protected release approval, attest the exact pinned source, package hashes, license/SBOM and target. Verify untrusted, stale, wrong-board and incompatible packages are denied. Migration requires either reversible compatible data snapshot or tested forward-only recovery path; test power cut at activation and migration. No A/B root filesystem or standard AUTOSAR compliance is presumed.

**Security minimum:** identity comes from authenticated IPC, not caller-provided JSON; least-privilege app/agent access; separate Nina's persona view from untrusted content; never expose vehicle writes or microphone grants through HMI cards; user/profile scope on caches and sessions; exclude keys/contacts/message bodies/recordings from logs. Real IVX-SEC review and threat model remain prerequisites for product-grade security claims.

**Hardware/product constraints:** physical Pi4 and Q6A acceptance separately; Q6A vendor firmware, boot chain and acceleration need proof; RTL-SDR reception, USB microphone AEC reference, rotary touch+RGB protocol need real bench tests. AGL Vimba 22.0.1 is **offline-inspected reference material**, not verified IVX runtime. The TrailCurrent Godwit reference is explicitly unfinished and not ready for deployment in a vehicle. Both CarPlay and Android Auto require separate lawful receiver access, approval and behavior testing.

### 9.1 Image and update acceptance

Use [PLT-003 §5](../IVX-PLT/IVX_Image_Composition_and_OTA_v0.1.md#5-acceptance-and-handoff) and [VAL §9.1](../IVX-VAL/IVX_Integration_and_Validation_Strategy_v0.2.md#91-image-and-update-acceptance) for the following handoffs.

| Required cases | Decision | Accountable repository | Evidence |
|---|---|---|---|
| PLT-OTA-T01–02 | Product image promotion | `meta-ivx` | V0 + V3 or V4 |
| PLT-OTA-T03–07 | M5 / G5 before field OTA | `ivx-platform` | V7 |
| PLT-OTA-T08 | Board repair before field deployment | `meta-ivx-bsp` | V3 or V4 |

- **IMP-WP08** produces the resolved recovery manifest (V0) and proves offline startup and recovery on the actual product image for each board. V3 applies to Pi 4 and V4 to Q6A. Since 24 December 2026 the emulator's image is the unit's image (the owner's decision): there is one image, and no separate product-image qualification is claimed or gated now.
- **IMP-WP16** records signed, isolated fault trials on each supported deployment profile. Include separate third-party and cockpit failures, interrupted publication, security floor changes and a complete recovery trace through the first normal write. Retain the existing PLT, SEC, SW and VAL cases.
- **IMP-WP09** owns the independent service entry and repair rehearsal per board, including replacement of an unbootable base and handling of identity and data. A successful package rollback cannot substitute for board repair.

`ivx` indexes the records by candidate, board, tier and decision. S08 remains a required V1 simulation under IMP-WP17, due at M5 with the package journal. It supplies no field approval.

## 10. Decision log, blockers, risk treatment and stop/go rules

| Risk ID / priority | Concrete blocker or design gap | Immediate action | Do not claim until |
|---|---|---|---|
| IMP-R01 P0 | Existing HAL source/API version unidentified | Obtain owner, revision, license and existing tests | HAL adapter compatibility passed on fake and boards |
| IMP-R02 P0 | Q6A layer/firmware/graphics constraints and provider overlap | Freeze vendor layer selection and required firmware license matrix | Q6A parses, builds, boots and runs panel/USB |
| IMP-R03 P0 | CarPlay receiver access and approved viewport unknown | Start vendor/certification inquiry and device matrix | CarPlay permission and receiver acceptance |
| IMP-R04 P0 | Android Auto receiver access and approved viewport unknown | Separate receiver legal/technical inquiry | Android Auto permission and receiver acceptance |
| IMP-R05 P1 | Nina's surface is audited at pinned revisions ([research](../../research/nina/automotive-split.md)); the automotive agent, its ontology and the target package are unverified | Pin source and inspect external API; create adapter fixtures | Nina end-to-end typed request/task/card and failure trace |
| IMP-R06 P1 | L8/7 dial device-ack barrier unproven | Verify exact hardware/firmware + atomic host mapping | No lost/wrong event under reconnect and remap |
| IMP-R07 P1 | PipeWire HFP/AEC/acoustic target not measured | Backend inventory, capture/focus fake, real bench loopback | Actual focus/capture revocation and intelligibility evidence |
| IMP-R08 P1 | AGL Pi4 image not yet booted for IVX | Record clean image boot and unit/process inventory | Reproducible native shell on Pi reference |
| IMP-R09 P1 | Theia TIPC, ABI and recovery unqualified | Compile, heartbeat, lifecycle and isolated package tests | Signed update and interrupted migration recovery proven |
| IMP-R10 P1 | Navigation provider/GNSS/map redistribution undecided | Evaluate licenses, offline/online behavior and guidance API | Functional tested navigation provider |
| IMP-R11 P1 | Closed 22 December for host CI: every repository runs the shared workflow on push. Still open: target CI (required checks dropped on 25 December 2026: no pull requests) | Add a target tier | Real green run for checked commit |
| IMP-R12 P1 | Security, privacy consent and driver distraction policy open | IVX-SEC and HMI review, policy/test record | Product threat model, rights and human-factors gate |
| IMP-R13 P1 | Stale dial events cross an unproven physical boundary | Apply SW v0.4 and API §7, qualify the host and firmware on both boards | VAL-IT01/16/31 with zero wrong-target effects |
| IMP-R14 P2 | Actual vehicle gateway/VSS mapping and freshness unverified | Inspect deployed KUKSA read grants, catalog and source evidence | Actual read-only observed feed, provenance and denial |
| IMP-R15 P2 | Hardware BOM/power/EMC and lab coverage incomplete | Version the device register and bench fixtures | Signed hardware qualification evidence |

**Stop rules:** Missing evidence yields BLOCKED/NOT_RUN rather than PASS. Do not ship with default credentials or unauthorized receiver assets. Do not bypass read-only vehicle capability restriction (since 25 December 2026: outside the signal domain a plugin owns, nothing writes). Do not allow Nina dependency to block native controls. Do not convert an unreviewed safety or distraction decision into a hardcoded hidden policy. Do not promote a release if its manifest contains a floating source or inconsistent package/data version (a release: day-to-day work is on the mains, and a milestone's candidate is named by one commit per repository).

## 11. Architecture-to-delivery traceability

| Architecture source | Code/repo consequence | Tests and milestone |
|---|---|---|
| [System Concept v0.6](../../system/IVX-SYS-001/) | Independent native infotainment + persistent agentic experience | M1/G1; product M6 |
| [Software Stack §2](../IVX-SW/IVX_Software_Stack_v0.4.md#2-logical-architecture) | L9–L0 ownership; AGL+Theia+Nina independent | M0–M6; SW T1–T7 |
| [Software Stack §3.1](../IVX-SW/IVX_Software_Stack_v0.4.md#31-package-updates-and-recovery) | Versioned package journal, no rootfs A/B assumption | M5, SW T6 |
| [HMI v0.2 §§5–10](../IVX-HMI/IVX_HMI_Architecture_v0.2.md#5-cockpit-presentation-and-applications) | Qt shell, native cards, Nina's native persona view and a distinct content WebView; dynamic dials | M1/M3, HMI-T01–31 |
| [Experience v0.2 §§4–7, 12–16](../IVX-EXP/IVX_Experience_Orchestration_v0.2.md#4-authoritative-state-model-and-terminology) | L8 policy, binding sync, epoch/revision and recovery | M1, EXP-T01–46 |
| [Audio v0.1 §§6–10, 12](../IVX-AUD/IVX_Audio_Architecture_v0.1.md#6-playback-roles-and-interaction-policy) | Independent focus/capture authority and call preemption | M2/M4, AUD tests |
| [Intelligence v0.1 §§4–11](../IVX-AI/IVX_Intelligence_Architecture_v0.1.md#4-nina-external-integration-contract) | Typed black-box Nina adapter and task/card state | M3, AI tests |
| [Connectivity v0.1 §§3–7](../IVX-CON/IVX_Connectivity_v0.1.md#3-phone-lifecycle-and-access) | Sessions, HFP and distinct projection receivers | M4/M5, CON-T01–10 |
| [Vehicle v0.1 §§4–9](../IVX-VEH/IVX_Vehicle_Integration_v0.1.md#4-observation-pipeline-and-schema-boundaries) | KUKSA authorized observed values, no live write | M4, SW T7 and VEH tests |
| [Platform v0.1 §§2–8](../IVX-PLT/IVX_Platform_and_Deployment_v0.1.md#2-architecture-and-repository-ownership) | Repository/BSP/manifest split, one restart owner and OTA | P1/P2/M5, PLT-T01–09 |
| [Architecture interface register](../../architecture/interfaces/) | Cross-repo contracts and error/expiry compatibility | M0 and every contract PR |
| [Validation register](../../validation/) | Evidence tier, original test IDs and run records | Every gate |

## 12. Revision and immediate next actions

**Revision 0.1** establishes a **practical suggested implementation sequence** grounded in the architecture and the **observed** GitHub organization structure. The repo inventory was verified via GitHub at writing; proposed paths, scripts, workflows, product targets and gate thresholds are **not implemented**. All new coding repositories are explicitly *planned*.

**Revision 0.2** aligns gates and evidence with VAL, maps native work to INF, and distinguishes documentation checks from proposed CI.

**0.2 review amendment · 21 December 2026** assigns PLT-003 product-image, OTA and service-repair evidence separately in §9.1.

**M0 closed · 25 December 2026** The owner closed M0 (gate G0) on the commits tagged `M0`; the disposition, the evidence and what is carried to later milestones are in [`baselines/M0.md`](../../baselines/M0.md) and in ivx `integration/g0.md`.

**Amendment · 25 December 2026, the milestones** The owner adapted M2 and M3 (section 5, under the milestone table): M2 is the defined plugins integrated in the one image; M3, Nina integration, is reached and shown by the plugins' installation.

**Amendment · 25 December 2026** brings the text into line with the owner's decisions made since the roadmap was written, found by a reading of M0's readiness: work goes straight to `main` without pull requests, also after M0 closes (§6, §7, §8, IMP-R11); no pins between the project's own repositories, third-party sources stay pinned and a milestone's candidate is still named by one commit per repository (§1, §3, §5 M0's exit gate, §7.2 G0); the run on a push is merge consistency in about five minutes and the long suites are periodic (§5, §6); one image for the emulator and the unit, no separate product-image gate or certification statement now (§5, §7.1, §7.2 G2, §9.1); facts of M1's and M2's rows that the owner's decisions overtook are noted in the rows (the plugin model, volume, the climate, navigation, settings), the repositories `ivx-infotainment`, `ivx-audio` and `ivx-vehicle` of §2 and §8 were never created (the work is in ivx-hmi and in the plugins' own repositories), and a re-cut of M2 is written under the milestone table as a proposal that is not decided; nothing Python on the device (M0-AC01); EXP-T33 not applicable as written (§5). No gate was removed and no status changed by this amendment; what was shown under the earlier wording is kept in the ledgers.

**Amendment · 2 January 2027** adds where M4, M5 and M6 stand (section 5), with the evidence of their gates and a page for each board under [`validation/`](../../validation/). CarPlay is not in this release (the owner). VAL-IT26 goes with the Q6A's own release, since M6's board is the Pi 4.

**First actionable engineering sprint, without calendar assumptions:**

1. Pin API v0.1 and SEC v0.1 in the host manifest and assign the implementation and evidence owners.
2. Move the preference reducer into ivx-hmi `experience/` (§2) and continue the EXP reducer and selection tests independently of Nina.
3. Put a tiny Qt Quick/QML shell + fake service cards in existing `ivx-hmi`.
4. Pin source checkout in existing `ivx`, add a working host CI workflow in each touched repo, record an actual Actions result.
5. Inventory the actual existing HAL and run the first Pi4 reference boot with captured logs; evaluate Q6A BSP and receiver licensing in parallel.

**Definition of roadmap progress:** count closed evidence-bearing milestones, not the number of created repositories or written files. A “blocked” target stays blocked in the dashboard even when the host simulator passes.
