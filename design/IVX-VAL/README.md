# IVX-VAL — Integration & Validation Strategy

**Current design proposal:** [IVX-VAL-001 v0.1 — Integration & Validation Strategy](IVX_Integration_and_Validation_Strategy_v0.1.md)

**Status:** Initial engineering strategy for review; procedures are proposed, no IVX target acceptance runs claimed.  
**Priority:** Medium for the document; immediate M0 priority for its test harness and CI foundation.  
**Ownership:** Cross-repository verification; subsystem owners retain authority over their acceptance criteria.

## What it covers

- A requirements-to-test trace from existing SW, HMI, EXP, AI, AUD, VEH, CON, PLT and SEC.
- Evidence tiers: source/static, deterministic host, desktop QML, Pi 4, Q6A, licensed phone/receivers, read-only vehicle, OTA faults and human factors.
- Thirty new cross-system scenarios (VAL-IT01–30), deterministic fake services and seeded fault injection.
- CI gates aligned to [IVX-IMP](../IVX-IMP/IVX_Implementation_Roadmap_v0.1.md), trusted signing separation, release evidence and stop/go criteria.
- Ten work packages and ten architecture decisions.

## Start here

1. Implement a versioned test register and the golden traces for EXP dial remapping, agent crash, audio capture interruption and read-only vehicle denial.
2. Add real host CI to the implementation repositories; a missing CI workflow is NOT_RUN, never PASS.
3. Validate source/target provenance before promoting simulation evidence to Pi 4, Q6A, receiver or vehicle claims.
4. Use the existing [run record template](../../validation/run-record.md) and [validation index](../../validation/) for recorded evidence.

**Important:** IVX-INF remains draft [PR #5](https://github.com/ivx-dev/ivx-docs/pull/5); its INF-T01–15 are not in the accepted main baseline until that PR merges.
