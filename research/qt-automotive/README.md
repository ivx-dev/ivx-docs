# Qt Automotive assessment

[Research](../README.md) · [HMI technology strategy](../../design/IVX-HMI/IVX_HMI_Architecture_v0.2.md#12-technology-and-reuse-strategy)

**Starting point.** HMI-ADR-001 and HMI-ADR-003 select Qt Quick/QML and AGL compositor reuse. The review concerns additional modules, licensing and target behavior. No module assessment is recorded as complete here.

| Candidate | Question | Evidence for IVX-HMI and IVX-PLT |
|---|---|---|
| Qt Quick and Controls | Can the shell render and accept touch at 1280 × 400 on both targets? | Actual renderer, frame timing, scaling, touch corners and center, memory and recovery |
| Web engine and embedding | Can on-demand web content run in an isolated profile? The persona no longer uses a web engine: it is Nina's native Qt Quick view (HMI-ADR-030). | Independent crash and resize tests, denied privileged bridge calls, resource budgets and distribution terms |
| Qt GRPC and Qt Protobuf | Nina's persona view speaks `panel.v1` through Qt GRPC. Is the module in the target image, and under which licence is it shipped? | Module present in the AGL image and SDK, the persona view's `panel.v1` exchange on target, and the licence decision below |
| Qt Multimedia | Can playback obey IVX-AUD focus and capture policy? | Authorized route, interruption, mute and backend restart traces |
| Qt Interface Framework | Does it simplify typed service clients while retaining the current HAL? | Compare one existing contract with and without the adapter, including absent devices and reconnect. |
| Qt Application Manager | Is there a verified gap in AGL application lifecycle support? | Document the missing behavior and demonstrate a single restart owner before adding a manager. |

Pin the Qt version, build options and module licenses per target.

**Licence terms to settle before a release (open, [practice review decision 7](../../architecture/IVX_Practice_Review_v0.1.md#owner-direction-and-decisions)).** Under the open-source Qt edition the modules IVX uses fall into two groups. Qt Base, Declarative, Wayland client, SVG and Multimedia are LGPL-3.0 (or GPL). Qt GRPC, Qt Protobuf, Qt Interface Framework and Qt Application Manager are GPL-3.0 only. Both licences carry the installation-information duty for consumer devices: the owner of the car must be able to install a modified version of the covered library, or for the GPL-3.0 modules of the whole program linked with them. That has to be reconciled with signed images and UCM admission (IVX-PLT-003, SEC-P11), either by a commercial Qt licence, by a documented way for the owner to install modified builds, or by not shipping the GPL-3.0 modules (for example a non-Qt gRPC client in the persona view). The Apache-2.0 notice on ivx-hmi and nina-car does not settle this; the shipped binaries do. Check the terms against the exact Qt version and modules in the release inventory. Record simulated results separately. The [Neptune study](../neptune3/) addresses component reuse. Safety-critical rendering and deferred camera features remain outside this assessment.
