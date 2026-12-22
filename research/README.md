# Engineering research

[Documentation](../README.md) · [Decision registers](../architecture/decisions/) · [Validation](../validation/)

Use this index to find the evidence behind a proposed choice and the next question to resolve. The index reflects the 20 December 2026 survey and the 22 December Nina follow-up. A candidate remains open until its owning design records a decision.

| Investigation | Available material | Decision owner and next question |
|---|---|---|
| [AGL UCB and board support](#agl-ucb-and-board-support) | [Image inventory and source inspection](agl/) | IVX-PLT · Can both boards provide the same service contracts? |
| [Neptune 3 UI](neptune3/) | Pinned QML component origins and adaptation experiments | IVX-HMI · Which QML components can be reused with compatible licensing and service boundaries? |
| [TrailCurrent Godwit](godwit/) | Pinned provider and peripheral candidates, six upstream host tests | IVX-INF, IVX-CON and IVX-PLT · Which files and fixtures pass the IVX contracts? |
| [FM operation model](infotainment/) | Executable ordering checks against the design examples | IVX-INF · Can the tuner prove when a requested frequency took effect? |
| [Qt Automotive](qt-automotive/) | Technology assessment questions | IVX-HMI and IVX-PLT · Which gaps remain after using AGL and the existing HAL? |
| [Smartphone projection](smartphone-projection/) | Separate receiver evidence checklists | IVX-CON · Which operating modes and viewports are approved for each receiver? |
| [Nina surface study](nina/) and [automotive split](nina/automotive-split.md) | IVX-AI §4 mapping, car plugin tests, Qt presenter build, panel schema and unresolved target dependencies | IVX-AI and IVX-HMI · Which of her existing ports carry each §4 interface, and what must change on either side? |

## AGL UCB and board support

Read the [AGL investigation](agl/) alongside [Platform](../design/IVX-PLT/) and [Connectivity](../design/IVX-CON/).

- [Image inspection and method](agl/evidence/README.md) record the Raspberry Pi 4 Vimba 22.0.1 reference, artifact hashes and inventory process.
- [Package ledger](agl/evidence/pi4-packages.csv) accounts for 4,150 packages from 415 recipes. Installation alone cannot demonstrate service availability or receiver access.
- [Board comparison](agl/boards.md) identifies the Pi display rotation and Q6A layer and firmware questions. Neither target has a boot result in this study.
- [Integration study](agl/integration.md) identifies the unresolved HAL revision, Theia transport checks and package recovery boundaries.

The fixed dial paths in the research model illustrate one configuration. Follow [HMI v0.2](../design/IVX-HMI/IVX_HMI_Architecture_v0.2.md#7-context-binding-manager-cbm) for dynamic binding. Structural checks on a fixed graph and finite Metis cases cannot establish hardware behavior, actual authorization or causal confirmation.

## Recording a finding

Include the question, source URL and revision or artifact digest, method, observed result, limitations, licensing considerations and affected design. Distinguish source inspection, simulation and target execution. Link a proposed decision to its owning register and a measured result to the corresponding [test record](../validation/run-record.md).
