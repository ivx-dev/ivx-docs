# IVX Engineering Documentation

System concept, subsystem designs, ADRs and specifications for Intelligent Vehicle Experience.

## Document hierarchy

| ID | Document family | Location | Implementation |
|---|---|---|---|
| IVX-SYS-001 | System Concept & Reference Architecture | [system](system/IVX-SYS-001/) | ivx |
| IVX-DEV | Device Design | [design](design/IVX-DEV/) | ivx-device, ivx-firmware |
| IVX-SW | Software Stack | [design](design/IVX-SW/) | meta-ivx, ivx-infotainment |
| IVX-HMI | HMI Architecture | [design](design/IVX-HMI/) | ivx-hmi |
| IVX-PLT | Platform & Deployment | [design](design/IVX-PLT/) | ivx-platform, meta-ivx, meta-ivx-bsp |
| IVX-CON | Connectivity | [design](design/IVX-CON/) | ivx-connectivity |
| IVX-PRJ | Smartphone Projection | [design](design/IVX-PRJ/) | ivx-projection (proposed) |
| IVX-AUD | Audio Architecture | [design](design/IVX-AUD/) | ivx-hmi for the first increment (§19); ivx-audio later |
| IVX-VEH | Vehicle Integration | [design](design/IVX-VEH/) | ivx-vehicle |
| IVX-AI | Intelligence Architecture | [design](design/IVX-AI/) | ivx-hmi `experience/` |
| IVX-INF | Native Infotainment Architecture | [design](design/IVX-INF/) | ivx-infotainment (proposed) |
| IVX-EXP | Experience Orchestration | [design](design/IVX-EXP/) | ivx-hmi `experience/` |
| IVX-API | Service & Interface Contracts | [design](design/IVX-API/) | Cross-repository (proposed) |
| IVX-SEC | Security & Privacy Architecture | [design](design/IVX-SEC/) | Cross-repository (proposed) |
| IVX-VAL | Integration & Validation Strategy | [design](design/IVX-VAL/) | Cross-repository (proposed) |
| IVX-IMP | Implementation Roadmap | [design](design/IVX-IMP/) | Cross-repository (proposed) |

**Stable points.** [M0](baselines/M0.md), 23 December 2026: the commit of every repository that carries the tag `M0`, what was shown at that point and what was not. [M1](baselines/M1.md), closed by the owner on 25 December 2026: the gate's disposition and what was carried to M2, M3 and M4. [M3](baselines/M3.md), closed by the owner on 26 December 2026. **M4, M5 and M6 are open;** their [evidence on 2 January 2027](validation/gates-M4-M6.md) says what was shown, what was only built and what was not done.

## Document baseline

| Document | Revision | Status | Priority | Remaining effort |
|---|---|---|---|---|
| [IVX-SYS](system/IVX-SYS-001/IVX_System_Concept_v0.6.md) | 0.6 | Baseline | Medium | Preserve scope and verify integration |
| [IVX-DEV](design/IVX-DEV/IVX_Device_Design_v0.3.md) | 0.3 | Baseline | Medium | Physical validation |
| [IVX-SW](design/IVX-SW/IVX_Software_Stack_v0.4.md) | 0.4 | Consolidation for review | High | Validate cross-layer contracts |
| [IVX-HMI](design/IVX-HMI/IVX_HMI_Architecture_v0.2.md) | 0.2 | Design established; amended in place 21–22 December (native persona, HMI-ADR-030/031) | High | Detailed implementation contracts |
| [System UI prototype](design/IVX-HMI/IVX_System_UI_Engineering_Prototype_v0.1.md) | 0.1 | Living prototype record; UI-P01–05 host evidence, UI-P06–09 not run | High | AGL compositor placement |
| [UX architecture](design/IVX-HMI/IVX_UX_Architecture_v0.3-draft.md) | 0.3-draft | Conceptual draft; not normative | Medium | Decide unified agency and its outage behaviour |
| [IVX-AUD](design/IVX-AUD/IVX_Audio_Architecture_v0.1.md) | 0.1 | Preliminary; §19 added 22 December (L8 wiring, AUD-EXP-P01–08 not run) | High | First executable increment, AGL audio inventory and acoustic validation |
| [IVX-VEH](design/IVX-VEH/IVX_Vehicle_Integration_v0.1.md) | 0.1 | Preliminary | High | Actual gateway and VSS mapping |
| [IVX-AI](design/IVX-AI/IVX_Intelligence_Architecture_v0.1.md) | 0.1 | Preliminary | High | Nina integration contract |
| [IVX-PLT](design/IVX-PLT/IVX_Platform_and_Deployment_v0.1.md) | 0.1 | Reviewed preliminary; merged | High | HAL, board and OTA qualification |
| [IVX-PLT-002](design/IVX-PLT/IVX_Communication_and_Process_Deployment_v0.1.md) | 0.1 | Proposed for review | High | Peer identity on TIPC, transport evidence (PLT-COM-T01–07) |
| [IVX-PLT-003](design/IVX-PLT/IVX_Image_Composition_and_OTA_v0.1.md) | 0.1 | Proposed for review | High | Mender and UCM reconciliation, per-application identity (PLT-OTA-T01–08) |
| [IVX-PLT-004](design/IVX-PLT/IVX_Build_Separation_v0.1.md) | 0.1 | Checkpoint plan, 26 December 2026 | High | System builder in CI (no new tests), plugin builder on the fleet's build machine, image builder on its own server |
| [IVX-CON](design/IVX-CON/IVX_Connectivity_v0.1.md) | 0.1 | Reviewed preliminary; merged | High | Bluetooth and receiver qualification |
| [IVX-PRJ](design/IVX-PRJ/IVX_Smartphone_Projection_v0.1.md) | 0.1 | Specification for M5, 26 December 2026; the owner's decision D1 was made on 27 December (a real phone in the laboratory only) | High | Runs of its cases with a real phone; wireless |
| [IVX-INF](design/IVX-INF/IVX_Native_Infotainment_Architecture_v0.1.md) | 0.1 | Reviewed draft baseline | High | Confirm native contracts and qualify FM, media and navigation providers |
| [IVX-EXP](design/IVX-EXP/IVX_Experience_Orchestration_v0.2.md) | 0.2 | Revised interaction model for review | High | Review L8 policy, IPC contracts, dial synchronization and human-factors qualification |
| [Experience Foundation](design/IVX-EXP/IVX_Experience_Foundation_v0.1.md) | 0.1 | Living record of the L8 reference; L8-P01–05 host evidence, P06–07 open | High | Asynchronous boundary and a contract test that is not bound to the reference |
| [IVX-API](design/IVX-API/IVX_Service_and_Interface_Contracts_v0.1.md) | 0.1 | Reviewed common contract; ten open defects in the executable profile ([D1–D10](architecture/interfaces/v0.1/README.md#defects-found-by-composing-the-traces--22-december-2026)) | High | Close D1–D10, then qualify IPC, trust, firmware barriers and delivery limits |
| [IVX-IMP](design/IVX-IMP/IVX_Implementation_Roadmap_v0.2.md) | 0.2 | Revised roadmap for review; inventory rechecked 22 December; where M4 to M6 stand, 2 January 2027 | Medium | Run the cases of M4 to M6, qualify boards |
| [IVX-SEC](design/IVX-SEC/IVX_Security_and_Privacy_Architecture_v0.1.md) | 0.1 | Reviewed requirements; revised by [v0.2](design/IVX-SEC/IVX_Security_and_Privacy_Architecture_v0.2.md), 26 December 2026, which is the current one | High | Verify identity, revocation, capture and backend enforcement |
| [IVX-VAL](design/IVX-VAL/IVX_Integration_and_Validation_Strategy_v0.2.md) | 0.2 | Revised gates for review | Medium | Run per-build validation and collect target evidence |

All 16 document families have versioned specifications. The [implementation roadmap](design/IVX-IMP/IVX_Implementation_Roadmap_v0.2.md) sequences the milestones; [IVX-VAL §9](design/IVX-VAL/IVX_Integration_and_Validation_Strategy_v0.2.md) defines the gates, and the G0 ledger is kept in ivx [`integration/g0.md`](https://github.com/ivx-dev/ivx/blob/main/integration/g0.md). Documents amended in place keep their version number; cite the Git revision with it. Document review and host model checks leave product qualification open.

See the [independent review and disposition register](architecture/IVX_Architecture_Reconciliation.md) and the earlier [baseline review](architecture/IVX_Architecture_Baseline_Review_v0.1.md) for the amendments, evidence and unresolved implementation questions. The [second practice review](architecture/IVX_Practice_Review_v0.1.md) separates verified host work from reported AGL emulator results, identifies release blockers and proposes [seven documentation work packages](architecture/IVX_Practice_Review_v0.1.md#disposition-and-proposed-affected-documents). The [Nina source audit](research/nina/automotive-split.md) distinguishes the automotive presenter, agent and ontology evidence. Family indexes retain prior revisions.

System Concept v0.6 governs scope. Markdown is the maintained design source. The original SYS, DEV and SW Word editions remain historical snapshots. Record the Git revision alongside the document version when citing a baseline.

## Supporting documentation

| Start here | What you can find |
|---|---|
| [Architecture decisions](architecture/decisions/) | Which decisions are agreed, which remain proposals and where their original records live |
| [Architecture diagrams](architecture/diagrams/) | How services interact, how a dial changes function and how a call interrupts projection |
| [Interface specifications](architecture/interfaces/) | Who owns each contract, what crosses the boundary and when a client must discard state |
| [Requirements](requirements/) | How the system goals map to subsystem principles and acceptance cases |
| [Research](research/) | Evidence and open questions for AGL, Neptune 3 UI, Godwit, native services, Qt Automotive and smartphone projection |
| [Validation](validation/) | Integration scenarios, expected observations and a reusable test record |
| [Assets](assets/) | The cockpit reference image, its source documents and limits on its use |

For an end-to-end example, follow the [rotary binding decision](architecture/decisions/#contextual-dials) through the [handoff diagram](architecture/diagrams/#changing-a-dial-binding), [interface contract](architecture/interfaces/#rotary-input-and-feedback) and [validation procedure](validation/#changing-context-during-rotation).

Formal design documents live here. Implementation repositories retain local technical documentation. Preserve document identifiers and revision history when revising a design. Planned documents are not implementation commitments.

[Organization architecture](https://github.com/ivx-dev)
