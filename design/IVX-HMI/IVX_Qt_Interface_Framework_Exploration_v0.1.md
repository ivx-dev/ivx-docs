# IVX Qt Interface Framework and Neptune 3 — reuse exploration

**Status:** implementation research; **no adoption decision or verified Qt IF build**  
**Date:** 2026-12-21  
**IVX conceptual baseline:** [IVX UX Architecture v0.3-draft](IVX_UX_Architecture_v0.3-draft.md) (proposed agency changes are not normative)  
**Experiment source:** ivx-hmi [`experiments/qtif-radio`](https://github.com/ivx-dev/ivx-hmi/tree/main/experiments/qtif-radio) (merged from PR #1 on 22 December; source-only, not built)

## 1. Purpose and boundaries

Assess which architectural patterns, generated Qt interfaces, application state models and tooling can be reused from Qt 6 Interface Framework (formerly Qt IVI) and Neptune 3. This is an experimental evaluation, not a decision to implement the Neptune System UI.

IVX constraints retained throughout: (1) native AGL compositor/Wayland and native launch infrastructure remain the platform owners; (2) IVI Core owns Qt application registration, UX-facing feature state and native application plugin loading, not domain truth; (3) L8 owns activity, attention and contextual control binding; (4) semantic agency is extended by Metis and Nina; (5) domain services own execution and authoritative results; (6) backend adapter may be WASM, with separately hosted Metis LLP radio composition/RPC; (7) UCM is the exclusive managed release authority; (8) Bazel and the pinned toolchain are the IVX build entry point, while Qt's CMake macros may run under Bazel.

## 2. Source inspection and provenance

Neptune source inspected: [qtproject/qt-apps-neptune3-ui](https://github.com/qtproject/qt-apps-neptune3-ui/tree/dev) **dev at 995eb2c822b82eba8849fcd6dc7de465a7ca72f3**, last commit 2023-06-27. The archived Neptune 3 overview URL supplied for review is [Qt archive](https://doc.qt.io/archives/neptune3ui/neptune3ui-overview.html); its archive endpoint did not load during inspection, so the exact in-repository [overview QDoc](https://github.com/qtproject/qt-apps-neptune3-ui/blob/dev/doc/src/neptune3ui-overview.qdoc), [middleware QDoc](https://github.com/qtproject/qt-apps-neptune3-ui/blob/dev/doc/src/neptune3ui-middleware.qdoc), [application architecture QDoc](https://github.com/qtproject/qt-apps-neptune3-ui/blob/dev/doc/src/neptune3ui-application-architecture.qdoc), and source were inspected instead. The repository's README lists Qt >= 6.2.5, Qt InterfaceFramework and Qt Application Manager.

Source files inspected:
- [remotesettings.qface](https://github.com/qtproject/qt-apps-neptune3-ui/blob/dev/src/remotesettings/remotesettings.qface): declared settings/feature properties; includes a counter-based application-switch pseudo-RPC which IVX should *not* reproduce as state.
- [drivedata.qface](https://github.com/qtproject/qt-apps-neptune3-ui/blob/dev/src/drivedata/drivedata.qface): cluster/navigation feature interface and simulator properties; IVX uses authoritative read-only KUKSA/VSS vehicle observations rather than this generic mock model.
- [remotesettings/backend/backend.pro](https://github.com/qtproject/qt-apps-neptune3-ui/blob/dev/src/remotesettings/backend/backend.pro) and [remotesettings-server/server.cpp](https://github.com/qtproject/qt-apps-neptune3-ui/blob/dev/src/remotesettings/remotesettings-server/server.cpp): generated backend_qtro plugin, QtRemoteObjects server and heartbeat; these demonstrate a *possible* IPC implementation, not a mandated IVX transport.
- [parking.qface](https://github.com/qtproject/qt-apps-neptune3-ui/blob/dev/examples/neptune3ui/parking-app-tutorial/chapter3-middleware/parking.qface), [frontend.pro](https://github.com/qtproject/qt-apps-neptune3-ui/blob/dev/examples/neptune3ui/parking-app-tutorial/chapter3-middleware/frontend/frontend.pro) and [backend_simulator.pro](https://github.com/qtproject/qt-apps-neptune3-ui/blob/dev/examples/neptune3ui/parking-app-tutorial/chapter3-middleware/backend_simulator/backend_simulator.pro): minimal generator reference.
- [tuner info.yaml](https://github.com/qtproject/qt-apps-neptune3-ui/blob/dev/apps/com.pelagicore.tuner/info.yaml), [TunerStore.qml](https://github.com/qtproject/qt-apps-neptune3-ui/blob/dev/apps/com.pelagicore.tuner/stores/TunerStore.qml), [AmFmTuner.qml](https://github.com/qtproject/qt-apps-neptune3-ui/blob/dev/apps/com.pelagicore.tuner/stores/AmFmTuner.qml): tuner is QML application runtime, with local mutable simulation data and hardcoded station models. Its frequency increment branch compares to the **minimum** instead of the **maximum**, so it is not acceptable as production tuning/authoritative-state logic. An IVX radio-app native .so is therefore a different application packaging choice, not a direct Neptune tuner port.
- [neptune3-ui.pro](https://github.com/qtproject/qt-apps-neptune3-ui/blob/dev/neptune3-ui.pro): legacy qmake/ifcodegen build; **do not transplant** into IVX's Bazel/CMake flow.

Current Qt 6 material: [Qt Interface Framework 6.12](https://doc.qt.io/QtInterfaceFramework/), [Dynamic Backend System](https://doc.qt.io/QtInterfaceFramework/backend-system.html), [generator](https://doc.qt.io/QtInterfaceFramework/get-started-ifcodegen.html), [CMake integration](https://doc.qt.io/QtInterfaceFramework/buildsystem-integration.html) and [qt_ifcodegen_add_qml_module](https://doc.qt.io/QtInterfaceFramework/cmake-qt-ifcodegen-add-qml-module.html). Current Qt documents support QFace/QFace-based generation, C++/QML frontend APIs, dynamically selected backends and simulator backends. Qt's own note explicitly does **not guarantee generated-code compatibility across Qt IF versions**: pin the generator/library/toolchain together and test regeneration.

## 3. Reuse classification

| Source concept | IVX assessment | Reason or restriction |
|---|---|---|
| QFace model + ifcodegen/Jinja templates | **Prototype candidate** | Can generate feature API, C++/QML registration and test backends; do not make QFace an independent second source of truth beside the approved IVX-API Artheia .art contracts. |
| Generated Qt IF frontend / dynamic backend selection | **Prototype candidate** | Fits IVI Core's Qt-facing feature API and provider discovery; verify service availability, subscriptions, state revision and backend recovery. |
| Simulator backend | **Reuse concept** | Useful for SITL/QEMU development and deterministic UI tests; production service remains authoritative and simulated input must not enter live deployment inadvertently. |
| Neptune store → view → panel → control | **Reuse design discipline** | Store as application-facing state projection; views bind to stores; controls remain reusable. No domain execution authority in QML stores. |
| QML modules/shared controls/theme | **Selective reuse** | Fit native Qt/QML; styling, geometry and gesture semantics remain IVX-specific. |
| Qt Application Manager app metadata/launcher | **Study only** | Manifest, installability and lifecycle patterns relevant; do not adopt Qt AppManager as a second launch/Wayland/compositor owner beside AGL and UCM. Its package manifest was compared; the IVX plugin manifest is Nina's `plugin.yaml` with a view and a system part (IVX-HMI v0.2, plugin model). |
| Neptune native multiprocess compositor | **Do not adopt** | Neptune System UI is Wayland server/compositor in multiprocess mode, incompatible with already accepted native AGL compositor ownership. |
| Neptune tuner QML playback and station data | **Do not copy** | Mock streams/local state and tuning defect; no real domain service outcome contract. |
| QtRemoteObjects server/backends | **Optional transport alternative** | IVX retains transport-agnostic feature API and existing Artheia/TIPC, gRPC/KUKSA, D-Bus service contracts. |
| Neptune deployment store/updater | **Do not adopt** | UCM remains exclusive product release and update authority. |
| QML app manifest runtime:qml | **Reference only** | Not equivalent to IVX native radio-app .so loaded by Qt host/IVI Core. |

Reuse is subject to license review before copying any upstream source. Neptune QML source carries GPL-3.0 / Qt Automotive commercial notice and documentation separate FDL licensing. Qt Interface Framework has its own commercial/open-source obligations. **Architectural concepts are not a license to transplant code.**

## 4. Proposed IVX integration mapping

A generated *Qt Interface Framework frontend* would reside at the **IVI Core / radio-app** feature boundary and expose properties, availability, changed signals and requests to QML. IVI Core manages the application-facing state projection; generated frontend properties must be updated from actual service snapshots/events, not from optimistic commands.

There is a material mismatch: current Qt IF generated **backend plugins are native QIfServiceInterface implementations**, whereas the IVX radio-backend design calls for a bounded WASM adapter plus a separately hosted Metis LLP rule composition with RPC connection to the director. A WASM module cannot simply be loaded as a native Qt IF plugin. An IVX-specific **thin native Qt IF backend bridge** would be required to connect frontend requests/state to the WASM adapter/IPC while keeping the latter isolated. This is a proposed adapter boundary, **not an accepted concrete implementation**. Evaluate whether this adds unjustified complexity compared with direct Artheia→Qt projection before adoption.

The Metis radio LLP composition remains an associated part of radio-backend and supplies domain reasoning/instruments via existing RPC port machinery. Its local process, restart boundaries and exact contract are still unqualified. The separate radio-service owns frequency and hardware operation; Metis's approved deed and a transport acknowledgment are not substitutes for a service-confirmed tuning state. L8 remains owner of active application, attention and contextual encoder binding, including its applied-ack barrier.

## 5. Qt 6.12 prototype experiment and execution status

**Prototype scaffold:** [ivx-hmi draft PR #1](https://github.com/ivx-dev/ivx-hmi/pull/1), experiments/qtif-radio. Files: synthetic radio.qface, modern CMake entry invoking qt_ifcodegen_add_qml_module(frontend) and qt_ifcodegen_add_plugin(backend_simulator), plus instructions and evidence limitations.

**Build-environment inspection:** ivx-hmi main (commit 6d74395) already pins Qt **6.12.0** (qtbase, qtdeclarative, multimedia, QtWayland, SVG, shader tools and ICU), GCC **15.3.0** from ivx-toolchain and a Bazel-owned CMake 3.31.1/Ninja 1.12.1 smoke. **Qt InterfaceFramework and ifcodegen are not in that pinned SDK archive list.** The current local container also lacks the Qt 6 SDK and Bazel launcher, and GitHub source cannot be cloned from it due DNS restrictions. Therefore **there was no successful Qt IF configure, build, code generation, runtime test or QEMU run**. Do not equate scaffold creation with a built prototype. No Qt IF CI pass is claimed.

| Experiment | Required evidence | Status |
|---|---|---|
| QTIF-E01 | Pin matching Qt IF 6.12 generator, runtime, license and host tools in Bazel-managed dependency closure | **BLOCKED** — not provisioned |
| QTIF-E02 | Generate/build radio.qface frontend and QML types under Bazel/CMake; inspect generated artifacts | **NOT_RUN** |
| QTIF-E03 | Generate/build simulator, test dynamic backend discovery/missing backend | **NOT_RUN** |
| QTIF-E04 | Load native radio-app .so in IVI Core (the accepted plugin model) with the generated frontend, under native AGL, launch/return home | **NOT_RUN** |
| QTIF-E05 | Bridge QIfServiceInterface to bounded WASM adapter and show trap/timeout containment | **NOT_RUN** |
| QTIF-E06 | Register radio LLP composition with Metis director RPC; test restart/absence | **NOT_RUN** |
| QTIF-E07 | Tune intent → decision → service outcome → UX state snapshot → L8 applied binding; stale/replay negative tests | **NOT_RUN** |
| QTIF-E08 | Service/app crash isolation, watchdog/retry/quarantine, no systemic crash | **NOT_RUN** |
| QTIF-E09 | Artheia .art to Qt model projection, generation repeatability, Qt ABI and license/AGL image audit | **NOT_RUN** |

An exploratory manual build on a host provisioned with the required Qt 6.12 module is documented in the spike README; **IVX qualification still requires the Bazel-owned build**, CI evidence and QEMU/AGL integration. No decisions about exact ABI, transport, generator input, process placement or Qt IF adoption are implied by this report.

## 6. Questions for the next implementation design review

1. Can the Qt IF generator be extended to consume the validated IVX-API/Artheia model (or an explicitly checked projection), rather than independently hand-maintaining .qface?
2. Can one frontend expose a stable feature API while simulator, WASM and production service providers switch without losing event revisions or replaying effects?
3. Is QIfServiceInterface's native plugin boundary acceptable as a small trusted bridge, or should IVX use generated plain Qt types without Qt IF's dynamic backend loader?
4. Is Qt IF's generator/runtime licensing and binary compatibility suitable for the AGL image/toolchain and plugin release granularity?
5. Does an isolated Qt application host still meet the IVI Core registry/state contract while AGL owns all actual surfaces and native launch?
6. Can plugin load/recovery remain independent from L8, Metis director and the authoritative radio-service?

**Next gate:** require actual generation/build evidence before choosing Qt Interface Framework as an IVX implementation dependency.

## 7. Living engineering record

This document is the evolving record of coding-agent exploration, separate from the UX architecture decision document. Native AGL compositor ownership is a fixed architectural constraint, not an experiment or an alternative to evaluate. Neptune's compositor is excluded from adoption.

The coding agent shall update this record with each substantive experiment, including failed attempts. Keep the current experiment matrix synchronized with the evidence log; do not silently discard negative findings. Each entry records date, experiment ID, source and dependency revisions, commands, environment, actual results and evidence links, limitations, reusable components, rejected approaches, and the next experiment. Distinguish observed results from hypotheses and proposed design changes. Use PASS, FAIL, BLOCKED or NOT_RUN; a scaffold or successful unrelated CI job is not a successful experiment.

For each candidate, record whether IVX can reuse upstream code (subject to licensing), adapt a pattern, generate equivalent code, or should reject it. Record integration cost and any conflict with accepted IVX boundaries. The coding agent may propose architecture changes but must not silently promote experimental findings into accepted architecture. Link reviewed decisions back to the UX architecture only after approval.

### 7.1 Evidence log

| Date | Experiment | Evidence and result | Next action |
|---|---|---|---|
| 2026-12-21 | Initial source inspection / QTIF-E01 | Neptune source inspected at revision recorded in §2; [draft generator probe](https://github.com/ivx-dev/ivx-hmi/pull/1) created. Qt IF dependency absent from pinned SDK; build BLOCKED. No generated or runtime evidence. | Provision matching Qt IF and generator, run E02–E03, record actual artifacts and failures. |
