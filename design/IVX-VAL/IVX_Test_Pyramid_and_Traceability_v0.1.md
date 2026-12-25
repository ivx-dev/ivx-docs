# IVX-VAL-002 — Test Pyramid and Traceability, as found

| | |
|---|---|
| Document | IVX-VAL-002 v0.1 |
| Date | 25 December 2026 |
| Status | A statement of fact with proposals. It decides nothing: what a gate demands is in [IVX-IMP §5 and §7.2](../IVX-IMP/IVX_Implementation_Roadmap_v0.2.md) and [IVX-VAL §9](IVX_Integration_and_Validation_Strategy_v0.2.md#9-milestone-release-and-qualification-gates), and changing it is the owner's. |
| For | M6, the product prototype decision: what it will need on testing and traceability, and how far today's state is from it |

## 1. Purpose and how to read it

The roadmap's [§7](../IVX-IMP/IVX_Implementation_Roadmap_v0.2.md#7-test-pyramid-and-traceability-strategy) says what the
test pyramid and the trace from a requirement to its evidence should be, and §7.1 names eight golden scenarios. This
document says what exists on 25 December 2026, counted from records, and sets it beside what M6 asks.

**Rules of this document.** A number comes with where it was read. **PASS** is written only for a run that is recorded:
a hosted CI run with its number, or a file in a ledger's evidence folder. What an agent reported and nobody filed is
called "reported". What could not be seen in a record is **not established**. Nothing was built or run for this
document: it reads the repositories, the hosted runs' logs and the ledgers.

**What was read** (`main` of each, 25 December 2026):

| Repository | Commit | Latest hosted run read |
|---|---|---|
| ivx | `6a58508` (the last completed run read is on `e503ad7`) | "IVX host" 51793877155, success; "IVX remote" 51793339272 on `0b263f9`, success |
| ivx-hmi | `4f906d4` | "IVX host" 51793934618, success; "Generated files" 51793933800; "Nina takes the plugins" 51793933935; nightly fuzz 51761242730; Nina's Qt window 51780608473 on `f79489f` |
| nina-car | `c3deec8` | "ci" 51789850506, success |
| ivx-docs | `b14aacf` | "Validation register" 51795215092, success |
| meta-ivx | `022f2c2` | "IVX host" 51794262580, success |
| ivx-device, ivx-toolchain | `574ab13`, `f205c6f` | "IVX host" 51743427335 and 51743434468, success |
| meta-ivx-emu | `5afd3d8` | no workflow in the repository |

The ledgers are in `ivx/integration/`: `g0.md` (M0), `g1.md` (M1), `g2.md` (M2), `g3.md` (M3), with `evidence/`. The
four plugin repositories that are private (ivx-hvac-plugin, ivx-nav-plugin, ivx-manual-plugin,
ivx-diagnostics-plugin) were not read for this document: their tests are **not established** here.

## 2. The pyramid as found

```
                       vehicle, phone, OTA lab, human factors (V5–V8)     0 recorded runs
                     boards: Pi 4 and Q6A (V3, V4)                        0 recorded runs
                 agent counts and rehearsals in a guest                   by hand, cited by the ledgers
              the image in the emulator (V2i): rig cases E01–E14          14 cases, 11 with a run on the last image
          integrated host path: native stack, remote pair (V1)            8 Bazel tests, 4 of 8 scenarios, 5 remote checks
      deterministic host model and replays (V1)                           332 host tests, 8 legacy traces
  unit and component tests (V1, V2 for the views)                         94 targets (ivx-hmi), 273 tests (nina-car)
static and source checks (V0)                                             register, locks, generated files, audit
```

| Tier in practice | What exists, and how it was counted | Runs when | Latest recorded result |
|---|---|---|---|
| Static and source (V0) | ivx-docs `validation/check_register.py`; ivx host stages `workspace` (source locks, 65 tests), `addresses`, `register`; ivx-hmi "Generated files"; the SOME/IP and ara::com audit (PLT-COM-T05); nina-car's check that every skipped test is on a named list | every push, except the audit (see the remote row) | register: "15 families, 260 owner cases, 35 integration cases and 138 references", run 51795215092; `workspace` "Ran 65 tests … OK", run 51793877155 |
| Unit and component, ivx-hmi | 94 Bazel test targets in the hosted run's log (49 under `//tests`, 14 `//experience`, 7 `//plugins`, 6 `//vehicle`, 5 `//audio`, 10 in the plugins' own modules, 3 others). The BUILD files name 72 test rules (41 `cc_test`, 26 `sh_test`, 4 `py_test`, 1 macro); the rest come from macros and the plugins' modules | every push (unchanged inputs are served from the cache); a nightly run of everything anew is scheduled | "Executed 41 out of 94 tests: 94 tests pass", run 51793934618 on `4f906d4`. **No scheduled (nightly) run is on record** |
| Unit and component, nina-car | 283 `func Test…` in 68 `_test.go` files; the hosted run reports 273 tests (317 with subtests) in 13 packages | every push | "PASSED 273 tests (317 with their subtests), in 13 packages", "FAILED 0", run 51789850506 on `c3deec8` |
| Unit, Nina's Qt window (ivx-hmi `nina-qt`) | 8 CTest tests | on a push that touches it | "100% tests passed, 0 tests failed out of 8", run 51780608473 |
| Deterministic host model (V1), ivx `scripts/ci host` | Python `unittest` counts printed by the run: 65 workspace, 193 of the emulator rig's own host tests, 13 invariants, 8 FM, 5 meta-ivx, 17 protocol v0.1, 31 protocol v0.2: 332. The eight legacy traces replayed and checked against six invariants | every push | all "OK"; eight replays `"tier": "V1", "result": "PASS"`; run 51793877155 on `e503ad7` |
| Integrated host path (V1), ivx `scripts/ci sitl` | 8 Bazel tests (`//sitl:contract_lock_test`, `oracle_test`, `source_lock_test`, `//sitl/native:gate_m1_test`, `scenario_test`, `stack_test`, and ivx-hmi's attention `policy_test` and `fuzz_test`) and the integrated scenarios | every push | "Executed 8 out of 8 tests: 8 tests pass"; S01, S02, S05, S06 PASS; S03, S04, S07, S08 NOT_RUN; the same run |
| Remote pair over TIPC, gRPC, audit, PER (ivx "IVX remote") | 5 checks named by id: PLT-COM-T01, T02, T04, T05, T07 | nightly (01:23 UTC) and by hand since 24 December; before that on every push | T01 32 of 32, T02 9 of 9, T04 15 of 15, T05 PASS, T07 23 of 23: run 51793339272 on `0b263f9`. **No scheduled run is on record yet** |
| Fuzz and negative | ivx-hmi `experience/attention/fuzz-sanitizers.sh` | nightly (02:23 UTC) | success, scheduled run 51761242730 of 25 December |
| The image in the emulator (V2i), ivx `integration/emu` | 14 case files E01 to E14 (E04 is the board's) | by hand (`scripts/ci emu --cases …`), three boots a case; **no hosted run** | on image `…20261225112949`: E01, E02, E03, E05, E06, E08, E09, E10, E11, E12, E13 PASS, 3 of 3 boots each; E07 NOT_RUN (its program is not among the rig's artifacts); E14 (a played drive) no record; `evidence/m1-m2-20261225/image-112949-ivx-image.txt`, `evidence/m1-m2-20261224/image-112949.txt` |
| Agent counts and rehearsals in a guest | Questions asked of Nina and judged, the first word after her voice, a change from outside (HMI-T25) | by hand | the ledgers `g1.md` to `g3.md` cite them from subject files (for example 45 of 45 questions, HMI-T25 3 of 3 on the image). They are **not files of a repository**, apart from what a ledger's evidence folder holds; not re-read for this document |
| Boards (V3 Pi 4, V4 Q6A) | E04 and the board halves of E01, E02, E05, E06, E08, E09 | — | **no recorded run**; `validation/README.md` says the directory holds no completed board, phone or receiver run |
| Phone and receiver (V5), vehicle (V6), OTA and fault lab (V7), human factors (V8) | no test in code | — | **none** |

**As written against as found** (roadmap §7's table):

| Tier as written | As found |
|---|---|
| Unit (every push) | Exists and runs on every push in ivx-hmi and nina-car. Of the examples named: the EXP reducer, attention ordering and AUD focus leases have tests with ids; a VEH freshness mapper and a CON session state have no test naming a VEH or CON id |
| Component contract (every push) | Exists: the v0.2 contract profile's oracle (31 tests) and the service tests (denial, confirmed against unconfirmed, audio capture on a simulated microphone). "Vehicle zero-dispatch" is asserted in the integrated S06 only (`"writes":0`) |
| Deterministic integration (every push or periodic) | Exists for EXP-T02 to T07, T10, T12 to T18, T32 to T35 and HMI-T02 to T04. EXP-T11, T21 to T23 and HMI-T05 to T09, T15 to T17 have no test naming them; no AI-Tnn id is named anywhere |
| Property, fuzz, negative (periodic) | One fuzz target (attention policy), nightly, and planted-fault checks (§6). The listed cases (USB event order, session collision, expired authorization, web bridge injection, lost acknowledgement) are **not established** as tests |
| Desktop HMI (every push or periodic) | ivx-hmi's view tests run in the push run; a 1280×400 render comparison in CI is **not established**. In practice the picture is judged on the image in the emulator |
| Platform qualification (nightly or lab) | **Nothing recorded** on a board. PLT-T01 to T09 and SW T1, T2 are named by no test and no record. The image is exercised in the emulator instead (V2i), a tier the table does not have |
| Phone and receiver (licensed lab) | None. CON-T01 to T10: zero in code, zero records. Planned in the M4 and M5 plans |
| Vehicle read-only (simulator and bench) | Simulator only: the gateway's stand-in and KUKSA in the image (E09, E14). VEH-T01 to T25: zero in code; VEH-T23 to T25 are named in the M0 audit as owed |
| OTA recovery (isolated lab) | None under an id. PLT-OTA-T01 to T08 and SW T6: zero in code, zero records. Update trials in a guest are **reported**, not filed |
| End-to-end release | None. SW T1 to T7: zero in code, zero records |

Two things the written pyramid does not say and practice shows: the widest tested tier after the units is **the image
in the emulator**, and it runs **only by hand**; and the test record that §7 describes (design id, commits, image
hash, tier, stimulus, result, reviewer in one record) exists as a hand-written ledger row plus a text file, not as a
record a tool can read.

## 3. The tiers, and what each may and may not prove

From [IVX-VAL §3](IVX_Integration_and_Validation_Strategy_v0.2.md#3-verification-environments-and-runner-model), with
today's use:

| Tier | May prove | May not prove | Used today |
|---|---|---|---|
| V0 static, source | ids, links, schemas, a reproducible source inventory | anything at run time | yes, every push |
| V1 deterministic host model | reducers, decisions, ordering, stale rejection, zero fake writes | real audio, USB, a vendor's receiver | yes, every push; the bulk of all PASS rows |
| V2 desktop integration | presentation, card lifecycle, layout at desktop tier | the Q6A's GPU or web view sandbox, distraction, RF | partly (view tests); no render record |
| V2i the image in the emulator | what the unit's software does as built: units, services, plugins, shell and agent together | panel, touch, RF, acoustics, a real receiver or phone, timing on the unit's processor | yes, by hand: the rig and the agents' counts |
| V3 Pi 4 bench | boot, display, audio path, physical input on the development board | Q6A parity | no recorded run |
| V4 Q6A bench | the product target's graphics, USB, voice, SDR, power, latency | certified projection, vehicle actuation | no recorded run |
| V5 phone and receiver lab | HFP routing, Android Auto on an approved receiver | a vendor's approval from a simulator | none |
| V6 read-only vehicle | the real signal path and freshness, zero writes, cluster continuity | any actuation | none (the owner, 24 December: a lab rig with FlexRay comes first, not a vehicle) |
| V7 OTA and fault lab | package verify, quiesce, recover, power cuts | general bootloader recovery unless tested | none under an id |
| V8 human factors, privacy | readability, distraction, consent within a study | certification | none |

A pass at one tier is never read as a pass at another: every PASS in §4 is at V1 or V2i.

## 4. The traceability chain

**As it works today:**

```
rule or requirement in a design (ivx-docs)
   → test id in that design's register (EXP-Tnn, AUD-Tnn, …; VAL-ITnn across systems)
      → a test in code that prints or carries the id (a Bazel target, a Go test, a rig case's check line)
         → a recorded run: a hosted run's log, or a text file in ivx/integration/evidence/
            → a row in the milestone's ledger (g0.md … g3.md) with PASS, NOT_RUN or BLOCKED
               → the gate's disposition (VAL §9): one exists, baselines/M0.md
```

**What a tool checks.** Only the first two links. The "Validation register" workflow runs
`validation/check_register.py` on every push to ivx-docs that touches the designs. It verifies that the README's
baseline table names one current document for each of 15 families; that each register is a complete, ordered,
unduplicated series (AI 28, API 10, AUD 36, CON 10, EXP 46, HMI 31, INF 15, PLT 9, SEC 28, VEH 25, SW T1 to T7,
PLT-COM-T 7, PLT-OTA-T 8, VAL-IT 35, and the principles SEC-P 16, VAL-P 12); that every owner case a VAL-IT row
references exists (138 references); and that the eight OTA cases carry the same decision, owner and tier in IVX-IMP
and IVX-VAL. **It does not check** that an id has a test, that a test names an id that exists, that a ledger row
names a test or a run that exists, or that a run passed. Those three links are kept by hand.

**The numbers.** Method: the 302 ids of the fifteen families were searched (with their written ranges expanded, and
the `EXP_T15` form used in Go names) in every non-Markdown file of ivx, ivx-hmi, nina-car, meta-ivx, meta-ivx-emu,
ivx-device and ivx-toolchain outside the evidence folders ("named in code"), and in the ledgers, `m0-audit.md`,
`g0-history.md`, the evidence folders and `baselines/M0.md` ("named in a ledger or evidence file"). "With a recorded
PASS" is a ledger row that names the id with PASS, or an evidence line "PASS <id>". The search is textual: a test
that covers a case without naming its id is not counted, and that is the point of the measure.

| Family | Defined in | Defined | Named in code | Named in a ledger or evidence file | With a recorded PASS | Neither in code nor in a record |
|---|---|---:|---:|---:|---:|---:|
| AI-Tnn | IVX-AI | 28 | 0 | 0 | 0 | 28 |
| API-Tnn | IVX-API | 10 | 1 | 0 | 0 | 9 |
| AUD-Tnn | IVX-AUD | 36 | 23 | 29 | 16 | 7 |
| CON-Tnn | IVX-CON | 10 | 0 | 0 | 0 | 10 |
| EXP-Tnn | IVX-EXP | 46 | 22 | 20 | 19 | 24 |
| HMI-Tnn | IVX-HMI | 31 | 6 | 6 | 6 | 25 |
| INF-Tnn | IVX-INF | 15 | 10 | 9 | 5 | 5 |
| PLT-Tnn | IVX-PLT | 9 | 0 | 0 | 0 | 9 |
| SEC-Tnn | IVX-SEC | 28 | 2 | 0 | 0 | 26 |
| VEH-Tnn | IVX-VEH | 25 | 0 | 3 | 0 | 22 |
| PLT-COM-Tnn | IVX-PLT (communication) | 7 | 7 | 7 | 7 | 0 |
| PLT-OTA-Tnn | IVX-PLT (image and OTA) | 8 | 0 | 0 | 0 | 8 |
| VAL-ITnn | IVX-VAL | 35 | 4 | 4 | 1 | 29 |
| SW T1–T7 | IVX-SW §10 | 7 | 0 | 0 | 0 | 7 |
| M0-ACnn | IVX-IMP §5.0 | 7 | 4 | 7 | 7 | 0 |
| **All** | | **302** | **79** | **85** | **61** | **209** |

So: **302 defined, 79 named in code, 61 with a recorded PASS, 209 with neither a test nor a record.** Of the 79, 77 are named in a test source or a BUILD file and two only in product source (one PLT-COM and one M0-AC id). The 61 include EXP-T33, whose row reads "not applicable as written; L8's half PASS at the unit": 60 without it. Every recorded
PASS is at the host tiers (V1) or on the image in the emulator (V2i); the ledgers say so row by row ("at the service
alone", "on the rig"). Seven families have no recorded PASS at all: AI, API, CON, PLT, PLT-OTA, SEC, VEH, and the
seven software stack acceptance tests SW T1 to T7 that M6's gate names first.

**The ids, by family:**

| Family | Ids with neither a test nor a record | Named in code, no recorded PASS | In a record, not PASS |
|---|---|---|---|
| AI | AI-T01–28 | — | — |
| API | API-T01–06, API-T08–10 | API-T07 | — |
| AUD | AUD-T28–31, AUD-T34–36 | AUD-T16–18, AUD-T20–23 | AUD-T08–11, AUD-T16–23, AUD-T32 |
| CON | CON-T01–10 | — | — |
| EXP | EXP-T08, EXP-T09, EXP-T11, EXP-T20–28, EXP-T31, EXP-T36–46 | EXP-T19, EXP-T29, EXP-T30 | EXP-T19 |
| HMI | HMI-T01, HMI-T05–09, HMI-T11, HMI-T13–24, HMI-T26–31 | — | — |
| INF | INF-T05, INF-T06, INF-T10–12 | INF-T01–04, INF-T07 | INF-T02–04, INF-T07 |
| PLT | PLT-T01–09 | — | — |
| SEC | SEC-T01, SEC-T03, SEC-T04, SEC-T06–28 | SEC-T02, SEC-T05 | — |
| VEH | VEH-T01–22 | — | VEH-T23–25 |
| PLT-COM | — | — | — |
| PLT-OTA | PLT-OTA-T01–08 | — | — |
| VAL-IT | VAL-IT02, VAL-IT03, VAL-IT05–30, VAL-IT32 | VAL-IT31, VAL-IT34, VAL-IT35 | VAL-IT01, VAL-IT04, VAL-IT34 |
| SW | SW T1–7 | — | — |
| M0-AC | — | — | — |

Notes on the list. AUD-T16 to T18 and T20 to T23 (capture) have tests on a simulated microphone that pass in the push
run, and their ledger row is NOT_RUN because no capture in the car is shown. EXP-T29 and T30 (vehicle stale) are
named in the integrated S06 but have no ledger row of their own. EXP-T33 is recorded as not applicable as written
(roadmap §5, 25 December). VAL-IT34 is "RUN, not PASS". The M0 criteria are complete because M0 was closed on them.

## 5. The golden scenarios

Definitions: `ivx/integration/scenarios/m0.json` (the ordered inputs) and `ivx/integration/expected/m0.json` (the
expected trace), eight entries. The integrated cases are in `ivx/sitl/native` (`scenario_test`). Digests recorded for
the M0 candidate `8ae66c8` by two clean clones (`evidence/8ae66c8/A.json`, `B.json`): legacy traces `b0dc1b37…`,
native trace `7e522eda…`, native scenarios `50e21543…`. The last two are printed by today's hosted run as well; the
legacy digest is printed by no hosted log.

| Trace | What it is | Legacy host suite (V1, every push) | Integrated host path (every push) | On the image (rig) | Owed |
|---|---|---|---|---|---|
| S01 input switching | a detent is not retargeted to zoom before the gesture's boundary and the acknowledged binding | `01-held-gesture` PASS | PASS (2 tunes, then 1 zoom) | — | on the image's L8 |
| S02 Nina fails | her grant goes with her; a fresh native operation works | `02-nina-loss` PASS | PASS | E11 shows native use with her stopped (not this trace) | her core killed in a guest |
| S03 a call preempts capture | both assistants fenced at the first ring; no call capture before release | `03-call` PASS (model) | NOT_RUN | — | M4 |
| S04 manual pause | no unsolicited resume after an interruption | `04-manual-pause` PASS (model) | NOT_RUN, owed by nobody | E12 (a real player, the audio service), 3 of 3 boots: counted as S04's integrated run by ivx-controller's ruling of 25 December | — |
| S05 denial against confirmation | no false CONFIRMED; the current manual revision wins | `05-ack-only` PASS | PASS (messages provisional) | — | final messages |
| S06 vehicle stale | unavailable is not "parked"; zero writes | `06-stale-vehicle` PASS | PASS (`"writes":0`, messages provisional) | E09 restarts the Databroker (not this trace) | the real mapper (VEH-T23 to T25) before M4 |
| S07 profile change | every privilege and frame of the old profile refused | `07-profile` PASS (a queued event) | NOT_RUN | — | M4 |
| S08 package recover | an interrupted activation or migration restores or isolates | `08-service-restart` PASS: **a service restart with a queued event, not a package recovery** | NOT_RUN | — | M5 (the Theia package journal) |

All eight legacy replays: `"tier": "V1", "result": "PASS"` in run 51793877155; the invariants stage exercises six
invariants on S01, S02 and S05 and reports "no operation" for S03, S04 and S06. The integrated line of the same run:
`{"result":"PASS","scope":"integrated-host","run":"S01 S02 S05 S06"}`.

Three findings. (1) Four of eight golden traces have an integrated run; one more is counted on the image by a ruling.
(2) The legacy eighth trace does not test what §7.1 names S08. (3) §7.1 asks for seeded permutations of the event
order to be recorded: a recorded seeded run is **not established**.

**What the product has gained that no golden trace covers** (candidates, not decided):

| Candidate | What it would assert | What exists today |
|---|---|---|
| G09 a plugin's life | installed, shown as a card, expanded, removed: Home and the other plugins unharmed; a refused action leaves no state | the plugin tool's and IVI Core's tests on the host; E10 for the web radio; no trace across install to removal |
| G10 the view follows the layout | simple view at a third, full view from two thirds, for every plugin | not established as a test |
| G11 a deed of Nina's | a spoken request becomes one tool call of one plugin, confirmed by the service, or refused and said so | the agents' counts in a guest, by hand; "Nina takes the plugins" on a push (rules, not a run in the image) |
| G12 the first word | the microphone's first word after her voice is heard | a count by hand in a guest, reported in a subject and in no ledger; no rig case |
| G13 a ring and the dial | a ring mutes Nina; a press of the dial accepts the call | the rules are being written into IVX-EXP; no test |
| G14 an update | a signed package set installs, an interrupted one recovers, an unsigned one is refused | none under PLT-OTA ids; this is what S08 was to be |
| G15 a played drive | a recorded drive through the gateway's stand-in: position, a tunnel, a lost receiver; navigation and the cards follow, nothing is written to the car | the rig's E14, no recorded run yet |
| G16 a door opened while driving | the alert, its rank against a call and navigation | not established |

## 6. Planted faults

A planted fault reverts one rule and expects the named test to fail. Found:

| Suite | Where | Count on record | Hosted or local |
|---|---|---|---|
| Contract profile v0.2 oracle | ivx-docs `architecture/interfaces/v0.2/mutate.py`, run by `check.sh` | "26 of 26 mutations killed", "14 of 14 v0.1 defects reproduced" | **hosted, every push** of ivx (run 51793877155) |
| PLT-COM-T02 judge self-test | ivx `sitl/grpc` | "5 of 5 broken traces caught" | hosted, in "IVX remote" (run 51793339272) |
| PLT-COM-T04 judge self-test | ivx `sitl/remote` | 6 cases, 0 failed | hosted, in "IVX remote" |
| PLT-COM-T07 negative | an in-memory store in place of the kept one | red as expected (`evidence/8ae66c8/hosted/t07-mutant-mem.json`) | hosted at the M0 candidate |
| Native stack and M1 gate | ivx `sitl/native/mutate.py` | 37 of 37 (`g0.md`); "EXP: 9 of 9 killed" (`evidence/m1-m2-20261225/ivx.txt`) | **local only** ("not by CI" in its header) |
| Kept configuration | ivx `config/mutate.py` | 11 of 11 (`evidence/m1-m2-20261224/t07.txt`) | local only |
| ivx-hmi: audio policy, audio service, IVI Core, plugin tool, node plugins, weather, web radio (view and service), news | nine `mutate.py` files | **not established**: no count in a ledger or a hosted log | local only, each header says "by hand, not by CI" |
| nina-car: a planted wrong pick for EXP-T15 | `T15_PLANTED` | under the rule 0 of 45 wrong; with the fault planted 15 of 45, and the run fails (`g1.md`, the EXP-T15 row) | by hand; the push run skips it and names the skip |

So two planted-fault checks run hosted on a push or nightly; eleven scripts run only when somebody remembers.
CI is merge consistency in about five minutes (the owner, 24 December), so these belong to the nightly run or to
"by hand before a gate" with the result filed.

## 7. What M6 needs on testing

The M6 row: "Full SW T1–T7 and subsystem acceptance matrix, per-board reports, zero P0 architectural defects, signed
reproducible release candidate". VAL-G6: "G0–G5 evidence on applicable builds, pinned signed artifacts, reviewed
privacy/security, latency, acoustics and human factors, no unresolved P0 or unaccepted P1 blocker".

| # | M6 asks | Today, from records | State |
|---|---|---|---|
| 1 | SW T1 to T7, in full | no test and no record names any of the seven. Parts are shown under other ids (T2 native: E11 and EXP-T01; T5 assistant: M3's rows) but never filed as SW Tn | **open** |
| 2 | A subsystem acceptance matrix | no such file. The material is §4's table: 61 of 302 ids with a recorded PASS, all at V1 or V2i; seven families at zero | **open** |
| 3 | Per-board reports (Pi 4, Q6A) | none. VAL §6.3 defines the bundle; P1 and P2 have no ledger | **open**, needs the boards on the rig |
| 4 | Zero P0 architectural defects | **no defect list exists** in a repository. A class is defined once (VAL §7.2: failing to authenticate service calls, protect capture, prohibit a live vehicle write or reject an untrusted update is P0); the roadmap's risks IMP-R01 to R04 are marked P0 but are risks, not defects. "Zero" cannot be shown without the list | **open** |
| 5 | A signed release candidate | the M0 candidate is a tag `M0` on one commit per repository; the tag on ivx is annotated and **unsigned**. A signed image or package: not established | **open** |
| 6 | A reproducible release candidate | at M0 "reproducible" was shown to mean: two clean clones of the candidate ran all six `scripts/ci` modes with exit 0 and gave equal dependency commits and equal digests (contract model, descriptors, module lock, source lock, native executable, the traces), on one machine by one user. It was **not** shown for an image: a second build of the image compared with the first is not on record | **partly** (sources and host), image open |
| 7 | G0 to G5 evidence | G0: disposition filed (`baselines/M0.md`), M0 closed by the owner on 25 December 2026. G1: ledger `g1.md`, the gate items pass on the host tiers, no disposition. M2 and M3: ledgers `g2.md` (not reached), `g3.md` (reached by the owner's word); no disposition. G2 (boards), G4's phone and vehicle half, G5: nothing | **one of six** dispositions |
| 8 | Reviewed privacy and security | SEC-T: 2 of 28 named in code, none with a recorded PASS; no review record | **open** |
| 9 | Latency, acoustics, human factors | no measurement on record (V4, V8) | **open** |
| 10 | Licensing evidence | not read for this document: **not established** | open |
| 11 | Phone, Android Auto, vehicle read-only | plans exist (the M4 and M5 documents); CON, VEH: zero tests | **open** |
| 12 | Updates: PLT-OTA-T01 to T08 | zero in code, zero records | **open** |

**The gaps, in order of what blocks M6's decision most:**

1. **No evidence above the emulator.** Every PASS is V1 or V2i. Boards, phone, vehicle, OTA lab and human factors have no run. M6's gate is a Q6A candidate.
2. **209 of 302 ids have neither a test nor a record**, and the seven tests the M6 row names first (SW T1 to T7) are among them.
3. **The chain is kept by hand from the test id onward.** No tool ties a ledger row to a test and a run; the rig and the agents' counts have no hosted or filed-by-rule record; two nightly suites have no scheduled run on record.
4. **No defect list and no gate dispositions after G0**, so "zero P0" and "G0–G5 evidence" have nothing to be read from.
5. **The golden set stopped at M0**: four of eight integrated, one eighth trace that tests something else, and nothing for plugins, Nina's deeds, the microphone, updates or a drive.
6. **Signed and reproducible** is shown for sources at M0 only, unsigned.

## 8. Recommendations

Proposals for ivx-controller to order or drop. Each is small and has one owner.

| # | Proposal | Owner (proposed) | Closes |
|---|---|---|---|
| R1 | A trace check in ivx, on a push: every id a ledger names exists in a design's register, and every ledger row marked PASS names a test target or an evidence file that exists. Prints the table of §4. Seconds, no build | ivx | gap 3 |
| R2 | Evidence files named by run and carrying a header a tool reads: ids, commits of each repository, image name, tier, date, who ran it. The rig already writes most of it | ivx, ivx-image | gap 3, §7's record |
| R3 | The nightly runs' results filed: one line a night in a file of the ivx repository (run number, counts), and a red night reported to ivx-controller. Confirm that the two scheduled workflows fire | ivx, ivx-hmi | gap 3 |
| R4 | The planted-fault scripts in the nightly run, their counts in the log | ivx, ivx-hmi | §6 |
| R5 | The agents' counts in a guest filed in the evidence folder at the time, not only in a subject | whoever runs them | gap 3 |
| R6 | SW T1 to T7 as rows of a ledger of their own (`g6.md`), each pointing at the ids and runs that already show part of it, the rest NOT_RUN | ivx-controller | gaps 2, item 1 |
| R7 | The acceptance matrix generated by R1's tool: one row an id, one column a tier, the cell a run or NOT_RUN | ivx | item 2 |
| R8 | A defect list in the ivx repository (`integration/defects.md`): id, class P0 to P2 by VAL §7.2, where found, state. Start it with what the ledgers call "missing" | ivx-controller | gap 4 |
| R9 | New golden traces G09 to G16 of §5, first those the image already shows (G09, G11, G15), written as rig cases with an expected trace; S08 given its real meaning or renamed | ivx, ivx-plugin, theia | gap 5 |
| R10 | A second build of the image from the same commits compared with the first (package list and hashes), filed | ivx-image | item 6 |
| R11 | A disposition file for each gate as it is reached, in `baselines/`, as M0 has | ivx-controller | gap 4 |

**The owner's decisions (25 December 2026, his words to ivx-controller in quotation marks):**

| # | Question | Decided |
|---|---|---|
| 1 | Boards | "rpi4": M6's board evidence is taken on the Raspberry Pi 4. No report of another board is asked for M6 |
| 2 | Vehicle evidence | "skip it": M6 asks no vehicle evidence, neither a rig with FlexRay nor a read-only vehicle |
| 3 | What M6's decision rests on | "named subset", and then: "the 40 integration-level cases as the gate". The gate is SW T1 to T7 and the 33 integration cases VAL-IT (all but VAL-IT17, CarPlay, and VAL-IT24, a cluster and a vehicle). The owner cases those forty refer to are their support: they are traced and shown beside them, and none of them holds M6 by itself. An id outside stays NOT_RUN and holds nothing |
| 4 | Signing | "ground station key": a candidate is signed with the ground station's key. The ground station is not operated by the agents, and nobody of them reads or copies its key: how a candidate reaches the signing and comes back is to be said by the owner before the first signing |
| 5 | G5's text | "only android auto": the gate asks evidence for the Android Auto receiver alone (the roadmap's G5 line is changed with this) |
| 6 | New golden traces | "A new model will be developed by Claude by using automated test suite and using local LLM to run the golden." Read by ivx-controller as: the new golden set is developed by the agents with the automated suites, and the scenarios that need a language model are run against a model on the test machine, not a hosted one, so that a golden run needs no key, costs nothing and can be repeated. The reading is put back to the owner |

## 9. What could not be established

The counts of the nine ivx-hmi planted-fault scripts; a seeded-permutation run of the scenarios; a render comparison
at 1280×400 in CI; the tests of the four private plugin repositories; licensing evidence; whether the two nightly
workflows have ever fired on schedule (no scheduled run is listed for either); the agents' counts beyond what the
ledgers cite; anything on a board.

## Revision

| Version | Date | Change |
|---|---|---|
| 0.1 | 25 December 2026 | First statement, from the records named in §1 |

The register check passed on the commit that added this document (hosted run 51796658108).
