# IVX — Integration & Validation Strategy

| Document control | Value |
|---|---|
| Identifier | **IVX-VAL-001** |
| Version | **0.2 — 20 December 2026** |
| Status | Revised gates for review · target qualification pending |
| Parent | [IVX-SYS-001 v0.6](../../system/IVX-SYS-001/), [IVX-SW v0.4](../IVX-SW/IVX_Software_Stack_v0.4.md) |
| Related | [IMP v0.2](../IVX-IMP/IVX_Implementation_Roadmap_v0.2.md), [EXP v0.2](../IVX-EXP/IVX_Experience_Orchestration_v0.2.md), [SEC v0.1](../IVX-SEC/IVX_Security_and_Privacy_Architecture_v0.1.md), [HMI v0.2](../IVX-HMI/IVX_HMI_Architecture_v0.2.md), [AI v0.1](../IVX-AI/IVX_Intelligence_Architecture_v0.1.md), [AUD v0.1](../IVX-AUD/IVX_Audio_Architecture_v0.1.md), [VEH v0.1](../IVX-VEH/IVX_Vehicle_Integration_v0.1.md), [CON v0.1](../IVX-CON/IVX_Connectivity_v0.1.md), [PLT v0.1](../IVX-PLT/IVX_Platform_and_Deployment_v0.1.md) |
| Scope | Requirements-to-test traceability; simulator/host/board/phone/vehicle/OTA evidence; CI gating; fault injection; reproducibility; release qualification |
| Ownership | Cross-repository coordination, original subsystem test owners retain acceptance authority; integration manifests and release evidence in ivx |

## 1. Purpose, baseline and evidence discipline

IVX needs **repeatable proof of system behavior**, not a list of demos. The first target is a native Qt cockpit, deterministic L8 Experience policy and typed service simulator that operates without Nina; the hardware platform then progresses from Raspberry Pi 4 development/reference to Radxa Dragon Q6A product prototype. The core system must remain functional with network, Nina, projection and vehicle feeds unavailable. The final product includes independent mandatory CarPlay and Android Auto receivers, a controlled phone call/capture path, an RTL-SDR radio, two contextual rotary controls and read-only vehicle observations.

The source of requirements is the **current versioned subsystem design**, not a test writer's interpretation. Use stable IDs: SW T1–T7, HMI-T01–31, AUD-T01–36, VEH-T01–25, AI-T01–28, PLT-T01–09, CON-T01–10, EXP-T01–46, API-T01–10 and SEC-T01–28. Use INF-T01–15 from [Native Infotainment v0.1](../IVX-INF/). The full authoritative case text remains in the source documents. Test IDs in this strategy add integration/system acceptance where an owner-to-owner seam requires independent proof; they do not silently rename or replace source cases.

**Unverified:** no IVX board boot, acoustic measurement, certified receiver, signed update power-loss run or actual hardware security enforcement is established by the reviewed documents. Historical offline AGL source inspections, finite research models and upstream host tests must be reported with their original scope, not promoted to hardware acceptance.

## 2. Validation rules and grading

| ID | Validation invariant |
|---|---|
| VAL-P01 | Each PASS SHALL identify the exact tested source revision, target, fixture, prerequisites, setup, expected result and observed evidence. |
| VAL-P02 | A test on fake services SHALL NOT count as board, licensed receiver, live vehicle, acoustic, crypto or safety qualification. |
| VAL-P03 | A denied request is accepted only when the authoritative service or hardware evidence proves **zero forbidden dispatch**. |
| VAL-P04 | Command delivery, admission, provider acknowledgement and confirmed effect SHALL be tested as different states; a request is not success. |
| VAL-P05 | Recovery tests SHALL prove invalidated sessions/grants and new authoritative snapshots, not only that a process restarted. |
| VAL-P06 | Test identity, profile, source clock, current epoch, sequence/revision and service permission in all applicable replay cases. |
| VAL-P07 | A passing “unsupported capability” contract cannot close a mandatory product feature that has not been installed/tested. |
| VAL-P08 | Every nonpassing case SHALL have a defect or explicit blocking dependency, owner and planned rerun trigger. |
| VAL-P09 | No raw call/voice, real contacts, user private data, secrets or location traces appear in public test evidence. |
| VAL-P10 | The independent cluster, live vehicle write deny, microphone policy and package recovery SHALL remain explicit release blockers if not qualified. |
| VAL-P11 | Board-dependent cases are executed and recorded separately on Pi 4 and Q6A, never combined into a vague cross-target PASS. |
| VAL-P12 | Documentation review, code test, simulation, bench and production readiness are different review statuses. |

### 2.1 Result semantics

| Status | Meaning | Counts as passing? |
|---|---|---|
| NOT_RUN | Procedure is specified; no recorded execution in this exact environment | No |
| BLOCKED | Prerequisite/rights/hardware/fixture missing; attach ticket and owner | No |
| PASS | Observed behavior meets cited criterion with retained eligible evidence | Yes, for **that exact evidence tier and target only** |
| FAIL | Observed behavior violates cited criterion, including false success or forbidden side effect | No |
| INCONCLUSIVE | A run happened but instrumentation or conditions cannot prove the result | No |
| INVALID | Run setup, revision or proof is defective; rerun required | No |
| WAIVED | Explicitly accepted exception with approving authority, expiry and scope; does **not** make a mandatory receiver/security test pass | No |

Do not merge a test's **execution status** with its **review approval**. A simulator can PASS while Q6A remains BLOCKED. An open PR's test can pass locally and still have zero actual GitHub CI runs. Group evidence by the candidate identity in §8.1.

### 2.2 Requirement-to-evidence chain

Each test record links: source requirement/invariant → interface or work package → test case ID → scenario fixture → build/manifest SHA → target image + firmware hash → raw sanitized traces → assertion result → reviewer/disposition → follow-up issue. Use source-specific severity; a test with no authoritative requirement remains exploratory and cannot define product policy on its own.

**Proposed machine-readable register fields:** testId, authorityUri, authorityRevision, requirementIds, ownerRepository, candidateId, sourceLockSha, owningRepoSha, artifactDigests, providerConfiguration, environmentTier, target, prerequisites, expectedObservables, forbiddenSideEffects, runner, fixtureDigest, result, evidenceUris, issue, reviewer, reviewedAt. IVX-API should version shared result schemas. A row is not a PASS just because it has a link.

## 3. Verification environments and runner model

The host/CI roadmap [IVX-IMP §§6–7](../IVX-IMP/IVX_Implementation_Roadmap_v0.2.md) defines candidate GitHub Actions, self-hosted builders and lab tiers. IVX-VAL assigns **what each tier can legitimately prove**.

| Tier | Fixture / runner | Appropriate claims | Explicit non-claims |
|---|---|---|---|
| V0 · static/source | Markdown/JSON/YAML, pinned sources, dependency/license audit | IDs, link integrity, schema validity, reproducible source inventory, source/model correspondence | Runtime, platform security or device performance |
| V1 · deterministic host model | Linux CI, fake L5/phone/vehicle/Nina/audio and injected clock/scheduler | State reducer, authorization decisions, message ordering, stale rejection, zero fake writes | True hardware audio/USB and vendor receiver behavior |
| V2 · desktop integration | Qt Quick/QML, WebView under available desktop engine, fake backends, virtual input | Surface presentation, card lifecycle, layout/focus and component isolation at desktop tier | Q6A GPU/WebView sandbox, in-car distraction or RF quality |
| V2i · the image in the emulator (added 25 December 2026) | The one IVX image in QEMU, a pointer, the dials' stand-in and recorded sound, the car's signals from the gateway's stand-in | What the unit's software does as built: units, services, plugins, the shell and the agent together | Panel, touch, RF, acoustics, a real receiver, a real vehicle |
| V3 · Pi 4 bench | Pinned AGL reference image, Waveshare panel, real mic/audio/USB controls and RTL-SDR where available | Development-board boot, display, audio path, physical input and component interfaces | Automatic Q6A capability parity |
| V4 · Q6A bench | Qualified Radxa Dragon Q6A image and exact product peripherals | Product target graphics/USB/voice/SDR/power/restart/latency | Certified CarPlay/Android Auto or real vehicle actuation |
| V5 · licensed phone/receiver lab | Approved receiver implementations, selected phones/OS builds and HFP/BT traces | Separate CarPlay + Android Auto, HFP routing, viewport, call capture/focus | Vendor approval from a simulator or unlicensed mirror |
| V6 · read-only vehicle integration | Authorized gateway, KUKSA/VSS, independent cluster interface and safe bench instrumentation | Actual signal path/freshness, zero outbound vehicle writes, cluster continuity | Any approved vehicle actuation |
| V7 · OTA/fault and recovery lab | Isolated recoverable boot media, programmable power, signed test artifacts, migration fixtures | Theia package set verify/quiesce/recover, schema compatibility and first permitted write | General bootloader/rootfs recovery unless separately tested |
| V8 · human factors/privacy review | Target hardware and approved test protocol; privacy-consent fixtures | Measured readability/distraction/accessibility and consent behavior within study scope | Universal safety certification or automatic legal compliance |

A single integrated laboratory may cover several tiers but must emit separate evidence classifications. A Q6A pass cannot be inferred from Pi. No hard realtime or ASIL claim is implied by these tiers.

## 4. Test data, determinism and simulator architecture

The **host simulation** is the first executable integration asset. Run the actual L8 policy reducer, semantic service-client adapters and fake service owners against controlled state and event traces. Do **not** replace Nina's internal reasoning with a made-up graph: provide scripted external NinaHealth, PresentationRequest, TaskLifecycle, ActionRequest and Audio outcomes. Fake providers implement exact denial/confirmation/unconfirmed semantics and count operations. The underlying service contracts remain subject to IVX-API approval.

### 4.1 Canonical fixture contract

Each trace includes fixed initial profile and service epochs; capability catalogue; starting source snapshots/revisions; event sequence with causal dependencies and monotonic clock per source; injected failures; expected semantic decisions; forbidden effects and expected final domain state. The recorder shall save a deterministic seed and all fuzz/permutation inputs. Comparing traces must respect *causal* order: independent events may commute. The test should compare normalized authorized actions and final invariant satisfaction, not fragile frame timing or system-wide total order.

**VAL-IT01 fixture.** Start in simulated radio activity on right device session 5 with revision 41 applied through sequence 10. Run with an injected clock and the following ordered steps. The counts measure routed interactions before any domain coalescing. Use VAL-IT31 to verify service effects separately. For arbitration traces record the initial incumbent, ordered cursors, policy revision, eligible IDs and selected winner for each cut in EXP §5.1.

| Step | Event | Expected cumulative tune / zoom counts |
|---|---|---|
| 1 | Turn 11, request navigation foreground, then turn 12 within the held gesture | 2 / 0 |
| 2 | End gesture, offer map revision 42. Withhold the receipt. Deliver turn 13 and an old receipt for 41. | 2 / 0 |
| 3 | Apply 42 with verified input cut through 14. Deliver delayed turn 14. | 2 / 0 |
| 4 | Deliver fresh turn 15 twice. | 2 / 1 |

Repeat from step 2 with no receipt through expiry. Require zero additional operations, including after a late receipt, until a fresh decision is synchronized. Also verify that an old device session cannot cross the cut. The host trace assumes a cut. Prove the physical barrier independently at V3 and V4. Only confirmed domain state can drive confirmed feedback.

### 4.2 Fake service contracts

| Fake | Minimum independent controls and assertions |
|---|---|
| Audio authority | Grant/revoke/deny, manual pause, active route, exact graph enforcement *simulated*; track capture owner and proof IDs |
| Radio/media | Capability, verified tuning/current frequency, receipt without effect, delayed callback, provider crash, stale source, zero duplicate dispatch |
| Phone/projection | Selected peer, HFP profiles, ring correlation, call IDs, USB projection loss, disallowed viewport and fresh activation |
| Vehicle | Synthetic VSS quality, expiry and mapping, read authorization, strict zero-write counter; simulator credentials distinct |
| Nina | Health, task offers, presentation, typed action and controlled crash; no assumed internal execution graph |
| Physical dial | Stable left/right ID, USB session, detents/touch, applied descriptor ACK, late/duplicate frames, firmware mismatch |
| Platform/Theia | Process supervision event, update hold, package-set journal, compatible migration and expected isolation outcome |
| Renderer | Native card applied/dismissed/fail, persona crash, external WebView bridge attempt, surface transition/ack |

Simulation is only acceptable if fake service interfaces intentionally reflect the **real owner's semantics**. A fake that auto-confirms every command or silently allows a live vehicle write produces meaningless green tests.

## 5. Integration acceptance scenarios and failure injection

Cross-subsystem IDs below are **new integration additions** (VAL-ITxx). They do not duplicate or supersede the component owners' existing test case definitions. Each case must run in its minimum designated tier and, where stated, again on the final product target.

| ID | Scenario and injected failure | Required observable/negative proof | Tier / source |
|---|---|---|---|
| VAL-IT01 | Change radio → navigation mid-rotation, delayed old detents and missing binding ACK | Zero detents retargeted to zoom; input blocked during uncertain face state | V1,V3,V4; EXP-T02–07, HMI-T04/08, API-T06 |
| VAL-IT02 | Nina killed while native radio, media and task card are active | Native operation continues. Revoke only Nina-dependent bindings, cards and audio grants. | V1,V2,V4; HMI-T02/16, EXP-T12, API-T07 |
| VAL-IT03 | Card selection by voice, touch and rotary with reordered options | One semantic selection per authorized action; stale card rejected | V1,V2; HMI-T29, EXP-T15 |
| VAL-IT04 | L5 acknowledges radio/volume command but actual state does not change | Shows pending/unconfirmed, never fabricated success or extra dispatch | V1,V3,V4; AI-T07–08, EXP-T18/19, API-T05 |
| VAL-IT05 | Late verified sample after an uncertain retune | Refresh current state without reopening the outcome | V1,V3,V4 · INF-T03 |
| VAL-IT06 | Manual pause before call/interruption then reconnect | Remains paused; no unsolicited media restart | V1,V3,V5; AUD-T06, HMI-T12, EXP-T20 |
| VAL-IT07 | Same ring on HFP and projection, active or pending capture by either assistant. Test decline and delayed release on answer. | One logical call, both grants revoked, no call capture before answer and verified release, zero overlap. While it rings the only capture of an assistant is Nina's `CallWord` route, asked for by her when her `Wake` route is ended with the reason `Ringing`: after her name the call's two deeds and no other; her name and anything else leaves one row that says so and not the words; without her name no turn, no row, no answer (EXP §10.1, decided 25 December 2026) | V1,V4,V5 · CON-T07, AUD-T16–19, HMI-T11, EXP-T21/22/47/50, AI-T14, SEC-T14, API-T08 |
| VAL-IT08 | Answer call, lose USB projection, retain eligible HFP | No duplicate answer/end; only verified audio route survives | V1,V5; CON-T07, EXP-T24 |
| VAL-IT09 | End, miss or decline call. Replay grants for Nina and projected assistant. | Both require fresh activation and authorization. Passive wake follows its separate policy: for Nina there is none while a call is on: the `CallWord` route is ended when the call is answered or the ring ends, and she asks for `Wake` again only after the event that the call is over (EXP §10.1, decided 25 December 2026). | V1,V4,V5 · AUD-T17, AI-T15, EXP-T23/48/49, SEC-T14 |
| VAL-IT10 | External web content requests a privileged native bridge or the microphone, or a client other than the admitted persona view connects to `panel.v1` | No privileged dispatch/capture; separate stores and renderer lifetimes | V2,V4; HMI-T27/28, SEC-T09–13 |
| VAL-IT11 | Profile switch with pending phone contact callback, card and task | Zero cross-profile private data/action; new epoch and grant | V1,V5; AI-T10, CON-T04, SEC-T05–08 |
| VAL-IT12 | Lose or expire KUKSA speed while showing web activity | Conservative unknown driving state, no parked inference | V1,V6 · VEH-T02/14, SEC-T18 |
| VAL-IT13 | Climate requests from native app, Nina, dial and simulator | Zero live writes, visibly separate simulation | V1,V6 · VEH-T11–13, VEH-T15, SEC-T16–17, INF-T13, API-T09 |
| VAL-IT14 | Gateway reconnect or VSS catalogue change | Invalidate old scope, reject schema mismatch, obtain a fresh snapshot | V1,V6 · VEH-T04/07, EXP-T30 |
| VAL-IT15 | Native UI shell crashes then L8 or Nina crashes separately | One restart owner. L8 loss enters restricted L7 fallback. Nina loss alone preserves native policy. Reject obsolete grants. | V1,V3,V4; PLT-T04, EXP-T12/32/33 |
| VAL-IT16 | USB dial disconnect/reconnect, stale session and touch bounce | Fresh identity/session, synchronized face, no duplicate/wrong operation | V1,V3,V4; PLT-T03, HMI-T09/24, SEC-T19 |
| VAL-IT17 | CarPlay receiver denies split viewport or returns unsupported input | Approved fallback fullscreen/native return or explicit blocked; no invented mode | V5; CON-T05, HMI-T13 |
| VAL-IT18 | Android Auto receiver denies split viewport or loses video | Independent receiver-specific fallback/test record | V5; CON-T06, HMI-T14 |
| VAL-IT19 | Power cut during signed package activation and reversible migration | Journal and matching package+data set, health before first write | V7; PLT-T06/07, SW T6, PLT-OTA-T05 |
| VAL-IT20 | Power cut during irreversible migration, then health failure | Verified compatible forward recovery or safe isolation | V7; PLT-T07, SEC-T22, PLT-OTA-T06 |
| VAL-IT21 | Invalid signature, wrong target, stale package or unavailable dependencies | Rejected before quiescence/activation with durable reason | V7; PLT-T06, SEC-T21, PLT-OTA-T03 |
| VAL-IT22 | Restart PipeWire and WirePlumber separately while Nina holds the floor | Reconcile routes, no stale capture, honest listening state | V1,V3,V4 · AUD-T24/25, PLT-T05, SEC-T12/13 |
| VAL-IT23 | Native media/SDR with phone, network and Nina absent | Eligible FM/media volume works, unavailable functions explicit | V3,V4 · SW T2, INF-T01 |
| VAL-IT24 | Independent cluster link drops during navigation and OTA | Cluster retains mandatory display; stale optional guidance cleared by receiver | V6,V7; VEH-T17, HMI-T19 |
| VAL-IT25 | Revoke PBAP/MAP/ASR mid-transfer. Inject callbacks during and after cleanup, then restart mid-revocation. | No stale reads or publications. Account for prior transfers separately. Verify zero unauthorized egress after enforced cutoff and no restored grants. | V1,V4,V5 · SEC-T04/07/26/28 |
| VAL-IT26 | Q6A metadata passes, then exercise boot and rendering | Record V0 separately. A measured boot/render regression is FAIL. Missing prerequisites are BLOCKED. An unattempted V4 run is NOT_RUN. Gate remains blocked until qualified. | V4 · PLT-T01, SW T1 |
| VAL-IT27 | Equal-rank sources with different local counters, duplicates and session resets. Permute within a cut and across cuts. | EXP §5.1 winner for identical cuts, replayable permitted outcomes for different cuts. Bounded queue and zero stale grants. | V1 · EXP-T34/42 |
| VAL-IT28 | Attempt wrong IPC peer, malformed schema, clock mismatch, stale revision, duplicate command | Reject unauthorized work before dispatch, deduplicate identical retries and recover by snapshot | V1,V3,V4 · API-T01–05, SEC-T01–04 |
| VAL-IT29 | Production image accidentally contains test credentials/remote debug | Release gate fails; no promotion | V0,V4; SEC-T23 |
| VAL-IT30 | Diagnostics contain synthetic contact, route, transcript or token | Redaction guard fails unsafe artifact, PASS only when no leak | V0,V4; SEC-T24 |
| VAL-IT31 | Restore FM after Nina loss. Inject old 41, apply 43 beyond the cut, confirm a turn then turn again. | Reject 41. Exactly two new effects under 43 with different IDs. Second request uses the first confirmed revision. | V1,V2,V4 · API-T04/06/07, EXP-T12, INF-T01 |
| VAL-IT32 | Lose callback after dispatch, fill outcome slots, refresh provider state and retry an evicted ID | Busy before overflow, deadline produces unconfirmed, no duplicate effect, old outcome stays closed | V1,V4 · API-T05/10, AI-T27, INF-T03 |
| VAL-IT33 | Search and reroute offline, expire fix and invalidate queued guidance | No implicit network request, stale guidance or obsolete remote cue. Record available route coverage and provider limitations. | V1,V3,V4 · INF-T08/09, AUD-T20 |
| VAL-IT34 | Fail a settings write during profile switch and expire a deferred notice | Last committed value remains, zero cross-profile publication or expired notices | V1,V2,V4 · INF-T14/15, SEC-T05 |
| VAL-IT35 | Hold an unrelated native gesture through Nina loss, then restart L8 separately | Optional loss preserves native operation. L8 loss fences old grants and limits L7 to approved fallback until resynchronized. | V1,V2,V4 · EXP-T01/12/32, HMI-T16/17 |

**Enforcement gate.** V1 doubles test policy decisions only. Run SEC-T01–04 against authenticated target IPC and SEC-T12–15 against actual OS, ALSA and audio graph restrictions at V3 and V4. Record peer identity, denied access and backend evidence separately for each board. V5 additionally verifies each licensed receiver. Missing or inconclusive enforcement evidence blocks the applicable gate even if all mocks pass.

### 5.1 Fault-injection matrix

| Fault family | Stimulus | Assert both effects |
|---|---|---|
| Ordering and duplication | Reordered provider result, duplicate detent, old request ID | No duplicate action; current state converges |
| Time and staleness | Expired target, missing clock conversion, no timely snapshot | No stale acceptance; honest unavailable status |
| Process death | Nina, Experience, HMI, Audio, Phone or KUKSA separately | Independent native continuity and scoped revocation |
| Devices | USB rotary, SDR, mic and display hot-unplug | Old session revoked; no unsanctioned fallback |
| Phone/link | HFP drop, USB projection loss, PBAP/MAP grant revoked | No new dial; active verified call preserved where valid |
| Safety/privacy | Unknown vehicle motion, unauthorized VSS, mic bypass | Restricted presentation, no control writes or covert capture |
| Updates | Restart during update hold, failed signature, migration interruption | One restart owner; incompatible writers isolated |
| Resource exhaustion | Queue flood, OOM, storage full, network timeout | Bounded memory; no privileged fallback or stale result |
| Software supply chain | Wrong dependency/board, altered artifact, revoked signing key | Deployment stops; retained reason and audit evidence |

## 6. Native service, phone, audio, vehicle and human-factors measurement

Qualify semantic contract **and** physical behavior. A tune command may return a successful receiver configuration while the antenna receives static; report station lock, RDS and audible playback separately. Likewise, a focus request is not verified attenuation until backend graph and loopback measurement agree. For HFP, record actual duplex capture/routing and competing assistant mic closure, not just ring UI.

### 6.1 Measured quantities and units

| Domain | Proposed measurement | Source of authoritative threshold |
|---|---|---|
| Rotary | Event losses/wrong-way rate, event→feedback, binding apply barrier, reconnect time | HMI/DEV/PLT agree after actual Elecrow bench |
| Screen | 1280 × 400 logical landscape, touch coordinate transform, dropped frames, GPU/memory | HMI/PLT product review; Pi/Q6A independently |
| FM | Tune latency, sample drops, sensitivity/antenna context, stereo/RDS correctness, CPU | INF/AUD/PLT provider comparison and band plan |
| Audio | Capture revoke, focus transition, duck/un-duck gain, AEC residual, underruns, mic channels | AUD bench protocol and acoustic acceptance |
| Phone | HFP ring→view/capture, handoff, reconnection, media source owner | CON/AUD and actual selected phone matrix |
| Navigation | First fix/search/route, offline bundle coverage, reroute, stale prompt suppression | INF + map provider licensing and navigation requirements |
| Vehicle | VSS freshness/quality, gap invalidation, zero actual outbound writes | VEH gateway/source contract and authorized bench |
| Package update | Stage/verify/quiesce, interrupted migration, first admitted write | PLT/Theia transaction acceptance |
| Performance | CPU/RAM, boot time, thermal, power, suspend/resume and fallback | PLT/DEV per-board approved specification |
| Human factors | Touch target accessibility, eye-off-road behavior, day/night LED brightness and glanceable status | HMI/EXP and appropriate jurisdiction/product review |

**Do not manufacture numeric thresholds.** Capture raw values and uncertainty, then publish approved pass criteria in the owning specification; a test with undefined threshold is exploratory, or INCONCLUSIVE for a claimed quantitative requirement.

### 6.2 Phone and receiver matrix

Treat HFP/A2DP/AVRCP/PBAP/MAP independently and exercise grant denial/revocation. **CarPlay** and **Android Auto** have separate compulsory product qualification records for receiver version/license, phone model/OS, USB/wireless transport, approved viewport, touch coordinate transform, call path, audio roles, disconnect and native return. A full-screen fallback must be genuinely receiver-approved. A software simulator or browser mirror cannot satisfy these records.

### 6.3 Board evidence bundle

For each Pi 4 and Q6A build: pin AGL release, selected BSP/layer sources, source manifest, machine/board revision, firmware, kernel/DTB, image hash, rootfs package inventory, used panel/USB serials and renderer. Record cold boot, first native frame and usable touch, rotated panel mapping, mic/audio graph, SDR, device discovery, lifecycle owner, device loss, power mode, suspend/resume, thermal and memory. A successful BitBake parse is V0/H1 metadata evidence, **not** boot evidence.

## 7. CI and continuous qualification

The documentation workflows check selected models and references. Require separate run records for the candidate implementation and each target. Follow the [observed vs proposed repository inventory in IVX-IMP §2](../IVX-IMP/IVX_Implementation_Roadmap_v0.2.md#2-verified-github-snapshot-versus-intended-system); re-check repository workflow state before implementing gates.

| Trigger | Gate | Required output |
|---|---|---|
| Docs PR | Markdown links/anchors, stable ID uniqueness, schema examples and cross-document references | Machine-readable errors and exact changed files |
| Service PR | Format, build, unit, schema compatibility, negative permissions and fake services | Test reports tied to head SHA |
| L8/HMI PR | EXP seeded traces, QML launch, card/action revocation, CBM wrong-target race | Host simulator evidence, no assumed hardware ACK |
| Security/IPC PR | Principal/epoch/profile rejection, fuzz/secret/SBOM, authorization contract tests | Denial and zero-dispatch counters |
| Layer/BSP PR | BitBake metadata, provider conflicts, license inventory and qualified build when runner available | Exact layer manifest and hardware-status label |
| Nightly | Extended randomized scenarios, sanitizer/fuzz corpus, performance drift and fault injection | Retained seed, actual run/defect history |
| Integration manifest PR | Exact lock checkout, source compatibility, full fake service graph, release-gate precheck | Reproducible integration artifact and evidence index |
| Protected release | Trusted builder image/package, signatures, Q6A bench, authorized projection and OTA | Approved qualification dossier with unmet gates flagged |

### 7.1 Runner trust separation

Hosted PR CI (H0) receives **no** signing keys, vendor receiver binaries, real phone data or hardware credentials. Trusted image builder (H2) has pinned toolchain and restricted caches. Bench runners (H3) operate hardware with physical safety controls, controlled power and serial/audio logging. Licensed receiver lab (H4) is private and emits only sanitized reports. Sign/promote is a protected, separately approved workflow; a pull request cannot publish a production release directly.

### 7.2 Failure rules

- If a mandatory **merge-stage** host check fails, PR is blocked until corrected or reviewed scope-specific exception documented. A missing workflow is **NOT_RUN**, not PASS.
- If hardware does not exist, record BLOCKED with owner/dependency, never a green placeholder check. A host test can merge while a later product milestone remains blocked, but that blocker stays visible.
- Failure to authenticate service calls, protect capture, prohibit live vehicle write or reject untrusted update is P0 for affected security/release paths.
- An external receiver may be mandatory and unavailable; the mandatory receiver gate remains BLOCKED, never demoted to optional.

## 8. Evidence format, trace retention and reports

Adopt [validation/run-record.md](../../validation/run-record.md) as the human-readable run form, with the machine-readable evidence record owned by VAL in the integration repository. Link the tested API schema and build revisions. Minimum record:

| Field | Meaning |
|---|---|
| runId, recordedAt UTC, testId, authority revision | Unique immutable run reference and exact cited requirement |
| sourceLockSha, owningRepoSha, firmware/image/package digests | Reproducible build under test |
| tier, target, board/device identity, simulator flag | Separates V1 from V4 and real vehicle from synthetic VSS |
| external provider/receiver/version/license evidence | Pin upstream software and permitted operating mode |
| initial state, grants, profile/session, capabilities | Preconditions checked rather than assumed |
| stimuli with monotonic clock and event order | Causal replay sequence and failure-injection time |
| expected and observed service outcomes | Denial, admission, dispatch, effect evidence and current state |
| forbiddenSideEffectCounters | Vehicle writes, duplicate dial, mic capture, network egress |
| metrics, thresholds, instrument calibration | Measurement with units and reviewer-approved criteria |
| status, reviewer, evidence URI/digest, defect or blocker | Decision and exact rerun requirement |
| redaction and visibility classification | Public-safe, internal restricted or lab privileged |

Evidence should be **append-only** when used to justify a release: if a prior run was wrong, record INVALID and link a corrected rerun. Sanitized traces must not contain actual phone contact names, mic samples, transcripts, precise private location or tokens. Raw sensitive lab evidence, if required and authorized, lives outside public GitHub with restricted retention. Asset names in documents do not prove a file/CI artifact exists.

### 8.1 Dashboard and progress arithmetic

Index each result by document and authority revision, case, tier, target and immutable candidate identity. The identity binds the integration lock, source, image, package, firmware and relevant provider and receiver configuration digests. Record applicable synthetic fixture and toolchain digests. A missing required identity field invalidates the evidence.

**Regression check.** Store a PASS for image A. Change only the image digest to B or the receiver configuration. The new candidate must show NOT_RUN until tested, while A retains its historical PASS. A missing prerequisite can then produce BLOCKED. Never carry forward reviewer approval. Publish separate host and target counts, outstanding blockers and waiver expiry.

Track document coverage independently of executed cases. The FM host model does not qualify an RF provider.

## 9. Milestone release and qualification gates

Align with [IVX-IMP §5 and §7.2](../IVX-IMP/IVX_Implementation_Roadmap_v0.2.md). Proposed entry/exit:

| Gate | Product or engineering milestone | Required outcome |
|---|---|---|
| VAL-G0 | M0 engineering foundations | Source locks and fixture schemas, actual CI runner and first passing host negative tests; IMP M0 criteria and PLT-COM-T01–07 with separate local/remote results |
| VAL-G1 | M1 deterministic native HMI | Nina-stopped native controls, EXP/CBM races, cards and service-denial traces on V1/V2 |
| VAL-G2 | P1 Pi 4 and P2 Q6A | PLT-T01–03 and SW T1 on both targets. Independent V3 and V4 reports. A metadata parse cannot pass P2. For product image promotion also require PLT-OTA-T01–02 per board (§9.1). |
| VAL-G3 | M2 native domains and audio | FM, media, volume and PipeWire evidence. INF-WP04/07 with VAL-IT33/34 and simulated portion of VAL-IT13. Verify basic local guidance, documented offline limits, settings persistence, notification expiry and read-only climate. |
| VAL-G4 | M3 Nina and M4 phone and read-only vehicle | Require both records below. Neither stream completes the other. |
| VAL-G5 | M5 projection and Theia OTA | Legally approved Android Auto acceptance (CarPlay is not in this release, the owner, 2 January 2027), signed packages and interrupted migration evidence including PLT-OTA-T03–07 (§9.1) |
| VAL-G6 | M6 Q6A release candidate | G0–G5 evidence on applicable builds, pinned signed artifacts, reviewed privacy/security, latency, acoustics and human factors, no unresolved P0 or unaccepted P1 blocker |

**G4 evidence split.** M3 requires Nina agent and renderer isolation, card authority and loss/recovery evidence (VAL-IT02/03/10/31/35). M4 requires HFP duplex audio and capture isolation (VAL-IT07/09), permissions (VAL-IT11/25), real input (VAL-IT16), read-only vehicle and cluster independence (VAL-IT12–14/24). At G4 use the HFP, native vehicle and native cluster portions. Record projected transport combinations separately at G5 and update interruption evidence at G5/G6. A partial exercise never closes the full integration case.

**Evidence progression.** G1 uses host and desktop runs of the applicable cases. G3 uses provider and bench evidence, including V3 and V4 where listed. (Since 24 December 2026, the owner: there is one image for the emulator and the unit, and what a milestone shows is shown on that image in the emulator; a board's evidence is P1's and P2's and is not gated against it now.) G4 adds V5 phone and V6 vehicle records. G5 adds approved receiver and V7 package tests. G6 requires every applicable case at all designated tiers, including deferred combinations. Missing prerequisites keep the affected gate blocked.

A gate disposition is APPROVED, REJECTED or BLOCKED and includes reviewer, rationale, evidence IDs, outstanding risks and next decision date. The gate may progress with an explicit bounded exception only if policy permits; an unqualified mandatory receiver, failed mic isolation or live vehicle write cannot be quietly waived into “passed”.

Before M4 require VEH-T23–25 real KUKSA mapper SITL evidence under IMP-WP14; M0 S06 and generic gRPC smoke do not qualify it. [PLT-COM-T01–07](../IVX-PLT/IVX_Communication_and_Process_Deployment_v0.1.md#6-build-deployment-and-m0-acceptance) are planned G0 checks; remote capability missing is BLOCKED, not a local fallback pass.

### 9.1 Image and update acceptance

Apply [PLT-003 §5](../IVX-PLT/IVX_Image_Composition_and_OTA_v0.1.md#5-acceptance-and-handoff) with [IMP §9.1](../IVX-IMP/IVX_Implementation_Roadmap_v0.2.md#91-image-and-update-acceptance). The board tier is fixed by the target. Use V3 on Pi 4 and V4 on Q6A.

| Required cases | Decision | Accountable repository | Evidence |
|---|---|---|---|
| PLT-OTA-T01–02 | Product image promotion | `meta-ivx` | V0 + V3 or V4 |
| PLT-OTA-T03–07 | M5 / G5 before field OTA | `ivx-platform` | V7 |
| PLT-OTA-T08 | Board repair before field deployment | `meta-ivx-bsp` | V3 or V4 |

1. **Image promotion.** Require the V0 inventory for T01 and board evidence for T01 and T02 against the exact product image and seed. Run with candidate absent and corrupt, no network and no remote store. Keep the two boards independent. G2 bring-up alone cannot promote a product image.
2. **Field OTA.** Require all five V7 cases for each supported board and candidate profile before enabling the first field campaign. Retain PLT-T06/07, SEC-T21/22, SW T6 and VAL-IT19–21. Record each cut point before and after each persistence barrier, recovered pair, observed floor, elapsed budget, hold state and first permitted write or isolation. Run third-party and cockpit failures separately. A failed subcase fails its parent.
3. **Field deployment.** Require separate T08 evidence for each target's approved repair procedure on disposable media. Include the starting failure, service authorization, measured result, protected identity and data disposition. V7 package tests do not establish boot repair.

For each decision, require PASS for every applicable case on the same candidate and target. Missing or blocked evidence prevents promotion. Record a reason and the owning repository for each gap. Neither a V0 document check nor the M0 S08 V1 simulation qualifies a board or field update.

## 10. Repository responsibilities and executable work packages

The [IVX-IMP repo inventory](../IVX-IMP/IVX_Implementation_Roadmap_v0.2.md#2-verified-github-snapshot-versus-intended-system) distinguishes the nine **existing** organization repositories from proposed application/service repos. Do not claim a new repo or workflow was created solely by publishing IVX-VAL.

| Package | Proposed owner / directory | Deliverable, minimum CI contract |
|---|---|---|
| VAL-WP01 | ivx-docs / validation | Stable test case inventory, requirement mapping, run template and evidence review policy |
| VAL-WP02 | ivx / integration/scenarios | Deterministic S01–S08 + VAL-IT01–35 golden traces, seed, canonical expected outcomes |
| VAL-WP03 | ivx-experience proposed | Reducer and CBM fake event/ack framework; retry/stale and profile scope |
| VAL-WP04 | ivx-hmi existing | Qt desktop card/renderer validation; 1280×400 snapshot and input |
| VAL-WP05 | ivx-audio proposed / ivx-connectivity proposed | Independent call/capture/duplex and source ownership fixtures |
| VAL-WP06 | ivx-vehicle proposed | Fake + actual read-only VSS mapping, provenance, zero outbound writes |
| VAL-WP07 | meta-ivx / meta-ivx-bsp | Pinned AGL parse, Pi4/Q6A images and per-target evidence |
| VAL-WP08 | ivx-platform proposed | Supervisor, peripheral hotplug, journal and OTA power-fault bench |
| VAL-WP09 | ivx-dev/.github existing | Versioned reusable workflows and local caller checks with tested permissions |
| VAL-WP10 | ivx / release and ivx-docs / validation | Status dashboard, acceptance dossier, blocker ledger and release decisions |

### 10.1 First executable work queue

1. **Register tests and link owners.** Start with EXP-T02–07, SEC-T01–05, SEC-T12–16, SW T1–T2; define exact expected results and forbidden effects.
2. **Implement deterministic fixture runner** with simulated L8 + typed radio/audio/vehicle/phone/Nina doubles, fixed seed and snapshot trace comparison.
3. **Run an actual GitHub Actions host check** for fixture, docs/schema and negative tests; publish the run SHA/result without secrets.
4. **Add Qt/QML desktop HMI harness**, fake dial and applied-ack barrier, independent persona placeholder, then failure injection.
5. **Start parallel hardware inventory** and Pi4 reference boot; Q6A firmware/layer evidence and licensed projection receiver acquisition are distinct blockers.
6. **Bring up real audio and dial bench tests**; later actual HFP/phone/vehicle read-only/OTA with explicit safety controls.
7. **Promote only measured evidence** from simulator to board/receiver tier; never overwrite a failed case with a host-only pass.

## 11. Architecture decision register and open items

| ADR | Decision | Status |
|---|---|---|
| VAL-ADR-001 | One traceable case register per owner, integrated by stable IDs | Proposed detail on SW acceptance approach |
| VAL-ADR-002 | Explicit test status and evidence tier, no simulator-to-hardware promotion | Established direction; formal schema proposed |
| VAL-ADR-003 | Deterministic host scenario runner before board integration | Proposed, aligned IMP M0/M1 |
| VAL-ADR-004 | Test authoritative effect and forbidden side effects, not only API returns | Inherited from AI/AUD/VEH |
| VAL-ADR-005 | Require distinct Pi 4 and Q6A records | Inherited SW/PLT |
| VAL-ADR-006 | Require a licensed receiver record of its own for each receiver: Android Auto in this release; CarPlay is not in it (the owner, 2 January 2027) | Inherited SW/CON |
| VAL-ADR-007 | Power-loss and signed package/data recovery is a specific gate | Inherited PLT |
| VAL-ADR-008 | Failing security isolation blocks target/release acceptance | Proposed by SEC |
| VAL-ADR-009 | Protected release evidence distinct from untrusted PR CI | Proposed supply-chain governance |
| VAL-ADR-010 | Read-only actual vehicle bench, no actuation testing without new scope | Inherited VEH |

**Open:** production transport, deployment limits and message coverage beyond the reviewed IVX-API v0.1 profile, quantitative latency/acoustic/distraction thresholds, precise USB feedback/gesture ACK proof, existing HAL integration evidence, real Pi4/Q6A boots, trusted key provisioning, actual Nina IPC, PBAP/MAP privacy rules, licensed receiver protocols and firmware access, Theia journal/power tests, lab hardware availability and privacy/evidence retention approval.

## 12. Traceability, review and revision

| Source | Existing test set / clause | Primary VAL addition |
|---|---|---|
| [SW v0.4 §10](../IVX-SW/IVX_Software_Stack_v0.4.md#10-acceptance-plan-and-revision-record) | T1–T7 | System gate mapping |
| [HMI v0.2 §15](../IVX-HMI/IVX_HMI_Architecture_v0.2.md#15-validation-and-acceptance-scenarios) | HMI-T01–31 | QML/dial/presentation V1–V4 |
| [EXP v0.2 §16](../IVX-EXP/IVX_Experience_Orchestration_v0.2.md#16-planned-acceptance-scenarios) | EXP-T01–46 | Deterministic L8, CBM and recovery |
| [SEC v0.1 §11](../IVX-SEC/IVX_Security_and_Privacy_Architecture_v0.1.md#11-proposed-acceptance-tests) | SEC-T01–28 | Trust/permission/negative-path gate |
| [AUD v0.1 §16](../IVX-AUD/IVX_Audio_Architecture_v0.1.md#16-planned-acceptance-scenarios) | AUD-T01–36 | Real capture, focus, AEC and call |
| [AI v0.1 §13](../IVX-AI/IVX_Intelligence_Architecture_v0.1.md#13-acceptance-scenarios) | AI-T01–28 | Nina black-box task/authority |
| [CON v0.1 §7](../IVX-CON/IVX_Connectivity_v0.1.md#7-packaging-privacy-and-acceptance) | CON-T01–10 | HFP and two licensed receivers |
| [VEH v0.1 §11](../IVX-VEH/IVX_Vehicle_Integration_v0.1.md#11-proposed-acceptance-tests) | VEH-T01–25 | Freshness, zero writes and cluster |
| [PLT-003 §5](../IVX-PLT/IVX_Image_Composition_and_OTA_v0.1.md#5-acceptance-and-handoff) | PLT-OTA-T01–08 | Product image, V7 package recovery and independent repair |
| [PLT v0.1 §7](../IVX-PLT/IVX_Platform_and_Deployment_v0.1.md#7-acceptance-and-implementation-order) | PLT-T01–09 | Pi/Q6A, one supervisor, OTA |
| [API v0.1 §10](../IVX-API/) | API-T01–10 | Compatibility, lifecycle, authorization, input and recovery |
| [INF v0.1 §7](../IVX-INF/IVX_Native_Infotainment_Architecture_v0.1.md#7-acceptance-cases) | INF-T01–15 | Native controls, provider effects and snapshot reconciliation |
| [IMP v0.2](../IVX-IMP/IVX_Implementation_Roadmap_v0.2.md) | M0–M6 / G0–G6 | Work and evidence gate alignment |

**Revision 0.1** · Reviewed 30 integration scenarios across nine evidence tiers. Includes revocation races, physical input ordering, backend enforcement and build-specific release decisions. No target acceptance is claimed.

**Revision 0.2** adds VAL-IT31–35, separates routing from service effects and maps platform and integration evidence to IMP. All new acceptance cases require candidate-specific runs.

**0.2 review amendment · 21 December 2026** adds PLT-003 owner references and separates promotion, field OTA and service repair in §9.1.
