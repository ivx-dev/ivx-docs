# Neptune 3 UI reuse investigation

[Research](../README.md) · [HMI v0.2 §12](../../design/IVX-HMI/IVX_HMI_Architecture_v0.2.md#12-technology-and-reuse-strategy)

**Decision to support.** HMI-ADR-002 agrees on selective reuse. A pinned component inventory, file-level rights review and target measurements remain open. The following candidates come from the HMI design.

| Candidate | Inspect before reuse | Demonstration |
|---|---|---|
| Controls, lists and dialogs | Qt imports, styling, focus behavior, icons, fonts and accessibility | Navigate by touch and dial with visible selection and no clipped content. |
| Cards and templates | Data model, lifecycle assumptions and embedded logic | Render a typed selection in native QML. Reject an expired action and restore the previous activity. |
| Media and climate views | Dependencies on a specific service, launcher or vehicle API | Substitute an IVX presentation model. Show unavailable data and denied adjustments without false feedback. |

For each candidate record upstream revision, source path, dependencies, license and notices, changes required, target results and disposition. Compare the cost of adapting the component with a small native QML equivalent. Preserve AGL surface ownership and the [separate persona and content lifecycles](../../design/IVX-HMI/IVX_HMI_Architecture_v0.2.md#51-accepted-hybrid-persona-and-interaction-presentation).

Start with a single control, list and card on the desktop simulator. Repeat on the two target boards before treating rendering performance as established. Relevant cases include HMI-T05, HMI-T15 and HMI-T26–T30.
