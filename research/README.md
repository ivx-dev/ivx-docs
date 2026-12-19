# Engineering research

[Documentation](../README.md) · [Decision registers](../architecture/decisions/) · [Validation](../validation/)

Use this index to find the evidence behind a proposed choice and the next question to resolve. The status below describes the material available on 20 December 2026. A candidate remains open until its owning design records a decision.

| Investigation | Available material | Decision owner and next question |
|---|---|---|
| [AGL UCB and board support](#agl-ucb-and-board-support) | Offline image and source inspection under review in [PR #2](https://github.com/ivx-dev/ivx-docs/pull/2) | IVX-PLT · Can both boards provide the same service contracts? |
| [Neptune 3 UI](neptune3/) | Reuse direction and component review plan | IVX-HMI · Which QML components can be reused with compatible licensing and service boundaries? |
| [Qt Automotive](qt-automotive/) | Technology assessment questions | IVX-HMI and IVX-PLT · Which gaps remain after using AGL and the existing HAL? |
| [Smartphone projection](smartphone-projection/) | Separate receiver evidence checklists | IVX-CON · Which operating modes and viewports are approved for each receiver? |

## AGL UCB and board support

The following links pin the research revision reviewed here. The draft stays separate from the [platform and connectivity design proposals](https://github.com/ivx-dev/ivx-docs/pull/3).

- [Image inspection and method](https://github.com/ivx-dev/ivx-docs/blob/018260e7a78d5995aef9aedee662acb33d219b9f/research/agl/evidence/README.md) record the Raspberry Pi 4 Vimba 22.0.1 reference, artifact hashes and inventory process.
- [Package ledger](https://github.com/ivx-dev/ivx-docs/blob/018260e7a78d5995aef9aedee662acb33d219b9f/research/agl/evidence/pi4-packages.csv) accounts for 4,150 packages from 415 recipes. Installation alone cannot demonstrate service availability or receiver access.
- [Board comparison](https://github.com/ivx-dev/ivx-docs/blob/018260e7a78d5995aef9aedee662acb33d219b9f/research/agl/boards.md) identifies the Pi display rotation and Q6A layer and firmware questions. Neither target has a boot result in this study.
- [Integration study](https://github.com/ivx-dev/ivx-docs/blob/018260e7a78d5995aef9aedee662acb33d219b9f/research/agl/integration.md) identifies the unresolved HAL revision, Theia transport checks and package recovery boundaries.

The fixed dial paths in the research model illustrate one configuration. Follow [HMI v0.2](../design/IVX-HMI/IVX_HMI_Architecture_v0.2.md#7-context-binding-manager-cbm) for dynamic binding. Structural checks on a fixed graph and finite Metis cases cannot establish hardware behavior, actual authorization or causal confirmation.

## Recording a finding

Include the question, source URL and revision or artifact digest, method, observed result, limitations, licensing considerations and affected design. Distinguish source inspection, simulation and target execution. Link a proposed decision to its owning register and a measured result to the corresponding [test record](../validation/run-record.md).
