# IVX-HMI — Human–Machine Interface Architecture

**Current document:** [IVX-HMI-001 v0.2](IVX_HMI_Architecture_v0.2.md)

Foundational design accepted; detailed contracts proposed for implementation review. This specification establishes persistent voice-first agentic interaction, cross-modal continuity, contextual rotary binding, synchronized feedback, native fallback, AGL/Qt/Neptune reuse and Godwit as an implementation reference.

The document includes 12 implementation work packages and 31 planned acceptance scenarios. No implementation or validation completion is implied. Subsequent detailed specifications should trace requirements and decisions back to IVX-HMI-001.

Version 0.2 records the accepted persistent minimizable persona (rendered natively in Qt Quick by Nina's view over `panel.v1`, corrected 2026-12-21), native QML cards, independent content WebView and Nina black-box integration (including the internal Pi agentic loop as context, not an IVX dependency).

Previous revision: [v0.1](IVX_HMI_Architecture_v0.1.md).

## Engineering prototypes

- [IVX System UI — Engineering Prototype v0.1](IVX_System_UI_Engineering_Prototype_v0.1.md): living implementation guide for HMI-WP03/WP10, original cockpit layout, launcher/presentation contracts and native AGL integration. Prototype evidence is not baseline adoption or product qualification.
