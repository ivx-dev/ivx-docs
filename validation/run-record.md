# Validation run record

Copy this template into a run-specific file. Replace the guidance in each field and link the result from the [validation index](README.md).

| Field | Record for this run |
|---|---|
| Run ID and date | Unique run reference and UTC timestamp |
| Case and authority | Original test ID, document revision and requirement link |
| Environment | Model, simulator, bench or vehicle. Identify the target and board revision. |
| Build | Image digest, manifest revision, relevant package and firmware versions |
| External dependencies | Device or receiver version, permissions and operating mode |
| Initial state | Synthetic profile, active sessions, grants and baseline readings |
| Criterion | Observable result and any approved threshold with its source |
| Result | Planned, blocked, failed or passed for this environment |
| Reviewer | Responsible team or reviewer and review date |

## Trace

| Relative time | Stimulus | Expected transition | Observed transition | Sanitized evidence |
|---|---|---|---|---|
| Before | | | | |
| During | | | | |
| After recovery | | | | |

## Disposition

Record unmet prerequisites, discrepancies, evidence limitations, cleanup and remaining work. Link any follow-up issue or rerun. Remove credentials, tokens, personal identifiers and unredacted message or location data before sharing.
