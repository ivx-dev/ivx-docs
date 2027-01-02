# Integration and acceptance evidence

[Documentation](../README.md) · [Requirements and case registers](../requirements/) · [Run record template](run-record.md)

**Where the gates stand:** [M4, M5 and M6, criterion by criterion](gates-M4-M6.md) (2 January 2027). **The boards:** [Raspberry Pi 4](boards/pi4.md), [Q6A](boards/q6a.md), [emulator](boards/emulator.md).

These procedures are planned. This directory contains no completed board, phone or receiver acceptance runs; the pages above say what was measured or tried without being such a run. Use the original test ID and record the design revision with each result. A model check, an offline image inspection and a live hardware run answer different questions.

Run `python3 validation/check_register.py` from the repository root to check the current baseline, owner registers and VAL v0.2 integration cases and owner case references. It also checks that every PLT-OTA case appears exactly once in the IMP and VAL §9.1 tables with matching decision, owner and tier. This V0 check cannot certify the behavior of any referenced case.

## Acceptance plan

| [Software Stack v0.4 §10](../design/IVX-SW/IVX_Software_Stack_v0.4.md#10-acceptance-plan-and-revision-record) | Minimum setup | Evidence that matters |
|---|---|---|
| T1 · Platform | Pi 4 and Q6A, recorded independently | Boot, panel and touch, HAL comparison, capability failures, one restart owner per process |
| T2 · Native | Local media, radio, dials, Nina stopped and network disconnected | Usable native controls, correct feedback and honest unavailable states |
| T3 · Phone | Paired test phone, contact access both granted and denied | Call progress, two-way audio, approved data access, manual pause preserved |
| T4 · Projection | Separate CarPlay and Android Auto runs (CarPlay is not in this release, 2 January 2027) | Receiver access and build, permitted viewport, touch mapping, call route, disconnect and native return |
| T5 · Assistant | Native and projected voice clients, call interruption | Capture release, user activation, focus enforcement, task and card behavior |
| T6 · [Package recovery](../design/IVX-PLT/IVX_Image_Composition_and_OTA_v0.1.md#5-acceptance-and-handoff) | PLT-OTA-T01–08 on isolated media with recoverable test data | Power loss at activation and migration, transaction journal, compatible versions and first permitted write |
| T7 · Vehicle | Isolated simulator, then authorized read-only feed | Provenance, expiry, no live dispatch and independent cluster continuity |

Use the [VAL result definitions](../design/IVX-VAL/IVX_Integration_and_Validation_Strategy_v0.2.md#21-result-semantics). Planned tests start as **NOT_RUN**. Keep the result specific to the candidate build, evidence tier and target. Record approval separately. A simulated receiver cannot close either hardware receiver case.

## Changing context during rotation

**Cases** — HMI-T04, HMI-T08, HMI-T09, AI-T18, API-T06/07 and VAL-IT31. Follow the [binding sequence](../architecture/diagrams/#changing-a-dial-binding).

1. Start tuning radio with the right dial. Record physical ID, session, sequence, active binding revision and confirmed frequency.
2. While turning, bring navigation forward. Verify that pending steps finish on a still-valid tuning binding or are discarded after cancellation. Map zoom must remain unchanged.
3. Confirm the applied zoom face and ordered input cut. Inject a delayed event from before that cut followed by one valid new gesture. Expect exactly one zoom operation from the new gesture.
4. Reconnect the dial and replay an earlier session event. Verify rejection until the new session is synchronized. Repeat during a Nina-requested temporary binding and stop Nina.

5. Reapply FM after Nina loss. Reject a delayed request under the withdrawn binding. Confirm two new turns using the independently refreshed state revision for the second effect.

Keep the input trace, binding transitions, feedback receipts and observed service revisions together. A screenshot alone cannot establish that the wrong service received zero requests.

## Call during assistant capture

**Cases** — AUD-T16–T19, HMI-T11, AI-T14/15/17, SEC-T14, VAL-IT07/09. Use the [call sequence](../architecture/diagrams/#call-during-projection).

1. Pause music manually. Run four trials, with Nina and the projected assistant each holding active and pending conversational capture separately. Inject a duplicate ring and a delayed grant. Verify immediate revocation on first ring, fenced callbacks and no call capture during ringing.
2. Exercise answer with delayed release and with failed release. Exclusive call capture requires confirmed answer and verified backend cutoff. Check zero overlap and report unavailable local audio if isolation fails.
3. Exercise decline, missed call and hang-up independently. Neither assistant may reopen conversational capture without fresh activation and authorization. Verify passive wake separately and preserve manual pause.

Record policy decisions and backend enforcement as separate events. Use synthetic call references. Omit audio samples, phone numbers and transcripts from shared evidence.

## Vehicle data loss and write denial

**Cases** — VEH-T02, VEH-T06, VEH-T07, VEH-T11–T15, AI-T11 and AI-T12.

Start with an authorized observation. Expire it, disconnect the source and inject a late event. Check that the UI and Nina withdraw the value and that unknown speed never implies a stationary vehicle. Reconnect using a fresh session and snapshot.

Exercise the application, Nina and rotary request paths against an instrumented read-only boundary with no live actuator path. Require explicit denial, zero outbound vehicle operations and no false confirmation. Verify any simulated change in a separate labeled environment.

## Recording results

Copy the [run record](run-record.md) for each target and scenario. Link evidence to an immutable build and state the actual result separately from the expectation. Preserve failed attempts when a rerun succeeds. Keep sensitive traces in approved storage and link only sanitized material here.

## Service contract checks

[IVX-API-001 §10](../design/IVX-API/IVX_Service_and_Interface_Contracts_v0.1.md#10-acceptance-and-implementation-handoff) lists API-T01–10. Run the [host profile](../architecture/interfaces/v0.1/) to inspect generated types, routes and selected event orderings. Target IPC and physical binding tests remain open.

## Experience Orchestration (planned)

[IVX-EXP-001 §16](../design/IVX-EXP/IVX_Experience_Orchestration_v0.2.md#16-planned-acceptance-scenarios) adds EXP-T01–50 for activity/attention policy, binding sync and gesture races, agent presentation, phone and projected capture interruption, native fallback, recovery, driving-context invalidation and deterministic event ordering. All cases remain **planned** until a simulator or target run records the corresponding evidence tier.

## Security and privacy

[IVX-SEC-001 §11](../design/IVX-SEC/IVX_Security_and_Privacy_Architecture_v0.1.md#11-proposed-acceptance-tests) defines SEC-T01–28 for authorization, grant revocation, actual mic bypass prevention, read-only vehicle zero-dispatch, WebView isolation, privacy and signed updates. These tests are **NOT RUN** under the design revision; host mocks cannot close board-enforcement gates.

## Cross-subsystem integration and release gates

[IVX-VAL-001 §5](../design/IVX-VAL/IVX_Integration_and_Validation_Strategy_v0.2.md#5-integration-acceptance-scenarios-and-failure-injection) adds VAL-IT01–35 with distinct evidence tiers V0–V8, deterministic fake services, per-board reports, receiver lab requirements and approved signing/power-loss gates. Use the [run record](run-record.md). Do not count unspecified, BLOCKED or INCONCLUSIVE tests as passed.

## Native Infotainment (planned)

[IVX-INF-001 §7](../design/IVX-INF/IVX_Native_Infotainment_Architecture_v0.1.md#7-acceptance-cases) defines INF-T01–15. The [FM model](../research/infotainment/) checks a finite set of operation orders. The [Godwit runs](../research/godwit/#host-evidence) exercise upstream DSP and dial fixtures. IVX service, RF, physical control and board acceptance remain open.
