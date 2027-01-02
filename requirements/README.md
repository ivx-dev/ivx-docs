# Requirements and traceability

[Documentation](../README.md) · [Decisions](../architecture/decisions/) · [Interfaces](../architecture/interfaces/) · [Validation](../validation/)

[IVX-SYS-001 v0.6](../system/IVX-SYS-001/) governs product scope. This matrix connects its outcomes to the principles and planned acceptance cases already defined by the design teams. The identifiers belong to the cited revisions. Detailed proposals retain their review status.

## Source registers

| Owner | Design requirements | Acceptance register |
|---|---|---|
| Service contracts | [v0.1 · API-01–08](../design/IVX-API/IVX_Service_and_Interface_Contracts_v0.1.md#1-contract-authority) | [API-T01–10](../design/IVX-API/IVX_Service_and_Interface_Contracts_v0.1.md#10-acceptance-and-implementation-handoff) |
| Software Stack | [v0.4 §§1–9](../design/IVX-SW/IVX_Software_Stack_v0.4.md) | [T1–T7](../design/IVX-SW/IVX_Software_Stack_v0.4.md#10-acceptance-plan-and-revision-record) |
| Experience | [EXP-P01–16](../design/IVX-EXP/) | [EXP-T01–50](../design/IVX-EXP/IVX_Experience_Orchestration_v0.2.md#16-planned-acceptance-scenarios) |
| Platform | [PLT §§2–6](../design/IVX-PLT/) | [PLT-T01–09](../design/IVX-PLT/IVX_Platform_and_Deployment_v0.1.md#7-acceptance-and-implementation-order) |
| Connectivity | [CON §§2–6](../design/IVX-CON/) | [CON-T01–10](../design/IVX-CON/IVX_Connectivity_v0.1.md#7-packaging-privacy-and-acceptance) |
| HMI | [v0.2 · HMI-P01–P12](../design/IVX-HMI/IVX_HMI_Architecture_v0.2.md#2-foundational-interaction-principles) | [HMI-T01–T31](../design/IVX-HMI/IVX_HMI_Architecture_v0.2.md#15-validation-and-acceptance-scenarios) |
| Audio | [v0.1 · AUD-P01–P12](../design/IVX-AUD/IVX_Audio_Architecture_v0.1.md#1-purpose-and-design-principles) | [AUD-T01–T36](../design/IVX-AUD/IVX_Audio_Architecture_v0.1.md#16-planned-acceptance-scenarios) |
| Vehicle | [v0.1 · VEH-P01–P15](../design/IVX-VEH/IVX_Vehicle_Integration_v0.1.md#2-foundational-vehicle-principles) | [VEH-T01–T25](../design/IVX-VEH/IVX_Vehicle_Integration_v0.1.md#11-proposed-acceptance-tests) |
| Intelligence | [v0.1 · AI-P01–P16](../design/IVX-AI/IVX_Intelligence_Architecture_v0.1.md#2-foundational-principles) | [AI-T01–T28](../design/IVX-AI/IVX_Intelligence_Architecture_v0.1.md#13-acceptance-scenarios) |
| Security & Privacy | [v0.1 · SEC-P01–16](../design/IVX-SEC/IVX_Security_and_Privacy_Architecture_v0.1.md#2-normative-security-and-privacy-principles) | [SEC-T01–28 (planned)](../design/IVX-SEC/IVX_Security_and_Privacy_Architecture_v0.1.md#11-proposed-acceptance-tests) |
| Integration & Validation | [v0.2 · VAL-P01–12](../design/IVX-VAL/IVX_Integration_and_Validation_Strategy_v0.2.md#2-validation-rules-and-grading) | [VAL-IT01–35 (planned)](../design/IVX-VAL/IVX_Integration_and_Validation_Strategy_v0.2.md#5-integration-acceptance-scenarios-and-failure-injection) |
| Native Infotainment | [v0.1 · INF-01–06](../design/IVX-INF/IVX_Native_Infotainment_Architecture_v0.1.md#1-scope-and-invariants) | [INF-T01–15](../design/IVX-INF/IVX_Native_Infotainment_Architecture_v0.1.md#7-acceptance-cases) |
| Image composition and OTA | [PLT-OTA-01–06](../design/IVX-PLT/IVX_Image_Composition_and_OTA_v0.1.md#1-decision-for-the-first-image) | [PLT-OTA-T01–08](../design/IVX-PLT/IVX_Image_Composition_and_OTA_v0.1.md#5-acceptance-and-handoff), PLT-T06/07 and VAL-IT19–21 |
| Communication deployment | [PLT-COM-01–08](../design/IVX-PLT/IVX_Communication_and_Process_Deployment_v0.1.md) | [PLT-COM-T01–07](../design/IVX-PLT/IVX_Communication_and_Process_Deployment_v0.1.md#6-build-deployment-and-m0-acceptance), VAL-G0 |
| Vehicle mapper | [VEH §4](../design/IVX-VEH/IVX_Vehicle_Integration_v0.1.md#4-observation-pipeline-and-schema-boundaries) | VEH-T23–25, IMP-WP14 pre-M4 |

## Integration trace

The rows below select representative checks across owners. Run the full source register when accepting a subsystem.

| Required outcome | Source | Evidence to collect | Planned cases |
|---|---|---|---|
| Same service semantics on Pi 4 and Q6A | SW §3, VEH-P13, AUD-P11 | Per-board capability reports with unavailable features explicit | T1, VEH-T20, AI-T21 |
| Native controls survive Nina and network loss | HMI-P09, AI-P06, AUD-P03 | Local radio and volume work without assistant or network | T2, HMI-T02, HMI-T23, AI-T01, AUD-T27 |
| Dials change function predictably | HMI-P05–P07, AI-P13 | [Gesture and feedback trace](../validation/#changing-context-during-rotation) with no redirected steps | HMI-T04, HMI-T08, HMI-T09, AI-T18, PLT-T03, API-T06/07, VAL-IT31 |
| Voice, touch and rotary share a semantic result | HMI-P03, AI-P02, AI-P04 | Equivalent requests and service authorization for each modality | HMI-T29, AI-T04, AI-T06 |
| Persona and external web content remain isolated | HMI-P12, AI-P07, AI-P12 | Minimize and crash recovery plus blocked privileged actions | HMI-T26, HMI-T27, HMI-T28, AI-T22 |
| Calling survives denial of contacts access | SW §6, AI-P08 | Successful hands-free call with no unauthorized import or profile leakage | T3, CON-T02/04, SEC-T06 |
| Both smartphone receivers work independently | SW §6, HMI §10 | Approved viewport, input routing, audio and native return for each | T4, HMI-T13, HMI-T14, AUD-T28, AUD-T30 |
| Calls preempt assistant capture and respect manual pause | AUD-P02, AUD-P04, AI-P09 | [Capture trace](../validation/#call-during-assistant-capture) and current playback intent | T5, AUD-T16–19, AI-T14/15/17, SEC-T14, VAL-IT07/09 |
| Acknowledgement cannot establish success | AI-P05, VEH-P07 | Receipt without effect remains unconfirmed, manual state wins | AI-T07, AI-T08, HMI-T10 |
| Recovery preserves compatible data and drops stale authority | SW §3.1, AI-P10, VEH-P14 | Package and schema pair, restart order and first admitted write | T6, HMI-T22, AI-T28, VEH-T18 |
| Expired or missing signals become unavailable | VEH-P03, VEH-P04, AI-P15 | Source timestamps, expiry, visible invalidation and fresh snapshot | T7, VEH-T02, VEH-T07, VEH-T14, AI-T12 |
| Live vehicle access remains read-only | VEH-P02, VEH-P06, AI-P14 | [Denial and zero dispatch](../validation/#vehicle-data-loss-and-write-denial) for every client | T7, VEH-T11, VEH-T12, VEH-T15, AI-T11 |
| Critical functions remain independent | VEH-P11, AUD-P12 | External cluster and mandatory warning continuity during IVX interruption | T7, VEH-T17, HMI-T19, AUD-T36 |
| Equal-rank attention decisions replay | EXP §5.1 | Initial state, tick cursors, eligible set, winner and policy revision | EXP-T42, VAL-IT27 |
| Operation recovery never repeats an uncertain effect | API §6 | Bounded lookup, overflow, expiry, refreshed state and evicted ID trace | API-T05/10, VAL-IT32 |
| Native guidance, settings and climate survive partial failure | INF §§4, 6 | Provider coverage, stale guidance, persistence failure and live write count | INF-T08/09, INF-T13–15, VAL-IT13/33/34 |

## Gaps to keep visible

- G2 needs independent PLT evidence on both boards. G4 requires M3 and M4 evidence. G5 needs separate CarPlay and Android Auto records; CarPlay is not in this release (the owner, 2 January 2027). What exists for G4 to G6: [evidence](../validation/gates-M4-M6.md). See [VAL §9](../design/IVX-VAL/).
- Quantitative latency, thermal, resource and acoustic limits need target measurements and review. Record observations separately until a threshold is approved.
- An optional feature can pass the unavailable-capability contract while hardware support remains blocked. An unavailable mandatory receiver leaves its own acceptance case blocked.
