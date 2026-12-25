# IVX — M4, the phone: plan and technical specification

| Field | Value |
|---|---|
| Document | IVX-IMP-003 v0.1 |
| Date | 25 December 2026 |
| Status | Proposed, for the owner's and the agents' reading. Planning only: nothing here is built, run or ordered |
| Reads with | [Roadmap](IVX_Implementation_Roadmap_v0.2.md) §5 (M4), [IVX-CON](../IVX-CON/IVX_Connectivity_v0.1.md), [IVX-AUD](../IVX-AUD/IVX_Audio_Architecture_v0.1.md), [IVX-EXP](../IVX-EXP/IVX_Experience_Orchestration_v0.2.md), [IVX-SEC](../IVX-SEC/IVX_Security_and_Privacy_Architecture_v0.1.md), [Plugin integration plan](IVX_Plugin_Integration_Plan_v0.1.md), [M5, Android Auto](IVX_M5_Android_Auto_Plan_and_Spec_v0.1.md) |

The owner, 25 December 2026: M4 is the phone, M5 is projection with Android Auto only; each gets a plan and a
technical specification. This is M4's. Words marked **to be confirmed** were not established while writing.

## 1. Scope

**M4 is the phone as a plugin of the common shell:** a phone is paired over Bluetooth, calls are made, answered and
ended hands-free with sound both ways, the phone's contacts and recent calls are shown and dialled by name, and Nina
does the same by her tools.

| Of the roadmap's M4 row | Where it stands now |
|---|---|
| Bluetooth pair, HFP, call policy, duplex path | **This document.** Gate ids kept: CON-T01, T02, T04, T07; EXP-T21, T22, T23 (T22 and T24 together with M5); AUD's call role (AUD-T06 passes today only with a role the test gives itself: the car's configuration has none); scenario S03 (a call preempts capture), whose integrated rerun M0 left to M4 |
| "Actual read-only KUKSA observation" and "VEH no-write tests" | **Overtaken.** Plugins read the car through `vehicle/link` today, and by the owner's decision Climate and Cabin set signals. What replaces "no write": one writer per signal (the build's check) and the one conditions table. Not part of M4 |
| "ESP32 real firmware and binding sync" | **Not the phone's.** In the image the dials are a stand-in; the encoder's reader is not built. It belongs with the boards (M0's carried list: a physical dial). **To be confirmed** by `ivx`: what of the firmware exists |
| Scenario S07 (profile change) | The owner has since decided: named sets in the car's ONE profile, nothing per person. A phone's data is the phone's, not a set's. S07's rerun stays owed with `IVX_PROFILES`, which is off; M4 shows only its phone half: on a change of set no contact is shown that the connected phone did not give |

**Not in M4 (proposed, the owner's to change, section 7):** messages (MAP); the phone as a music source (A2DP,
AVRCP: CON-T03 moves with it to a later step, the car has the web radio); two phones at once; conference calls
beyond what the phone itself offers; anything of projection (M5).

## 2. The stack on the image as it is

Found in the accepted image 20261225112949 (its manifest): BlueZ 5.86 with obexd, oFono 2.19, PipeWire 1.6.8 with
its Bluetooth plugin and the HFP codecs CVSD and mSBC, its echo-cancel module, WirePlumber 0.5.14, AGL's own
`phone` application and `libqtappfw` (whose telephony and PBAP paths IVX-CON found disabled). Whether the daemons
run and which HFP backend is switched on: **to be confirmed** in a guest (step 1).

| Part | Choice | Why | Licence |
|---|---|---|---|
| Pairing, bonds, the link | BlueZ (`org.bluez` Adapter1, Device1, Agent1) | It is the image's, and CON §4 names it | GPL-2.0-or-later, a daemon of the base system |
| Calls: dial, answer, end, hold, tones, call waiting | **oFono** as the hands-free unit (`VoiceCallManager`, `VoiceCall`, `Handsfree`, `NetworkRegistration` for signal and operator) | In the image; its call model is whole and old (several calls, hold, tones); the call's control lives outside the sound daemon, so a PipeWire restart (AUD-T24) does not lose the call's state; it has a simulator (below) | GPL-2.0, a daemon; we speak to it, we do not link it |
| The call's sound | PipeWire's Bluetooth plugin with **its oFono backend** (`bluez5.hfphsp-backend = ofono`): the SCO link appears as a source and a sink node; wideband (mSBC) where the phone offers it | One HFP provider only (CON §4: "exactly one"); the sound stays in the graph that `ivx-audiod` rules. mSBC through this backend: **to be confirmed** by a run | MIT |
| Contacts, recent calls | PBAP through obexd (`org.bluez.obex` Client1, PhonebookAccess1): `pb`, `fav`, `ich`, `och`, `mch`, `cch` | In the image | GPL-2.0, a daemon |
| Not taken | PipeWire's own (native) HFP telephony | Younger, and it ties the call's control to the sound daemon. Kept as the way back if oFono's sound path fails on a board | |
| Not taken | AGL's `phone` application and `libqtappfw` | Not a plugin of our shell; its paths are disabled (CON §4) | |
| How our code speaks to them | `sd-bus` (libsystemd, already in the image) from the presenter | No Qt in the presenter, no interpreter | LGPL-2.1-or-later |

**A ruling asked of ivx-controller: D-Bus.** Our rule is "everything of ours is an Artheia node; gRPC only toward
AGL". BlueZ, oFono and obexd speak D-Bus and nothing else. Recommended: the rule's sense is kept by reading it as
"toward the base system, its own interface, in ONE place": the phone plugin's presenter process is the only speaker
of D-Bus for the phone, nothing of ours speaks D-Bus to anything of ours, and the view, Nina and every other plugin
meet the phone only as Artheia messages. No bridge daemon in between: it would add a process and no safety.

**The call's sound in the audio service** (IVX-AUD §6 to §9 and §12 decide the policy and name the logical roles CALL_OUTPUT and CALL_MIC; this is the wiring):

| Moment | What happens | Rule it comes from |
|---|---|---|
| A ring | The presenter tells `ivx-audiod` "ring" for its session. The capture generation advances first: Nina's wake and hearing are fenced, her speech suspended; media ducks or pauses | AUD table "Incoming ring"; S03; EXP-T21 |
| Answered or dialled | The presenter asks a lease for the role CALL (new in the car's configuration, priority above navigation). On the grant `ivx-audiod` links the SCO source to the speakers and the microphone, through the echo canceller, to the SCO sink; if the route fails the call's sound goes to no other device (AUD §12). Media pauses, navigation's prompts are shown and not spoken | AUD table "Answered call"; AUD line "HFP call: exclusive conversational capture" |
| The call ends, however | The lease ends, the links are cut, media comes back only if it was playing by a person's will (HMI-T12, EXP-T20); Nina does not hear again before a new wake | EXP-T23 |
| The sound path fails, the call stands | The call stays on the handset, the screen says where the sound is; one key gives it back to the phone ("private") | CON §4, HFP row |

Nobody but `ivx-audiod` links a node. The echo canceller's reference is the rendered sum, as AUD §11 asks; its
quality with the microphone array is a board's question (section 8).

## 3. The model

One presenter node, `system.phone` (ledger id: the next free, **to be confirmed** by `ivx`; 26 by today's list),
in a repository of its own, `ivx-phone-plugin` (Apache-2.0; proposed public: it holds nothing private). In outline;
enums begin at 1, 0 is UNSET, as in every plugin.

| Message or operation | Holds | Rule |
|---|---|---|
| `Now` (state, told at each change) | adapter on or off; the bonded devices (an opaque id, a label, connected or not); the selected phone's session number; per function READY, NOT_OFFERED, REFUSED, FAILED for calls, contacts, history; signal, battery, operator as the phone gives them; the calls | The one source for the view and for Nina. A new link is a new session; what belonged to the old one is dropped (CON-02) |
| `Call` | id within the session; direction; state DIALLING, ALERTING, INCOMING, WAITING, ACTIVE, HELD, ENDED with why; the other side as number and, if the phone's book has it, name; since when; where the sound is (CAR, HANDSET, NONE) | Only what oFono reports is a state. "Dialling" is shown from our asking, "active" never before the phone says so |
| `Dial {number or contact id, expected revision, request id}` | | Dialled ONCE. No answer in time is UNCONFIRMED and is settled by asking the phone, never by dialling again (CON §3.2) |
| `Answer`, `Decline`, `HangUp {call}`, `Hold`, `Swap`, `Tones {digits}`, `Mute {on}`, `SoundTo {CAR or HANDSET}` | request id, session, the call | Refused with a reason if the call or the session is not the current one. Mute is ours (the microphone's link), the rest is asked of the phone |
| `Contacts {query, from, count}` → rows; `Recents {from, count}` → rows | name, labelled numbers, a contact id valid for this session | Read from memory filled by PBAP while the phone is connected; a page at a time; never the whole book in one answer (SEC-P08) |
| `PairingOpen {seconds}`, `PairingConfirm {device, yes}`, `Select {device}`, `Forget {device}` | | Section 4 |

**The view** (the layout rule: the shell says the class, the plugin has two faces over this one state):

| Where | What it shows |
|---|---|
| Collapsed card on Home | No phone: "No phone" and nothing else. Connected: signal and battery. In a call: who, how long, End |
| SIMPLE (the pane's first step) | Ringing: who, Answer and Decline, large. In a call: who, time, End, Mute, Tones, Sound to the handset. Idle: favourites and the last five calls as large rows, one key to the number pad |
| FULL (the second step and the whole width, the same view wider) | Left: Favourites, Recents, Contacts with letters to jump by, Number pad. Right: the call, or the chosen contact's numbers. A page for devices: pair, select, forget |

A ring comes to the front whatever is shown: that is the shell's and L8's (one logical call view, EXP-T21, T22), not
the plugin's own window; asked of `ivx-plugin` in section 6.

**Rules.**
1. A deed is asked of the phone and is done when the phone's own state says so. Nothing is drawn or said as done before.
2. While a call rings or stands, Nina does not hear (AUD's default; S03). So in a call the deeds are a hand's: the keys on the screen, the dial. After the call she waits for a new wake (EXP-T23).
3. A ring while Nina speaks: she is cut, her open question lapses as it does when her core ends, and she is told after the call that it lapsed, not what was said in it.
4. A call and navigation: no spoken prompt during a call; the turn is shown; a prompt that became stale is dropped, not said later.
5. Calls while the car drives are allowed. Proposed as refused while driving (rows for the one conditions table, the owner's to decide): opening the pairing page, typing a new number on the pad, scrolling the whole contact list. Favourites, recents, answering, ending and the tones' pad inside a call stay.
6. A second call that waits is shown with Answer (the first is held) and Decline; more than the phone offers is not invented.

**Nina's tools, as lines to be said on the subject before they are built and counted by claudia before an image for anybody:**
`phone_now` (is a phone there, is there a call, signal and battery); `phone_find {name}` (at most five matches, name
and label, a number only when asked for); `phone_call {contact or number}` (she says whom, then dials once; more
than one match, or a weak one, is her question card with the matches; a cut-short "yes" never dials);
`phone_redial`; `phone_answer`, `phone_decline` (only while it rings and only if the owner wants her to hear a
"yes" during a ring: section 7); `phone_hang_up` is NOT a tool, by rule 2. Her sentences never read a number or a
name out of the call history unasked.

## 4. Pairing and what is kept

| Matter | Proposal |
|---|---|
| Who opens pairing | A hand on the unit, on the devices page, the car parked. Nina may open the page ("pair my phone") but confirms nothing. **The owner's question** |
| How | Discoverable for 120 seconds, then off by itself. The six digits are shown on the unit and the phone; Yes on both. No fixed PIN, no pairing that the unit accepts alone |
| How many | Five bonded phones, ONE selected and connected for calls. A sixth asks which to forget |
| Coming back | The last selected phone is tried at start and when it comes near, with bounded tries; never a call started or music begun because a link came back. A second phone does not take over during a call (CON §3.1) |
| Contacts | The phone asks its owner whether the car may read them: his "no" leaves calling whole (CON-T04). Read into memory when the phone connects |
| What is kept on the unit | The bond (BlueZ's own store, on the unit's data), the label and that it was the selected one. Contacts, favourites and call history: IN MEMORY ONLY while that phone is connected, gone at disconnect, at forget and at restart, by the owner's rule; in no file, no log, no other plugin, never sent out |
| Forget | Stops reading, drops what is in memory, removes the bond and the wish to reconnect, says that the phone's own side must be removed there |
| Logs | Session and request numbers, states, reasons, times. Never a name, a number, a device's address or a word of sound (SEC-P12) |

## 5. How it is tested

| Tier | With what | Shows | Does not show |
|---|---|---|---|
| Host | The presenter against stand-ins of oFono, BlueZ and obexd on a private bus (native, small; a phone book and calls from a script); the audio service's fixture; L8 | CON-T01's states, CON-T02's one command path and "no dial twice", CON-T04, the model's rules; S03 through the integrated host path; EXP-T21 and T23; the CALL role (AUD-T06 with the car's own configuration) | Bluetooth, sound |
| The image in the emulator, no radio | Two virtual controllers in the guest (BlueZ's `btvirt` over the kernel's virtual HCI) with a "phone" made of a second oFono and its modem simulator (`ofono-phonesim`) in the audio-gateway role, and an obexd as the book. **To be confirmed** by `ivx-image`: the kernel option, both tools in a recipe, whether SCO passes a virtual controller | Real BlueZ pairing and the real oFono and obexd under the plugin; the card, both faces, a ring over another plugin; Nina's tools and claudia's count | Radio, two-way sound if SCO does not pass |
| The rig: a guest with a USB Bluetooth adapter given to it, a real phone | The adapter and phone of section 7 | CON-T01, T02, T04, T07 with a real phone; sound both ways, wideband, the echo; SW T3's phone part | The board's radio and microphone array |
| The Pi 4, its own radio | The board | The same on a board, with the array | |

Each run records, as CON §7 asks: image, adapter, phone and its system's version (in the lab's own record, not in a
public file), profiles negotiated, timings, and logs without names or numbers.

## 6. The plan

Proposed owner of the plugin: **a new agent, `phone`**, as `nav` has navigation; the others give what is theirs.

| # | Step | Who | Size | Waits for | Done when |
|---|---|---|---|---|---|
| 1 | Inventory in a guest of the accepted image: which of bluetoothd, ofonod, obexd run; WirePlumber's HFP backend; kernel options for USB adapters and the virtual HCI; whether `./demo` can give a guest a USB adapter (never the owner's guest) | `ivx-image` | hours | nothing | a page of facts on the subject (the inventory CON §4 asks for before a provider is chosen) |
| 2 | The D-Bus ruling; the repository; the ledger's row; the model in `.art`; Nina's tool lines said | `ivx-controller`, `ivx`, `phone` | hours | the owner's answers 1 to 3 | the model reviewed by `ivx-plugin` |
| 3 | The CALL role in the car's audio configuration, the ring's fence and the capture's hand-over; S03 on the integrated host path | `ivx` (audio), `nina-controller` (her side of the fence) | a day | 2 | AUD-T06 without a role of the test's own; S03 PASS on the host |
| 4 | The presenter against the stand-ins: states, dial once, contacts in memory, forget | `phone` | days | 2 | host tier of section 5 |
| 5 | The view: card, SIMPLE, FULL, the devices page; the ring coming to the front in the shell | `phone`, `ivx-plugin` (the shell's part and L8's one call view) | days | 4, the layout form | pictures at the three sizes; EXP-T21 on the host |
| 6 | The packages and their settings in a layer of the plugin's repository; oFono's backend in PipeWire; the virtual controllers and the stand-in phone as a rig case | `ivx-image` | a day | 1, 4 | a guest pairs with the stand-in and shows a call's states |
| 7 | Nina's tools built in; her silence in a call; the count | `nina-controller`, `claudia` | a day | 5 | claudia's numbers; no image for anybody before them |
| 8 | A real phone on the rig: pairing, calls both ways, sound, wideband, the echo, contacts refused and given, the link lost in a call | `phone`, `ivx-image`, `claudia` | days | the hardware of section 7 | CON-T01, T02, T04, T07 recorded; M4's ledger |

**The first three pieces of work for the next session:** step 1 (`ivx-image`); the D-Bus ruling and the phone
agent's brief with the model's outline (`ivx-controller`); the CALL role and the ring's fence on the host (`ivx`).

**What M5 (Android Auto) will need from here, named and not specified:** (a) the ONE pairing and the list of
bonded phones, and a way for another Bluetooth service of the same phone to be registered beside hands-free
(Android Auto's wireless start begins over Bluetooth); the selected phone is one for calls and projection (CON
§3.1); (b) a call during projection is still THIS plugin's call with the CALL role: one logical call view,
no second answer or dial (EXP-T22), and a verified call survives the projection's end (EXP-T24); (c) the
microphone: the capture service's grant for a call is exclusive, and a projected assistant is another role that the
ring fences like Nina (CON-T07).

## 7. Questions for the owner

| # | Question | Recommended |
|---|---|---|
| 1 | Hardware for the rig: which USB Bluetooth adapter, which phone? | One common Bluetooth 5 USB adapter that Linux drives without a vendor's blob, and ONE Android phone, the same one M5 will use; an iPhone later for the difference in contacts' permission |
| 2 | Who may pair? | A hand on the unit, parked; Nina opens the page and confirms nothing |
| 3 | Contacts and call history on the unit | Only in memory while the phone is connected, as you said; nothing kept, also not favourites |
| 4 | Calls while driving | Allowed; refused while driving: pairing, typing a new number, scrolling the whole list |
| 5 | Does Nina hear during a ring ("answer it") or is every ring a hand's? | A hand's at first; her answering by voice is a second step after the echo is measured |
| 6 | Messages? The phone's music? | Neither in M4; music from the phone as a later step, messages only on your word |
| 7 | A new agent for the phone plugin, and is its repository public? | Yes, `phone`; public, Apache-2.0 |

## 8. Risks

| Risk | What shows it early |
|---|---|
| The call's sound through a USB adapter given to a guest stutters or does not come at all | Step 1 and the first real call on the rig; if so, sound is judged on the Pi only |
| oFono's sound path in PipeWire lacks wideband or breaks on a restart | Step 6's first call; the way back is PipeWire's own HFP |
| Echo with the microphone array: the far side hears itself | The first two-way call on the Pi; measured, not listened to |
| Phones differ: contacts' permission, call waiting, what they report | Two phones' records side by side before anything is called done |
| The D-Bus system bus's permissions for our service user, and the base system changing under us | Step 1 lists the policy files; a rig case fails when a name is gone |

## Amendments after the agents' reading (25 December 2026)

Ruled by ivx-controller on nina-controller's reading; they correct section 3 where it described Nina otherwise than she is in the image today. None asks for work before M4 begins.

| # | Where | Amendment |
|---|---|---|
| A1 | Section 3, "A ring"; section 6, step 3; section 7 | Nothing fences Nina's hearing at a ring today: in every image she reads the microphone herself, the audio service's capture operations are not built, and the switch that would route her microphone through the service is off until the owner's word. The ring's fence therefore needs two things first: the audio service's capture built, and the owner's yes to that switch. It is added to the owner's questions |
| A2 | Section 3, rule 2 and "The call ends" | The car keeps the cloud's wake word, heard through the same microphone (the owner's decision of 22 December 2026). After a call the service gives Nina the route back and she is asleep until her name; she does not stay deaf until a finger. That needs one reason word between the audio service and her that means "ask again when it ends"; today a grant taken from her is held until a person turns her hearing on |
| A3 | Section 3, rule 3 | A question of hers does not lapse at a ring today, and when her core ends a deed that waits for a yes is lost and nobody is told (a known gap, ruled no build). What a ring does to an open question is therefore to be decided with M4, not assumed: the plan's sentence is a proposal |
| A4 | Sections 2 and 8 | **There is no echo canceller in the image today**: PipeWire's echo-cancel module is present with its null canceller only, nothing in the layers configures it, and Nina's microphone is silence while she speaks. A call needs the far end taken out of the microphone, so a real canceller (a recipe change and a measurement) is a piece of work of M4 and a risk of it, found by ivx-image on 25 December 2026 |
| A5 | Section 7 | Decided by the owner on 25 December 2026: Nina's microphone is routed through the audio service (the switch gets his word once the way is built and counted); a ring mutes Nina; a call is accepted by a press of the rotary encoder. The experience's rules for these are written in IVX-EXP |
| A6 | Sections 3 and 7 | The owner on 25 December 2026, on which dial answers, how a call is refused and a press during a call: "from nina voice". Read by ivx-controller as: beyond the press that accepts, a call's commands are spoken to Nina (voice first, as everywhere in IVX). What that asks of the ring's fence, and that she does not listen while a call is on, is written in IVX-EXP; the reading is put back to the owner |
| A7 | Sections 3 and 7 | Confirmed by the owner on 25 December 2026: "Voice commands to Nina while the phone rings - OK"; rejecting the call is a valid command for her. While a call is on she does not listen ("Nina does not listen during a call"). The rules and the change this asks of the audio contract (her name is still listened for during the ring, one narrow grant for a word of the call) are in IVX-EXP 10.1; it needs the echo canceller of A4 |
| A8 | Section 7 | Decided by the owner on 25 December 2026: the lab has **one phone, signed in with the test account, the same account as IVX's own Google login**. So what the phone brings (contacts, calls, its Google applications) is the test account's and nobody's personal data; the phone's account is named in no repository. With one phone, "who may pair" is that phone alone for now. The questions it does not answer keep their recommendations as working rules until he says otherwise: contacts in memory only, pairing refused while not parked, messages and music after calls |
| A9 | Section 6 | The owner on 25 December 2026: "We don't start M4 yet, we integrate in plugin. Until plugin integrated, nothing moves on M4." M4 begins after the defined plugins are integrated in the image (M2); no agent is named for it before that |
