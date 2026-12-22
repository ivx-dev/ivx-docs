# Architecture decisions

[Documentation](../../README.md) · [Diagrams](../diagrams/) · [Requirements](../../requirements/)

[System Concept v0.6](../../system/IVX-SYS-001/) sets product scope. Each architecture decision record (ADR) keeps its identifier and status in the owning design. This index connects decisions that affect more than one subsystem. An agreed direction can still have an open implementation contract.

## Decision registers

| Register | Records | Review focus |
|---|---|---|
| [Image composition and OTA v0.1](../../design/IVX-PLT/IVX_Image_Composition_and_OTA_v0.1.md) | PLT-OTA-01–06 | Proposed base image, launcher, package ownership and offline recovery |
| [Communication and Process Deployment v0.1](../../design/IVX-PLT/IVX_Communication_and_Process_Deployment_v0.1.md) | PLT-COM-01–08 | Proposed TIPC, native AGL, Qt RPC and lifecycle ownership |
| [Service contracts v0.1 §11](../../design/IVX-API/IVX_Service_and_Interface_Contracts_v0.1.md#11-decision-and-revision-register) | API-ADR-001–005 | Logical protocol, discovery, lifecycle, evidence and compatibility |
| [Security v0.1 §12](../../design/IVX-SEC/IVX_Security_and_Privacy_Architecture_v0.1.md#12-architecture-decisions-and-open-qualification-gates) | SEC-ADR-001–012 | Identity, authorization, privacy, capture and release trust · reviewed requirements |
| [Validation v0.2 §11](../../design/IVX-VAL/IVX_Integration_and_Validation_Strategy_v0.2.md#11-architecture-decision-register-and-open-items) | VAL-ADR-001–010 | Evidence tiers, deterministic testing, CI and acceptance · reviewed v0.1 decisions, revised gates for review |
| [Experience v0.2 §17](../../design/IVX-EXP/IVX_Experience_Orchestration_v0.2.md#17-architecture-decision-register) | EXP-ADR-001–021 | Deterministic L8, activity lifecycle, attention, CBM, synchronized binding and recovery; details proposed for review |
| [Native Infotainment v0.1 §6](../../design/IVX-INF/IVX_Native_Infotainment_Architecture_v0.1.md#6-implementation-map-and-decisions) | INF-ADR-001–004 | Proposed service ownership, card composition, FM confirmation and navigation providers |
| [HMI v0.2 §16](../../design/IVX-HMI/IVX_HMI_Architecture_v0.2.md#16-architecture-decision-register) | HMI-ADR-001–031 | Activity, dynamic controls, native presentation, persona and content isolation |
| [Audio v0.1 §17](../../design/IVX-AUD/IVX_Audio_Architecture_v0.1.md#17-architecture-decision-register) | AUD-ADR-001–017 | Playback, capture, interruption policy and backend enforcement |
| [Vehicle v0.1 §12](../../design/IVX-VEH/IVX_Vehicle_Integration_v0.1.md#12-architecture-decisions) | VEH-ADR-001–013 | Observations, live access, capability authorization and cluster independence |
| [Intelligence v0.1 §14](../../design/IVX-AI/IVX_Intelligence_Architecture_v0.1.md#14-architecture-decisions) | AI-ADR-001–017 | Nina’s external contract, native fallback, memory and task recovery |

HMI entries 002–021 use abbreviated numbers in the source. Use the HMI-ADR prefix when referring to them across subsystems. The [Software Stack review](../../design/IVX-SW/consistency-review-v0.3.md#resolution-of-the-architecture-review) records earlier cross-subsystem resolutions.

## Contextual dials

**Agreed in HMI-ADR-008, 016 and 017, also VEH-ADR-009.** Left and right identify physical controls. The active context determines their functions. The comfort and volume pairing in the device illustration and historical SW v0.3 §4 is one possible configuration. A radio tuning gesture must never turn into a map zoom because the foreground activity changed.

**Proposed detail in HMI-ADR-018–020.** The L8 Context Binding Manager chooses a binding, L7 applies it and the peripheral service delivers feedback. The exact gesture boundary, synchronization mechanism and firmware support need validation. See the [handoff](../diagrams/#changing-a-dial-binding) and [test](../../validation/#changing-context-during-rotation).

## Decisions shared by several teams

| Question | Current decision and consequence | Detail still open |
|---|---|---|
| Can the cockpit run without Nina? | Nina is a mandatory installed component (HMI-ADR-031), and HMI-ADR-011 and AI-ADR-002–004 keep native operation and service authorization working when her capabilities are lost. The [fault model](../IVX_Practice_Review_v0.1.md#fault-model-for-decision-5) says what continues for each loss. | Adapter version negotiation and task revalidation. The Metis Director is a local deterministic engine with no LLM or network dependency; its crash is handled as an L8 crash (EXP §4) |
| Can a web surface execute an action? | HMI-ADR-022 and 024–031 separate Nina's native persona window, native QML cards and external web content (HMI-ADR-023, the persona WebView, is superseded). AI-ADR-014 limits executable content and bridge privileges. | Web engine for the content WebView, profile isolation and resource budgets |
| What happens after a call? | AUD-ADR-009–010 preserve manual pause and require fresh activation and authorization for both assistants under SEC §6. AI-ADR-008 separates microphone, playback and conversation. | Lease durations, route transitions and measured interruption latency |
| Can a comfort request reach a vehicle? | VEH-ADR-001–002, 010 and 012 keep live integration read-only behind the existing gateway and KUKSA. The external cluster retains critical composition. | Allowed readings, freshness limits and any later capability approval |
| Who controls package updates? | [Software Stack §3.1](../../design/IVX-SW/IVX_Software_Stack_v0.4.md#31-package-updates-and-recovery) assigns deployed transactions to Theia UCM; Mender only delivers the artifacts (IVX-PLT-003). AI-ADR-015 keeps that responsibility independent of Nina. | Installer binding, migration evidence and board repair |
| Which projection receiver is required? | [Software Stack §6](../../design/IVX-SW/IVX_Software_Stack_v0.4.md#6-phone-and-projection) requires both CarPlay and Android Auto. Each needs its own acceptance record. | Receiver access and approved viewport for each |

## Recording a change

Update the owning register with the decision, status, reason, alternatives considered, consequences and affected contracts. Preserve the earlier record when a decision changes and identify its successor. Link the affected [requirements](../../requirements/) and [validation cases](../../validation/). A research result can support a change but does not approve it.
