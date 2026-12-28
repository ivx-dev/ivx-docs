# IVX-PLT — Platform & Deployment

[IVX-PLT-001 v0.1](IVX_Platform_and_Deployment_v0.1.md) is a reviewed preliminary design.

It covers the downstream AGL build, Raspberry Pi 4 and Dragon Q6A qualification, the existing HAL, contextual peripheral contracts, supervision and Theia package recovery. The nine acceptance cases are planned.

[IVX-PLT-003 v0.1 — Image composition and OTA](IVX_Image_Composition_and_OTA_v0.1.md) proposes which components ship in the serviced base and which can change through an update that Mender delivers and Theia UCM admits and activates. It covers the launcher, factory provisioning, interrupted updates and board repair.

Implementation ownership spans `ivx-platform`, `meta-ivx` and `meta-ivx-bsp`. See also [Connectivity](../IVX-CON/) and [HMI Architecture](../IVX-HMI/).

[IVX-PLT-002 v0.1 — Communication and Process Deployment](IVX_Communication_and_Process_Deployment_v0.1.md) is proposed for review and defines the three communication stacks, lifecycle ownership and M0 transport evidence.

[IVX-PLT-INV v0.1 — The invariants](IVX_Invariants_v0.1.md) lists the rules that the owner gave, each with the automatic check that holds it and who keeps that check.
