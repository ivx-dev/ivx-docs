# M4, M5 and M6: each gate's criteria and their evidence

State of 2 January 2027. What the milestones are: [roadmap §5](../design/IVX-IMP/IVX_Implementation_Roadmap_v0.2.md#where-m4-m5-and-m6-stand-on-2-january-2027).
What a gate asks: [IVX-VAL §9](../design/IVX-VAL/IVX_Integration_and_Validation_Strategy_v0.2.md#9-milestone-release-and-qualification-gates).
The boards: [Raspberry Pi 4](boards/pi4.md), [Q6A](boards/q6a.md), [emulator](boards/emulator.md).

**In short: none of the three gates can be approved on this evidence.** Much is built and tested on a host. No case of these gates has a filed
run on a board, with a phone, with a receiver or with a vehicle.

## How to read it

| Word | Meaning here |
|---|---|
| **PASS, V1** | a test that names this case passed on a host, in a run that is linked. It counts for V1 and for nothing above it |
| **part** | a test or a run touches the case and does not show the whole of it. Not a PASS |
| **reported** | the maintainers say so; there is no public record, or this page's author could not check it. Not a PASS |
| **none yet** | no evidence was found. The status is NOT_RUN |

The linked runs on GitHub were read on 2 January 2027. "Run here" is a run of the public tests on a desktop PC for this page, the same day. The status
words and the tiers V0 to V8 are [IVX-VAL §2.1 and §3](../design/IVX-VAL/IVX_Integration_and_Validation_Strategy_v0.2.md#21-result-semantics).

The runs that the tables cite:

| Short name | Repository at commit | Result |
|---|---|---|
| [hmi] | ivx-hmi [`5a54b51`](https://github.com/ivx-dev/ivx-hmi/commit/5a54b51) | success, every test target |
| [ivx-host] | ivx [`c40a486`](https://github.com/ivx-dev/ivx/commit/c40a486) | success; S01, S02, S05, S06 PASS; **S03, S04, S07, S08 NOT_RUN** |
| [ivx-remote] | ivx `c40a486` | success; PLT-COM-T01, T02, T04, T05, T07 PASS |
| [car] | nina-car [`0f21547`](https://github.com/ivx-dev/nina-car/commit/0f21547) | success |
| [rules] | nina-narratives [`2d0593e`](https://github.com/nina-ai-dev/nina-narratives/commit/2d0593e) | success: 161 scenes of the car on 3 seeds each, 847 traces. Also green at [`1705073`](https://github.com/nina-ai-dev/nina-narratives/commit/1705073), with the one gate for warnings ([run](https://github.com/nina-ai-dev/nina-narratives/actions/runs/53272314709)) |
| [nav] | ivx-nav-plugin [`607aa71`](https://github.com/ivx-dev/ivx-nav-plugin/commit/607aa71) | success, 8 of 8 test targets |
| [hvac] | ivx-hvac-plugin [`6c13acd`](https://github.com/ivx-dev/ivx-hvac-plugin/commit/6c13acd) | success, 6 of 6 |
| [diagnostics] | ivx-diagnostics-plugin [`1fb866b`](https://github.com/ivx-dev/ivx-diagnostics-plugin/commit/1fb866b) | success, 4 of 4 |
| [testing] | ivx-testing [`20f8852`](https://github.com/ivx-dev/ivx-testing/commit/20f8852) | success, 56 tests against a made-up panel |
| updater | meta-ivx-emu [`fe340e0`](https://github.com/ivx-dev/meta-ivx-emu/commit/fe340e0) | no run on GitHub. Run here, both all good: [`tests/ivx-update-modules/host.py`](https://github.com/ivx-dev/meta-ivx-emu/blob/fe340e0/tests/ivx-update-modules/host.py), 176 cases and 311 controls; [`tests/ivx-update/host.py`](https://github.com/ivx-dev/meta-ivx-emu/blob/fe340e0/tests/ivx-update/host.py), 35 cases and 80 controls |

**No run on GitHub exists** for ivx-phone-plugin, ivx-android-auto-plugin and meta-ivx-emu: these three have no workflow. What is said of their tests is
read in their source, reported by the maintainers, or run here.

[hmi]: https://github.com/ivx-dev/ivx-hmi/actions/runs/53267591394
[ivx-host]: https://github.com/ivx-dev/ivx/actions/runs/53268682714
[ivx-remote]: https://github.com/ivx-dev/ivx/actions/runs/53268816988
[car]: https://github.com/ivx-dev/nina-car/actions/runs/53272320999
[rules]: https://github.com/nina-ai-dev/nina-narratives/actions/runs/53262287855
[nav]: https://github.com/ivx-dev/ivx-nav-plugin/actions/runs/53267598279
[hvac]: https://github.com/ivx-dev/ivx-hvac-plugin/actions/runs/53267594349
[diagnostics]: https://github.com/ivx-dev/ivx-diagnostics-plugin/actions/runs/53267602220
[testing]: https://github.com/ivx-dev/ivx-testing/actions/runs/53256374241

## M4 (its half of G4): phone and vehicle

The row's exit gate: SW T3 and T7, CON-T01 to T04 and T07, the vehicle's no-write tests, EXP's call, gesture and failure cases on the bench. IVX-VAL §9 adds
VAL-IT07/09, VAL-IT11/25, VAL-IT16, VAL-IT12 to 14 and VAL-IT24, and VEH-T23 to T25 before M4.

| Criterion | Evidence | State |
|---|---|---|
| SW T3, a paired phone | none yet with a phone. The presenter has tests against stand-ins of BlueZ, oFono and obexd (ivx-phone-plugin `tests/service/phone_test`, `call_turn_test`, `names_test`); reported passing on 27 December with their controls | NOT_RUN |
| CON-T01, pair, cancel, reconnect, forget | none yet under this id. Pairing is built, only while parked ([`a70c352`](https://github.com/ivx-dev/ivx-phone-plugin/commit/a70c352)) | NOT_RUN |
| CON-T02, calls with contact access denied | none yet | NOT_RUN |
| CON-T03, media from the phone | none yet | NOT_RUN |
| CON-T04, contacts revoked during a sync | none yet | NOT_RUN |
| CON-T07, a ring during capture, a lost cable during a call | none yet | NOT_RUN |
| VAL-IT07, VAL-IT09: capture ends at a ring, two-way sound | part. AUD-T16, T17 and T18 **PASS, V1**, on a simulated microphone (`//audio:capture_test`, [hmi]). AUD-T19 (the call's route fails): no test names it. Integrated S03: NOT_RUN [ivx-host]. No call has been heard: no Bluetooth card, no echo measured | NOT_RUN |
| A call's mute and route in the car | part. `//audio:call_mute_test` passes [hmi]; the route on a real card (ivx-hmi [`16a2ce8`](https://github.com/ivx-dev/ivx-hmi/commit/16a2ce8)): none yet | NOT_RUN |
| VAL-IT11, VAL-IT25, permissions and the change of account | none yet. Integrated S07: NOT_RUN [ivx-host] | NOT_RUN |
| VAL-IT16, real dials: unplug, replug, bounce | part. The reader and the board's logic pass against a pseudo-terminal (`//dials/usb:reader_test`, `usb_test`, `tree_test`, `//dials/firmware:firmware_test`, `//tests/system-ui:dials_usb_ui_test`, [hmi]). No board was connected and the firmware was never compiled for one | NOT_RUN |
| SW T7, VAL-IT12 to 14, vehicle observation | part. S06 (an observation expires, nothing is written) **PASS, V1** [ivx-host]. `//vehicle/link:broker_test`, `readings_test`, `requests_test`, `conditions_test` pass [hmi], without these ids. The simulated car only | NOT_RUN |
| VEH-T23 to T25, before M4 | none yet; no test in the public repositories names them | NOT_RUN |
| The vehicle's no-write tests | none yet under an id. The rule itself has changed: see "Struck or changed" | NOT_RUN |
| VAL-IT24, the independent cluster | none yet; not in M6's forty either | NOT_RUN |
| EXP's call, gesture and failure cases on the bench | none yet on a bench. On a host EXP-T10, T12 to T16 and T33 to T35 **PASS, V1** (`//experience:lease_test`, `attention_test`, `choices_test`, `screen_lost_test`, [hmi]) | NOT_RUN on the bench |

## M5 (G5): Android Auto and packages

The row's exit gate: SW T4 and T6, each receiver by itself, both kinds of migration with power cuts, one owner of a restart. IVX-VAL §9 adds PLT-OTA-T03 to T07.

| Criterion | Evidence | State |
|---|---|---|
| CarPlay, CON-T05, VAL-IT17 | struck from this release by the owner | not in this release |
| SW T4, CON-T06, VAL-IT18: Android Auto with a real phone | reported: on 27 December a phone by cable on the laboratory's Pi 4 showed maps and played videos. It was not run as one of these cases and no record is public. The engine's patches of that day say what the bench showed ([`5006025`](https://github.com/ivx-dev/ivx-android-auto-plugin/commit/5006025), [`978f11f`](https://github.com/ivx-dev/ivx-android-auto-plugin/commit/978f11f)) | NOT_RUN |
| The screen's surface and a crash of the receiver | part. AA-T01 and CON-T08 are named by `//tests/catalog:projection_test`, which passes [hmi] with a stand-in | V1 only |
| AA-T02 to T05, HMI-T13, HMI-T14 | none yet as runs of these cases; `tests/service/manager_test` names what it covers, reported passing | NOT_RUN |
| Wireless Android Auto | none yet; the phone's connection is handed over ([`e24cf5f`](https://github.com/ivx-dev/ivx-phone-plugin/commit/e24cf5f)), the rest is not built | not built |
| Right to the receiver | none. The key of the published receivers is another company's; the owner allows it in the laboratory with his own phone and nowhere else ([IVX-PRJ §9](../design/IVX-PRJ/IVX_Smartphone_Projection_v0.1.md)) | **BLOCKED** for any product |
| SW T6, VAL-IT19, PLT-OTA-T05: a power cut in an update, reversible | part: run here, 21 of the updater's host cases cut the power while packages are laid, between them, in the commit, twice in a row, and with a new platform in the bundle. Each time the former software is there again, or the new one where it was already committed. In this test "power" is the end of every process; what a disk had not yet written is not lost, as it could be in a car. No power was cut on a board | NOT_RUN |
| VAL-IT20, PLT-OTA-T06: a power cut in an irreversible migration | none yet; no migration of that kind exists in a bundle | NOT_RUN |
| VAL-IT21, PLT-OTA-T03: unsigned, stale, wrong machine | part: run here, the updater refuses a plugin that is older than the car ever ran, is built for another machine or Qt, or is not signed by the fleet's keys. The bundle's own signature is checked by Mender's client: its test is meta-ivx-emu `tests/mender-verify`, not run here because it needs an image's packages. On an image: none yet | NOT_RUN |
| PLT-OTA-T04, T07 | none yet | NOT_RUN |
| PLT-OTA-T01, T02, T08 (per board, not G5's) | none yet | NOT_RUN |
| The update that a person starts ([IVX-PLT-UPD](../design/IVX-PLT/IVX_User_Triggered_Update_v0.1.md)) | reported: passed from end to end in the emulator on 27 December, through a ground station, after four faults were mended; that the platform is asked only when Nina was asked was not shown (meta-ivx-emu [`913c570`](https://github.com/ivx-dev/meta-ivx-emu/commit/913c570), [`48f7b60`](https://github.com/ivx-dev/meta-ivx-emu/commit/48f7b60), [`bf64722`](https://github.com/ivx-dev/meta-ivx-emu/commit/bf64722), [`4a318ec`](https://github.com/ivx-dev/meta-ivx-emu/commit/4a318ec)). Run here: its helper, 35 host cases and 80 controls, all good | V2i reported, host checked |
| One owner of a restart | part. PLT-COM-T01 and T04 **PASS, V1** [ivx-remote]. On a board: none yet | V1 only |
| Integrated S08, the platform's package journal | NOT_RUN, as the run itself says [ivx-host] | NOT_RUN |

## M6 (G6): the prototype decision

The gate by the owner's decision of 25 December is the forty cases of [`integration/m6-subset.md`](https://github.com/ivx-dev/ivx/blob/main/integration/m6-subset.md): SW T1 to T7
and 33 of VAL-IT; one of them, VAL-IT26, needs the Q6A and goes with the Q6A's own release. **None of them has passed as a whole.** The generated [matrix](https://github.com/ivx-dev/ivx/blob/main/integration/matrix.md) shows NOT_RUN for all but
VAL-IT34, which was run and is not a PASS. The table says what exists under each. "Ledger" is a row of ivx `integration/g1.md` or `g2.md`.

| Case | What exists below it | State |
|---|---|---|
| SW T1 platform | the Pi 4 starts and runs, [reported](boards/pi4.md); no filed inventory; nothing on the Q6A | NOT_RUN |
| SW T2 native, no Nina, no network | HMI-T02 (V1 and emulator), AUD-T27: ledger | NOT_RUN |
| SW T3 phone | see M4 | NOT_RUN |
| SW T4 Android Auto | see M5 | NOT_RUN |
| SW T5 assistant | EXP-T15, `//experience:choices_test` [hmi] | NOT_RUN |
| SW T6 package recovery | see M5 | NOT_RUN |
| SW T7 vehicle (the simulated feed) | S06 at V1 [ivx-host] | NOT_RUN |
| VAL-IT01 a dial while the page changes | S01 at V1 [ivx-host]; EXP-T02 to T07 at V1, HMI-T04 in the emulator: ledger | NOT_RUN |
| VAL-IT02 Nina dies | S02 at V1 [ivx-host]; HMI-T02: ledger | NOT_RUN |
| VAL-IT03 one choice by voice, touch, dial | EXP-T15 at V1 [hmi] | NOT_RUN |
| VAL-IT04 accepted and not done | S05 at V1 [ivx-host]; EXP-T18: ledger | NOT_RUN |
| VAL-IT05 a late sample | INF-T03 at the FM service on a host: ledger; no receiver here | NOT_RUN |
| VAL-IT06 a pause made by hand | AUD-T06, HMI-T12 at V1, `//audio:policy_test` [hmi]; HMI-T12 in the emulator: ledger | NOT_RUN |
| VAL-IT07 a ring during capture | AUD-T16, T18 at V1 [hmi] | NOT_RUN |
| VAL-IT08 the cable lost in a call | none yet | NOT_RUN |
| VAL-IT09 a call ends | AUD-T17 at V1 [hmi] | NOT_RUN |
| VAL-IT10 a web page asks for a privilege | SEC-T09a in the emulator, reported | NOT_RUN |
| VAL-IT11 another account | none yet | NOT_RUN |
| VAL-IT12 the vehicle's speed is lost | `//vehicle/link:readings_test` [hmi], without an id | NOT_RUN |
| VAL-IT13 who may set the climate | S06 at V1; `hvac_test` with a real Databroker and a simulated car [hvac], without an id. INF-T13: none yet | NOT_RUN |
| VAL-IT14 the gateway comes back | `//vehicle/link:broker_test` [hmi], without an id | NOT_RUN |
| VAL-IT15 the screen, L8, Nina die in turn | EXP-T33 at V1 [hmi]; EXP-T32: ledger | NOT_RUN |
| VAL-IT16 dials unplugged | see M4 | NOT_RUN |
| VAL-IT18 Android Auto loses its picture | see M5 | NOT_RUN |
| VAL-IT19 to 21 power cuts, signatures | see M5 | NOT_RUN |
| VAL-IT22 the sound system restarts | AUD-T24, T25 in the emulator: ledger | NOT_RUN |
| VAL-IT23 FM and media alone | none yet; no receiver is decided for the Pi 4 | NOT_RUN |
| VAL-IT25 access taken away in a transfer | none yet | NOT_RUN |
| VAL-IT26 the Q6A starts | not for M6: its board is the Pi 4, and this case goes with the Q6A's own release. A kernel and a card image were built, reported; the board is not here | not M6's |
| VAL-IT27 equal claims | EXP-T34 at V1, `//experience:attention_test` [hmi] | NOT_RUN |
| VAL-IT28 wrong peer, wrong schema | the contract profile's checks in [ivx-host]; no run of the case | NOT_RUN |
| VAL-IT29 test keys in an image | none yet | NOT_RUN |
| VAL-IT30 personal data in diagnostics | none yet | NOT_RUN |
| VAL-IT31 two turns after Nina is lost | S02 at V1 [ivx-host] | NOT_RUN |
| VAL-IT32 an answer is lost | none yet | NOT_RUN |
| VAL-IT33 navigation without a network | **PASS, V1** of INF-T08, INF-T09 and this case by name, in `//tests/service:navigation_test` of ivx-nav-plugin [nav], with its own stand-ins for map and search. V3 and V4: none yet. The matrix does not have this run yet | NOT_RUN above V1 |
| VAL-IT34 settings and notices | run on a host, not a PASS: ledger. INF-T15: `//tests/notices:notices_test` [hmi] | RUN |
| VAL-IT35 a gesture while Nina is lost | EXP-T12 at V1 [hmi]; EXP-T01 at V1 and in the emulator: ledger | NOT_RUN |

What else the gate asks:

| Criterion | Evidence | State |
|---|---|---|
| G0 to G5 | M0, M1 and M3 are closed by the owner ([baselines](../baselines/)), with open rows carried; M2 has no closing page. G2 (both boards) has no report that passes. G4's M4 half and G5: above | open |
| A report for each board | [Pi 4](boards/pi4.md), [Q6A](boards/q6a.md), [emulator](boards/emulator.md): they say what is not measured, they are not acceptance reports | part |
| No P0 defect, no P1 that is not accepted | [`integration/defects.md`](https://github.com/ivx-dev/ivx/blob/main/integration/defects.md) lists no P0 and three open P1 (D1, D3, D12). It was last changed on 27 December, so it is not today's count | open |
| A signed release candidate, reproducible | none yet. Packages are signed by a fleet's key as they are made; no candidate is frozen and none was built twice and compared | none yet |
| Privacy and security reviewed | the model is written ([IVX-SEC](../design/IVX-SEC/)) and its review is open. SEC-T01 to T35: none has a filed run; SEC-T09a is reported. The guest's and the car's security tests were moved here by the owner on 26 December | none yet |
| Latency | none yet against an approved figure | none yet |
| Acoustics (AUD-T10, T11, T35) | none yet; the direction of a voice and the echo in a call are not measured | none yet |
| Human factors | none yet | none yet |
| Licences | open for the Q6A's firmware and for Android Auto's credential | open |

### The test levels of IVX-VAL-002

[IVX-VAL-002 v0.2](../design/IVX-VAL/IVX_Test_Pyramid_and_Deployment_v0.2.md) asks a release campaign for levels 0 to 5 on one frozen set of commits. No such campaign has been run. What there is:

| Level | Evidence | State |
|---|---|---|
| 0, unit | the runs above. Not in all repositories: three have no workflow | part |
| 1, rules (`carbench`) | [rules]: every scene and trace passed, in parallel jobs | PASS at `2d0593e` and `1705073` |
| 2, whole Nina by text | reported, 31 December, on the local model: of 68 missions 50 green, 10 unsteady, 8 red. Five missions of the dashboard's moments do not count until they are rerun | reported |
| 3, scripted screen | reported, 1 to 2 January: 30 of 30 with the network, 32 of 32 without | reported |
| 4, agent tester | reported, 1 to 2 January: 12 of 13; the red one passed three times alone afterwards | reported |
| 5, unit in hand | none yet with the test card | NOT_RUN |

The reports of levels 2 to 4 are not public. The missions and the runner are ([ivx-testing `sitl/`](https://github.com/ivx-dev/ivx-testing/tree/main/sitl)).

## Struck or changed since the gates were written

The gates' own text was not changed by this page. Where it asks for more than the owner now does, he decides which holds.

| What | Decision |
|---|---|
| CarPlay | not in this release (2 January 2027; on 25 December: "only android auto") |
| Android Auto | the laboratory only, the owner's phone, his key on the unit, in no image (27 December) |
| "Read-only vehicle" | a plugin that owns a branch of the vehicle's signals also sets it (25 December, [IVX-VEH-002](../design/IVX-VEH/)); the vehicle's gateway allows or refuses. So "no write at all" is no longer what the tests should show, but "no write outside the plugin's branch, none without its token" |
| A real vehicle | no vehicle evidence for M6 (25 December) |
| M6's board | the Raspberry Pi 4 (25 December). IVX-VAL §9 and roadmap §7.2 still name a Q6A candidate |
| Security tests in the guest and the car | moved to M6 (26 December) |
| Test campaigns of M4 and M5 | moved to M6 (27 December); the queue is [`baselines/M6-queue.md`](../baselines/M6-queue.md) |
