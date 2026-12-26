# IVX — M5, Projection: Android Auto. Plan and technical specification

| Field | Value |
|---|---|
| Document | IVX-IMP · M5 plan and specification, v0.1 |
| Date | 25 December 2026 |
| Status | **Superseded on 26 December 2026 by [IVX-PRJ-001 v0.1, Smartphone Projection](../IVX-PRJ/IVX_Smartphone_Projection_v0.1.md)**, which keeps this document's rules (§4) and replaces its receiver choice, architecture and plan. Kept as the record of 25 December |
| Decided by the owner | M5's projection is **Android Auto only** (25 December 2026). CarPlay is out. The receiver in the lab: **tested on the Raspberry Pi 4** (25 December 2026), so section 7's question 1 is answered yes for the lab, and the first real session is the phone at the board's USB, not a phone passed into a guest. The phone: **one lab phone with the test account, the same as IVX's Google login** (25 December 2026), which answers section 7's question 2 |
| Reads with | [Roadmap §5](IVX_Implementation_Roadmap_v0.2.md#5-milestone-plan-and-evidence-gates), [IVX-CON §5](../IVX-CON/IVX_Connectivity_v0.1.md#5-projection-session-contract), [IVX-AUD §12](../IVX-AUD/IVX_Audio_Architecture_v0.1.md#12-routing-telephony-and-projection), [IVX-EXP v0.2 §10](../IVX-EXP/IVX_Experience_Orchestration_v0.2.md#10-resource-coordination-with-audio-phone-and-projection), the M4 phone plan (written beside this one) |

Marked **TBC** where a fact could not be established today; nothing marked so is to be built on before it is checked.

## 1. Scope

| In M5 | Not in M5 |
|---|---|
| Android Auto shown and operated on the unit, **wired (USB) first**, wireless second | CarPlay (Apple's MFi programme, an authentication chip that is not in the parts list: IVX-CON §1) |
| It is a **plugin of the common shell**, in a repository of its own: a card, a simple view, a full view | A second cockpit, a full-screen mode that removes navigation of the shell |
| Its sound and microphone through the audio service, its calls reconciled with the phone plugin of M4 | The phone itself (pairing, hands-free calls, contacts): M4 |
| A lab prototype on the rig and the Pi 4 | Any unit in a vehicle; any image for other people (asked of the owner each time) |
| | The old row's other half, "Theia process/OTA, journaled package recovery" (SW T6, the S08 rerun): that is Theia's and Mender's work and is in hand elsewhere |

The roadmap's M5 row and SW T4 ("run separately for CarPlay and Android Auto ... a pass for each receiver") are overtaken in one point: there is one receiver. CON-T06, HMI-T13, HMI-T14, AUD-T28, AUD-T30 and CON-T08 stay the measure; CON-T05 (CarPlay) is not planned.

## 2. The receiver

Android Auto's protocol between phone and head unit is Google's and is not published. A car maker or its supplier gets Google's receiver software and has each head unit certified, through an approved test laboratory, under an agreement with Google; a lab that builds no vehicle is not offered this (the agreement's terms: **TBC**, no public page found today). Every open receiver was made by observing the protocol. What follows: it works with today's phones for as long as Google does not change or close the protocol; it carries no approval; it is for the lab and for nobody's car.

| Option | Licence | State | Effort | Risk |
|---|---|---|---|---|
| A. Google's programme (receiver library, certification) | Agreement with Google | The only approved way; needs a car maker or tier-one standing | Not ours to begin | None technical; not available to us now |
| B. **aasdk** (the protocol library: Boost.Asio, libusb, OpenSSL, protobuf) with **our own receiver process and Qt 6 view** | GPL-3.0 (aasdk) | The base of all OpenAuto variants; several maintained forks; Qt-free at its core, so Qt 6 is no obstacle. Which fork is the healthiest today: **TBC** by reading the last year of commits | Medium: sinks for video, audio, input, sensors; days to a first picture | The protocol moves; a fork goes quiet |
| C. OpenAuto whole (f1xpl, and forks such as opencardev's) | GPL-3.0 | A complete head-unit application in Qt 5 widgets/QML with its own windows, audio and settings; wireless start through a "head unit server" in some forks | Low to a first picture on a desk, high to make it a plugin: it is a cockpit of its own | It fights the shell for screen, sound and Bluetooth |
| D. Another open receiver (a Rust crate `android-auto` exists; licence and maturity **TBC**) | TBC | Young | Unknown | No track record |
| E. Google's Desktop Head Unit | Google's SDK terms | A developer's tool to try phone apps on a PC; not a receiver for a product and not for an embedded unit | — | Not usable as ours; useful as a reference picture |

**Recommendation: B.** aasdk as the protocol library inside one receiver process of our own, video into our Qt 6 view, sound into our audio service. OpenAuto (C) is read as the worked example of each sink, not taken whole.

**Licence.** aasdk is GPL-3.0, so the process that links it is GPL-3.0. The owner accepts GPL where a dependency needs it. So: the plugin's repository (`ivx-android-auto-plugin`) is **GPL-3.0** as a whole, the simplest honest form; our Apache-2.0 code (shell, audio service, phone plugin) talks to it only across the process boundary, by Artheia messages, and stays Apache-2.0. The `.art` message definitions of the plugin live in that repository under Apache-2.0 so that others may generate against them. Fixes to aasdk are carried as patches in the repository's layer. Whether GPL-3.0's installation-information clause matters for a unit is a question for a product, not for the lab: noted, not solved.

Google Maps in the unit was declined because its terms forbid embedded vehicle use. Android Auto is another matter: the phone runs Google's applications under the phone owner's terms and the unit only shows and hears them; but an unapproved receiver is for the lab only.

## 3. Architecture

```
 phone ──USB (accessory mode)──┐                         ┌── view library in IVI Core (Qt 6, OpenGL, no web view)
 phone ──Wi-Fi (TCP) ──────────┤  ivx-aa-receiver        │     card · Simple.qml · Full.qml
        Bluetooth RFCOMM start ┘  (GPL-3.0, aasdk)  ◄────┤── presenter node (session, rules)
                                   video ─ decoder ──────┘── frames by dmabuf / shared texture
                                   audio channels ──► ivx-audiod (roles, leases)      microphone ◄── capture grant
                                   sensors ◄── Vehicle Observer (driving, night)      keys, touch, dial ◄── shell
```

| Part | What it is | Notes |
|---|---|---|
| `ivx-aa-receiver` | One native process: aasdk, the TLS session, the channels. No window of its own | Started by Theia's supervisor only when the plugin is installed; nothing Python |
| Presenter node | The plugin's Artheia node: session state and the rules of §4. May live in the receiver process | State, never pixels, goes over Theia |
| View | A library IVI Core loads; shows the decoded picture, sends touch | Frames do not cross Theia: the decoder's buffers are handed to the view (dmabuf into a Qt Quick texture; in the VM a shared-memory copy) |
| Decoder | H.264 from the phone (720p at 30 fps to start) | Pi 4: V4L2 stateful decoder; Radxa: its V4L2/Venus decoder (**TBC** on the image); VM: software (FFmpeg/GStreamer `avdec_h264`) |
| USB | The phone is switched to Android's open accessory mode and re-enumerates | A udev rule for the accessory ids, no other USB endpoints routed (IVX-CON §4); on the Pi 4 the unit is the USB host, which is the right role |
| Wireless (second) | Bluetooth: the phone finds the unit by a service record and exchanges the Wi-Fi details over an RFCOMM channel; then a TCP session over a 5 GHz network the unit offers (access point or Wi-Fi Direct). Details of the exchange and the port: **TBC** against the pinned source | Needs from M4: the pairing, one RFCOMM service registered through the phone plugin's Bluetooth owner (not a second owner of BlueZ). Needs from the image: a 5 GHz access point beside any client Wi-Fi (the Pi 4's radio does one channel at a time: **TBC** whether both can stand) |

**Messages (outline, `.art`, names proposed):**

| Message / operation | Direction | Content |
|---|---|---|
| `Session` (state) | presenter → all | `state`: idle, attached, negotiating, presenting, releasing, failed(reason); `transport`: usb, wifi; `phone_label` as the phone names itself (shown, never used as identity); `generation` |
| `Viewport` (state) | presenter → view | negotiated width, height, margins, density; the view's transform for touch |
| `Start`, `Stop` | shell or Nina → presenter | begin or end presenting; ending never ends a call |
| `Touch`, `Key`, `Rotary` | view / shell → presenter | only while `presenting` and for the current `generation`; a late event is dropped (CON-T08) |
| `NowPlaying`, `NextTurn` | presenter → view | what the phone reports on its media-status and navigation-status channels, for the simple view (availability per phone: **TBC**) |
| audio | receiver → `ivx-audiod` | a stream per channel with its role; the lease is asked before the first sample |
| `Sensors` | presenter ← Vehicle Observer | driving or parked, night; nothing else. No position from our side unless the owner says so |

## 4. Rules

**The two faces (the owner's layout rule).** The shell alone decides the size and tells a class.

| Class | Size | What is shown |
|---|---|---|
| card | Home | "Android Auto": phone attached or not, one key to open |
| simple (the pane's first step) | 455 or 640 by 400 | **Not the projected screen squeezed.** Connection state; what plays (title, artist, play/pause, next); the next turn and distance as the phone reports them; three big keys: Maps, Media, Phone (each opens the full view on that app); "Disconnect" |
| full (second step and whole) | 910 or 1280 by 400 | The projected screen |

**The picture on a 400-high screen.** The phone renders one of a few fixed sizes (800×480, 1280×720, 1920×1080 in the open implementations) and the head unit declares margins that it will not show, with a density; the phone then lays out inside what remains. Proposed: ask for 1280×720 with a vertical margin of 320, which leaves **1280×400**, at a density chosen so that keys are a finger wide (start at 160 dpi, tune by eye). For the pane at 910×400 a horizontal margin of 370 leaves **910×400**. Whether 400 is above the phone's minimum height is the first thing to try (IVX-CON §1 warns of it): **TBC on a real phone**. If the phone refuses 400, the fallback is 800×480 scaled to 667×400 in the middle, with the shell's own keys in the bars; that is HMI-T13's case.

**When the pane changes step.** The margins are told at the start of a session. Proposed order: (1) try to renegotiate the video channel without leaving the session (**TBC** whether today's phones accept it); (2) if not, keep one negotiated size, 1280×400, and at 910 show it scaled to 910×284 with the transport keys in the bars above and below; touch goes through the same transform. Never restart the session for a resize: it stops the music.

**Screen.** The shell owns the screen. Projection is one plugin's view in the pane or the whole width; the shell's edge and the two upper corners stay the shell's; a swipe of two fingers still steps the layout. Nothing of ours is drawn over the projected picture.

**Sound.** `ivx-audiod` owns focus. The receiver's channels arrive as roles: media → *media*, guidance and the phone assistant's speech → *guidance* / *assistant*, system sounds → *notification*, a call → *call*. Ducking is the service's alone: the receiver is told to play at full level and never ducks itself (AUD-T30: if the phone already mixes guidance into media, one attenuation owner is named and no double duck). The phone's own "audio focus" requests are answered from the lease, not the other way round.

**Microphone.** One capture owner at a time. The microphone goes to the phone only through the capture service, and only while the projection holds the grant: for the phone's assistant after its key or its wake word on the phone, and for a call. A ring revokes any other capture first.

**Two assistants.** Nina is the car's and answers her wake word and the shell's voice key always. Google's assistant is the phone's: it is reached by the microphone key *inside* the projected screen and by a long press of the dial while the full view has focus. Nina never forwards speech to the phone on her own and does not listen while the phone's assistant holds the grant. Nina's tools for this plugin are few and said before they are built: open, close, "play/pause on the phone", "what is playing on the phone". Starting phone applications by name is the owner's question (§7).

**Calls.** One owner of a call. While a projection session is presenting, the phone routes a call through Android Auto: the projection is then the command route and the audio path, and the phone plugin (M4) shows the same call once, by the correlation IVX-CON §5 describes, and sends no second answer or hang-up. Without a session, or when it ends in a call, the call is the phone plugin's over hands-free; the projection's leases are revoked and nothing hangs up as a side effect (IVX-CON §5, step 3).

**Guidance.** One guidance at a time. The last one started wins: starting a route in our Navigation plugin tells the presenter, which shows a line in the simple view ("the car is guiding") and does not stop the phone, since we cannot; starting one on the phone tells our Navigation, which pauses its prompts (the route stays) and says so once. Only one of the two holds the *guidance* role in the audio service.

**Driving.** The receiver reports driving or parked from the Vehicle Observer (unknown counts as driving). The phone applies its own restrictions; nothing of ours overrides them. The shell's rules for our own cards hold as they are.

**Privacy.** Nothing of the phone's content is recorded, logged or kept: no frame, no sound, no title, no number. The log has states, sizes and timings. The picture never leaves the unit. The phone's label is shown and not stored beyond the session unless the owner says so. The session's keys live in memory.

## 5. Testing

| Where | What can be shown | With |
|---|---|---|
| Host, no phone | The presenter's rules (§4) against a **stand-in receiver** that plays a recorded H.264 clip of our own making and scripted channel events: state machine, viewport and touch transform, leases and ducking, guidance exclusion, call correlation with a stand-in phone, late events (CON-T08), a killed receiver (HMI-T14, AUD-T28) | bazel tests; planted faults |
| Guest (the one image) | The same with the real view in the shell: card, simple, full at 910 and 1280, a step while "presenting", sound heard on the private sink | a rig case; software decode |
| Guest with a real phone | USB passthrough of one phone into QEMU (the accessory re-enumeration needs both ids passed): the real session | only on the owner's word, with a lab phone |
| Pi 4 / rig | Wired session, hardware decode, touch accuracy at corners and centre, a call both ways, disconnect and return, 30 minutes of music with guidance over it | CON-T06, SW T4, HMI-T13/T14, AUD-T28/T30 |
| Wireless | Start by Bluetooth, session over 5 GHz, loss and return | after M4's pairing |

New cases to add to the register when the work starts: AA-T01 simple view never shows the projected picture; AA-T02 a step of the pane does not restart the session; AA-T03 one guidance; AA-T04 one call, one answer; AA-T05 nothing of the phone's content in any log (a search of the journal after a session). claudia's count: Nina's four sentences for this plugin, and that she does not answer while the phone's assistant holds the microphone.

## 6. Plan

| # | Step | Who | Size | Needs | Done when |
|---|---|---|---|---|---|
| 1 | Read the open receivers, pick and pin the aasdk fork; write down the protocol facts marked TBC here; licence file and notices | a new agent `projection` (or `theia`, free after the GPX simulator) | a day | — | a short report with the pin and the answers |
| 2 | Repository `ivx-android-auto-plugin` (GPL-3.0, private until looked at once), `.art` messages, plugin.yaml, the ledger's id | `projection`, `ivx` for the id, `ivx-plugin` for the form | hours | the shell's layout form (model.room) | scaffold builds alone |
| 3 | Stand-in receiver, presenter with the rules, the view with both faces, on the host | `projection` | 2 to 3 days | 2 | host tests of §5 pass; pictures at the three sizes |
| 4 | Audio roles and capture grant with the audio service | `projection`, `ivx-plugin` (audio) | a day | 3 | leases and ducking by test |
| 5 | The real receiver on aasdk, wired, software decode, against a lab phone on a desk | `projection` | 2 to 4 days | a phone, the owner's yes | first picture, touch, sound |
| 6 | Layer and package; the local image carries it; rig case in a guest | `ivx-image`, `projection` | a day | 5 | case passes 3 of 3 |
| 7 | Pi 4: hardware decode, USB, the 400-high question on real phones | `ivx-image`, `projection` | 2 days | the board | CON-T06 wired |
| 8 | Calls with M4's phone plugin; guidance with Navigation | `projection`, M4's agent, `nav` | 2 days | M4 | AA-T03, AA-T04 |
| 9 | Wireless | `projection`, `ivx-image` | 3 days and more | M4's Bluetooth, 5 GHz AP | session without a cable |

**The first three pieces of work for the next session:** step 1 (the reading and the pin, no phone needed); the `.art` messages and the two faces as a paper for `ivx-plugin` to read (part of step 2); the stand-in receiver's recorded clip and scripted channels (the start of step 3).

## 7. For the owner

| # | Question | Recommendation |
|---|---|---|
| 1 | An unapproved, reverse-engineered receiver in the lab: yes? | Yes, for the lab and the rig only; no image for anybody else carries it without being asked |
| 2 | Which phone for the rig, and may it be passed into a guest over USB? | One Android phone kept for the lab, with no personal account on it; yes to passthrough |
| 3 | Wireless now or later? | Later: after wired works and M4's pairing exists |
| 4 | The two assistants as in §4 (Nina never forwards speech to the phone)? | Yes |
| 5 | May Nina start phone applications by voice ("open Spotify on the phone")? | Not at first: only open/close and play/pause |
| 6 | May our position be given to the phone's session (it improves the phone's maps in tunnels)? | No, until asked for |
| 7 | A new agent for this plugin, or `theia`? | A new one, started when M4 is under way |

## 8. Risks

| Risk | What shows it early |
|---|---|
| The phone refuses a 400-high viewport | Step 5's first hour on a real phone |
| Google changes or closes the protocol | A phone update breaks the session: keep one lab phone un-updated as the reference |
| Two owners of Bluetooth or of the microphone | A call during a session in step 8; AUD's "no double duck" case |
| Hardware decode on the boards | Step 7; software decode as the fallback at 720p |
| GPL-3.0 code beside Apache-2.0 | Kept to one process and one repository; a build check that nothing of ours links aasdk |

## 9. Sources (looked at on 25 December 2026)

- OpenAuto, an Android Auto head-unit emulator on aasdk and Qt, GPL-3.0: github.com/f1xpl/openauto; fork github.com/opencardev/openauto. aasdk (Boost, libusb, OpenSSL): the library those build on; github.com/f1xpl/aasdk and its forks (which fork to pin: TBC).
- A Rust crate describing the protocol's framing (TLS, protobuf messages, Bluetooth to negotiate, Wi-Fi to carry): docs.rs/android-auto.
- Certification of head units through approved third-party laboratories: just-auto.com, report on an approved Android Auto projection test laboratory.
- Why wireless Android Auto uses Bluetooth and 5 GHz Wi-Fi: engadget.com, 9to5google.com (2022).
- Google's Desktop Head Unit, a developer's test tool: developer.android.com/training/cars/testing/dhu.
- Not found today and marked TBC above: Google's partner terms; the exact video sizes, margins and wireless exchange in the pinned source; the healthiest aasdk fork.
