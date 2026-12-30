# IVX — M4, telephony: technical specification v0.2

| Field | Value |
|---|---|
| Document | IVX-IMP-003 v0.2 (telephony) |
| Date | 27 December 2026 |
| Status | Proposed. Replaces sections 2 to 6 of [IVX-IMP-003 v0.1](IVX_M4_Phone_Plan_and_Spec_v0.1.md) where they differ; v0.1's amendments A1 to A9 stand |
| Reads with | [M4 plan v0.1](IVX_M4_Phone_Plan_and_Spec_v0.1.md), [IVX-EXP 10.1](../IVX-EXP/IVX_Experience_Orchestration_v0.2.md) (the ring, `CallWord`), [IVX-CON](../IVX-CON/IVX_Connectivity_v0.1.md), [IVX-AUD](../IVX-AUD/IVX_Audio_Architecture_v0.1.md), [IVX-HMI §19](../IVX-HMI/IVX_HMI_Architecture_v0.2.md) (plugins), [IVX-PRJ-001 §5.2](../IVX-PRJ/IVX_Smartphone_Projection_v0.1.md) (one Bluetooth owner) |
| Source taken from | [github.com/trailcurrentoss/TrailCurrentGodwit](https://github.com/trailcurrentoss/TrailCurrentGodwit) at commit `c63285a4e21ef073a00bd27c37c37ab3ef57e051`, MIT licence (section 1) |

The owner, 27 December 2026: "M4 is telephony part. start subagent to create spec for it from MIT code on partner
repo." This is that specification. It keeps the design of v0.1 and the owner's decisions of 25 December, and builds
the phone from a working head unit's telephony instead of from nothing.

## 1. The partner repository and its licence

TrailCurrentGodwit is a Qt 6 head unit on **AGL Vimba 22.0.0** (Yocto wrynose), the same AGL release IVX builds on. It
calls over Bluetooth hands-free today: BlueZ for the link, oFono for the calls, obexd for contacts, PipeWire and
WirePlumber for the sound, all reached over D-Bus from its single HMI process.

**Licence, checked file by file on 27 December 2026.** The top `LICENSE` is MIT. `THIRD_PARTY_LICENSES.md` lists the
files that are not, and none of the telephony sources is among them. They carry no header of their own, so the top
licence covers them.

| Path in Godwit | Licence | Taken? |
|---|---|---|
| `hmi/src/ofono.{h,cpp}` (79 + 331 lines) | MIT | Logic ported (section 3) |
| `hmi/src/bluez.{h,cpp}` (178 + 904 lines) | MIT | Logic ported, the pairing agent and the Bluetooth power and bond handling only |
| `hmi/src/phonebook.{h,cpp}` (83 + 468 lines) | MIT | Logic ported: the PBAP steps and the vCard reading |
| `hmi/qml/apps/PhoneApp.qml` (226), `CallView.qml` (66) | MIT | As a reference for our two faces; not copied (our shell, our layout) |
| `hmi/qml/Intents.js` (372), the call part of `hmi/qml/Hmi.qml` (3941 in all) | MIT | Read only: Nina understands by her model, not by patterns |
| `os/meta-godwit/recipes-connectivity/bluez5/bluez5_%.bbappend`, `files/godwit.conf` | MIT | Settings adapted into meta-ivx |
| `os/meta-godwit/recipes-connectivity/bluez5/files/0001-gobex-…patch` | **GPL-2.0-or-later** (a BlueZ change) | Not copied. Its fix, a crash when the transport closes, is to be asked of BlueZ upstream or carried under BlueZ's own licence in the BlueZ recipe. Recorded as a risk |
| `os/meta-godwit/recipes-godwit/godwit-hmi/files/godwit-hmi-dbus.conf`, `godwit-obexd.service` | MIT | The pattern adapted (section 5) |
| `os/meta-godwit/recipes-multimedia/pipewire/pipewire_%.bbappend`, `wireplumber/files/62-godwit-mic.conf` | MIT | Adapted: they close our echo canceller gap (A4) |
| `os/boards/dragon-q6a/…/0001-Bluetooth-btusb-Use-16-bit-SCO-alt-setting…patch` | **GPL-2.0-only** (a kernel change) | Not copied. A board matter for the Dragon Q6A (M6): wideband SCO through a USB controller. Noted under risks |
| `hmi/src/messages.cpp` (626), MAP | MIT | Not taken: messages come after calls, on the owner's word |

What we take carries the MIT notice: `Copyright (c) 2026 TrailCurrent Open Source`, with the permission text, in
the phone plugin's `NOTICE` and in each file that holds a substantial ported part. That file's head names the Godwit
path and commit it came from.

## 2. What Godwit has, read from its code

| Area | What is there | State |
|---|---|---|
| Calls (`Ofono`) | Watches `org.ofono.Manager` for modems and uses the HFP modem of the connected phone; follows `VoiceCallManager` `CallAdded`/`CallRemoved` and each `VoiceCall`'s `PropertyChanged`; `Dial`, `Answer`, `Hangup` (declines a ringing call when none is active), mute through `CallVolume`; one list of calls with oFono's states (incoming, waiting, dialing, alerting, active, held); retries the system bus until it is up | Works on its boards by its own README ("calls show and can be answered, dialled and ended") |
| Bluetooth (`Bluez`, `BluezAgent`) | Adapter power (through ConnMan where it owns rfkill); paired phones with connected state; pairing started from the phone: the unit becomes visible, both sides show six digits, Yes on the unit; `Trusted` set after pairing so the phone reconnects without asking; an `org.bluez.Agent1` that refuses services for unpaired devices; reconnects the last phone; AVRCP player and A2DP | Works; A2DP and AVRCP are music, not M4 |
| Contacts (`Phonebook`) | PBAP through obexd on the system bus: `pb` (contacts, with FN, N, TEL, ADR) and `cch` (recent calls); reads again every 10 minutes and when Phone opens; `nameFor(number)` for a ringing number | Works; the vCards are written to `/var/cache/godwit` and removed after reading |
| The views | Phone app (contacts, recents, keypad), the call view (initials, name, time, mute, end), a ring on the encoder: press answers, turn silences, hold ends | Works; demo data off the head unit |
| Voice | Its assistant matches "call NAME" and similar by patterns, finds the contact, and calls through the same `Calls.dial`. The wake word is off for the whole of a call, ring included | Works; differs from our rule during the ring (section 6) |
| Sound | AGL's system-wide PipeWire with its Bluetooth WirePlumber instance (HFP through oFono, A2DP); a WebRTC echo canceller in front of the microphone, its reference the default output's monitor | Works; no measurement of the echo is published |
| BlueZ settings | Device class `0x200420` (car audio); `ControllerMode = bredr` (an iPhone leaves the LE key exchange unanswered after a dual-mode pairing and the phone reports failure); `bluetoothd --noplugin=hostname` (the plugin replaces the class with a computer's) | Works |
| Tests | None for telephony (its tests are for CAN, levelling, the mixer, solar) | Unit tests are ours to write |

## 3. Architecture in IVX

**One phone plugin, `ivx-phone`, in a repository of its own** (`ivx-dev/ivx-phone-plugin`, Apache-2.0 with the MIT
notice for the ported parts), packaged as `ivx-plugin-phone` and published to the fleet's depot like every other
plugin ([IVX-PLT-REL](../IVX-PLT/IVX_Plugin_Release_v0.1.md); IVX-HMI §19: a C++ plugin, its process a Theia node, no WASM). Its parts:

| Part | What it is | From Godwit |
|---|---|---|
| The presenter, `system.phone` (a Theia node, C++, no Qt) | The only speaker of D-Bus for the phone: BlueZ (`Adapter1`, `Device1`, `Agent1`, `ProfileManager1`), oFono (`Manager`, `Modem`, `VoiceCallManager`, `VoiceCall`, `CallVolume`, `Handsfree`, `NetworkRegistration`, `HandsfreeAudioManager` and `HandsfreeAudioCard` read only) and obexd (`Client1`, `PhonebookAccess1`). Through `sd-bus`; tells its state as Artheia messages; takes deeds as Artheia operations | `Ofono`'s modem choice, call list and its states; `Bluez`'s pairing flow, agent rules, trust and reconnect; `Phonebook`'s PBAP steps, retries and vCard reading. Ported from QtDBus to sd-bus: the logic and its edge cases are kept, Qt is not |
| The view (a Qt library loaded by the shell) | The card, SIMPLE and FULL faces at 455, 910 and 1280 wide (section 7) | `PhoneApp.qml` and `CallView.qml` as references for what a call screen needs |
| Nina's part (`nina/`) | Her tool lines and prompt for the phone (section 8) | None |
| The image's part (a layer in the plugin's repository, and settings in meta-ivx) | bluez5, ofono, obexd on the system bus, PipeWire's WebRTC echo canceller, the D-Bus policy for the plugin's user | Section 5 |

**The D-Bus ruling (revisor, 27 December 2026, replacing the ruling v0.1 asked of ivx-controller).** Everything of
ours meets anything else of ours as Artheia messages. BlueZ, oFono and obexd speak only D-Bus, so the phone
presenter speaks it to them, in this one process. Nothing else of ours speaks D-Bus to them, and no bridge daemon
stands between: it would add a process and no safety. The audio service keeps its own path to PipeWire.

**How it is started and installed (revisor, 27 December 2026, on ivx-image's step 7).** D-Bus decides by user, and Theia's
supervisor runs its children as one user; so the presenter is a systemd unit with a user of its own, `ivx-phone` (as
`google` is), and stays a Theia node over TIPC. Its system part (the unit, the user, the D-Bus rights, obexd's system unit
with `--plugin=bluetooth,mns`, the smallest set obexd starts with) comes in the bundle as `ivx-phone-system`; the plugin is in
the depot for cars that have that part, as the climate is. oFono's own rule that whoever sits at the console may call is
taken out: only `ivx-phone` (and `pipewire` for the sound) reach the three daemons.

**The call's sound (revisor, 27 December 2026, on claudia's reading of oFono 2.19).** oFono lets only its registered audio
agent connect a card, and the link ends when the agent closes its socket. In the image the agent is WirePlumber, which does
CVSD and mSBC and the PipeWire nodes, with the echo canceller on that path. It stays so: `SoundTo` is asked of `ivx-audiod`
(the CALL role's route: car or handset), which carries it out through WirePlumber (the Bluetooth card's profile on for the car,
off for the handset); the presenter never connects a card itself, and shows the phone's report as the state. The adapter,
pairing and bonds are the phone plugin's; the card's profile is the audio service's, and the SCO link WirePlumber's. The ask is the audio node
port's `Route` (`CallRouteAsk`), allowed only to the process holding the `Call` role while its turn is granted; with no
phone's card the answer is `FOCUS_NO_CARD`, and the presenter answers `SoundTo` REFUSED with that reason. `ivx-audiod`
writes no links: the echo canceller's place is the image's WirePlumber configuration (meta-ivx, ivx-image), which takes
`Call` and `Communication` streams and the HFP nodes through PipeWire's `webrtc-echo-cancel` (revisor, 27 December 2026,
step 6).

**One Bluetooth owner (IVX-CON §4, IVX-PRJ-001 §5.2).** The phone presenter owns the adapter: power, visibility,
pairing, bonds, the agent. Nothing else sets an adapter property. For M5 it offers one operation,
`RegisterProfile {uuid, role}`. Projection's wireless start asks with Android Auto's RFCOMM UUID and receives the
connection's file descriptor, so the projection engine never talks to BlueZ itself. (The engine found in M5's reading
sets Powered, Discoverable and Pairable and registers its own profile; that is patched out there.) This operation is
specified now and built when M5 needs it.

## 4. The model

As v0.1 section 3 (`Now`, `Call`, `Dial`, `Answer`, `Decline`, `HangUp`, `Hold`, `Swap`, `Tones`, `Mute`, `SoundTo`,
`Contacts`, `Recents`, `PairingOpen`, `PairingConfirm`, `Select`, `Forget`), with these changes from Godwit's reading:

| Change | Why |
|---|---|
| `Call.state` follows oFono's six (INCOMING, WAITING, DIALLING, ALERTING, ACTIVE, HELD) plus ENDED with a reason; DIALLING is shown from our asking until oFono's own call object exists | Godwit's mapping, with v0.1 rule 1 (nothing drawn as done before the phone says so) |
| `Decline` is its own operation; `HangUp` never declines | Godwit's `hangup()` does both; one deed per name keeps Nina's tools and the audit clear |
| `Mute` is `ivx-audiod`'s, on the car's side: the node port's `Mute` (`CallMuteAsk`), only for the holder of the `Call` role while its turn is granted, and it ends with the turn | oFono 2.19's hands-free driver has no mute (`drivers/hfpmodem/call-volume.c`: `.mute = NULL`), so `CallVolume.Muted` is NotImplemented on every phone (ivx-image's reading) and is not used. The service sets Props mute on the echo canceller's source `ivx.call.source`, else on the call's recording stream, never by unlinking; `muted` in the state is the service's answer |
| `Contacts` rows carry no address field | Godwit reads ADR for directions to a contact; not in M4 (section 9) |
| `Now.contacts` is READY, NOT_OFFERED, REFUSED or FAILED, and the read is retried as Godwit does: when the phone connects, when the person opens the phone, and every 10 minutes while connected | A phone sends no word of a changed contact (Godwit's finding) |

Enums begin at 1, 0 is UNSET. The ledger's id for `system.phone` is the next free one, given by `ivx`.

## 5. The image

| Piece | IVX | From Godwit |
|---|---|---|
| BlueZ | `Class = 0x200420`, `ControllerMode = bredr`, `bluetoothd --noplugin=hostname`; the name phones see is IVX's | `bluez5_%.bbappend`, `godwit.conf` |
| oFono | In the image already; the HFP hands-free role | `ofono` in the HMI's RDEPENDS |
| obexd on the system bus | A system service run as the phone plugin's user, `Type=dbus`, `BusName=org.bluez.obex`. **Its files go to `RuntimeDirectory=ivx-phone` (tmpfs, mode 0700), never a cache on disk.** Each vCard file is read and unlinked at once | `godwit-obexd.service`, with Godwit's `/var/cache/godwit` replaced by memory (section 9) |
| D-Bus policy | The plugin's user may send to `org.bluez`, `org.ofono`, `org.bluez.obex` and own `org.bluez.obex`; no one else of ours may | `godwit-hmi-dbus.conf`, narrowed to the plugin's user |
| PipeWire, WirePlumber | AGL's Bluetooth WirePlumber instance with the oFono HFP backend; **PipeWire's `webrtc-echo-cancelling` PACKAGECONFIG and the echo-cancel module with WebRTC's canceller** in front of the microphone, its reference the rendered output | `pipewire_%.bbappend`, `62-godwit-mic.conf`. This answers A4: the image today has only the null canceller |
| The audio service | The `Call` role (it ducks music and prompts, pauses Nina, nothing ducks it); the call's route, car or handset, set on the Bluetooth card on the Call holder's ask; no links of its own | v0.1 section 2; Godwit routes by WirePlumber's policy, and so do we, for the canceller |

The echo canceller's place and its settings are the image's WirePlumber configuration (meta-ivx), not `ivx-audiod`'s,
which writes no links (revisor, 27 December 2026, step 6). It can serve Nina's microphone too once that switch has the
owner's word (A1, A5).

## 6. The ring, the call and Nina

The owner's decisions stand as they are written in v0.1's amendments and IVX-EXP 10.1:

| Decision | How it is built |
|---|---|
| A ring mutes Nina (A5) | At the first credible ring the audio service ends her `Wake` route with the reason `Ringing`; her voice has no turn |
| Voice commands to Nina while the phone rings, OK; rejecting is one of them (A7) | She asks for `CallWord` at once and is granted it for the whole ring; after her name her core offers `phone_answer` and `phone_decline` and nothing else. **Godwit differs here: its wake word is off for the whole call, ring included.** We keep our rule |
| A press of the rotary encoder accepts (A5) | The dial's press during a ring is `Answer`, as Godwit's encoder does; turning does not decline (Godwit turns to silence the ring: we take that, silence only) |
| Nina does not listen during a call (A7) | When the call is answered or the ring ends, the service ends the `CallWord` route; during an active call she has no grant. After the call she waits for the one event and asks for `Wake` again (A2) |
| One lab phone with the test account (A8) | The phone's data is the test account's; it is named in no repository |
| Pairing only parked | `PairingOpen` is refused unless the car is parked (a row of the one conditions table) |

**No plugin change during a call (revisor, 27 December 2026, on ivx-image's inventory).** Installing, removing or updating
any plugin restarts units of the bundle and, today, PipeWire with them: it would cut a call. So the bundle waits while a call
is on (it asks the phone presenter's state) and goes on when the call has ended; and PipeWire is restarted only when its own
settings changed (ivx-image's change to `ivx-bundle`, with a host test and its control).

The echo canceller of section 5 is a condition of `CallWord` (IVX-EXP 10.1): without it a word to her can only be said
in the ring's pauses.

## 7. The views

One state, two faces, the shell's classes (the layout rule): the collapsed card on Home, SIMPLE at 455 wide, FULL
from two thirds (910) on, as IVI Core shows a view. No favourites (nothing kept: the owner); the idle face shows the last
five calls. A call in progress is shown at every size. The presenter asks Theia's State Management whether the car is
parked, as IVI Core's CarWatch does (one judge: the vehicle observer, IVX-HMI 20.6); no answer or Unknown is not parked,
so pairing stays closed. `Car` is the stand-in's, refused when State Management answers. What each shows is v0.1 section 3's table. From Godwit's call screen we take what it shows that
v0.1 did not name: the caller's initials when no picture exists, "Calling NUMBER" while dialling, "Mic muted" beside
the time, and in a ring the hint of the dial's press. The ring comes to the front through the shell and L8 (one
logical call view, EXP-T21, T22), never through a window of the plugin's own.

## 8. Nina's tools

As v0.1 section 3: `phone_now`, `phone_find {name}`, `phone_call {contact or number}`, `phone_redial`,
`phone_answer`, `phone_decline` (the last two only under `CallWord`). `phone_hang_up` is not a tool: she does not
listen during a call. What Godwit's patterns cover tells us the phrases her prompt must expect ("give NAME a call",
"call NAME on the mobile", "call NAME back", a number said as digits). Her model understands them, the tool lines
describe them, and claudia counts them at M6. When a name has more than one match, or the match is weak, she asks
with a choice card. A cut-short "yes" never dials.

## 9. What we do not take, and why

| Not taken | Why |
|---|---|
| Godwit's single HMI process, its windows and its encoders' screens | Our shell owns the screen and L8 the activities; the phone is a plugin |
| Contacts' addresses (ADR) and directions to a contact | Not in M4; a later step with Navigation, on the owner's word |
| vCards and contacts in a cache on disk (`/var/cache/godwit`) | The owner's rule: contacts, favourites and history in memory only, while the phone is connected. Ours go to tmpfs and are unlinked at once |
| Messages (MAP, `messages.cpp`) and dictation | After calls, on the owner's word (v0.1 question 6) |
| The phone's music (A2DP, AVRCP) | Not in M4 (v0.1 section 1) |
| The intent patterns (`Intents.js`) | Nina understands by her model and her tools |
| The two GPL patches (gobex crash, btusb SCO alt setting) | Not MIT; each belongs with its upstream (BlueZ, the kernel) and its own recipe if carried |

## 10. The plan

No new agent: revisor writes the model, the rulings and reviews; claudia implements and tests; ivx-image builds the
image's part. Testing campaigns (guest, rig, a real phone, claudia's counts) are **M6's**, by the owner's word of
27 December ("leave testing for milestone 6"). Every step below brings its unit tests, each with a control.

| # | Step | Who | Size | Needs | Done when |
|---|---|---|---|---|---|
| 1 | The inventory in a guest of the accepted image: which of bluetoothd, ofonod, obexd run, WirePlumber's HFP backend, the echo-cancel module and its canceller | ivx-image | hours | nothing | a page of facts on the subject |
| 2 | The model in `.art` (section 4), the ledger's id, the repository `ivx-phone-plugin` with the MIT notice, Nina's tool lines | revisor | a day | 1 | the model reviewed; the repository builds alone |
| 3 | The presenter: the ports of `Ofono` (calls), `Bluez` (agent, pairing, trust, reconnect) and `Phonebook` (PBAP, vCards in memory) to sd-bus, against stand-ins of the three daemons on a private bus | claudia | 3 to 4 days | 2 | host unit tests: states, dial once, decline vs hang up, contacts never on disk (a check of the tmpfs path), forget drops memory; each with a control |
| 4 | `RegisterProfile` for M5 (specified, built when M5's wireless step begins) | claudia | hours | 3 | a unit test with a stand-in profile manager |
| 5 | The view: card, SIMPLE, FULL; the ring through the shell; the dial's press | claudia, revisor (the shell's part) | 2 to 3 days | 3 | pictures at 455, 910, 1280 on the host |
| 6 | The audio: the CALL role in the car's configuration; the ring's `Ringing` reason and `CallWord`; the call's route (`CallRouteAsk`) and the HFP card's profile; the WebRTC canceller in the image's WirePlumber configuration (meta-ivx) | revisor (audio service), claudia | 2 days | 3; the capture operations (A1) | host unit tests of the role and the routes |
| 7 | The image: bluez5 settings, obexd on the system bus with tmpfs, the D-Bus policy, PipeWire's WebRTC canceller, the plugin's package | ivx-image | a day | 3 | the image builds; the plugin installs from the depot |
| 8 | Nina's tools built in, her `CallWord` behaviour | revisor, claudia | a day | 5, 6 | her unit tests |
| — | Guest with virtual controllers and a stand-in phone; the rig with a USB adapter and the lab phone; CON-T01, T02, T04, T07; claudia's counts | claudia, ivx-image | M6 | M6 | M6's ledger |

## 11. Questions for the owner

| # | Question | Recommended |
|---|---|---|
| 1 | The phone plugin's repository public? | Yes, `ivx-dev/ivx-phone-plugin`, Apache-2.0 with the MIT notice; it holds nothing private |
| 2 | The USB Bluetooth adapter for the rig (M6) | One common Bluetooth 5 adapter that Linux drives without a vendor blob |
| 3 | Carry Godwit's two GPL fixes (obexd crash; SCO alternate setting on the Q6A) in their own recipes, under their own licences? | Yes when a run shows the fault on our image; not before |
| 4 | Contacts' addresses for directions to a contact | Later, with Navigation |

## 12. Risks

| Risk | What shows it early |
|---|---|
| obexd crashes when the phone closes the transport (Godwit carries a fix) | Step 3's stand-in cannot show it; the first real phone at M6. The fix is known |
| Wideband SCO through a USB controller (Godwit's Q6A kernel fix) | The Q6A at M6; the Pi 4 and the guest use their own paths |
| An iPhone fails a dual-mode pairing | Godwit's `ControllerMode = bredr` is taken from the start |
| The echo canceller's quality with the car's microphone | Measured at M6; the WebRTC canceller is what Godwit ships |
| The port from QtDBus to sd-bus loses an edge case Godwit handles | Each of Godwit's handled cases (bus not up yet, modem gone during a call, a phone refusing a page, a pairing cancelled) is a unit test in step 3 |

## Attribution

Parts of the phone plugin are ported from TrailCurrentGodwit (https://github.com/trailcurrentoss/TrailCurrentGodwit,
commit `c63285a4e21ef073a00bd27c37c37ab3ef57e051`), under the MIT licence: Copyright (c) 2026 TrailCurrent Open Source.
The full notice goes with the code in the plugin's repository.
