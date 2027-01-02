# IVX-IMP — Implementation Roadmap

**Current:** [IVX-IMP-001 v0.2 — Implementation Roadmap](IVX_Implementation_Roadmap_v0.2.md)

**Also:** [IVX-IMP-002 v0.1 — Plugin Integration Plan](IVX_Plugin_Integration_Plan_v0.1.md): how M2, as the owner adapted it on 25 December 2026, is reached: the checklist for one plugin, the shared prerequisites, the steps per plugin and the order.

**Also:** [IVX-IMP-003 v0.2 — M4, telephony: technical specification](IVX_M4_Telephony_Spec_v0.2.md) (27 December 2026: the phone built from TrailCurrentGodwit's MIT telephony; replaces v0.1's sections 2 to 6 where they differ)

**Also:** [IVX-IMP-003 v0.1 — M4, the phone: plan and technical specification](IVX_M4_Phone_Plan_and_Spec_v0.1.md) and [M5, Android Auto: plan and technical specification](IVX_M5_Android_Auto_Plan_and_Spec_v0.1.md), both of 25 December 2026. M5's plan is superseded by [IVX-PRJ-001 v0.1](../IVX-PRJ/IVX_Smartphone_Projection_v0.1.md) (26 December 2026); M4 and M5 start together after M3.

**Where it stands:** [M4, M5 and M6 on 2 January 2027](IVX_Implementation_Roadmap_v0.2.md#where-m4-m5-and-m6-stand-on-2-january-2027), and [the evidence of their gates](../../validation/gates-M4-M6.md).

**Status:** Practical proposed delivery roadmap for design review. Host CI runs in every implementation repository; target and board tests are not claimed.

**Priority:** Medium for the document; P0 for first repository, CI and host-test bootstrap.

## What it contains

- Nine repositories in the 22 December inventory, each running the shared host workflow on push. See §2 and §6.
- Explicit distinction between observed repos, proposed new component repositories and external Nina/Perotheia dependencies.
- Proposed integration workspace layout and pinned SHA manifest in `ivx`.
- M0–M6 milestones plus parallel Pi4/Q6A hardware qualification paths, exit criteria and dependency graph.
- GitHub Actions caller/reusable workflows, build and test runner tiers, supply-chain and release checks.
- Host simulator, service contract, Qt/QML, hardware, phone, projection, read-only vehicle and OTA test strategy.
- 18 reviewable coding-agent work packages, initial ordered backlog, 15 risks and stop/go gates.

## Governing specifications

[System Concept v0.6](../../system/IVX-SYS-001/), [Software Stack v0.4](../IVX-SW/IVX_Software_Stack_v0.4.md), [Experience v0.2](../IVX-EXP/IVX_Experience_Orchestration_v0.2.md), [Platform v0.1](../IVX-PLT/IVX_Platform_and_Deployment_v0.1.md), [HMI v0.2](../IVX-HMI/IVX_HMI_Architecture_v0.2.md), [Audio v0.1](../IVX-AUD/IVX_Audio_Architecture_v0.1.md), [AI v0.1](../IVX-AI/IVX_Intelligence_Architecture_v0.1.md), [Connectivity v0.1](../IVX-CON/IVX_Connectivity_v0.1.md) and [Vehicle v0.1](../IVX-VEH/IVX_Vehicle_Integration_v0.1.md).

## Next step

L8 lives in ivx-hmi `experience/`; the preference reducer moves there from ivx-experience. M0 closes on M0-AC01–07 with S01, S02, S05 and S06 through the integrated host path; S03, S04, S07 and S08 are due at M4, M2, M4 and M5. Work is committed to `main` without pull requests (the owner, 22 December 2026), with evidence recorded per commit; closing M0 does not change that. Work remains scoped to verified availability; do not imply licensed receivers, target boot or HAL compatibility are complete.

Previous revision · [v0.1](IVX_Implementation_Roadmap_v0.1.md)
