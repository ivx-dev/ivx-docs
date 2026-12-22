# IVX-VAL — Integration & Validation Strategy

**Current design:** [IVX-VAL-001 v0.2 — Integration & Validation Strategy](IVX_Integration_and_Validation_Strategy_v0.2.md)

**Status** · Revised v0.2 gates for review. Hardware and runtime qualification remain open.

**Priority:** Medium for the document; immediate M0 priority for its test harness and CI foundation.

**Ownership:** Cross-repository verification; subsystem owners retain authority over their acceptance criteria.

## What it covers

- A requirements-to-test trace from existing SW, HMI, EXP, AI, AUD, VEH, CON, PLT, INF, API and SEC.
- Evidence tiers: source/static, deterministic host, desktop QML, Pi 4, Q6A, licensed phone/receivers, read-only vehicle, OTA faults and human factors.
- 35 cross-system scenarios (VAL-IT01–35), deterministic fake services and seeded fault injection.
- CI gates aligned to [IVX-IMP](../IVX-IMP/IVX_Implementation_Roadmap_v0.2.md), trusted signing separation, release evidence and stop/go criteria.
- Ten work packages and ten architecture decisions.

## Start here

1. Implement a versioned test register and the golden traces for EXP dial remapping, agent crash, audio capture interruption and read-only vehicle denial.
2. Host CI runs in the implementation repositories (shared `host.yml`, on push). Add a target tier; a tier with no run is NOT_RUN, never PASS.
3. Validate source/target provenance before promoting simulation evidence to Pi 4, Q6A, receiver or vehicle claims.
4. Use the existing [run record template](../../validation/run-record.md) and [validation index](../../validation/) for recorded evidence.

[Native Infotainment v0.1](../IVX-INF/) defines INF-T01–15. Its FM host fixture provides model evidence only.

Previous revision · [v0.1](IVX_Integration_and_Validation_Strategy_v0.1.md)
