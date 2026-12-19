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

## Document baseline

| Document | Revision | Status |
|---|---|---|
| [IVX_System_Concept_v0.6.docx](system/IVX-SYS-001/IVX_System_Concept_v0.6.docx) | 0.6 | Accepted concept baseline |
| [IVX_Device_Design_v0.3.docx](design/IVX-DEV/IVX_Device_Design_v0.3.docx) | 0.3 | Existing design |
| [IVX_Software_Stack_v0.3.docx](design/IVX-SW/IVX_Software_Stack_v0.3.docx) | 0.3 | Current working design |
| [IVX-HMI-001 · HMI Architecture](design/IVX-HMI/IVX_HMI_Architecture_v0.2.md) | 0.2 | Foundational design accepted, detailed contracts proposed |
| [IVX-AUD-001 · Audio Architecture](design/IVX-AUD/IVX_Audio_Architecture_v0.1.md) | 0.1 | Initial proposal for review |
| [IVX-PLT-001 · Platform & Deployment](design/IVX-PLT/IVX_Platform_and_Deployment_v0.1.md) | 0.1 | Draft for design review |
| [IVX-CON-001 · Connectivity](design/IVX-CON/IVX_Connectivity_v0.1.md) | 0.1 | Draft for design review |
| [IVX_Software_Stack_v0.2.docx](design/IVX-SW/IVX_Software_Stack_v0.2.docx) | 0.2 | Previous revision |
| [IVX_Software_Stack_v0.1.docx](design/IVX-SW/archive/IVX_Software_Stack_v0.1.docx) | 0.1 | Archived revision |

System Concept v0.6 governs scope. [Software Stack v0.3](design/IVX-SW/IVX_Software_Stack_v0.3.md) reconciles the software and device designs. The [consistency review](design/IVX-SW/consistency-review-v0.3.md) records the findings, decisions and remaining engineering work.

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
