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
| IVX-AUD | Audio Architecture | [design](design/IVX-AUD/) | ivx-audio |
| IVX-VEH | Vehicle Integration | [design](design/IVX-VEH/) | ivx-vehicle |
| IVX-AI | Intelligence Architecture | [design](design/IVX-AI/) | ivx-experience |
| IVX-INF | Native Infotainment Architecture | [design](design/IVX-INF/) | ivx-infotainment (proposed) |
| IVX-EXP | Experience Orchestration | [design](design/IVX-EXP/) | ivx-experience (proposed) |
| IVX-API | Service & Interface Contracts | [design](design/IVX-API/) | Cross-repository (proposed) |
| IVX-SEC | Security & Privacy Architecture | [design](design/IVX-SEC/) | Cross-repository (proposed) |
| IVX-VAL | Integration & Validation Strategy | [design](design/IVX-VAL/) | Cross-repository (proposed) |
| IVX-IMP | Implementation Roadmap | [design](design/IVX-IMP/) | Cross-repository (proposed) |

## Document baseline

| Document | Revision | Status | Priority | Remaining effort |
|---|---|---|---|---|
| [IVX-SYS](system/IVX-SYS-001/IVX_System_Concept_v0.6.docx) | 0.6 | Baseline | Medium | Reconcile later decisions |
| [IVX-DEV](design/IVX-DEV/IVX_Device_Design_v0.3.docx) | 0.3 | Baseline | Medium | Physical validation |
| [IVX-SW](design/IVX-SW/IVX_Software_Stack_v0.3.md) | 0.3 | Baseline | High | Cross-document alignment for v0.4 |
| [IVX-HMI](design/IVX-HMI/IVX_HMI_Architecture_v0.2.md) | 0.2 | Design established | High | Detailed implementation contracts |
| [IVX-AUD](design/IVX-AUD/IVX_Audio_Architecture_v0.1.md) | 0.1 | Preliminary | High | AGL research and acoustic validation |
| [IVX-VEH](design/IVX-VEH/IVX_Vehicle_Integration_v0.1.md) | 0.1 | Preliminary | High | Actual gateway and VSS mapping |
| [IVX-AI](design/IVX-AI/IVX_Intelligence_Architecture_v0.1.md) | 0.1 | Preliminary | High | Nina integration contract |
| [IVX-PLT](design/IVX-PLT/IVX_Platform_and_Deployment_v0.1.md) | 0.1 | Reviewed preliminary; merged | High | HAL, board and OTA qualification |
| [IVX-CON](design/IVX-CON/IVX_Connectivity_v0.1.md) | 0.1 | Reviewed preliminary; merged | High | Bluetooth and receiver qualification |
| [IVX-EXP](design/IVX-EXP/IVX_Experience_Orchestration_v0.1.md) | 0.1 | Initial architecture proposal | High | Review L8 policy, IPC contracts, dial synchronization and human-factors qualification |
| [IVX-IMP](design/IVX-IMP/IVX_Implementation_Roadmap_v0.1.md) | 0.1 | Practical delivery plan for review | Medium | Confirm repository ownership, enable CI, implement host simulator, qualify boards and receivers |

## Designs in review — not yet on main

| Document | Revision | Status | Priority | Review / next gate |
|---|---|---|---|---|
| [IVX-INF — Native Infotainment](https://github.com/ivx-dev/ivx-docs/pull/5) | 0.1 | **Draft PR #5**; architecture review findings pending | High | Fix radio model stale-event handling, resolve inline review, qualify providers |
| [IVX-SEC — Security & Privacy](design/IVX-SEC/IVX_Security_and_Privacy_Architecture_v0.1.md) | 0.1 | **[Draft PR #6](https://github.com/ivx-dev/ivx-docs/pull/6)** | High | Approve identity, data policy and OS/backend enforcement gates |
| [IVX-VAL — Integration & Validation](design/IVX-VAL/IVX_Integration_and_Validation_Strategy_v0.1.md) | 0.1 | **[Draft PR #6](https://github.com/ivx-dev/ivx-docs/pull/6)** | Medium | Approve evidence tiers, CI gating and per-owner acceptance mapping |

Links to SEC/VAL above resolve on the **review branch** and after merging; these files are not on main until their PR is merged. Treat IVX-INF as draft until PR #5 is resolved; its proposed FM test results do not qualify hardware.

## Planned specifications — work queue

| Document | Revision | Status | Priority | Next deliverable |
|---|---|---|---|---|
| [IVX-API — Service & Interface Contracts](design/IVX-API/) | — | Planned / placeholder | High | Consolidate typed service operations, IPC identity, schema compatibility and authorization |

**Next design priority:** complete IVX-API using the EXP, AI, SEC, HMI, AUD, VEH and native-service contracts. Review INF PR #5 separately, then reconcile IVX-SW v0.4. SEC and VAL are ready for design review; no security certification, actual CI workflow, target boot, phone/receiver, live gateway or OTA acceptance is implied by writing specifications.

**Documentation coverage (15 planned families):** 11 versioned families on `main`; three v0.1 designs in review (INF, SEC and VAL); one planned placeholder (API). This is document existence and review status, **not an implementation-completion percentage**. System Concept v0.6 remains the product authority. [Implementation Roadmap v0.1](design/IVX-IMP/IVX_Implementation_Roadmap_v0.1.md) defines milestones and CI/testing work.

Previous Software Stack revisions: [v0.2](design/IVX-SW/IVX_Software_Stack_v0.2.docx), [v0.1](design/IVX-SW/archive/IVX_Software_Stack_v0.1.docx). Current [v0.3 Word version](design/IVX-SW/IVX_Software_Stack_v0.3.docx).

System Concept v0.6 governs scope. [Software Stack v0.3](design/IVX-SW/IVX_Software_Stack_v0.3.md) reconciles software/device designs. The [consistency review](design/IVX-SW/consistency-review-v0.3.md) records remaining architecture work.

## Supporting documentation

| Start here | What you can find |
|---|---|
| [Architecture decisions](architecture/decisions/) | Which decisions are agreed, which remain proposals and where their original records live |
| [Architecture diagrams](architecture/diagrams/) | How services interact, how a dial changes function and how a call interrupts projection |
| [Interface specifications](architecture/interfaces/) | Who owns each contract, what crosses the boundary and when a client must discard state |
| [Requirements](requirements/) | How the system goals map to subsystem principles and acceptance cases |
| [Research](research/) | Evidence and open questions for AGL, Neptune 3 UI, Qt Automotive and smartphone projection |
| [Validation](validation/) | Integration scenarios, expected observations and a reusable test record |
| [Assets](assets/) | The cockpit reference image, its source documents and limits on its use |

For an end-to-end example, follow the [rotary binding decision](architecture/decisions/#contextual-dials) through the [handoff diagram](architecture/diagrams/#changing-a-dial-binding), [interface contract](architecture/interfaces/#rotary-input-and-feedback) and [validation procedure](validation/#changing-context-during-rotation).

Formal design documents live here. Implementation repositories retain local technical documentation. Preserve document identifiers and revision history when revising a design. Planned documents are not implementation commitments.

[Organization architecture](https://github.com/ivx-dev)
