# IVX-VAL — Integration & Validation Strategy

**Current design:** [IVX-VAL-001 v0.2 — Integration & Validation Strategy](IVX_Integration_and_Validation_Strategy_v0.2.md)

**Status** · Revised v0.2 gates for review. Hardware and runtime qualification remain open.

**Priority:** Medium for the document; immediate M0 priority for its test harness and CI foundation.

**Ownership:** Cross-repository verification; subsystem owners retain authority over their acceptance criteria.

**The levels of testing:** [IVX-VAL-002 v0.2 — Test Pyramid and where each level runs](IVX_Test_Pyramid_and_Deployment_v0.2.md) (31 December 2026): six levels from unit tests to the unit in hand, the names carbench and sitl, and a proposal for push, night and release.

**As found:** [IVX-VAL-002 v0.1 — Test Pyramid and Traceability](IVX_Test_Pyramid_and_Traceability_v0.1.md) (25 December 2026): what testing exists at each tier, counted from records; the trace from a design's test id to a recorded run, with the ids that have neither; the golden scenarios; and what M6 needs on testing.

**Where the gates stand:** [the evidence of M4, M5 and M6](../../validation/gates-M4-M6.md) (2 January 2027).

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
