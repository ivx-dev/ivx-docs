# IVX-PRJ — Smartphone Projection: technical specification

| Field | Value |
|---|---|
| Document | IVX-PRJ-001 v0.1 |
| Date | 26 December 2026 |
| Status | Specification for M5. Replaces the plan part of [M5, Android Auto v0.1](../IVX-IMP/IVX_M5_Android_Auto_Plan_and_Spec_v0.1.md), whose rules (its §4) are kept here. Nothing is built yet |
| Decided by the owner | M4 (the phone) and M5 (projection) start together, after M3 (26 December 2026). Projection is **Android Auto** (25 December 2026); CarPlay is a later backend, not planned. The subsystem is a projection subsystem beside the shell, not part of IVI Core (26 December 2026) |
| Reads with | [IVX-CON §5](../IVX-CON/IVX_Connectivity_v0.1.md#5-projection-session-contract), [IVX-AUD §12](../IVX-AUD/IVX_Audio_Architecture_v0.1.md#12-routing-telephony-and-projection), [IVX-EXP v0.2 §10](../IVX-EXP/IVX_Experience_Orchestration_v0.2.md), [M4, the phone](../IVX-IMP/IVX_M4_Phone_Plan_and_Spec_v0.1.md), [IVX-SEC](../IVX-SEC/) |

Marked **TBC** where a fact is not established; nothing marked so is built on before it is checked.

## 0. The finding that comes first: the head unit's credential

An Android Auto phone opens its session only with a head unit that proves itself by a certificate issued under
Google's own certificate authority ("Google Automotive Link"), and the private key that goes with it.

Checked on 26 December 2026 in the sources: **every open receiver carries the same production head unit's
certificate and private key**, a head-unit maker's, issued in 2014 and valid to 2045. It is compiled into
OpenAutoCore (`src/Common/Cryptor.cpp`) and shipped as files in opencardev/aasdk (`cert/headunit.crt`,
`cert/headunit.key`); the two certificates are the same, byte for byte. The open receivers work because they present
another company's key.

So the development track cannot reach a real phone without a copied manufacturer's key, which our own direction
("development must not depend on copied manufacturer private keys or authentication bypasses") excludes. Everything
up to the real phone does not need it, and is planned so (§8). **The real-phone steps wait on the owner's decision D1
(§9).** Whatever is decided:

- No key is compiled into anything of ours. The engine is patched to read its credential from a file through a
  credential provider (§5.4); a build check fails if a private key is in the engine's sources or binary.
- No image, bundle, pack, repository or log of ours carries that key or any other head-unit key.
- The seam is the same for an authorized credential later: only the file changes.

## 1. Scope

| In | Not in |
|---|---|
| Android Auto shown and operated on the unit: wired (USB) first, wireless second | CarPlay (a later backend of the same manager; Apple's programme and its chip) |
| A projection subsystem of its own, supervised by Theia, beside the shell | Android Automotive OS: AGL stays the host; no Android in IVX |
| Projection as one activity in L8's model; the shell owns the screen and the layout | A second cockpit; projection taking the whole experience |
| Its sound and microphone through the audio service; its calls reconciled with M4's phone | The phone itself (pairing, hands-free, contacts): M4 |
| The lab: the emulator guest, the Pi 4, later the Dragon Q6A | Any unit in a vehicle; any image for other people |

## 2. Upstream (read on 26 December 2026)

| Project | Licence | State | Use for IVX |
|---|---|---|---|
| **OpenAutoCore** (buzzcola3) | GPL-3.0 | Headless receiver daemon; Bazel with Bzlmod; Linux amd64 and arm64; USB (AOAP) and wireless (BlueZ profile, Wi-Fi, TCP); H.264 and VP9; separate media, guidance, system and telephony audio; microphone, touch, sensors; a typed shared-memory transport to a frontend process. One maintainer, last commit 3 August 2026, 4 stars | **The engine candidate.** Its split (a headless daemon, a frontend process over shared memory) is the split this design needs, and it builds the way we build |
| **aasdk** (opencardev fork, branch `newdev`) | GPL-3.0 (file headers; no licence file at the top, TBC) | The protocol library under all OpenAuto variants; active, last commit 11 June 2026 | The fallback engine: our own handlers on it if OpenAutoCore goes quiet |
| OpenAuto (opencardev fork) | GPL-3.0 | A Qt 5 head-unit application; last commit February 2026 | Reference code for each channel; not taken whole (its own windows, sound and settings fight the shell) |
| Crankshaft (opencardev) | GPL-3.0 | A Raspberry Pi distribution around OpenAuto; active (November 2026) | Reference for hotplug, start-up and Pi hardware settings; not a base |
| Google's Desktop Head Unit | Google's SDK terms | Google's head-unit emulator for a desktop | Reference behaviour; and the first answer to the 400-high question (§6.3) without any receiver of ours |

Commercial projection stacks (Cinemo, NXP, Ittiam, ThinkSeed) and QNX's smartphone-connectivity SDK confirm the shape:
a projection manager with protocol backends, using the platform's display, input, audio, sensor and connectivity
services. None is available to the lab; each still needs the car maker's agreement with Google.

**Ruling (revisor, 26 December 2026): OpenAutoCore as the engine, pinned to one commit and carried in our layer with
our patches; aasdk as the fallback.** Its maturity is the risk (one maintainer): it is read whole in WP01 before
anything is built on it.

## 3. Architecture

```
 phone ─USB (AOAP)─┐   ivx-prj-engine (GPL-3.0)          ivx-prj-bridge (GPL-3.0)          IVI Core / System UI (Apache)
 phone ─Wi-Fi/TCP──┤   OpenAutoCore, pinned + patches ═shm═ OpenAutoTransport's other end ─dmabuf fds─► projection view
  BT start (M4) ───┘   protocol, TLS, 17 channels          GStreamer decode → frames          (Qt Quick texture)
                       credential provider (file)          PipeWire streams, one per role ──► ivx-audiod (leases, focus)
                                                           microphone ◄── capture grant ◄─── ivx-audiod's capture arbiter
                                                           touch, keys ◄──────────────────── the view, the dial
                                                           sensors ◄── driving, night ◄───── Vehicle Observer
                       ivx-prj-manager (Apache-2.0): session manager, Artheia node, L8 events ◄─► L8, System UI
```

| Process | Licence | What it does | What it may touch |
|---|---|---|---|
| `ivx-prj-engine` | GPL-3.0 | OpenAutoCore: device discovery, AOAP switch, the protocol and its TLS, channel handlers | The phone's USB device (udev rule for the AOAP ids only); the projection network (§5.3); its credential file; the shared memory to the bridge. Nothing else |
| `ivx-prj-bridge` | GPL-3.0 | The frontend side of OpenAutoTransport: decodes video, hands frames to the view, plays and captures sound through PipeWire, forwards touch, keys and sensors | The shared memory; PipeWire as a client; the frame socket to the view; the manager over Artheia |
| `ivx-prj-manager` | Apache-2.0 | Session manager and the subsystem's Artheia node: state, generations, the L8 events (§4), the rules of §6 | Artheia only |
| Projection view | Apache-2.0 | A view library IVI Core loads; shows frames, sends touch; the card, simple and full faces | The frame socket; Artheia |

**Why three processes.** The protocol code is GPL-3.0; the shell, the audio service and the manager stay Apache-2.0.
GPL code is kept to the engine and the bridge, in one repository (`ivx-projection`, GPL-3.0 as a whole; its `.art`
messages Apache-2.0). Ours meets it only across process boundaries, over Artheia messages and a frame socket carrying
buffers, not code. A build check proves that nothing Apache links a GPL target. That is a technical boundary; whether it
settles every GPL question for a product is a lawyer's matter, noted, not solved.

**Theia supervises** the engine, the bridge and the manager as one application, apart from the shell. A System UI or
IVI Core restart does not end the phone's session: the view reattaches, the manager re-sends the state, and the bridge
holds the last frame until a view takes it again (HMI-T14). An engine crash ends the session; its grants are revoked
by the audio service (AUD-T28), and the manager reports `failed(engine)`.

**The engine has no authority**: no vehicle actuator, no global audio policy, no layout, no Bluetooth of its own (§5.2).

### 3.1 Data plane and control plane

Frames and sound never travel over Artheia or JSON messages. The data plane:

| Stream | Path |
|---|---|
| Video | engine → bridge (compressed H.264/VP9, shared memory) → GStreamer parse and decode → dmabuf → frame socket (`SCM_RIGHTS`, with size, format, timestamp, generation) → the view's texture. In the emulator guest: software decode and memfd buffers |
| Audio out | engine → bridge (decoded PCM per channel) → one PipeWire stream per role |
| Microphone | ivx-audiod's granted capture stream → bridge → engine; never the microphone device itself |
| Touch, keys | view → bridge, in the projected picture's coordinates, tagged with the generation |

**Who reaches the frames (revisor, 27 December 2026, on claudia's and ivx-image's findings).** The frame socket
`/run/ivx-plugins/android-auto/frames.sock` is 0660, group `ivx-projection` (915, the base's). Only the System UI's unit has
that group, by its drop-in, never in the user table: the group is the boundary. The bridge also takes one view at a time
and only from the System UI's user (`SO_PEERCRED`), a second look only, as `agl-driver` is not the shell's alone; it cannot
tell the shell's program apart, as `/proc/PID/exe` of another user needs ptrace. Inside the System UI's unit, a web card's
renderer cannot reach the socket (Chromium's sandbox, checked on the M6 image); the shell's own process can. The Bluetooth
hand-over beside it is 0660 `ivx-android-auto`, the folder 0751.

The control plane is Artheia: state, requests, grants, the generation.

| Platform | Decoder (GStreamer) |
|---|---|
| Emulator guest (amd64) | `avdec_h264`, software |
| Raspberry Pi 4 | `v4l2h264dec` (stateful V4L2); software fallback at 720p |
| Dragon Q6A | the Qualcomm V4L2 decoder of its Linux BSP (**TBC** on the image) |

## 4. Integration with L8 and the shell

Projection is one activity of L8's model. The manager publishes; L8 decides; the shell lays out.

| Message (`.art`, proposed) | Direction | Content |
|---|---|---|
| `ProjectionAvailable` | manager → L8 | a phone can present: transport (usb, wifi), the phone's label as it names itself (shown, never used as identity) |
| `ProjectionSession` (state) | manager → all | idle, attached, negotiating, ready, presenting, releasing, failed(reason); generation |
| `ProjectionPresentationRequested` | manager → L8 | the phone asks for the screen (a turn, a call, its assistant) |
| `ProjectionPresentationGranted` / `Withdrawn` | L8 → manager | the class (card, simple, full) and the size |
| `ProjectionSurfaceReady` | manager → System UI | first valid frame of this generation |
| `ProjectionInput` | view → bridge | touch, key, rotary; dropped unless presenting and of the current generation (CON-T08) |
| `ProjectionDisconnected` | manager → L8 | why; L8 rebuilds the native activity from current state |
| `NowPlaying`, `NextTurn` | manager → view | what the phone reports on its media and navigation status channels, for the simple face (per phone: **TBC**) |

Their ontology concepts join the experience model when L8's Metis composition reads them; until then L8's adapter maps
them. These are the contract's names; the IPC definitions come in WP04.

## 5. Platform integration

### 5.1 Service identity

One system user `ivx-prj` for the engine and the bridge, another `ivx-prj-mgr` for the manager. No login, no
home in a writable shared place. systemd hardening on both: `NoNewPrivileges`, `ProtectSystem=strict`,
`PrivateTmp`, `DeviceAllow` the AOAP USB device only (engine), no capabilities but what the AP needs (none in the
engine: the AP belongs to connectivity).

### 5.2 Bluetooth: one owner

OpenAutoCore's wireless manager registers its own BlueZ profile. IVX has one Bluetooth owner (M4's phone plugin,
IVX-CON §4). The engine is patched: the owner registers Android Auto's RFCOMM profile and hands the connection's file
descriptor to the engine; the engine never talks to BlueZ itself. Wireless (WP06) begins only after M4's pairing.

### 5.3 Network

Wireless projection needs a 5 GHz network the unit offers. Connectivity (connman's tethering) owns it, not the engine.
The engine listens on that network's address only; a firewall rule admits its port from that subnet and nothing
else. Whether the Pi 4's one radio can offer the AP beside a client network: **TBC**.

### 5.4 The credential provider

The engine reads its head-unit certificate and key from one file, `/security-zone/prj/headunit.pem`, root-owned,
readable by `ivx-prj` only (0440), never in an image, bundle or pack: it is laid on a unit like the zone's other
identity, and only after D1. Without the file the engine refuses to start sessions and says why; the manager reports
`failed(no-credential)`. On boards with a real secure element the key moves into it behind the same provider.

### 5.5 Package and updates

One Yocto recipe set in the IVX layer: the engine and the bridge (GPL-3.0, with the source offer and licence notices
the image's licence manifest needs), the manager and the view. Shipped in the signed bundle like every package (the
release door, IVX-SEC); a preinstalled plugin of the shell, not removable while a session is open. Its version is
pinned with the engine's upstream commit.

## 6. Rules

### 6.1 Screen

The shell owns the screen. Projection is one plugin's view, in the pane or the whole width; the shell's edge and the
two upper corners stay the shell's; two fingers still step the layout. Nothing of ours is drawn over the projected
picture. Faces: **card** (Home: phone attached or not, one key); **simple** (455 or 640 × 400: never the projected
screen squeezed; state, what plays, the next turn, three keys Maps, Media, Phone, and Disconnect); **full**
(910 or 1280 × 400: the projected screen).

### 6.2 The picture on a 400-high screen

The phone renders a fixed video size (800×480, 1280×720, 1920×1080) and the head unit declares margins it will not
show, with a density; the phone lays out inside what remains. Proposed: 1280×720 with a vertical margin of 320, leaving
1280×400, at about 160 dpi; for 910 wide a horizontal margin of 370 more. Never stretched, never cropped beyond the
declared margins. A step of the pane does not restart the session (it stops the music): renegotiate the video
channel if the phone allows it (**TBC**), else keep 1280×400 and scale it into the pane with the shell's keys around.

### 6.3 Is 400 high accepted?

The first question to answer, before a line of our receiver. Google's Desktop Head Unit takes a configuration of
resolution, margins and density: run it on a desktop against the lab phone (developer mode, Google's own tool, no key
of anybody's) at 1280×720 minus 320 and at 800×480. Whether Nina can stay beside projection in a product is a
certification matter: **TBC**, and noted.

### 6.4 Sound

ivx-audiod owns focus. Each projected stream comes as its own role: media → *media*, guidance → *guidance*, the
phone's assistant → *assistant*, system sounds → *notification*, a call → *call*. The engine is told to play at full
level and never ducks itself; ducking is the service's alone (AUD-T30, one attenuation owner, no double duck). The
phone's own audio-focus requests are answered from the lease. Example: native radio keeps playing while the phone shows
its map; a turn instruction ducks the radio and restores it after.

### 6.5 Microphone and the two assistants

One capture owner at a time, through the capture arbiter. The phone gets the microphone only while the projection
holds the grant: for its assistant, after its key inside the projected screen (or a long press of the dial while the
full face has focus), and for a call. Nina is the car's: her wake word and the shell's voice key are always hers. Nina
never forwards speech to the phone, and does not listen while the phone's assistant holds the grant. A ring revokes any
other capture first. This needs the audio service's capture operations built (M4's A1) and, for calls, a real echo
canceller (M4's A4).

### 6.6 Calls and guidance

One owner of a call: while presenting, the phone routes a call through projection, which is then the command route and
the audio path; M4's phone shows the same call once (IVX-CON §5) and sends no second answer. Without a session the call
is M4's over hands-free; a session ending never hangs up. One guidance at a time: the last started wins; only one holds
the *guidance* role.

### 6.7 Driving and vehicle context

The bridge sends driving or parked and night from the Vehicle Observer (unknown counts as driving); the phone applies its
own restrictions. **No position** is sent to the phone (OpenAutoCore's sensor message carries location; the bridge leaves
it out) until the owner says otherwise. Nothing of the phone reaches a vehicle service.

### 6.8 Privacy

Nothing of the phone's content is recorded, logged or kept: no frame, no sound, no title, no number, no name. The log
has states, sizes, timings and reasons. The phone's label lives for the session only. Session keys live in memory. The
picture never leaves the unit.

## 7. Security model

| Threat | Answer | Case |
|---|---|---|
| A hostile or broken phone attacks the engine through the protocol | The engine is the only process that parses the phone's bytes; it runs as its own user with no authority (§3, §5.1): a compromise reaches the shared memory, its credential and the projection network, nothing of the vehicle or the person | PRJ-T06 a fuzzed frame stream crashes or is refused; nothing outside the engine is touched |
| The engine's credential is taken | It is one unit's file in the zone (§5.4), never in an image; it gives the power to pose as a head unit, not to reach the car | PRJ-T07 no private key in any image, bundle, pack or repository |
| Projection takes the microphone or the speakers | Only by grant (§6.4, §6.5); revoked at disconnect and at engine loss | AUD-T28, PRJ-T03 |
| Late input after a disconnect or a step | Dropped by generation | CON-T08 |
| The phone's content leaks into logs | §6.8 | AA-T05: a search of the journal after a session finds none of it |
| A rogue device on the projection network | The engine listens only on the AP subnet; the AP's admission is connectivity's (WPA3 or WPA2 with a key made per unit) | PRJ-T08 |
| GPL code links into Apache code | The build check | PRJ-T09 |

## 8. Work packages

M4 and M5 run together from the close of M3. What needs no phone and no credential is first.

| # | Work package | Who | Size | Needs | Done when |
|---|---|---|---|---|---|
| PRJ-WP01 | Upstream investigation: OpenAutoCore read whole and built on amd64 and arm64 in a scratch tree; pinned; protocol coverage, dependencies, licences, the credential's path in the code; aasdk compared | a new agent `projection` | 1–2 days | — | a report on the subject; the pin; the patch list (credential provider, Bluetooth handover, no position) |
| PRJ-WP01b | The 400-high question with Google's Desktop Head Unit and the lab phone (§6.3) | `projection`, the owner's lab phone | hours | the phone | sizes the phone accepts, with pictures |
| PRJ-WP02 | `ivx-projection` repository, `.art` messages, the stand-in engine (a recorded H.264 clip of our own making and scripted channels on the same transport), the manager and its rules, on the host | `projection`, `ivx-plugin` for the plugin form | 3 days | WP01 | host tests of §6 pass with the stand-in |
| PRJ-WP03 | AGL integration: recipes, the service identities and hardening, udev, Theia lifecycle, the credential provider, the build checks (PRJ-T07, T09) | `ivx-image`, `projection` | 2 days | WP02 | the guest runs the subsystem with the stand-in; restart of System UI keeps the session |
| PRJ-WP04 | Presentation: frame socket, the view's texture, faces at three sizes, L8 events and grants | `projection`, `ivx-plugin` (shell) | 3 days | WP02 | pictures at 455, 910, 1280; PRJ-T01, T02 |
| PRJ-WP05 | Audio: roles, leases, ducking, the capture grant; coexistence with radio and Nina | `projection`, audio | 2 days | WP04; the capture operations (M4) | AUD-T28, AUD-T30, PRJ-T03 |
| PRJ-WP06 | The real phone, wired, on the Pi 4: first picture, touch at corners and centre, sound, hardware decode, 30 minutes of music with guidance over it | `projection`, `ivx-image`, `claudia` | 3–4 days | **D1**, the lab phone, WP03–05 | CON-T06 wired; HMI-T13 |
| PRJ-WP07 | Wireless: Bluetooth start through M4's owner, the 5 GHz AP, loss and return; normal pairing, not developer mode | `projection`, `ivx-image`, M4's agent | 3 days and more | WP06; M4's pairing | a session without a cable |
| PRJ-WP08 | Calls with M4; guidance with Navigation | `projection`, M4's agent, `nav` | 2 days | WP06; M4's calls | AA-T03, AA-T04 |
| PRJ-WP09 | Qualification: isolation (PRJ-T06), driving restrictions, phones matrix, signed packaging, recovery; the production track's requirements written down | `projection`, `revisor`, `claudia` | days | WP06–08 | the cases recorded; a list of what a product needs |

WP01 to WP05 together are about two weeks of agent work and need neither a phone (except WP01b) nor D1. WP06 to WP09 are
about two more weeks after D1.

## 9. For the owner

| # | Decision | Recommendation |
|---|---|---|
| D1 | The head unit's credential (§0). (a) The lab uses the published head-unit key of the open receivers, on the lab phone only, in no image for anybody, knowing that it is another company's key; (b) the real phone waits for an authorized credential (a car maker's agreement with Google, or a commercial stack under one), and the lab builds and tests everything else against the stand-in; (c) M5 stops at WP05 for now | **(b)**, which keeps your own rule; (a) is a decision about another company's key that only you can take |

**D1 decided (the owner, 27 December 2026): (a), lab only.** "a) lab only. we can use my phone for testing." The published head-unit key of the open receivers is used on the lab Pi 4 with the owner's own phone, and nowhere else. The owner lays the certificate and key on the unit himself, in `/security-zone/android-auto/` (owner `ivx-android-auto`, 0400). No agent fetches, reads, copies or prints them. They are in no repository, patch, package, image, log or chat (§0 stands for everything we ship), and the image's build checks that no such key is in it before it is signed. Because the phone is the owner's own: its name, address and identifiers are in no file of ours (counts only); its contacts and calls are never logged or kept beyond memory; test calls go only to numbers the owner names; no message goes to anybody.
| D2 | Position to the phone | No, until asked (unchanged from v0.1) |
| D3 | May Nina start phone apps by voice? | Not at first: open, close, play/pause (unchanged) |
| D4 | The agent for M5 | A new one, `projection`, started with M4 |

Questions of v0.1 already answered by the owner: Android Auto only; the Pi 4 for the lab; one lab phone with the test
account.

## 10. Tests

New cases, to the register when WP02 starts: PRJ-T01 the simple face never shows the projected picture; PRJ-T02 a pane
step does not restart the session; PRJ-T03 every grant is revoked at disconnect and at engine loss; PRJ-T04 one guidance;
PRJ-T05 one call, one answer; PRJ-T06 a hostile frame stream reaches nothing outside the engine; PRJ-T07 no private key in
any image, bundle, pack or repository of ours; PRJ-T08 the engine is unreachable but from the projection subnet; PRJ-T09
nothing Apache links a GPL target; AA-T05 no phone content in the journal. claudia counts Nina's four sentences for this
plugin and that she is silent while the phone's assistant holds the microphone.

## 11. Sources (looked at on 26 December 2026)

- OpenAutoCore: github.com/buzzcola3/OpenAutoCore (branch `development`): README, `doc/Architecture.md`,
  `doc/OpenAutoTransport.md`, `doc/DeviceManager.md`, `src/Common/Cryptor.cpp`.
- aasdk: github.com/opencardev/aasdk (branch `newdev`): `cert/`, `src/Messenger/Cryptor.cpp`; github.com/f1xpl/aasdk.
- OpenAuto: github.com/opencardev/openauto, github.com/f1xpl/openauto. Crankshaft: github.com/opencardev/crankshaft.
- Google's Desktop Head Unit: developer.android.com/training/cars/testing/dhu.
- QNX SDK for Smartphone Connectivity; Cinemo CORE Projection; NXP Android Auto Projection; Ittiam; ThinkSeed: the
  vendors' public product pages, read for the architecture only.
