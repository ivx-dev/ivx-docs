# IVX — Vehicle Management Plugin Catalogue

| Document control | Value |
|---|---|
| Identifier | IVX-VEH-002 |
| Version | 0.1 |
| Status | Started 25 December 2026. A first definition for the owner's decisions; nothing in it is built unless a line says so |
| Parent | [IVX-VEH-001 v0.1](IVX_Vehicle_Integration_v0.1.md) §§2, 4, 6 |
| Related | IVX-HMI (the shell and its cards), IVX-EXP (the experience layer), IVX-AI (Nina), IVX-PLT (packages and updates) |
| Signal basis | VSS 6.0 as installed in the image (`/usr/share/vss/vss_6.0-agl.json`, 1291 signals), KUKSA Databroker 0.7.1 |

## 1. Where this starts

The vehicle is described today by standard signals: the vehicle's own bus is turned into COVESA VSS signals by the
mapper, and KUKSA's Databroker holds them. That is the ground. The next step is what stands on it: a catalogue of
plugins for managing the vehicle, each one a plugin in the common shell like the radio or the weather, each one built
on one domain of the standard signals and adding what a signal list cannot have: profiles, programmes, sequences,
scenes.

The catalogue as the owner gave it (25 December 2026), with the two he added the same day:

| Plugin | Standard vehicle signals | Additional functionality |
|---|---|---|
| Climate | VSS HVAC | Climate profiles, automatic comfort |
| Seats | VSS Seat | Memory profiles, massage programmes |
| Doors & Windows | VSS Door | Convenience actions |
| Mirrors | VSS Mirror | Position profiles |
| Cabin Lighting | VSS interior lights | Dynamic colour effects |
| Exterior Lighting | VSS body lights | Welcome and goodbye sequences |
| Wipers | VSS wiper | Automatic rain response |
| Occupancy | VSS occupant | Passenger detection and cabin context |
| Cabin Experience | Custom service | Comfort scenes, preferences |
| Vehicle Integration | VSS and vehicle-specific extensions | Manufacturer-specific functions |
| Onboard Debugger | VSS diagnostics, faults and control-unit health | Explains the car's errors and researches them |
| Car Manual | None (the vehicle's manual as data) | Answers questions from the manual, with the place it read |

**How they reach the screen (owner, 25 December 2026).** Twelve plugins on the ordinary path would be twelve
buttons in the row and twelve small cards on Home, most with nothing worth a card. (Of the twelve entries one,
Occupancy, is no plugin at all, §5.8, and five are sections of one, §5.0.) So the small domains share one
plugin on the screen, an umbrella (§5.0, a proposal), and what Nina and Metis know about the car is one ontology
grounded in the VSS signals, not a vocabulary per plugin (§4.1).

Two findings of the owner stand behind it. First, set beside Android Automotive's vehicle properties, the COVESA
signals lack little, and COVESA's definition of the cabin is the more developed of the two (his comparison;
his table for climate, seats, mirrors and doors is in §6). Second, in an earlier project a language model that was given the vehicle's manual to
look things up in answered questions about the car precisely; the Car Manual plugin is that.

## 2. What every plugin of the catalogue keeps to

These are decisions that exist already, but for the first three rows: on 25 December 2026 the owner decided that
the Climate plugin talks to KUKSA directly. Carrying every signal of a domain over into our own transport is worth
it only for what the experience layer and Nina's picture of the car need, and that is not a whole domain. §2.1 says
what this asks of a plugin.

| Rule | Where it comes from |
|---|---|
| A vehicle management plugin that owns a domain of signals is connected to the Databroker itself, for that domain and nothing else: it reads its branch and writes its targets. Each signal domain has exactly one owner (owner, 25 December 2026); Climate is the first to be built so. The Vehicle Observer stays the one source of the car's state (speed, gear, readiness) and of what Nina's picture of the car holds | owner, 25 December 2026; changes IVX-VEH-001 VEH-P16 for these plugins |
| A domain has one owner. Everybody else (Nina, a scene of Cabin Experience, another plugin, a card) asks the owning plugin for a named, typed capability ("set this zone to 22 degrees") over our own transport, and never writes the domain's signals beside it. No process tells another anything through a VSS value | IVX-VEH-001 VEH-P16 (this half is unchanged), §6 |
| Reading across domains. A signal the vehicle measures (the air outside, the rain, a seat taken) may be read by whoever needs it, through the one library. A target, or a state that another plugin sets, is asked of its owner. The car's state (parked, started, driving, not known) always comes from the Vehicle Observer | this document, after revisor's review |
| What protects a person is one table. For each deed on each kind of thing and each state of the car: carried out, refused, or carried out only when a person asked. Nina's rules and the plugin's own refusal are both made from that one table, so that a voice and a finger meet the same condition; the vehicle's own protection (a window's pinch protection, a seat's controller) stays the last word. A deed that needs "parked" is refused when the car's state is not known | this document, after revisor's review |
| A sequence names what it will move before it begins (a memory recalled, a scene, a massage programme, a welcome sequence): one that cannot name its things is not offered. Each of its requests is judged as the deed it is, and a hand on one of its things ends the whole sequence | Nina's rule for long effects; this document |
| What this vehicle can do is found out at run time (which stations answer, which targets a provider takes), never listed in the plugin. No answer is "not known" and is refused as such | §2.1; first shown by Climate |
| A request is settled by what the vehicle then reports (asked, confirmed, refused, not seen, overtaken by a hand), never by the echo of the target | IVX-VEH-001 VEH-P07 |
| Missing, stale and unknown are kept apart from a value; nothing is shown as zero or as off because it was not heard | IVX-VEH-001 VEH-P03, P04 |
| Profiles, memories, programmes and scenes are named sets in the car's one profile, the account's. A name may be a person's ("Anna's seat"); it is only a name. Nothing is kept per person or per seat, and a seat is never read for who sits in it | owner, 25 December 2026, keeping the ruling of 24 December |
| A plugin is a native node on Theia with a view in the shell, its messages in the model, its operations offered to Nina as tools. Category `management/devices`, as Climate has today | the plugin specification; `plugins/hvac/plugin.yaml` |
| A plugin written from scratch with much movement on its screen is drawn with Qt, not as a page: it can be made lighter there and is easier to keep in hand. The web view stays for the simple cards ported from Nina Live | owner, 25 December 2026 |
| Such a plugin is first a Qt application on the build machine, with a Databroker and a simulated vehicle for its signals and a stub in place of the shell; then the same code is the plugin's view in the image | owner, 25 December 2026; as Nina Qt was done |
| A plugin has a repository of its own. Climate is the first; the plugins that live in ivx-hmi today are separated later | owner, 25 December 2026; as Nina Live keeps its plugins |
| Climate and the Onboard Debugger are in private repositories, under Apache-2.0, and reach a car from its fleet's depot ([IVX-PLT-REL](../IVX-PLT/IVX_Plugin_Release_v0.1.md)) as installed plugins; the public image's sources carry nothing of them. Climate's assets are looked at again when it is ready, and the owner then says whether it goes public. The debugger may carry signals specific to a manufacturer, which are not shown in our public sources | owner, 25 December 2026 |
| "Smooth" is measured on the Radxa board | owner, 25 December 2026 |
| The additional functionality is made of the standard capabilities. A profile, a programme or a scene is data the plugin keeps and a sequence of ordinary requests; it needs no signal of its own. Where it does need one, the signal is named as an extension and belongs to Vehicle Integration | this document |
| One image for the emulator and the lab rig. In the emulator the vehicle's stand-in answers; on the rig the FlexRay gateway does | owner, 24 December 2026 |
| One collapsed card and one expanded view, and the expanded view is a different view at each layout, not one view scaled. In a third of the screen (the pane at 455 by 400) it is the **simple** view: the one thing a person does there, large. In two thirds or the whole width (910 or 1280 by 400) it is the **full** view. The shell alone decides the size (a hand's swipe, Nina, the car's state); the plugin decides only what it shows at the size it is given, and both views are faces of one presenter's state, so changing the size loses nothing (a route goes on, a setting half made stays). Where the sizes divide is the shell's one definition, never a number in a plugin. Found while making Climate (simple: the temperatures and the few keys; full: the cabin) and to be kept by every plugin that has an expanded view: navigation shows turn by turn in a third and the map from two thirds on. Which view stands goes by the pane's STEP, not by its width in pixels: the first step is always the simple view, also when Nina's window is small and that step is 640 wide; the second step is always the full view, so the same movement of a hand always gives the same thing. Two thirds and the whole width are the SAME full view, wider, never a third design (owner, 25 December 2026) | owner, 25 December 2026; the plugin model's form of it: ivx-hmi `ivi-core/README.md` when ivx-plugin has written it |
| Voice first. Every function the unit is allowed is reachable by Nina's tools; the card shows the state and offers the few things a hand wants. Her ontology marks each deed on each kind as mild (easily taken back) or lasting (it waits for a second look): unlocking a door is not the weight of opening a window. Where a deed touches access to the car, the owner rules | HMI 20.11a; Nina's ontology |

**The plugin decides what it shows in the area it is given (the owner, 25 December 2026, later the same day: "keep their width rule - We recorded this as design principle for plugin to decide what to show depending on the area").** The shell gives a plugin its area and tells it the pane's step (`model.room`); which view the plugin shows there is the plugin's own decision. A plugin may choose by the step (two roots, `Simple.qml` and `Full.qml`, exchanged by the shell) or by the width it has (Climate and Cabin: full from 860 pixels). So the earlier sentence that the view goes by the pane's step and never by pixels is no longer a rule for every plugin: it is one of the two ways, and the lint does not refuse a plugin that compares its width. What stays for all: a view scaled down is not a simple view; a change of size loses nothing of what was chosen or open.

### 2.1 What the direct connection asks of a plugin

What the observer and the capability gateway did for Climate until now does not go away; it moves into the plugin.

| Matter | What it takes |
|---|---|
| The same care in every plugin, written once | The care moves into the plugin, and code is not duplicated (owner, 25 December 2026). Connection, subscription, the difference between a value and "not heard", a request settled by the vehicle's report, behaviour when the Databroker starts anew: one library that every domain plugin links, made from the code that followed Climate's requests until now. Not written again in each plugin. After a new start the library asks again only a request that settles (set to a value: done twice, nothing more happens), never a relative one (warmer, cooler: done twice, it does more) |
| Two writers | The gateway's three climate paths go when the plugin writes them. A signal has one writer |
| What a vehicle takes | Beforehand the Databroker says that a path exists and that it can be set. Bounds it says for a quarter of the signals only (324 of 1291 carry a minimum or maximum; a station's temperature has none, a massage type and a light effect are free words). So a property's bounds have three sources: the catalogue, the vehicle's own description (§5.10), or none known; and "none known" is not "any value". It cannot be asked whether anybody in this vehicle carries a setting out; the first request shows it. So "this car can" has three answers: not in this car, possible, refused when asked |
| One writer, checked | It is no longer so by construction. Each plugin declares the paths it sets in one list, and the build's check refuses a path that two may set |
| Access | A plugin's connection carries a token for its own branch. While all our plugins run as one user under one supervisor, a token for each branch separates nothing between them; it is a promise of our code, enough for plugins of our own. The image's tokens today are AGL's development tokens, of which one may set everything: on the emulator and the rig that is as before, and it is named here so that it is not forgotten when a plugin can be installed from a server: a plugin that arrives later gets no connection to the vehicle without a token cut for it |
| Tests | A plugin's own test now needs a Databroker, or a stand-in for one, on the build machine |
| The web view | A card drawn as a page talks to its plugin as every card does. A page never talks to the Databroker |

## 3. How it is layered

```
 vehicle bus (FlexRay on the rig)          the vehicle's stand-in (emulator)
              |                                        |
        gateway + mapper  ------------------------------
              |                 vehicle signals -> VSS 6.0 paths
        KUKSA Databroker
          |                         ^ |
          | read                    | |  each domain plugin: its own branch, read and set
   Vehicle Observer                 | v
   (the car's state; which    +--------- vehicle management plugins ---------+
    seats are taken; Nina's   | Climate                                      |  each: service node + view;
    picture of the car)       | Vehicle (the umbrella, 5.0): doors & windows,|  the additional functionality
          |                   |   mirrors, cabin and exterior lighting,      |  lives here
          | typed ports       |   wipers, "This car"; Seats inside or beside |
          v                   +----------------------------------------------+
   State Management, L8, Nina          ^ named capabilities, over our own transport
                                       |
                 Nina's deeds on things of the car (4.1), scenes, the cards

   Vehicle Integration: what this vehicle has; extensions beyond VSS; the mapping
   Onboard Debugger: its input is the platform's diagnostic service (Theia), which talks to the vehicle
   Car Manual: no vehicle signal; the manual as a data package; asked by Nina and by the Onboard Debugger
```

## 4. What an entry of the catalogue defines

The COVESA Capabilities project (Data Expert Group; its climate and seat pages of March 2024 set capabilities beside
VSS signals and Android's vehicle properties) describes a domain as pairs of capabilities, one that provides a value
and one that controls it, each with typed parameters and a zone key, and marks what is "not in VSS". The entries here
take that shape and add what a plugin needs.

| Part | What it says |
|---|---|
| Zones | The places the domain has (a seat, a door, a row) and how a vehicle says which of them it has |
| Observations | VSS path, type, unit, how old a value may be, what "not known" looks like on the card |
| Capabilities | Name, parameters with unit and range, the paths it writes, what must hold before (the car's state above all), the signal that settles it |
| Additional functionality | What it is made of, what data it keeps and for whom, what starts it |
| For Nina | Her tools and what her rules read before a deed (as `plugins/hvac/nina/` today) |
| View | The card and the full view |
| Stand-in and rig | What answers in the emulator; which of it the rig's bus really carries |
| Tests | The cases of the plugin's own test, and the rig case |

### 4.1 One ontology of the car, not one per plugin

The owner, 25 December 2026: there is a great deal of domain meaning in managing these plugins from Metis and from
Nina, and it has to be coherent across them, not made anew in each plugin. It is work on the car's ontology, and it
differs from what exists because it is now grounded in the real signal set.

What that asks, as this document sees it after the review of the ontology's author (revisor, 25 December 2026);
the form is his to decide, and his plan says it.

**What exists, so that nobody takes it for new work.** Nina's ontology has a closed set of deeds that hold across
classes of things (begin, end, pause, resume, raise, lower, set, open, shut, arm, disarm and others), each marked
with where it applies, what undoes it, and whether doing it twice does more. A plugin says in its port what its own
kinds of thing are to her and which deed each of its verbs is: the climate plugin does so today (its zone is a
climate; "warmer" is raise). So "her deeds name things of the car, never a plugin" is how it works now. What is
missing is the car's kinds, its places, and the vocabulary every plugin's port shares.

**What it overturns.** The car's skills say today that a skill in a car carries no deed: she offers and passes on,
and the vehicle is read-only to IVX. The climate plugin's deeds already contradict that, and this catalogue ends it:
the cabin's remedies (cooler, warmer, fresher, quieter, dimmer) become proposals of real deeds on real things.

| Matter | Today | Asked |
|---|---|---|
| Things | Climate's zone, brought by its plugin's port | The car's kinds under her classes: station, seat, door, window, shade, trunk, sunroof, mirror, lamp, wiper, tyre, and what else the catalogue has. Coherence comes from adding kinds and rows, not verbs |
| Places | Each VSS branch names places its own way: `Station.Row1.Driver`, `Seat.Row1.DriverSide`, `Mirrors.DriverSide`, `DirectionIndicator.Left`, `Windshield.Front`. And they do not line up: climate has stations for four rows and no middle; seats and occupants two rows with a middle; doors two rows, no middle; spotlights four rows; ambient light two. The rear middle seat has no station of its own | One vocabulary of places, mapped to each branch's words. The driver's side by VSS's own rule: `Vehicle.Cabin.DriverPosition` is LEFT, MIDDLE or RIGHT, and with LEFT or MIDDLE the driver's side is the left. A table from seat to the station that serves it |
| Properties | Per plugin | From the signal: type, unit, allowed words; bounds from one of three sources (§2.1). And "can it be set" as three separate facts: VSS allows it (its "actuator"); we allow it (never a seat's own switches, a brake lamp, an indicator, the wiper's drive, the parking brake, although VSS calls them all actuators); this vehicle takes it |
| Deeds | `hvac_set`, warmer, cooler, fan, each mapped to one of her deeds | No new deed where one fits: open and close are open and shut on a closure; switch on and off are begin and end; more and less are raise and lower; set to is set; stop is end or pause; lock and unlock are shut and open on a lock. Fold is the one to decide |
| Grounding in VSS | none | Her rules carry no signal path, by a rule of the car's contracts that stands. The tie is ONE table beside the ontology: every kind, place and property with its path; and a test that reads the installed catalogue and fails when a path is missing or its type, unit or allowed words differ. Her rules read kinds and places; the table says where each is in the vehicle |
| What a deed needs | Climate's reach: free, fixed, not known, at its end | One family for how far a setting can still move, shared by every port; the car's state with its four values; the one table of what protects a person (§2) |
| How a deed ends | Climate: asked, confirmed, refused, not seen, overtaken | One family for every thing; it comes from the one library (§2.1) |
| Modes, named sets, sequences | none | Automatic, synchronised, maximum; a profile, a memory, a scene as a named set; a sequence as something that begins, ends and is ended by a hand, and names its things first (§2) |
| Faults | none | States of things the ontology has: a lamp defect, blades worn, washer fluid low, a tyre low. A diagnostic code is not a thing: it belongs to one only through the owner's table of codes, and the Onboard Debugger joins the two where that table names the thing (§5.11) |
| Readings that are no plugin's thing | none | Range, fuel level and charge, the tyres' pressure, the air outside, service due, the trip: half of the signal set lies outside the entries of §5, and it holds what people ask a car most. The ontology takes them as readings whichever plugin shows them (§5.0, "This car") |
| What is usual | The start of it: an opening standing open | One notion of "not as usual" for a thing in a state of the car (a window open while parked and left: yes; the low beam on at night: no). The card of exceptions (§5.0), "what is open before leaving" (§5.3) and Nina's own telling take it from the same rule, not from a list in a view |
| For Metis as well | Nina's units only | The car's vocabulary as a unit that stands without her persona's units, so that the experience layer's rules can include it and name the same kinds, places and deeds (§5.9) |
| What moves when it changes | | Her classes are shared with Nina Live: a change there moves Live's reference results, the car's composition and every plugin's built image. The car's own kinds go where only a plugin's port brings them, so that Live does not move for a car's mirror. The plan says which |

Climate's deeds belong to this ontology too: the new deeds its full implementation needs (§5.1) are made in it,
not beside it.

## 5. The entries

### 5.0 The umbrella: Cabin, one plugin for every adjustment in the car that is not climate

**What the owner asked (25 December 2026):** one umbrella plugin that holds the visual part of the small vehicle
plugins (lights, windows, wipers, mirrors), which stay inside it.

**Decided by the owner (25 December 2026).** Every adjustment inside the car is in two plugins, **Climate** and
**Cabin**. Those are the words on the button and on the card; no plugin is renamed for it. Cabin is the umbrella: it
combines the parts of cabin management in one plugin, has a view of its own, and is meant to be public. The seats
are in it, in a simplified version; the seat team can supply assets and logic later, so the seat section is made to
be replaced. That Climate and Cabin meet through what the vehicle reports (below, "One picture of the cabin") is
accepted for this case.

**The proposal, as far as it is not yet decided.**

| | |
|---|---|
| What it is | One plugin, on the screen **Cabin**: one button in the row, one card on Home, one expanded view. Inside it, a section for each small domain |
| Its sections | Doors & Windows (with trunk, sunroof, shades), Mirrors, Cabin Lighting, Exterior Lighting, Wipers; and **"This car"**: what the vehicle has (§5.10) and the readings that are no plugin's thing and that people ask most: range (`Vehicle.Powertrain.Range`), fuel level and charge, charging and its time to complete, the tyres (`Vehicle.Chassis.Axle.*.Wheel.*.Tire.Pressure`, `IsPressureLow`), the air outside (`Vehicle.Exterior.AirTemperature`), service due (`Vehicle.Service`), the trip. All reading only. Seats: a section, simplified (the owner). Whether "This car" belongs under a button called Cabin is open: range and tyres are not adjustments of the cabin; they can be answered by Nina from the ontology's readings first and get a screen later (question, §8) |
| Not in it | Climate (a plugin of its own, with its own application's screen). The Onboard Debugger and the Car Manual (of another nature: they explain; and the debugger is private). Occupancy has no screen at all: it is part of what the Vehicle Observer tells about the car, and no plugin. Cabin Experience: its scenes could be a section here; its logic is the experience layer's (§5.9) |
| The card on Home | The car at a glance, exceptions first: what is not as usual ("rear left window open; low beam on; washer fluid low; a tyre low"), and one calm line when nothing is. Never a row of switches. What counts as an exception is a rule, the same one Nina tells by (§4.1, "what is usual"), not a list in the view; a small table is enough to begin |
| The expanded view | A picture of the car from above with its doors, windows, mirrors, lamps and wipers in their present state, each touchable; beside it the chosen section's few controls. The sections are a strip inside the view, not buttons of the shell |
| One plugin underneath as well | One program, one connection to the Databroker, one view library, drawn with Qt. It owns the signal branches of its sections (`Vehicle.Cabin.Door`, `Vehicle.Body.Trunk`, `Vehicle.Body.Hood`, `Vehicle.Cabin.Sunroof`, `Vehicle.Cabin.RearShade`, `Vehicle.Body.Mirrors`, `Vehicle.Cabin.RearviewMirror`, `Vehicle.Cabin.Light`, `Vehicle.Body.Lights`, `Vehicle.Body.Windshield`, reading `Vehicle.Body.Raindetection`), so each of those domains still has exactly one owner |
| Made of sections, not of one lump | Inside, a section is a unit: its table of signals for the library, its capabilities, its part of the picture and its controls. A section that grows too large can leave and become a plugin of its own without Nina noticing, because her deeds name things of the car (§4.1), never a plugin |
| For Nina | Her tools are named by thing and deed, never by plugin, and each is answered by the plugin that owns the thing. Whether one tool serves a deed over several kinds (open: a window, the sunroof, a shade, the trunk) or each kind has its own is the ontology's plan to propose |
| First step | Read and show for every section: the picture of the car and the card of exceptions. It needs no decision about what may be set, but one about what counts as an exception; it is useful at once. Capabilities follow section by section after the questions of §8 (doors' locks; the exterior lights; the wipers) |

**One picture of the cabin, shared with Climate (owner, 25 December 2026: accepted).** Climate's
full view shows the whole cabin as well, and for the full experience the windows, the sunroof and the wipers are
shown there too, beside the air. Proposed so that nothing is drawn twice and no plugin needs another to run:

| | |
|---|---|
| One scene | The picture of the cabin is ONE Qt component, drawn once, with a layer for each kind of thing (air, windows and sunroof, shades, wipers, doors, lamps, seats). Its places are the ontology's places (§4.1). Climate's view and the umbrella's view both use it and switch on the layers they show |
| What crosses between the two plugins | State and requests, never drawing. A view shows a thing it does not own from what the vehicle reports of it (read across, §2): Climate's presenter reads a window's position as it reads the air outside. A finger on such a thing is a request to the plugin that owns it, the one request every plugin answers (§5.9), and it is settled and refused there, by the one table of what protects a person |
| Each stands alone | Without the umbrella installed, Climate shows the cabin with the air and what it can read; a touch on a window then says that nothing in this car answers for it. Without Climate, the umbrella shows no air |
| For Nina | Nothing changes: a window is the same thing wherever it is drawn |
| Where the scene lives | Cabin is public, so the scene is drawn new with nothing of the earlier application in it. A private plugin may use a public scene; the other way round it may not. Until the owner has looked at what is drawn, it stays in the private workspace where it is made |

**What changes in the catalogue by it.** §5.3 to §5.7 stay as the definition of each domain, its signals and what
is to settle; they describe sections of one plugin and no longer five plugins. On the screen the catalogue is then:
Climate, Cabin, and the two that explain (Onboard Debugger, Car Manual).

Signal paths below are copied from the installed catalogue; `Row*`, `<side>`, `<zone>` stand for the zones named
with each branch. "Actuator" is VSS's word for a signal that has a target value; that a path is an actuator in the
catalogue does not mean a given vehicle lets it be set.

### 5.1 Climate

**State today: built, for a simulated vehicle only** (`plugins/hvac`, plugin id 3): the driver's and the front
passenger's temperature and the driver's fan can be set, until now through a node beside the Vehicle Observer and from now on by the plugin's own connection (§2); Nina's tools `hvac_now`, `hvac_set`,
warmer, cooler, fan. Tested with the vehicle's stand-in and the simulator; not run on a vehicle or the rig.
A setting the car keeps for itself (fixed) or says nothing of (not known) is refused by the plugin and not handed on
(ivx-hmi `1f6d695`, 25 December 2026).

**Next (owner, 25 December 2026): the first plugin of the catalogue to be made whole.** The owner has a climate
management application from an earlier project, written for Android. Its visual part is ported to Qt as this
plugin's view: its simple view is the collapsed card, its complex view the expanded card. It has many animations,
made from the designers' pictures; they are carried over as animations in whatever way is lightest, and not as half
a gigabyte of pictures. Behind the screen stand the VSS signals, by the plugin's own connection (§2). The plugin
gets a repository of its own. The first piece of work is a measured comparison of web and Qt rendering for its
heaviest animation; the owner's recommendation is Qt. The five gaps of §6.1 are what the implementation must settle.

| | |
|---|---|
| Branch | `Vehicle.Cabin.HVAC`, 31 signals: 7 for the cabin, 3 for each of 8 stations |
| Zones | `Station.Row1..Row4.Driver` and `.Passenger` |
| For the cabin | `AmbientAirTemperature` (the air inside the cabin, measured, read only); `IsAirConditioningActive`, `IsRecirculationActive`, `IsFrontDefrosterActive`, `IsRearDefrosterActive`; `IsAutoPowerOptimize`, `PowerOptimizeLevel` |
| For a station | `Temperature` (Celsius; the catalogue gives no bounds: 16 to 28 degrees by halves is this vehicle's, §2.1), `FanSpeed` (percent), `AirDistribution` (UP, MIDDLE, DOWN) |
| Not in VSS | Automatic mode, zone synchronisation, maximum cooling, automatic recirculation, maximum defrost (§6.1); the climate as a whole on and off; whether a station exists in this vehicle (COVESA's page marks it so too); a temperature measured at a station |
| Next capabilities | air conditioning, recirculation, the two defrosters, air distribution, the rear stations |
| Additional | **Climate profiles**: a named set of station settings, kept in the car's one profile. **Automatic comfort**: a target the plugin holds by ordinary requests (for example from the air outside, `Vehicle.Exterior.AirTemperature`, and which seats are taken: both read across, §2), since VSS has no automatic mode to switch on |
| For Nina | Her climate rules were kept thin on purpose until the full implementation. Every new capability (air conditioning, recirculation, the defrosters, distribution, the rear stations, profiles, the modes of §6.1) needs a deed of its own in her ontology, which is a change of its own with its own tests: scheduled beside the port of the view, not a side effect of it |
| Borders | Seat heating is a Seats signal; windscreen heating is under Wipers' branch (`Vehicle.Body.Windshield.<Front or Rear>.IsHeatingOn`); mirror heating under Mirrors. A person thinks of all of them as "warm": shown together by Cabin Experience, owned where the signal is |

### 5.2 Seats

| | |
|---|---|
| Branch | `Vehicle.Cabin.Seat`, 342 signals: 57 for each of 6 seats |
| Zones | `Row1` and `Row2`, each `DriverSide`, `Middle`, `PassengerSide`; `Vehicle.Cabin.SeatRowCount`, `SeatPosCount`, `DriverPosition` say what the vehicle has |
| Position | `Position`, `Height`, `Tilt`, `Seating.Length`, `Backrest.Recline`, `Headrest.Height`, `Headrest.Angle`, `SeatBeltHeight` |
| Support | `Backrest.LumbarSupport` (and top, mid, bottom), `Backrest.LumbarHeight`, `Backrest.SideBolsterSupport` (and left, right), `Backrest.UpperShoulderSupport`, `Seating.SideBolsterSupportLeft`, `…Right` |
| Warm and cool | `HeatingCooling` (percent, negative cools), also for `Backrest`, `Seating`, `NeckScarf` (with `NeckScarf.FanSpeed`) |
| Massage | `Massage.IsAvailable`, `Massage.SupportedTypes`, `Massage.TypeActive`, `Massage.Level`, `Massage.Status` |
| Sensed, read only | `OccupancyStatus` (UNKNOWN, OCCUPIED, EMPTY), `IsBelted`, `Airbag.IsEnabled`, `Airbag.IsDeployed` |
| The seat's own switches | about twenty `Is…SwitchEngaged` signals: the buttons on the seat. Read, to know that a hand is moving it; never pressed by us |
| Additional | **Memory profiles**: the position and support signals of one seat stored under a name, recalled as a sequence of requests. **Massage programmes**: a course of type and level over time |
| To settle | A seat moves a person. What must hold before the driver's seat moves (the car's state), and before any seat moves backwards (somebody behind it) |

### 5.3 Doors & Windows

| | |
|---|---|
| Branch | `Vehicle.Cabin.Door`, 44 signals: 11 for each of 4 doors. Beside it: `Vehicle.Body.Trunk.<Front or Rear>` (10), `Vehicle.Cabin.Sunroof` (5), `Vehicle.Cabin.RearShade` (3), `Vehicle.Body.Hood` (3), `Vehicle.Cabin.Convertible.Status`, `Vehicle.Cabin.IsWindowChildLockEngaged`, `Vehicle.Cabin.DoorCount` |
| Zones | `Row1` and `Row2`, each `DriverSide` and `PassengerSide` |
| A door | `IsOpen`, `IsLocked`, `Position`, `Switch`, `IsChildLockActive` (read only) |
| Its window and shade | `Window.Position`, `Window.IsOpen`, `Window.Switch`; `Shade.Position`, `Shade.IsOpen`, `Shade.Switch`. A switch takes INACTIVE, CLOSE, OPEN, ONE_SHOT_CLOSE, ONE_SHOT_OPEN. A position does not say which end is open: 0 is the start and 100 the end, and which of them is "closed" is a fact of the vehicle (§5.10); nothing is worked out from a percentage before it is known |
| The sunroof | Its `Position` is measured only (-100 tilted, 0 closed, 100 open); it is moved by its `Switch` alone, which also has TILT_UP and TILT_DOWN. Tilted is not closed |
| Additional | **Convenience actions**: air the car (every window a hand's width), close everything (windows, sunroof, shades), shade the sunny side, tell what is open before leaving |
| To settle | Locks and the opening of doors are access to the car, a different matter from comfort. A window that closes can catch a hand: CLOSING is always the vehicle's own one-shot switch, so that its pinch protection stays in charge, never a position we drive. Opening catches nothing and may be a position, where the vehicle takes one and has said which end is open; "a hand's width" exists only there, and elsewhere airing the car opens the windows fully |

### 5.4 Mirrors

| | |
|---|---|
| Branch | `Vehicle.Body.Mirrors`, 12 signals: 6 for each side; and `Vehicle.Cabin.RearviewMirror.DimmingLevel` |
| A mirror | `Pan`, `Tilt`, `Yaw` (percent), `IsFolded`, `IsHeatingOn`, `IsLocked` |
| Additional | **Position profiles**: stored with the seat memory of the same name and recalled with it; fold when parked. A mirror lowered in reverse is NOT made by us: gear in, mirror down, gear out, mirror back would be a loop of ours in a moving car, which this document refuses for wipers and lights too. Where the vehicle has that function itself, we switch its setting (§6, automatic mirror tilt) |

### 5.5 Cabin Lighting

| | |
|---|---|
| Branch | `Vehicle.Cabin.Light`, 43 signals |
| Zones | ambient light for `Row1` and `Row2`, each side; spotlights for `Row1..Row4`, each side |
| Signals | A colour is "#RRGGBB" by VSS's description, with no list of allowed ones; a colour by name is the plugin's or Nina's to turn into it. `AmbientLight.*.Color`, `.Intensity`, `.IsLightOn`; `Spotlight.*.Color`, `.Intensity`, `.IsLightOn`; `InteractiveLightBar.Color`, `.Effect`, `.Intensity`, `.IsLightOn`; `IsDomeOn`, `IsGloveBoxOn`; `PerceivedAmbientLight` (measured) |
| Additional | **Dynamic colour effects**: colour and brightness by scene, by the time of day, by what plays |
| To settle | An effect that changes many times a second cannot be made of requests through the Databroker and the bus. Either the vehicle has effects of its own that we choose (`InteractiveLightBar.Effect` is such a signal), or ours are slow changes. Which, depends on the vehicle |

### 5.6 Exterior Lighting

| | |
|---|---|
| Branch | `Vehicle.Body.Lights`, 26 signals |
| Signals | `LightSwitch` (OFF, POSITION, DAYTIME_RUNNING_LIGHTS, AUTO, BEAM), `IsHighBeamSwitchOn`; `Beam.Low.IsOn`, `Beam.High.IsOn`, `Running.IsOn`, `Parking.IsOn`, `Fog.Front.IsOn`, `Fog.Rear.IsOn`, `Backup.IsOn`, `LicensePlate.IsOn`, `Brake.IsActive`, `Hazard.IsSignaling`, `DirectionIndicator.Left.IsSignaling`, `…Right…`; an `IsDefect` beside each lamp (10, read only) |
| First function, read only | Which lights are on; a lamp that is defect, said by Nina and listed by the Onboard Debugger |
| Additional | **Welcome and goodbye sequences**: a course of lamps when the car is unlocked or left |
| To settle | The lights a car shows on the road are regulated and belong to the vehicle. A sequence can run only while the car stands and is parked, and the unit may be asleep at the very moment of a goodbye: it may have to be a programme the vehicle runs and we only choose |

### 5.7 Wipers

| | |
|---|---|
| Branch | `Vehicle.Body.Windshield`, 36 signals: 18 for `Front` and for `Rear`; and `Vehicle.Body.Raindetection.Intensity` |
| Signals | `Wiping.Mode` (OFF, SLOW, MEDIUM, FAST, INTERVAL, RAIN_SENSOR), `Wiping.Intensity`; `Wiping.WiperWear`, `Wiping.IsWipersWorn`; `WasherFluid.Level`, `WasherFluid.IsLevelLow`; `IsHeatingOn`; `Wiping.System.*` (the wiper drive: mode, positions, blocked, overheated, error) |
| Additional | **Automatic rain response**: the vehicle wipes by itself in `RAIN_SENSOR`; what the plugin adds is around it: rain begins and a window or the sunroof is open (offer to close, through Doors & Windows), worn blades and low washer fluid said in time |
| To settle | Wiping while driving is the driver's sight. We choose a mode; we are never the loop between rain and wiper |

### 5.8 Occupancy

**Not a plugin.** It has no screen and sets nothing: it is part of what the Vehicle Observer tells about the car,
and an entry here because the catalogue names the domain.

**State today: partly built**: the observer reports seat occupancy for Nina's rules of the cabin (presence only).

| | |
|---|---|
| Branches | `Vehicle.Occupant` (60 signals: 10 for each of 6 seats), `Vehicle.Cabin.Seat.*.OccupancyStatus` and `IsBelted`, `Vehicle.Driver` (6) |
| Signals, all read only | `Occupant.*.Identifier.Subject`, `.Issuer`; `HeadPosition` (6 values); `MidEyeGaze.Azimuth`, `.Elevation`; `Driver.IsEyesOnRoad`, `IsHandsOnWheel`, `AttentiveProbability`, `DistractionLevel`, `FatigueLevel`, `HeartRate` |
| Additional | **Passenger detection and cabin context**: which seats are taken as a fact for every other plugin (the rear stations of the climate are not driven for an empty row; a scene knows the rear is occupied). Presence only: the seat is never read for who sits there (IVX-SEC) |
| To settle | It has no card of its own and sets nothing. Gaze, head position, heart rate and an identity are a person's data: which of them are read at all is the owner's decision, and none is read until then |

### 5.9 Cabin Experience

A service of our own; no VSS branch. **Comfort scenes**: one name for settings across plugins ("rest": seat back,
light low and warm, climate a degree up, radio quiet). **Preferences**: what is liked, kept in the car's one
profile, the account's (the profile plugin, id 22, exists and is switched off; it holds one profile and nothing per
person or seat). A scene is carried out as the ordinary requests of
the plugins it names, each settled on its own, so a scene can be half done and says which half.

To settle: IVX already has an experience layer (L8), a composition of its own with linear logic. As it stands on
main it rules the screen only: what is in the left pane and how large, from the car's state and what is asked to be
shown. It sends no request to a plugin's capability and keeps nothing for a person, so a scene is a new kind of
effect for it, not something it does today under another name. The proposal for the next version, not decided: not
two engines side by side. The logic of a scene (what it asks of whom, in which state of the car, what a hand on a
control ends, which half is done) is rules in L8's composition whose effects are the plugins' ordinary requests; the
plugin Cabin Experience is then the scenes and preferences as data, its card, and Nina's tools. For the experience
layer to ask a plugin for something it needs the one request every plugin answers (a thing, a deed, a value, and
how it ended) in the one vocabulary (§4.1); without it the layer gets a port for each plugin and the vocabulary
splits again. A scene names its things before it begins, each is judged as the deed it is (a recalled memory moves a
seat: §5.2's condition holds for it), and a hand on one of its things ends the whole scene (§2).

### 5.10 Vehicle Integration

What differs from vehicle to vehicle, in one place: (1) **what this vehicle has**: which stations, seats, doors and
functions exist, shown to a person as "this car can". The vehicle says little of it beforehand: `SeatRowCount`,
`SeatPosCount`, `DoorCount`, `DriverPosition`, `Massage.IsAvailable` and `SupportedTypes` for each seat, `AxleCount`,
`Powertrain.Type`, `BodyType`; nothing says which climate stations, mirrors, lamps, shades or a sunroof exist. The
rest is this vehicle's description, kept here: what exists, the bounds and steps the catalogue does not give
(§2.1), which end of a window's travel is closed (§5.3); (2) **extensions**: signals a
manufacturer has beyond VSS, declared as an overlay on the catalogue with the same rules as a standard signal (type,
unit, zone, read grant), and the functions built on them; (3) the mapping from the vehicle's bus to the paths, with
its version. On the lab rig this is where the FlexRay matrix meets the catalogue.

### 5.11 Onboard Debugger

The plugin that reads what the car says is wrong with it, explains it and looks into it.

**State today: begun (25 December 2026), in a private repository; the platform has no service yet that asks the vehicle's control units for their faults (its diagnostic service answers a workshop's tester about our own unit), so the plugin defines the small port it needs and runs on a stand-in until that service exists.**

**Its input is the diagnostic service (owner, 25 December 2026).** The plugin does not connect to the vehicle. The
platform's diagnostic service (Theia) does, and the plugin works with that service: the fault codes, what belongs to
each, and the operations the service offers. The codes and their meaning are specific to a car, as the manual is;
the owner supplies the codes. The VSS signals below are the second source: what the vehicle already publishes as
signals.

| | |
|---|---|
| VSS signals, all read only | `Vehicle.Diagnostics.DTCCount`, `DTCList`; `Vehicle.Service.IsServiceDue`, `DistanceToService`, `TimeToService`; `Vehicle.IsBrokenDown`; the `IsDefect` of every lamp; `IsError` of the assistance systems (ABS, ESC, TCS, EBA, EBD, cruise control, lane departure, obstacle detection, driver monitoring); never their `IsWarning`, which says that the system is warning now (a lane is being left), not that it is faulty; wiper drive faults; `Chassis.*.Brake.PadWear`; `Powertrain.TractionBattery.ErrorCodes`, `StateOfHealth`; `Powertrain.Transmission.ClutchWear`; `Vehicle.ControlUnit.*.Health.*` (66 signals: network, power, temperature, load and software supervision of each control unit) |
| Not in the VSS catalogue | The OBD branch of earlier VSS versions is absent from 6.0 as installed. Freeze frames and the detail of a fault come from the diagnostic service, not from a signal |
| Beside the vehicle | The unit's own faults: what the platform's supervisor and diagnostics hold about our own software. The same plugin can show both, kept apart |
| Additional | **Explains**: a fault code in plain words, how serious, whether to drive on. **Researches**: looks the fault up, first in the Car Manual (§5.12), then, if the owner allows it, outside; keeps a history of faults with the car's state when each appeared, so that "it happens when cold" can be seen. A code is not a thing of the car: the owner's table of codes says which thing a code belongs to, and where it does, the debugger joins it to that thing's own state (a lamp that reports defect, §4.1) |
| To settle | What leaves the car when a fault is researched outside (the code, the model of the car; never the vehicle's number). It reads and tells; it clears no fault and resets nothing |

### 5.12 Car Manual

The vehicle's manual as something Nina can look things up in: a question is answered from the passages found, with
the chapter and page it read, and "the manual does not say" when it does not.

| | |
|---|---|
| Signals | None of a domain. The right manual is chosen by `Vehicle.VehicleIdentification.Brand`, `.Model` and `.Year`, and never by `.VIN`, which is in the same branch and is not read |
| Parts | The manual as a data package for one vehicle model, prepared outside the car (text, pictures' captions, tables; cut into passages with their place); a search over it in the car; one tool for Nina: find the passages for a question |
| Additional | Asked by the Onboard Debugger for a warning light or a fault; asked by any plugin's "how do I" |
| To settle | Whose manual and by what right: a manufacturer's manual is its own work and cannot lie in a public repository; the package is the client's. Whether the search runs in the car without the network (then the index and a small search are on the unit) or needs it. The manual's language and the language of the answer |

## 6. The gaps against Android Automotive

The owner set Android Automotive's vehicle properties beside VSS (25 December 2026). Little is missing, and what is
missing is of one kind: VSS has the things (a temperature, a seat position, a mirror), Android also has the modes
and behaviours over them. The right column is this document's check of each row against the catalogue installed in
the image.

| Android Automotive capability | Its property | VSS has | The gap | In the installed VSS 6.0 |
|---|---|---|---|---|
| Automatic climate mode | `HVAC_AUTO_ON` | HVAC signals | What "automatic" means | No signal for it |
| Dual-zone synchronisation | `HVAC_DUAL_ON` | Temperature per zone | Zones held together | No signal for it |
| Maximum cooling | `HVAC_MAX_AC_ON` | Air conditioning | A mode of its own | No signal; `IsAirConditioningActive` only |
| Automatic recirculation | `HVAC_AUTO_RECIRC_ON` | Recirculation | An automatic mode | No signal; `IsRecirculationActive` only |
| Maximum defrost | `HVAC_MAX_DEFROST_ON` | Defrost signals | A mode of its own | No signal; `IsFrontDefrosterActive`, `IsRearDefrosterActive` only |
| Seat easy access | `SEAT_EASY_ACCESS_ENABLED` | Seat position | A convenience behaviour | No signal for it |
| Seat memory | `SEAT_MEMORY_SELECT`, `SEAT_MEMORY_SET` | Seat signals | Storing and recalling a profile | No signal for it |
| Automatic mirror folding | `MIRROR_AUTO_FOLD_ENABLED` | `IsFolded` | The setting "fold by itself" | `IsFolded` can be set; no setting for automatic |
| Automatic mirror tilt | `MIRROR_AUTO_TILT_ENABLED` | Mirror position | The setting "tilt by itself" | No signal for it |
| Child lock | `DOOR_CHILD_LOCK_ENABLED` | Door signals | Setting it | `IsChildLockActive` is read only; `Vehicle.Cabin.IsWindowChildLockEngaged` can be set |

Every row is "additional functionality" in the catalogue's sense, and each can be closed in one of two ways. Which
one is decided per vehicle and written down by Vehicle Integration (§5.10):

- **The vehicle has the mode itself** (its climate controller has an AUTO button; the seat has memory keys). Then it
  is a state of the vehicle that a hand can change beside us, and we must see it: an **extension signal** over VSS,
  read and set by the plugin that owns the domain, like any standard signal.
- **The vehicle does not have it.** Then the plugin makes it of standard capabilities and keeps the mode itself.

### 6.1 Climate, which is first

| Gap | If the vehicle has it | If not: how the plugin makes it | To settle |
|---|---|---|---|
| Automatic mode | Extension: automatic on/off for the cabin or a station; while it is on, fan and distribution are the vehicle's and are shown as such | The plugin holds a target temperature and moves fan and distribution by requests (the "automatic comfort" of §5.1) | A hand on the fan ends automatic: for the zone or for the cabin? |
| Zone synchronisation | Extension: synchronisation on/off | Each change of the driver's station is repeated for the stations held to it; a hand on another station ends it for that one | Which stations follow: the front passenger only, or the rows too? |
| Maximum cooling | Extension | Air conditioning on, lowest temperature, fan 100 %, recirculation on; what was set before is kept and put back when it ends | |
| Automatic recirculation | Extension (it needs the vehicle's air sensor) | Not made by the plugin: there is nothing in VSS to decide it from. Shown as "not in this car" | |
| Maximum defrost | Extension | Front defroster on, fan 100 %, air conditioning on, distribution UP; what was set before is put back when it ends | Android's own alignment (COVESA's climate page) sets this property beside `IsFrontDefrosterActive` alone |
| Climate on and off | Extension (Android has it as a property of its own, HVAC_POWER_ON; VSS has no such signal) | Off: every station's fan to 0 and air conditioning off, what was set before kept; on: put back. A hand on a fan while it is off switches it on | Do the defrosters stay as they are when the climate is switched off? Proposed: yes, they are for seeing |
| Air to more than one place at once | Extension: VSS's `AirDistribution` takes ONE of UP, MIDDLE, DOWN, while a car commonly lets them be combined (Android's HVAC_FAN_DIRECTION is a set of bits) | Not made: without the extension the three directions are one of three, and choosing one ends the other | The extension's form (a list of directions for a station) is Vehicle Integration's (§5.10) |

"What was set before is put back" needs a keeper: if the plugin is started anew while maximum defrost or maximum
cooling runs, what was set before is gone unless it was written down. It is kept in the profile's store; where it
was not, the mode ends as "not put back" and says so.

For the port of the owner's application this gives the rule of work: every control on its screen is one of three: a
standard capability, one of the modes above, or something neither has, which is then listed here before it is
built.

### 6.2 Android Automotive's domains beside the vehicle's signals

The owner's second table (25 December 2026): domains Android Automotive has as part of its vehicle interface that
are not, or not wholly, a matter of VSS. They are worth examining because each is something a head unit must have
from somewhere. The right columns are this document's: what the installed catalogue holds, and where IVX has the
matter today. None of them becomes a vehicle management plugin by this table; where IVX's answer is thin, that is
said.

| Domain | Android Automotive has | COVESA's relation (owner's table) | In the installed VSS 6.0 | Where IVX has it |
|---|---|---|---|---|
| Display | Display units, display configuration | Related information, no complete display management | `Vehicle.Cabin.Infotainment.HMI`: `Brightness`, `DayNightMode`, `DisplayOffDuration`, `IsScreenAlwaysOn`, `FontSize`, the units and formats (17 signals) | The compositor and IVI Core for the surfaces; the Settings and Screen plugins for what a person sets. Units and day/night are not taken from VSS today |
| Audio | Audio hardware configuration and its vehicle properties | Infotainment signals, not Android's audio management | `Infotainment.Media.Volume`, `Media.Audio.Balance`, `Bass`, `Fade`, `Treble`; `Navigation.Volume`, `Mute` | The audio service (IVX-AUD): turns, zones and levels are its own state. IVX-VEH-001 keeps volume out of VSS on purpose, so that no loop arises between the mixer and a signal |
| Power management | The vehicle's power state and power policies | Some related state signals | `Vehicle.LowVoltageSystemState`, `Vehicle.LowVoltageBattery.*`, `PowerOptimizeLevel` and `IsAutoPowerOptimize` (vehicle, cabin, body, infotainment) | The observer sets the car's state in the platform's State Management from speed, gear and readiness (IVX-EXP §9). Power policies (what is switched off, in what order, when the car sleeps) are not written yet |
| User management | The first user, switching users | Not a domain of vehicle signals | `Vehicle.Occupant.*.Identifier` only | Decided, not running: roles by seat (driver, right seat, rear) from the unit's directional microphone. Today every turn counts as the owner's and no image reads a directional microphone. The profile plugin exists, holds the account's one profile and is switched off. Nobody signs in to the car |
| Diagnostics | Fault codes and diagnostic operations | Related information, no complete interface | `Vehicle.Diagnostics.DTCCount`, `DTCList`, and the fault and health signals listed in §5.11; no operations (clear, read a freeze frame, run a test) | The Onboard Debugger (§5.11) for reading and explaining. Operations are not planned: it clears nothing |
| UX restrictions | Restrictions that depend on the driving state | Related state signals, not Android's restriction model | `Vehicle.Speed`, `Vehicle.IsMoving`, the gear, the parking brake | One driving state for the whole unit, set by the observer, and each plugin's own rule over it (the film stops and is refused while driving). There is no table of restrictions in one place; if the catalogue's plugins each bring rules for "while driving", such a table becomes worth having |

## 7. Order of work, as proposed

| Step | What | Why here |
|---|---|---|
| 1 | Climate made whole: the owner's climate application ported as the plugin's view, the whole HVAC branch behind it, the five modes of §6.1; the capability and zone model written down from it as the pattern | The owner's priority; it exists and has been through every layer once |
| 2 | Vehicle Integration, part (1): this vehicle's description (what exists, bounds, which end is closed) | Every other plugin needs it to know its zones and limits |
| 3 | The car's ontology (§4.1), beside step 1: kinds, places, properties and deeds grounded in VSS 6.0 | Every plugin's part for Nina and Metis is made in it; doing it per plugin first would have to be undone |
| 3a | Seats: heating first, then position and memory | The largest branch; memory profiles are the first real "additional functionality" |
| 4 | Cabin Lighting, as the first section of Cabin that sets something | Visible at once, low consequence |
| 5 | Onboard Debugger, reading only; Car Manual with one manual | Both read only; both are Nina's strength |
| 6 | The umbrella plugin Cabin (§5.0): the picture of the car and the card of exceptions for all its sections, reading only; capabilities section by section after the questions of §8 | One plugin instead of five; reading first needs no decision |
| 7 | Cabin Experience, when two domains can be set | A scene needs something to compose |

## 8. Open, for the owner

| # | Question |
|---|---|
| 1 | Doors: do locking, unlocking and opening belong to this unit at all, or only showing what is open and the windows? |
| 2 | Exterior lights and wipers: set from the unit, or shown only (with faults said)? |
| 3 | Occupancy: which personal signals may be read: identity, gaze and head position, attention and fatigue, heart rate? |
| 4 | The cards: Climate's screen comes from the owner's application. The other plugins have no card in Nina Live to port: who draws them, and where: in Live first, as with every card so far? |
| 5 | The rig: which of these domains does its FlexRay really carry? The catalogue's first vehicle matrix is made from that list |
| 6 | Car Manual: which vehicle's manual, and may we use it? |
| 7 | Onboard Debugger: may a fault be researched outside the car, and with what sent? |
| 8 | Climate and the Onboard Debugger come from the fleet's depot (§2). The other plugins of the catalogue: part of every image, or installed for a vehicle in the same way? |
| 9 | Climate's two questions of §6.1: what a hand on the fan ends, and which stations follow in synchronisation |
| 11 | From §6.2: the car's power policies (what is switched off, in what order, when the car sleeps). Wanted now, beside the catalogue? (The other thin place, one table of what is restricted while driving, is answered by §2: the one table of what protects a person) |
| 12 | The umbrella (§5.0): named Cabin on the screen, seats inside it simplified (decided 25 December 2026). Open: do the readings of "This car" (range, tyres, service) show under Cabin, or are they Nina's to tell until they get a screen of their own; do the scenes of Cabin Experience show there? |
| 13 | The shared picture of the cabin (§5.0): decided, public and drawn new; the owner looks at it before it leaves the private workspace |

## 9. Sources

- The installed catalogue: `vss_6.0-agl.json` of image `agl-ivi-demo-qt-ivx-emu-20261224210027`; the counts and paths above were taken from it on 25 December 2026.
- COVESA, Capabilities project: [Climate Capability Details - VSS Alignment](https://covesa.atlassian.net/wiki/spaces/WIK4/pages/39066019/Climate+Capability+Details+-+VSS+Alignment), [Seat Capability Details - VSS Alignment](https://covesa.atlassian.net/wiki/spaces/WIK4/pages/39066673/Seat+Capability+Details+-+VSS+Alignment), [Common Vehicle Interfaces - Capabilities](https://covesa.atlassian.net/wiki/spaces/WIK4/pages/39074521/Common+Vehicle+Interfaces+-+Capabilities). The climate page was read on 25 December 2026 (last changed March 2024); the other two are named from it and not yet read.
- The comparisons with Android Automotive in §6 and §6.2: the owner's two tables of 25 December 2026; the property names are his and were not checked against Android's own list here.
- IVX-VEH-001 v0.1 for the observer and the first capability.
- The review of this document by the ontology's author (subject s-239a6e49, `steps/review.md`, 25 December 2026): its findings are taken in above.
