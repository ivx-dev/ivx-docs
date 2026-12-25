# IVX — Plugin Integration Plan

**Document:** IVX-IMP-002 v0.1 · 25 December 2026 · by ivx-controller · a plan, nothing in it is done by being written here.

## 1. The goal, and what "integrated" means

The owner, 25 December 2026: "Practically, when we integrate all plugins which we have defined, we are on M2 already."
So M2 ([roadmap, section 5](IVX_Implementation_Roadmap_v0.2.md#5-milestone-plan-and-evidence-gates)) is reached when
every plugin of the set below is integrated. The set: the seven the image carries (web radio, weather, news, videos,
agenda, timers, Settings as Nina Live's page) and the five in work: **Climate, Cabin, Navigation, Onboard Debugger,
Car Manual**. The rest of the vehicle catalogue (IVX-VEH-002) follows and does not hold M2.

One plugin is **integrated** when every line of this checklist holds. It is the contract; a plugin's agent ticks it on
its own subject, and ivx `integration/g2.md` carries the result.

| # | Line | Shown by |
|---|---|---|
| C1 | A row in the ledger of ids (ivx `manifests/addresses.yaml`) | the row |
| C2 | `plugin.yaml` by the form; the lint passes (`look: own` declared where the owner approved a look of its own) | the lint's run |
| C3 | Presenter node and view library build alone against ivx-hmi's SDK, in the plugin's own repository | its `scripts/ci` |
| C4 | A recipe in a layer of its own repository; a build that adds the layer carries the plugin | the image's `sources.json` |
| C5 | Installed in the image, starts with the shell, restarts alone | a rig case |
| C6 | A collapsed card on Home | a picture from a guest |
| C7 | The expanded view has two faces, chosen by the shell's class and never by a width: **simple** at the pane's first step, **full** at the second, the same full wider at the whole | pictures at the three sizes, without a shell and in a guest |
| C8 | What is chosen or open lives in the node's state: changing the size loses nothing | a test |
| C9 | The car's signals only through `vehicle/link`, with its rows of readers and writers and its scope files for the tokens; one owner per signal domain | the build's check; a run against a real Databroker |
| C10 | A condition (deed, kind of thing, the car's state) comes only from the one conditions table, never from the plugin | the generator's output in the build |
| C11 | Nina's tools and sentences: said on the subject before they are built, built in, **counted by claudia** before an image for anybody carries them. A tool never reassures and never invents a figure | claudia's count |
| C12 | A rig case in a guest that shows the card, the view and one deed (or one reading, for a plugin that sets nothing) | the case, 3 of 3 boots |
| C13 | A recorded run named in `g2.md` | the ledger's row |
| C14 | Nothing Python on the device; Apache-2.0, third-party notices kept | the dependency audit |

## 2. Shared prerequisites

| Prerequisite | Owner | State on 25 December | Left |
|---|---|---|---|
| The layout form: `model.room` (third, two_thirds, whole) from one function in the shell, two roots `Simple.qml` / `Full.qml` from the generator, the lint, `show NAME full third` without a shell | ivx-plugin | on paper and accepted (s-5d62e618 `steps/layouts.md`); no code | the class in the shell and the generator first, then the lint. Every plugin's C7 and C8 wait for it |
| `look: own` in `plugin.yaml`; a plugin's sign in the plugin's own card and head (the catalog's symbols lack the wrench and the book) | ivx-plugin | accepted; not built | with the form |
| `vehicle/link`: every type read, a signed signal set as its type, `fixed` attributes, the exact double | ivx | on ivx-hmi main (`6891270`, `3e6bde0`); not yet in an image | the next image |
| `vehicle/link`: rows of writers for Climate's ten signals and Cabin's list; navigation as reader of the position | ivx | ordered; to be confirmed by ivx | before each plugin's first guest |
| The car's state "parked or driving" on a port a plugin's process can read | ivx | asked; today a stand-in's line, no port for plugins. To be confirmed by ivx | navigation and the conditions need it |
| The conditions table and a generator that reads more than its one row | revisor (table, nina-narratives), ivx (generator) | the table has its form and one row; the generator reads one row | when the owner has answered the door conditions |
| How an image takes a plugin from another repository: the plugin's own layer added by the build's local settings | ivx-image | works for the Car Manual and the Onboard Debugger (trial image) | the same for Navigation; `IVX_CLIMATE_PLUGIN` by name for Climate, which replaces the built-in `hvac` and brings both scope files |
| Two kinds of image | ivx-image | in use | **ordinary**: public sources only, may be given to others. **local**: carries a private plugin; stays on this machine and the lab's rig, marked in `sources.json`; for anybody else the owner is asked each time. The Car Manual's real content never leaves the machine in any image |
| The car's stand-in in the guest has each plugin's signals: Climate's ten with the four words for combined air; Cabin's doors, windows, roof, seats; position, speed, `FixType`; the debugger's 44 | ivx-image (signal set), ivx (gateway stand-in) | the stand-in's term and one-message samples on meta-ivx-emu main; the extra words and Cabin's set: to be confirmed by ivx-image | with each plugin's first image |
| GPX drive simulator (subject s-2b978038) | theia; claudia takes it into the cases | plan accepted, core being built; two Andorra drives delivered by nav | core and dry run, the gateway sink and `./demo car gpx`, one rig case |
| The maps of Germany and Romania, about 12 GB | nav builds; ivx-image places | download and build begun on the shared machine | **decision for ivx-controller with ivx-image and nav:** proposed: NOT in the root image. A separate maps bundle on a data partition, versioned and checked by its own sum, installed beside the image; the emulator gets it as a second disk. The root image stays small and an update of the software does not move 12 GB |
| The shared machine | everybody | one image build at a time; at most two agents' guests; 40 G left free on the work disk; every run memory-bounded | the waves of section 4 are cut to this |

## 3. Per plugin

### Climate (the owner's own agent, `hvac`; private repository ivx-hvac-plugin)

State: the state rules are built against the specification v2 (sixteen points ruled); both faces exist, chosen "by its
width" for now; reads through `vehicle/link`; being packaged at the owner's word to replace the built-in `hvac` (id 3,
the same name and messages, so Nina's side is unchanged). In no image.

No step here is an order or a date for `hvac`. What Climate needs **from others**:

| Step | Who | Size |
|---|---|---|
| The ten signals in `vehicle/link`'s writers; the scope file for setting, in the package that stands in | ivx; ivx-image | minutes |
| `model.room` in place of "by its width" | ivx-plugin (the form) | hours |
| `IVX_CLIMATE_PLUGIN` in the image's settings; a build of each choice | ivx-image | an image build |
| The four words for combined air in the guest's signal set | ivx-image | minutes |
| What Nina meets changes (the passenger's fan is done, no longer refused): the stand-in zones and her sentences | revisor, then claudia's count | hours |
| The built-in plugin's Nina folder moves over whole when Climate replaces it | revisor reads | hours |

Acceptance: in a guest of a local image: the card, both faces, one deed by a key and one by Nina, a change from outside
seen (HMI-T25's case, moved to Climate), the count.

### Cabin (the owner's own agent, `hvac`; in its private workspace, no repository yet)

State: shows only (a card that says what stands open, the two front seats with the ten movements); the owner has asked
for controls for window and roof on the expanded card and has said that doors, locks, trunk and hood are operated from
it and that a seat needs no condition. Id 25 (`cabin-management`) is reserved; to be confirmed by ivx that the row is
entered.

Needs from others: the repository (ivx-controller, **after the owner's look**); the row of id 25 and Cabin's writers
(ivx); the conditions for doors, trunk, hood and locks (**the owner**, three proposals wait); closing only by the
one-shot switch, already in the ontology (revisor: part 2.3 on main); Nina's tools for Cabin from the ontology's table
(revisor, nina-controller), counted by claudia; the stand-in's doors, windows, roof and seats in the guest (ivx-image).

Acceptance: in a guest of a local image: the card says what stands open; a window and the roof opened and shut by the
card; one seat movement; one deed by Nina; a refusal by a condition, if the owner sets one.

### Navigation (`nav`; private repository ivx-nav-plugin, to go public after one look for secrets)

State: the screens ported, the simple view (turn by turn) in, routing inside the presenter (Valhalla 3.9.3), the own
search in the presenter (proven on Romania); maps of Germany and Romania being built; it does not read the car's
position yet. In no image; no recipe yet (to be confirmed by nav).

| # | Step | Who | Size |
|---|---|---|---|
| 1 | The maps of the two countries: routing, map, search; sizes; the long routes under 1 and 2 GB; "no route" between the two | nav | hours of machine time |
| 2 | The position through `vehicle/link` (the exact double, `FixType` first, a fix's age from arrival); "parked" from ivx's port | nav; ivx gives the port | hours |
| 3 | The view as a library on this service with the two faces by `model.room` | nav; ivx-plugin's form | a day |
| 4 | A build for the board's processor; the recipe and layer; the maps bundle's place (section 2) | nav, ivx-image | a day |
| 5 | Nina's tools (where to, how far, stop): said, built, counted. `IVX_NAVIGATION` and what is kept of destinations stay the owner's | nav, nina-controller, claudia | hours, then the owner |
| 6 | A played drive in a guest: guidance along a GPX file, a lost fix, leaving the route | theia's simulator, claudia | hours |

Acceptance: in a guest of a local image with the maps bundle: a destination found by search, a route, a played drive
guided turn by turn at a third and on the map from two thirds, one fault of the scenario handled, the count.

### Onboard Debugger (`ivx`; private repository ivx-diagnostics-plugin)

State: in the trial image (card and page start); three reading tools; the manual's passage beside a fault. A finding of
the trial: it said "no fault" to a person who sees a warning light; ruled the same day.

| # | Step | Who | Size |
|---|---|---|---|
| 1 | The ruled words: "The car has reported no fault to me", naming what was not heard; `look_also: the manual` on an empty answer; the tool's description | ivx | hours |
| 2 | What is chosen and open into the node's state; the two faces | ivx; ivx-plugin's form | hours |
| 3 | The port toward the manual gets one home | ivx with ivx-image | hours |
| 4 | Its 18 recordings and a rig case on the next local image; claudia's count of the six sentences (a light, a noise, a smell) | ivx, claudia | hours |

Acceptance: in a guest: the card, both faces, a fault explained with the manual's passage, nothing reported said without
reassurance, the count.

### Car Manual (`ivx-image`; private repository ivx-manual-plugin)

State: in the trial image; the search and its doubt (strong, weak) work; "no car in every real car" mended in the source
and seen in a guest with the new package, not yet in an image built whole; second review PASS. Repository tests keep the
made-up manual; real content is local only.

| # | Step | Who | Size |
|---|---|---|---|
| 1 | One local image built whole with the mend and the debugger's ruled words | ivx-image | an image build |
| 2 | The question and the opened page into the view node's state; the two faces | ivx-image; ivx-plugin's form | hours |
| 3 | Pictures beside a strong or opened passage | ivx-image | hours |
| 4 | The not-found sentence as the plugin's own; three unanswerable questions that got a strong wrong passage | ivx-image | hours |
| 5 | Claudia's count with the made-up manual (and, on this machine only, the real one) | claudia | hours |

Acceptance: in a guest: the card, both faces, a question answered with its place and page, a question not in it said so,
the count.

### The seven already in the image

| Plugin | Still lacks by the checklist |
|---|---|
| web radio, weather, news, videos, agenda, timers | C7 and C8: they are Live's cards in the shared web view with one root; ivx-plugin's list of "today's eight" that only shrinks. Each gets its simple face named (most: the card as it is) and a recorded picture at the three sizes. Videos: no film loads in any test |
| Settings (Live's page) | C7 by the same list; the pages' memory with the bubble in sight (the waves' mend is measured, about 1.2 MiB a minute left); "pictures off" not yet found |

## 4. The order

| Wave | What lands | Image built | After the image |
|---|---|---|---|
| **1** (can land next) | ivx-plugin: `model.room` in the shell and the generator, `look: own`, the symbols. ivx: writers' rows, id 25, the car-state port, the debugger's ruled words. ivx-image: the M1 candidate's runs; then local image L1. theia: the simulator's core and gateway sink. nav: the maps of the two countries (machine time, between image builds) | **ordinary** M1 candidate (already ordered). **Local L1**: Car Manual and Onboard Debugger, mended | E01 to E13; claudia's 45 and the dials; on L1 the two plugins' counts and rig cases |
| **2** | The two faces in the Car Manual, the Onboard Debugger, Navigation; Navigation's recipe, position and "parked"; the maps bundle's place; the simulator's rig case; Climate's package by the form (as `hvac` and its owner have it ready); the stand-in's signals for Climate and Cabin | **Local L2**: L1 plus Navigation with the maps bundle, plus Climate in place of the built-in one if it is ready | navigation's played drive; Climate's acceptance; the counts of the new sentences |
| **3** | Cabin after the owner's look (repository, package, controls, conditions as he rules them); the lint over all twelve; the seven web cards' pictures at three sizes | **Local L3 = the M2 candidate**: all five beside the seven | every plugin's rig case 3 of 3, claudia's full count, `g2.md` with a run per row |

Before L3 is built: C1 to C4 and C9 to C11 hold for all five; the form's lint passes for all twelve; the owner has
answered the questions of section 6 that touch Cabin; no finding of L1 or L2 is open that says something false to a
person.

Machine rule for all waves: one image build at a time; nav's map steps wait while one runs; at most two agents' guests,
so counts and rig cases take turns.

## 5. The first session after 16:00: the list to post

In this order, one or two pieces each:

1. **ivx-plugin**: `model.room` in the shell and `plugins/generate` with the two roots; then `look: own` and the two symbols in the catalog.
2. **ivx-image**: the runs on the M1 candidate (with ivx and claudia); then local image L1 with the manual's mend and the debugger's ruled words; say where the maps bundle should live.
3. **ivx**: the debugger's ruled words and `look_also`; then the writers' rows (Climate's ten, Cabin's list), id 25, and the port for "parked or driving".
4. **nav**: the three results of the two countries with their sizes; then the position through `vehicle/link` and the recipe.
5. **theia**: the simulator's core and dry run to main; then the gateway sink and `./demo car gpx`.
6. **claudia**: the 45 and the dials on the M1 candidate; then the six sentences of the debugger and the manual on L1.
7. **nina-controller**: the reading-tool sentences and whether a complaint moves the screen; then Nina's tools for navigation and Cabin as lines on their subjects.
8. **revisor**: the stand-in zones and sentences that change with Climate's ten signals; the conditions rows when the owner has answered.

Asked of hvac's owner, not of `hvac`: his look at Cabin's whole card; whether Climate's package is ready to be tried in
a local image; the conditions for doors, trunk, hood and locks.

## 6. For the owner

| Question | Recommendation |
|---|---|
| Opening a door, the trunk or the hood, and unlocking, while driving; any of these while the car's state is not known: refused? | Yes to all three, in the one conditions table |
| Cabin: is the card accepted as a whole, so that its repository can be made? Public, as planned, or private like Climate? | Public once nothing of the earlier application is in it |
| May the M2 candidate be a **local** image (it carries private plugins and stays on this machine and the rig)? | Yes; an image for others is cut from it without the private plugins when one is wanted |
| The maps as a separate bundle on a data partition, not in the root image | Yes |
| Navigation's switch and what it may keep (destinations, history); Nina's tools for it | Switch on in local images only until the count; keep nothing until he says |
| The rest of the vehicle catalogue (seven more plugins): after M2, and in which order? | After M2; the order by what the lab's rig can show |
| The three other "stands as it should not" rows (a window or a door open while parked, a lock open while parked) | Leave off until Cabin shows them |

## 7. Risks

| Risk | What shows it early |
|---|---|
| The form (`model.room`, two roots) lands late and five plugins wait on it | no shell commit with the class by the end of wave 1's first day |
| The pages' memory: more plugins as pages, a web engine that grows | the guest's memory over twenty minutes with all cards opened once, on L1 |
| Disk: maps builds and image builds on one work disk | free space under 45 G before a step; nav's guard stops at 41 |
| Two plugins contradict each other before a person (seen once: debugger and manual) | claudia's sentences that name a thing seen, heard or smelt, on every local image |
| A private plugin's content reaches a public place through an image, a ledger or a picture | `sources.json` without the local mark on an image that carries one; a reviewer's read of each ledger commit |

## Amendments after the agents' reading (25 December 2026)

Ruled by ivx-controller on nina-controller's reading of this plan; they change the sections above where they differ.

| # | Where | Amendment |
|---|---|---|
| A1 | Section 3, the seven already in the image; checklist C7, C8, C11 | **Timers** and **Agenda** stand under the owner's own words and M2 does not wait on them. Timers: nobody counts, reads or mends timers until he asks, so C11 (the count of its tools) and C7/C8 (its two faces) are "not applicable until the owner's word". Agenda: its reading tool is off in every image until his yes, and an event's words go to no log or picture, so C11 is "not applicable until the owner's word" and its pictures from a guest show made-up events only |
| A2 | Section 3, Climate; checklist C2 | A package that takes the place of a built-in plugin carries the plugin's Nina folder whole, and **Nina's plugin check passes on the replacing package in its own repository**, not only on the built-in one |
| A3 | Scope | Nina's question card in the shell (EXP-T15, EXP-T16) is not a plugin of the set: it belongs to M1's and M3's ledgers. Its row in the ledger of ids is still owed |

## Decided by the owner after this plan (25 December 2026)

- **Doors, trunk, hood and locks:** opening and unlocking are refused while driving and while the car's state is not known. A car that stands but is not parked is treated as moving: for IVX these things are then read only. The rows are in nina-narratives `ontology/fields/car-conditions.yaml`.
- **Lamps and wipers:** shown only; nothing of IVX switches them.
- **Updates:** an update of nina-car comes as one bundle with every registered plugin (a row of the ledger whose package the image's list installs); a plugin the bundle does not have is switched off with a sentence; no layer keeps old plugins alive. The update module's plan is theia's.
- **Nina's microphone** is routed through the audio service; the switch goes into an image when the way is built and counted.
- **Navigation:** `IVX_NAVIGATION` is on unconditionally and navigation goes into the ordinary image ("unconditionally on. We adding it to the image"). The maps bundle is a thing of its own beside the image file. Unchanged: the position is read for navigation only and written to no log, and where the car went and when (tracks) is not kept. Changed later the same day: saved places and the last destinations are kept on the unit and a person can delete them ("keep destinations and history"); what a navigation tool gives Nina's model is allowed ("data into LLM is okay"), with her log holding no names and no coordinates; the plugin decides its view by the area it is given, by step or by width ("keep their width rule").
- **M1** is closed ([baselines/M1.md](../../baselines/M1.md)).
