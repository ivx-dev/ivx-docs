# IVX-EXP — Experience Orchestration

**Current specification:** [IVX-EXP-001 v0.2 — Experience Orchestration Architecture](IVX_Experience_Orchestration_v0.2.md)

**Status:** v0.2 is a revised interaction model for design review. A minimal reference L8 exists with host evidence only; see [Foundation §7](IVX_Experience_Foundation_v0.1.md#7-engineering-acceptance).

**Priority:** High.

**Implementation:** `ivx-experience` is the logical L8 component: deterministic coordination, attention, activity, presentation and the logical Context Binding Manager (CBM). It lives in ivx-hmi as the plain C++ package `experience/` (decided 22 December 2026); the attention preference reducer moves there from the ivx-experience repository. `ivx-hmi` does QML rendering, places and supervises Nina's separately windowed persona (`ivx.persona/1`), hosts the content WebView and handles physical input and feedback. Services remain authoritative for actions.

The specification defines 19 sections, 21 architecture decisions, 14 work packages and 46 planned scenarios. It covers native operation when Nina's capabilities are lost, activity restoration, bounded temporary cards, synchronized dynamic rotary controls, calls and projection, privacy/vehicle context, failure cleanup and typed contract proposals.

## Architectural anchors

- [Software Stack v0.4](../IVX-SW/IVX_Software_Stack_v0.4.md) defines L8 independent of L6 and L7.
- [HMI Architecture v0.2](../IVX-HMI/IVX_HMI_Architecture_v0.2.md) establishes the voice-first hybrid UI and dynamic control binding.
- [Intelligence Architecture v0.1](../IVX-AI/IVX_Intelligence_Architecture_v0.1.md) maintains Nina as a separate black-box runtime.
- [Audio Architecture v0.1](../IVX-AUD/IVX_Audio_Architecture_v0.1.md) owns playback focus and microphone capture.
- [Platform v0.1](../IVX-PLT/IVX_Platform_and_Deployment_v0.1.md), [Connectivity v0.1](../IVX-CON/IVX_Connectivity_v0.1.md) and [Vehicle v0.1](../IVX-VEH/IVX_Vehicle_Integration_v0.1.md) define hardware, phone and observation boundaries.

## Next review decisions

Approve policy ordering and activity recovery; qualify the IVX-API and IVX-SEC bindings; prove the actual dial input/feedback synchronization barrier, define human-factors constraints and establish measurable target-specific acceptance thresholds. All numerical timing, licensing and device details remain subject to qualification.

Previous revision · [v0.1](IVX_Experience_Orchestration_v0.1.md)

## Engineering foundation

- [IVX Experience (L8) — Foundation and Engineering Integration v0.1](IVX_Experience_Foundation_v0.1.md): minimal executable L8, launcher contract and future Metis/ontology extension points; proposed evolution, not baseline replacement.
