# IVX-HMI — Human–Machine Interface Architecture

**Current document:** [IVX-HMI-001 v0.2](IVX_HMI_Architecture_v0.2.md)

Foundational design accepted; detailed contracts proposed for implementation review. This specification establishes persistent voice-first agentic interaction, cross-modal continuity, contextual rotary binding, synchronized feedback, native fallback, AGL/Qt/Neptune reuse and Godwit as an implementation reference.

The document includes 12 implementation work packages and 31 planned acceptance scenarios. No implementation or validation completion is implied. Subsequent detailed specifications should trace requirements and decisions back to IVX-HMI-001.

Version 0.2 records the accepted persistent minimizable persona (rendered natively in Qt Quick by Nina's view over `panel.v1`, corrected 2026-12-21), native QML cards, independent content WebView and Nina black-box integration (her internal Pi agentic loop is context, not an IVX interface). Her persona component is mandatory, in its own window, supervised by the System UI (HMI-ADR-031).

Previous revision: [v0.1](IVX_HMI_Architecture_v0.1.md).

## Engineering prototypes

- [IVX System UI — Engineering Prototype v0.1](IVX_System_UI_Engineering_Prototype_v0.1.md): living implementation guide for HMI-WP03/WP10, original cockpit layout, launcher/presentation contracts and native AGL integration. Prototype evidence is not baseline adoption or product qualification.
- [IVX UX Architecture v0.3-draft](IVX_UX_Architecture_v0.3-draft.md): conceptual draft of the modular feature-plugin platform (application framework, IVI Core, backend adapters, the feature generator) and the proposed unified agency through Metis. Not normative; the specifications above and in IVX-EXP prevail.
- [Qt Interface Framework and Neptune 3 — reuse exploration v0.1](IVX_Qt_Interface_Framework_Exploration_v0.1.md): living research record with experiments QTIF-E01–E09. No adoption decision; no Qt Interface Framework build has run.
