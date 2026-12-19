# Qt Automotive assessment

[Research](../README.md) · [HMI technology strategy](../../design/IVX-HMI/IVX_HMI_Architecture_v0.2.md#12-technology-and-reuse-strategy)

**Starting point.** HMI-ADR-001 and HMI-ADR-003 select Qt Quick/QML and AGL compositor reuse. The review concerns additional modules, licensing and target behavior. No module assessment is recorded as complete here.

| Candidate | Question | Evidence for IVX-HMI and IVX-PLT |
|---|---|---|
| Qt Quick and Controls | Can the shell render and accept touch at 1280 × 400 on both targets? | Actual renderer, frame timing, scaling, touch corners and center, memory and recovery |
| Web engine and embedding | Can the persistent Nina persona and on-demand content run in isolated profiles? | Independent crash and resize tests, denied privileged bridge calls, resource budgets and distribution terms |
| Qt Multimedia | Can playback obey IVX-AUD focus and capture policy? | Authorized route, interruption, mute and backend restart traces |
| Qt Interface Framework | Does it simplify typed service clients while retaining the current HAL? | Compare one existing contract with and without the adapter, including absent devices and reconnect. |
| Qt Application Manager | Is there a verified gap in AGL application lifecycle support? | Document the missing behavior and demonstrate a single restart owner before adding a manager. |

Pin the Qt version, build options and module licenses per target. Record simulated results separately. The [Neptune study](../neptune3/) addresses component reuse. Safety-critical rendering and deferred camera features remain outside this assessment.
