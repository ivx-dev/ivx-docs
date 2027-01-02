# IVX-VAL-002 — Test Pyramid and where each level runs

| | |
|---|---|
| Document | IVX-VAL-002 v0.2 |
| Date | 31 December 2026 |
| Status | Agreed by the maintainer on 31 December 2026. First every level has a dry run with the least tests that prove its way from start to verdict (§6); then the nightly run and the CI are scheduled as §4 says. |
| Before it | [v0.1](IVX_Test_Pyramid_and_Traceability_v0.1.md) (25 December 2026) counts what existed and traces the ids. It stays the record of that day; its tiers V0 to V8 say on *what* a test runs, the levels here say *what part of the system* it drives. |

## 1. Why a new page

v0.1 describes the classic tests of a head unit. It has no word for Nina: for her rules, which can be proved without
a language model; for her reasoning, which needs one; and for a tester that uses the screen as a person does. Nina
Live, the house's Nina, has all of these. The car follows the same levels, with the same tools where they fit.

## 2. The levels

| Level | What it drives | Model | Verdict by | In Nina Live | In the car |
|---|---|---|---|---|---|
| **0 Unit** | one part alone | none | the test | Go tests of each repository | Go, C++ and QML tests of each repository |
| **1 Rules** (`carbench`) | the Metis composition with the semantic world, and the plugins' deeds put to it | none | monitors and expected conclusions, on several seeds | nina-narratives `sitl/` (117 scenarios), its certification; nina-testing `plugins/` (each deed of a plugin asked of the rules) | trials of each unit and story scenes (nina-narratives `ontology/*/*/sim`, `workspaces/car/scenarios`); nina-car's tests with plugins loaded |
| **2 Whole Nina by text** (`sitl`) | the full stack in a guest; words typed into her chat | local, in place of **both** of hers: the live model that talks and the flash model that carries her tasks | code: the car's signals, the screen's state, the sound; never her words alone | nina-narratives `evaluation/homebench` with nina-live `scripts/harness/office.sh` | ivx-testing `sitl/`: 80 missions |
| **3 Scripted UI** | the screen, by a script | none, or level 2's | code | nina-testing: Playwright projects `fake`, `phone`, `voice`, `live`, `android` | ivx-testing `tests/car` and `qt`, the shell's own view tests; nothing drives the whole screen yet |
| **4 Agent tester** | the screen, by a second model that acts as a person toward a goal | a tester's model beside level 2's | code, over events and state; the tester only acts and tells | nina-testing `tester/`: 30 missions, a queue, reports | **not built** |
| **5 Unit in hand** | hardware, voice, touch, sound, with her real models | hers | a person, with a card | the house | the board and later the car |

Rules that hold at every level:

- A pass at one level is never read as a pass at another. A level that did not run is NOT_RUN, not PASS.
- A test goes to the lowest level that can fail on it. A red found high gets its test low, so it is found there next time.
- Reasoning in several steps is level 2's: the task loop must be on there, with rules that keep their state between
  beats. In the car both exist and are off today, so level 2 tests single commands and pairs only.
- Level 2 stands on the vehicle's real signals: its probe is a client of the KUKSA Databroker, plays the sensors a story
  needs through the simulated car, records every change, and judges a deed by the signal that changed after it. The
  broker's address is a parameter, so the same missions run in the guest, on the board and on the bench.
- A model varies. At levels 2 and 4 a mission runs three times: three greens are green, two are unsteady, fewer are red.

### What a red leaves behind (levels 2 to 4)

One folder for each failed turn: the dialogue; every tool call with its arguments and result; the rules' trace (which
rules fired, by beat); her surprises; the services' logs of that span; the screen's picture; the versions. In the car
the rules' trace and the surprises are not written yet. Test units only: a car's log holds no dialogue.

## 3. Names

The word SITL meant two things. From now on:

| Level | The car | Nina Live |
|---|---|---|
| 1, rules without a model | **carbench** | **ninabench**; today `nina-narratives/sitl`, being renamed. HomeBench stays the name of the published benchmark, whose harness stands at level 2 (`evaluation/homebench`) |
| 2, whole Nina by text, local model | **sitl** (its folder has that name already) | **sitl** |

The rename in Nina Live's repositories touches more than a hundred files and its CI. It is one mechanical change, made
with the maintainers of that side, not in passing.

## 4. Where each level runs

| Level | Every push (GitHub) | Every night | Release campaign |
|---|---|---|---|
| 0 Unit | **all of the repository**; a red blocks | all mains together | from the frozen commits |
| 1 Rules | **the short part**: images against their goldens, the trials of the units a change touches, all car scenes; aim under 15 minutes | **certification**, whole | certification of the frozen commit; its certificate is part of the release |
| 2 Whole Nina | – | **all missions, three runs**, on the newest build | all missions, five runs, and the long stories |
| 3 Scripted UI | against a fake panel, as today | on the newest build in the guest | the same on the release's bundle |
| 4 Agent tester | – | **the smoke missions** and those of the plugins that changed | **all missions** |
| 5 Unit in hand | – | – | the card on the board; a short set with her real models |

### 4.1 Certification belongs to CI, split

Measured on GitHub's runs of 30 and 31 December: 81 and 85 minutes, one job, one part after another.

| Part | Minutes |
|---|---|
| images, setup | 1 |
| ontology: consistency, 387 traces, 4,990 generated cases | 59 |
| 117 scenarios | 14 |
| the simulation's own tests (215) | 12 |

It needs no model, no secret and no hardware, and standard runners cost nothing for a public repository, so it stays
on GitHub. The parts do not depend on each other: as separate jobs, with the ontology cut in four, it should take
about 20 minutes (an estimate, not measured). A newer push to main replaces one that is still running.

**A gap to close with it:** the certification runs the units of a fixed list, and ten newer units are not on it: 159
of the ontology's 546 trial files (nine of the ten units are in the car's composition). The car's 20 story scenes are
not run there either: they have a form of their own. Of the car, the certification checks only that its image builds
to its golden. The trials and scenes pass, but only when run by hand. That is carbench's first task.

### 4.2 Nightly integration

On our own machines, because it needs a guest with KVM and a graphics card. **No self-hosted GitHub runner:** the
repositories are public, and such a runner would execute what a stranger's pull request says. A timer on our side
pulls the mains, runs, and publishes a result.

| Time | What | Stops the night if |
|---|---|---|
| 22:00 | the mains that are green on GitHub; build the bundle | the build fails |
| after it | a fresh guest, the bundle laid by the ordinary updater | the install or the health check fails |
| then | level 2: all missions | the smoke missions are red |
| then | level 3 on the same guest | – |
| then | level 4: smoke and what changed | – |
| 03:00 | the end, finished or not; what did not run is NOT_RUN | – |
| morning | one page: new reds, reds that went away, unsteady ones, times; each red with its folder | – |

- The guest has no speaker and no microphone, and no cloud key. The models run on a separate machine's graphics card.
- If another project needs the machine, the night waits and then runs a shorter set: smoke first.
- No cloud model takes part. An agent is called in the morning, and only for new reds.
- Nina Live's integration on GitHub runs every two hours and takes about two hours. Once a night and on request is enough.

### 4.3 Release campaign

Started by a person, for a frozen set of commits and one built bundle. Nothing is rebuilt between its steps.

1. Certification of the frozen commit, levels 0 and 1.
2. The bundle on a fresh guest, and as an update from the version that units have now; the way back, tried once.
3. Levels 2, 3 and 4, complete. A long run: memory, processor and errors over eight hours.
4. A short set with her real models, for levels 2 to 4 say nothing of these. It costs money, so the maintainer starts it.
5. The board: the bundle by the ordinary update, then the test card, by a person.
6. The record: versions, certificate, results by level, the known reds with a reason for each. The maintainer decides.

## 5. What stops what

| Level | Red means |
|---|---|
| 0, 1 | nothing is merged on top until it is mended; its author does that first |
| 2 | new red, three times of three: not offered to a unit. Known red: listed, with its cause (model, core, rules, plugin, stand, mission) |
| 3 | as level 2 |
| 4 | reproduced at level 2 or 3 first, then as there; one that cannot be reproduced is listed as seen |
| 5 | the maintainer's word |

## 6. As it stands, and in which order it is built

| Step | What | State on 31 December |
|---|---|---|
| 1 | The car's trials, scenes and plugins' rules into the certification; the certification split | done on a branch, landing |
| 2 | ivx-testing's own CI green again | red in its last eight runs; 2 of 56 tests in the latest |
| 3 | The rules' trace and the surprises written in the car | designed |
| 4 | The task loop on the local model, missions in several steps from the stories | the loop is built and off; no such mission |
| 5 | The nightly run of level 2 | the missions are started by hand |
| 6 | The agent tester for the car: missions, judging and queue from Nina Live; new eyes and hands for the car's screen | not begun |
| 7 | Scripted UI on the whole screen | not begun |

Steps 1 to 5 use what exists. Steps 6 and 7 are new work.

**On 2 January 2027** steps 1 and 2 are done: the rules' certification runs in parallel jobs with the car's scenes in it ([run](https://github.com/nina-ai-dev/nina-narratives/actions/runs/53262287855)), and ivx-testing's CI
is green ([run](https://github.com/ivx-dev/ivx-testing/actions/runs/53256374241)). Steps 6 and 7 have a first form in ivx-testing `sitl/`, started by hand, with results that are reported and not public. The nightly run (5) is not scheduled. In
[the evidence of M4 to M6](../../validation/gates-M4-M6.md#the-test-levels-of-ivx-val-002).

### The dry run

One small run per level, before anything is scheduled. A level's dry run is done when one command takes it from start to
verdict, a control test is seen red, and its report names the versions it ran on.

| Level | The least that counts |
|---|---|
| 0 | every repository's CI green on main |
| 1 | the certification with carbench, all parts, on GitHub |
| 2 | the smoke missions in a guest on the local model, and one mission in several steps with the task loop on |
| 3 | one script that opens every page of the car's screen in the guest and checks what it shows |
| 4 | one smoke mission in which a second model uses the car's screen; code judges |
| 5 | the test card on the board |

## 7. Revision

| Version | Date | Change |
|---|---|---|
| 0.1 | 25 December 2026 | the tests as found, the trace of the ids |
| 0.2 | 31 December 2026 | Nina's levels, the names, and where each level runs |
