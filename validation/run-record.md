# Validation run record

Use one immutable run ID per **test × evidence tier × target × candidate**. Copy this template to a run-specific file or attach a machine-readable record to the [validation strategy](../design/IVX-VAL/IVX_Integration_and_Validation_Strategy_v0.2.md). Link the evidence from the [validation index](README.md).

**Allowed result:** NOT_RUN, BLOCKED, PASS, FAIL, INCONCLUSIVE, INVALID, WAIVED. Only a documented PASS counts for the exact target and tier. A simulator pass never substitutes for Q6A, real phone/receiver, mic graph, vehicle or OTA evidence. A waiver does not establish a passed mandatory requirement.

| Field | Record for this run |
|---|---|
| Run ID and UTC date | Unique ID, test start and test end |
| Case and authority | Original test ID, owning design revision/requirement, work package and approved criterion |
| Environment and evidence tier | V0 static, V1 host, V2 desktop, V3 Pi 4, V4 Q6A, V5 licensed receiver, V6 read-only vehicle, V7 OTA lab or V8 human factors |
| Execution status | NOT_RUN / BLOCKED / PASS / FAIL / INCONCLUSIVE / INVALID / WAIVED |
| Candidate ID | Immutable integration lock, source, image, firmware, packages, toolchain, fixture and relevant provider configuration digests. A changed identity starts NOT_RUN. |
| Source and build | Owning repository commit SHA, integration manifest SHA, image/package/SBOM digests |
| Target | Board variant, firmware, peripheral identifiers, simulator flag and environment configuration |
| External provider | Phone/OS, receiver version and rights, source endpoint, service grant, actual permissions |
| Initial state | Current profile/vehicle, service and device sessions/epochs, revisions, source validity |
| Stimulus and clock | Reproducible event sequence, seed, injected fault, monotonic clock domain and timestamps |
| Criterion | Observable result, denied side effects and any approved quantitative threshold (source) |
| Measured outcome | Authoritative service state, backend proof and forbidden-effect counters; include units |
| Evidence | Sanitized log/trace links, immutable SHA256 digests, calibration and screenshots as applicable |
| Result reviewer | Responsible reviewer, date, approval/rejection/blocked status and rationale |
| Defect or blocker | Issue link, owner, necessary dependency, planned rerun trigger |
| Privacy and access | Redaction verification and visibility/retention classification |

## Trace

| Time or causal step | Stimulus | Expected transition | Observed transition | Authoritative proof / redacted evidence |
|---|---|---|---|---|
| Initial snapshot | | | | |
| Injected event | | | | |
| During fault | | | | |
| After recovery | | | | |

## Disposition

Record unmet prerequisites, case-to-environment limitations, scenario outcomes, unexpected negative effects, defect severity, cleanup and rerun requirements. Do not copy private contacts, phone numbers, transcripts, unredacted microphone/call audio, tokens, certificates or precise private location into a public repository. A block, missing workflow or missing receiver is **not** a passed test. For a corrected run, retain the original record and link a new run rather than silently editing history.

**Authority:** [IVX-VAL v0.2](../design/IVX-VAL/IVX_Integration_and_Validation_Strategy_v0.2.md) §2 and §8; [IVX-SEC v0.1](../design/IVX-SEC/IVX_Security_and_Privacy_Architecture_v0.1.md) for sensitive-data handling.
