# IVX-IMP — Implementation Roadmap

**Current:** [IVX-IMP-001 v0.1 — Implementation Roadmap](IVX_Implementation_Roadmap_v0.1.md)

**Status:** Practical proposed delivery roadmap for design review; implementation, CI and board tests not claimed.

**Priority:** Medium for the document; P0 for first repository, CI and host-test bootstrap.

## What it contains

- Verified GitHub organization inventory: seven existing repositories, six non-documentation repositories scaffolded with only README/LICENSE or organization profile, no tracked workflows.
- Explicit distinction between observed repos, proposed new component repositories and external Nina/Perotheia dependencies.
- Proposed integration workspace layout and pinned SHA manifest in `ivx`.
- M0–M6 milestones plus parallel Pi4/Q6A hardware qualification paths, exit criteria and dependency graph.
- GitHub Actions caller/reusable workflows, build and test runner tiers, supply-chain and release checks.
- Host simulator, service contract, Qt/QML, hardware, phone, projection, read-only vehicle and OTA test strategy.
- 18 reviewable coding-agent work packages, initial ordered backlog, 15 risks and stop/go gates.

## Governing specifications

[System Concept v0.6](../../system/IVX-SYS-001/), [Software Stack v0.3](../IVX-SW/IVX_Software_Stack_v0.3.md), [Experience v0.1](../IVX-EXP/IVX_Experience_Orchestration_v0.1.md), [Platform v0.1](../IVX-PLT/IVX_Platform_and_Deployment_v0.1.md), [HMI v0.2](../IVX-HMI/IVX_HMI_Architecture_v0.2.md), [Audio v0.1](../IVX-AUD/IVX_Audio_Architecture_v0.1.md), [AI v0.1](../IVX-AI/IVX_Intelligence_Architecture_v0.1.md), [Connectivity v0.1](../IVX-CON/IVX_Connectivity_v0.1.md) and [Vehicle v0.1](../IVX-VEH/IVX_Vehicle_Integration_v0.1.md).

## Next step

Approve code ownership and the minimum contract envelope; create the L8 simulator repository and a first Qt shell/test harness with real PR checks. Work remains scoped to verified availability; do not imply licensed receivers, target boot or HAL compatibility are complete.
