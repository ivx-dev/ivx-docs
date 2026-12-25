# IVX — Audio Architecture

| Document control | Value |
|---|---|
| Identifier | IVX-AUD-001 |
| Version | 0.1 |
| Status | Initial architecture proposal for review |
| Parent | IVX-SYS-001 v0.6 |
| Related | IVX-HMI-001 v0.2, IVX-SW, IVX-PLT, IVX-CON, IVX-AI, IVX-VEH |
| Scope | Infotainment playback, capture, focus, routing, acoustic processing and voice interaction |

## 1. Purpose and design principles

IVX is a persistent voice-first agentic experience, not a voice assistant with an attached music player. Nina is one client of a shared automotive audio platform. The platform must coordinate native media, SDR radio, web media, navigation, telephony, notifications, smartphone projection, Nina TTS, wake detection and ASR. Audio policy remains deterministic and operational without Nina. This document develops the supplied preliminary research into an implementation-oriented architecture; it does not claim that upstream components have been integrated or tested.

| ID | Principle |
|---|---|
| AUD-P01 | Independent audio authority; clients never directly change another client's volume or capture permissions. |
| AUD-P02 | Separate playback focus, capture permission, routing, mixing and conversational floor. |
| AUD-P03 | Voice-first but not voice-dependent; native audio works when Nina fails. |
| AUD-P04 | Preserve user intent, including manual pause, mute, volume and source changes. |
| AUD-P05 | Focus is a revocable, bounded lease, not an indefinite lock. |
| AUD-P06 | Authoritative policy is deterministic, authenticated and observable. |
| AUD-P07 | Restore current valid policy, not stale snapshots. |
| AUD-P08 | Maintain acoustic reference and bounded latency for full-duplex interaction. |
| AUD-P09 | Capture is purpose-limited, consent-aware and revocable. |
| AUD-P10 | Reuse AGL/PipeWire/WirePlumber and existing HAL; avoid parallel policy authorities. |
| AUD-P11 | Hardware-independent contracts with target-specific capabilities. |
| AUD-P12 | Safety-critical alerts and mandatory warning audio remain outside IVX ownership. |

## 2. Scope and boundaries

Initial system: one cabin playback zone, Sipeed 6+1 USB microphone array, Dragon Q6A primary target, Raspberry Pi 4 development/validation target. Exact output codec/amplifier, array channel layout, hardware DSP, sample rates and AEC support require bench verification. Do not assume ReSpeaker hardware or onboard AEC. Future multi-zone audio, passenger audio and additional microphones are extension points, not initial requirements.

Independent vehicle safety systems retain responsibility for mandatory warnings, emergency audio and safety-critical parking alerts. IVX may receive approved supplementary advisory events, but cannot guarantee delivery of legally required alerts. A numerical priority of 100 does not establish a safety mechanism. Vehicle gateway starts read-only; audio policy cannot authorize vehicle writes.

## 3. Logical architecture

```mermaid
flowchart TD
  N[Nina voice adapter] --> F[IVX Audio Control Service]
  M[Media / radio / web] --> F
  G[Navigation / notifications] --> F
  C[Telephony / projection] --> F
  E[Experience Orchestration L8] --> F
  F --> O[Output focus arbiter]
  F --> I[Capture arbiter]
  F --> P[Policy and reconciliation]
  O --> P
  I --> P
  P --> W[WirePlumber / selected AGL integration]
  W --> PW[PipeWire graph]
  PW --> S[Output devices]
  MIC[USB microphone array] --> PW
  PW --> A[Acoustic processing / AEC]
  A --> N
  A --> C
  PW -. playback reference .-> A
```

The diagram is logical, not a mandatory process or signal-flow topology. Audio samples flow through the media graph, not the policy daemon. Capture paths to Nina and telephony are conditional on grants.

| Component | Responsibility |
|---|---|
| Audio Focus Manager | Playback arbitration, grants, revocation, interruption notifications |
| Capture Manager | Purpose-specific microphone access and exclusivity |
| Audio Policy Manager | Interaction matrix, attenuation, pause/resume eligibility, routing intent and reconciliation |
| Audio Context Manager | Deterministic context projection from trusted service events and L8 requests |
| PipeWire | Audio graph, processing, mixing and stream transport |
| WirePlumber / AGL adapter | Device discovery, graph/session policy, enforcement of selected routing and stream controls |
| Existing HAL | Hardware capabilities and target-specific device integration |
| Nina | Voice intent, ASR/TTS coordination, FSTTM conversational floor |
| Experience Orchestration | Activity and attention policy; no direct audio graph ownership |
| HMI | Controls and confirmed state display; no independent audio arbitration |

Proposed implementation home: ivx-audio. Logical managers may share one daemon initially. Prefer an IVX-wide name such as ivx-audio-manager rather than nina-audio-manager. Assign one authoritative policy writer per controlled graph property and one process supervisor. Inspect the selected AGL audio service and WirePlumber rules before implementing; reuse or adapt existing mechanisms where suitable rather than running competing managers.

## 4. Independent resource domains

Playback focus grants permission to produce sound under a defined policy. Capture grants permission to access a microphone stream for a specific purpose. Routing chooses endpoints. Mixing combines streams. FSTTM manages the conversational floor; visual attention and rotary focus belong to Experience/HMI. None implies another.

A wake detector may remain active during media playback when privacy policy permits. ASR capture does not automatically pause playback; it may request a separate attenuation lease. TTS playback does not automatically authorize microphone access. A telephone call may own both playback and capture through separately tracked grants. Barge-in requires valid capture permission and conversational policy, not merely an output focus token.

## 5. Android Automotive reference and IVX focus primitives

AAOS is a functional reference, not a runtime dependency. Android audio focus concepts are adopted independently; the IVX implementation need not reproduce Android APIs or its exact enforcement behavior.

| Primitive | Direction | IVX semantics |
|---|---|---|
| GAIN | Request / regain notification | Long-lived playback request or notification of restored eligibility |
| GAIN_TRANSIENT | Request | Temporary playback that may suspend incompatible sources |
| GAIN_TRANSIENT_MAY_DUCK | Request | Temporary playback permitting compatible sources to continue attenuated |
| LOSS | Notification | Grant revoked; no automatic resumption |
| LOSS_TRANSIENT | Notification | Temporarily suspended; may regain eligibility |
| LOSS_TRANSIENT_CAN_DUCK | Notification | Continue under policy attenuation or pause if client requires |

Grant outcomes are GRANTED, DELAYED (bounded queue), DENIED. The lease states are those of the §8 diagram: requested, delayed, pending (admitted, enforcement not yet confirmed), active, suspended, released and revoked. Expiry is a reason for revocation, not a separate state. A grant is not evidence that a stream has started or that an acoustic effect occurred. The backend must confirm enforcement before incompatible audio is admitted.

## 6. Playback roles and interaction policy

Role and priority are assigned by trusted registration and policy, not caller-provided numbers. Proposed priorities are illustrative: active call 95, navigation 85, Nina/projected assistant speech 80, incoming ring 70, notification 40, media/radio/web 20, ambient 10. Supplementary advisory audio is a separately approved role. Capture uses its own policy, not this ordering. Pairwise interaction rules override numeric ordering; navigation can interrupt Nina even if an alternative priority configuration ranks Nina higher.

| Incoming activity | Existing media | Existing Nina TTS | Existing navigation | Existing call |
|---|---|---|---|---|
| Nina TTS | Duck or pause speech-heavy media | Replace/queue within same session | Delay boundedly | Deny/defer |
| Navigation prompt | Duck | Interrupt at safe boundary or cancel | Serialize, discard stale | Suppress/defer unless approved concurrent policy |
| Incoming ring | Duck/pause | Suspend | Short bounded defer | Telephony owns call waiting |
| Answered call | Pause | Suspend/cancel | Suppress/defer | Telephony session policy |
| Notification | Brief duck or mix | Defer | Defer | Suppress |
| New media source | Replace old foreground source | Wait/duck under current policy | Duck under current policy | Do not autoplay |

Default policy: one foreground entertainment source across native radio, media, web and projected media. Short prompts have bounded validity; stale navigation announcements are discarded rather than replayed after a maneuver. No uncontrolled mixing of two speech assistants. Ringing and answered-call states are distinct. On the first credible ring AUD revokes active and pending conversational capture for Nina and the projected assistant and fences late grants. Exclusive call capture requires confirmed answer and verified backend release. After decline, missed call or hang-up each assistant needs fresh user activation and new authorization. Passive wake follows separate privacy and capture policy. Nina TTS may be reconsidered only if still relevant and authorized by current floor, focus and user intent.

Example policy configuration (illustrative, not final schema):

```yaml
version: 1
rules:
  - incoming: nina_tts
    existing: media
    action: duck
    gain: 0.15
  - incoming: navigation
    existing: media
    action: duck
    gain: 0.25
  - incoming: navigation
    existing: nina_tts
    action: suspend
  - incoming: telephone_active
    existing: media
    action: pause
  - incoming: telephone_active
    existing: nina_tts
    action: suspend
```

Validate configuration for conflicts, missing role pairs, bounded queues and unauthorized overrides. Version policies; apply updates atomically and reconcile active leases. Semantic context may select among approved policies, never invent a new priority or bypass privacy.

## 7. Ducking, volume and restoration

Use independent user volume, role trim, mute and policy attenuation. For linear amplitude, effective gain = user gain × role trim × policy gain; attenuation dB = 20 log10(gain). A gain of 0.5 is approximately -6 dB, 0.25 is -12 dB, 0.2 is -14 dB, 0.1 is -20 dB. UI percentages need not map linearly to amplitude. Do not confuse 15% relative gain with setting the volume slider to 15%.

Proposed overlap rule: strongest active attenuation wins (minimum gain), avoiding uncontrolled multiplicative stacking. Pause dominates duck. Only an admitted lease attenuates; a suspended one contributes nothing until it is restored, except that the attenuation in force is held while the backend restarts, so media does not jump to full level. Remove only the ending lease's contribution, then recompute from all remaining constraints. Use bounded attack/release ramps to avoid clicks; tune gain and timing on real cabin hardware. Preserve headroom and avoid clipping when mixing.

Example, for two interruptions that are allowed to overlap (a policy in which Nina's speech and a navigation prompt mix; under §6's reference rule navigation suspends Nina's speech instead, and a suspended lease attenuates nothing): user media gain 0.65; Nina requests 0.15 attenuation, effective gain 0.0975. Navigation adds 0.25; effective remains 0.0975. Nina ends, navigation remains, effective becomes 0.1625. User changes base gain to 0.40, effective becomes 0.10. Navigation ends, effective becomes 0.40, not the original 0.65.

Track user playback intent separately from policy suspension. Resume only if the same source/session is still selected, user intent remains playing, content is valid and focus is granted. Manual pause, stop, mute, source replacement and disconnect must never be undone by lease release. For clients that cannot pause or acknowledge interruption, enforce graph mute/unlink or reject incompatible playback; do not pretend a paused transport exists.

Master volume normally binds to the left dial; call volume and other contexts follow IVX-HMI-001 dynamic binding. Keep media, call and speech level preferences distinct where supported. Show confirmed base volume, not transient duck gain, on the dial. User mute and policy attenuation are independent; microphone mute is a separate control.

## 8. Lease lifecycle and API

```mermaid
stateDiagram-v2
  [*] --> Requested
  Requested --> Pending: admitted
  Requested --> Delayed: queued (bounded)
  Requested --> Denied
  Delayed --> Pending: admitted
  Delayed --> Revoked: validity expired / owner gone
  Pending --> Active: enforcement confirmed
  Pending --> Revoked: timeout / failure
  Active --> Suspended: transient conflict
  Suspended --> Pending: eligible again
  Active --> Released
  Active --> Revoked: expiry / disconnect
  Suspended --> Revoked
  Denied --> [*]
  Released --> [*]
  Revoked --> [*]
```

Lease fields: authenticated client identity, registered role, stream/session ID, resource domain, requested mode, zone, opaque token, service epoch, policy revision, monotonic expiry, interruption behavior and correlation ID. Priority is server-assigned. Long-lived media/calls renew while owner and stream are healthy; transient prompts have bounded duration and watchdog. Owner death, stream disappearance, expiry, logout and route invalidation trigger reconciliation. Release is idempotent. Reject stale epoch/token and cross-client release. Never persist live grants across daemon restart.

Candidate local IPC: D-Bus or existing Perotheia communication contract after platform review. Illustrative operations: RegisterStream, RequestFocus, RenewFocus, ReleaseFocus, RequestCapture, ReleaseCapture, SetUserVolume, SetUserMute, ReportPlaybackIntent, GetSnapshot. Events: FocusGranted, FocusDenied, FocusLost, FocusRestored, CaptureRevoked, PolicyChanged, AudioDeviceChanged, StreamStateChanged. Events carry revision and correlation IDs; reconnecting clients obtain a full snapshot before applying deltas. §19.2 groups these operations and events into the message families used for the L8 wiring; it does not add a second vocabulary.

Behaviour fixed by the first implementation (ivx-hmi `audio/`, 22 December 2026) and adopted here:

- A reply to a request is pending, delayed or denied. Requested exists only inside the call and is never published.
- Suspension follows admission order: a newer lease is never suspended by an older one. A request into a role that an admitted lease is pausing is therefore delayed, within its validity, and not started underneath it.
- A pending lease that silences another stream waits for that client to pause, up to a pause bound, and then the stream is muted on the graph. The grant never waits longer than the confirmation bound plus the pause bound.
- After a backend restart every lease is suspended until the snapshot is reconciled. A command that fails or times out during reconciliation ends the wait and is then handled as any failed command: no lease becomes active on it.
- An outside change to a property AUD owns is published and re-applied once. A second outside change within a short window means two writers are fighting: AUD reports the backend degraded and stops writing that property. Outside changes far apart are separate incidents, and a degraded backend is tried again after a quiet period, so one misbehaving client cannot end focus management for the rest of the drive.

```json
{
  "method": "RequestFocus",
  "requestId": "tts-42",
  "streamId": "registered-nina-tts",
  "mode": "GAIN_TRANSIENT_MAY_DUCK",
  "requestedDurationMs": 15000
}
```

```json
{
  "status": "GRANTED",
  "token": "opaque-example",
  "epoch": 7,
  "policyRevision": 18,
  "effectiveRole": "nina_tts"
}
```

Caller identity is derived from authenticated IPC, not JSON. Stream registration must bind to actual graph ownership. Grant notification follows successful policy enforcement. Client requests are serialized or otherwise made linearizable; delayed callbacks must not resurrect stale leases. The daemon must not process PCM or block the real-time audio thread.

## 9. Capture policy and privacy

| Capture purpose | Default policy |
|---|---|
| Wake detection | Local, low-privilege, only when enabled and privacy permits |
| Nina ASR | User-initiated conversational session; bounded |
| Barge-in detection | During Nina speech only under valid consent and AEC capability |
| HFP/projected call | Exclusive conversational capture while active |
| Projected assistant | Explicit activation; exclusive with Nina conversational capture |
| Recording / web microphone | Denied by default; separate explicit permission |

**Revocation boundary.** At ringing, advance the capture generation before requesting graph disconnect. Reject old callbacks and new assistant requests during ringing and the call. Confirm backend cutoff for every competing route. If evidence is missing, keep local call capture closed and report the unavailable route alongside the actual call state. Recheck mute and the current call identity before granting. A delayed release after termination cannot reopen a route. See [SEC §6](../IVX-SEC/).

**The call's word while it rings (owner, 25 December 2026; [IVX-EXP §10.1](../IVX-EXP/IVX_Experience_Orchestration_v0.2.md#101-a-call-the-ring-the-press-and-nina-25-december-2026)).** One exception to "reject new assistant requests during ringing", and it is Nina's only. Nobody but Nina hears her name: she has one capture route with one purpose at a time, so AUD grants nothing "after her name". There is a second purpose, `CallWord`, beside `Wake`. At the first credible ring AUD ends her `Wake` route with the reason `Ringing`, as it ends every conversational capture; with that reason she may ask for `CallWord` and for nothing else, and asks at once. A grant is always the answer to an asking. The `CallWord` grant covers the whole ring: on it she is asleep and listens for her name, and her voice has no turn. What she does after her name is hers (IVX-EXP §10.1: the call's two deeds, answer and reject, and no other). When the call is answered or the ring ends AUD ends the `CallWord` route; she asks for `Wake` again only after the event that the call is over. During the call nothing of Nina's listens (the paragraph below; no exception is made there). The ledger of who hears says `CallWord` in its own column. During the ring the cabin's sound goes where it goes whenever she is asleep and listening for her name: no more and no less. Without an echo canceller (M4) a word to her can only be said in the ring's pauses. The names `CallWord` and `Ringing` are the proposal of her core's keeper and stand until the audio service's maker says otherwise. Not built.

Wake detection is not unrestricted recording. Default during active calls: suspend Nina wake/ASR and other conversational capture to avoid call-content leakage; any future exception requires explicit privacy review. Decided so for Nina (owner, 25 December 2026): while a call is on she does not listen, not for her name either. Hardware/software mute revokes capture and blocks regrant until user clears it. Display actual capture state, not inferred listening. No raw microphone or call audio in diagnostic logs. Define retention and network transmission in IVX-AI privacy policy. Nina's persona view and the content WebView have no microphone permission; capture reaches Nina only through the authorized Nina audio adapter.

Enforce access at graph/session and OS permission boundaries, not only cooperative callbacks. If the selected AGL stack cannot isolate unauthorized clients, record a security blocker. Avoid direct ALSA bypass by untrusted applications. On policy failure revoke capture conservatively.

## 10. Nina conversational integration

Nina is a black-box agentic subsystem; semantic core, Metis rules and Pi agentic loop are internal. The audio service receives typed voice lifecycle requests and emits confirmed grants/revocations. It does not interpret language or decide conversational meaning. FSTTM remains separate from audio focus.

| Phase | Capture | Output / media |
|---|---|---|
| Idle | Permitted wake detector | Normal media |
| Wake detected | Request ASR grant | Optional listening attenuation |
| Listening | ASR active | Duck as needed for intelligibility |
| Thinking | Release ASR unless explicit follow-up session | Restore media when no other constraint |
| Speaking | TTS output grant; permitted barge-in detector | Duck media |
| Follow-up | New or renewed bounded ASR grant | Listening policy |
| Finished | Release conversational grants | Reconcile media |

Avoid rapid volume pumping between short listening/thinking/speaking phases; a bounded hold/hysteresis is a tuning candidate, not permanent ducking.

Barge-in example: Nina speaks while music is ducked. User says stop. AEC-supported detector identifies user speech, Nina cancels TTS and releases its output lease. If the user continues speaking, ASR obtains a capture grant and optional listening attenuation; otherwise media returns to current base gain. Cancellation must stop buffered TTS as well as future generation. Do not restore music unconditionally while ASR still requires ducking. Reject self-triggering from TTS or projected assistant audio.

Navigation interruption: Nina speech is suspended or canceled, navigation prompt plays, then Nina may request continuation if its content is still relevant and conversational floor allows it. Never replay a stale response solely because focus returns.

## 11. Acoustic signal path and hardware

```text
Media / radio / TTS / navigation / call downlink
        -> per-stream gain and policy attenuation
        -> mixer / output processing -> speaker
                    |
                    +-> synchronized playback reference
USB array -> channel selection / beamforming (if supported)
          -> AEC -> noise suppression / gain control as validated
          -> authorized wake / ASR / call capture endpoints
```

AEC reference must represent actual rendered audio including ducking and all relevant streams, with timing aligned to microphone capture. Exact reference tap depends on hardware DSP and graph topology. Avoid double AEC/AGC when array firmware or Bluetooth/phone path already processes audio. Measure USB clock drift, resampling, latency, echo tail, clipping, channel mapping and acoustic coupling. Validate array performance with music, road noise, ventilation and speaker playback. PipeWire echo-cancel modules and available DSP backends are candidates; verify build support and quality. Do not claim full-duplex barge-in until measured.

## 12. Routing, telephony and projection

WirePlumber/AGL integration selects authorized output and capture devices, manages hotplug and profiles. Maintain logical roles (CABIN_OUTPUT, CABIN_MIC, CALL_OUTPUT, CALL_MIC) mapped through HAL capability discovery. Initial single-zone design can later extend to per-zone focus without changing client semantics.

Bluetooth A2DP sink handles phone media; AVRCP provides control/metadata; HFP hands-free handles call audio and SCO/eSCO transport. PBAP/MAP are connectivity services, not audio focus. Exact BlueZ/telephony backend and profile switching must be verified. Do not confuse A2DP media with HFP call audio. On call setup, coordinate profile/route transition and capture grant; if route fails, report failure and avoid leaking call audio to unintended devices. On hang-up restore eligible media route, not stale playback.

Projection is not mandatory; Android Auto is planned as an IVX feature plugin and CarPlay is not planned for now. Receiver adapters register distinct media, navigation, call and assistant roles when receiver contracts permit. If receiver exposes a composite stream, document limits and use receiver-supported focus/ducking controls; do not invent independent stream access. Prevent double attenuation between phone and host. Projection disconnect revokes all session grants. Wired-first/wireless-later remains proposed sequencing; receiver licensing and protocol access unresolved.

Web media is registered as a controlled playback client, with autoplay restricted and capture denied by default. Native and projected sources follow the same policy. No direct privileged bridge from external WebView.

## 13. Failure recovery and observability

| Failure | Required behavior |
|---|---|
| TTS crashes / network fails | Revoke lease, remove its attenuation, reconcile |
| Nina unavailable | Native media, radio, navigation and telephony remain usable |
| Audio manager restarts | New epoch; revoke stale capture, reconstruct trusted stream inventory and current intent |
| PipeWire/WirePlumber restarts | Invalidate backend state, re-register streams and reapply policy before admission |
| USB microphone removed | Revoke capture, notify Nina/call service; no silent switch to unapproved mic |
| Output device removed | Suspend affected streams; select approved fallback or report unavailable |
| Call setup fails | Release pending grants, restore eligible media |
| Policy update fails | Retain last validated policy or conservative fallback |
| Package OTA | Quiesce, revoke grants, restart under assigned lifecycle owner, reconcile |

Conservative fallback must not grant unauthorized capture or permit competing speech. Define a native playback recovery path rather than indefinite mute. Recovery is not a safety guarantee. Record structured events with monotonic time, role, pseudonymous session, policy revision, reason, requested/confirmed state and backend errors. Exclude audio samples, transcripts and unnecessary personal data. Use pw-top, pw-dump and WirePlumber diagnostics on test systems. Measure grant-to-enforcement delay, interruption latency, underruns, recovery, AEC quality and CPU/memory per target.

## 14. Technology and implementation strategy

| Candidate | Disposition |
|---|---|
| PipeWire | Adopt the underlying graph. The pinned AGL 22.0.1 image carries PipeWire 1.6.8 ([package evidence](../../research/agl/components.md)) |
| WirePlumber | Reuse session/device policy. The image carries WirePlumber 0.5.14, run as separate audio, Bluetooth, policy and video-capture instances; The AGL configuration enables WirePlumber's role policy (inspected 22 December, AUD-WP01, §14.1), so it is an existing writer of stream state |
| AGL audio services | `agl-service-audiomixer` 2.0 is in the image and handles volume and navigation gain from VSS signals ([source reference](../../research/agl/components.md)). It is an existing writer of master volume and mute (§14.1): the owner decides whether IVX-AUD replaces it or drives it (AUD-WP04) |
| Go | Preferred candidate for deterministic policy daemon, subject to IPC/backend integration |
| C++ | Candidate for native PipeWire adapter or daemon where bindings require |
| Rust | Alternative; evaluate toolchain and integration |
| Perotheia/Theia | Existing middleware and package-based lifecycle; no A/B assumption |

Do not choose language solely from preliminary preference. Keep policy core pure and independently testable, backend adapter replaceable, and graph processing outside daemon. A Go core with C/C++ adapter is a candidate, not a settled requirement. Verify license and build integration. Proposed repository structure: policy/, contracts/, adapters/{pipewire,agl,simulation}, clients/, tests/{unit,contract,integration,acoustic}, config/, docs/. Existing HAL and IPC must be inspected before public API freeze.

### 14.1 What the image already does (inventory, 22 December 2026)

Read from the emulator image (AGL 22.0.1 `agl-ivi-demo-qt`, qemux86-64, booted) and checked against the SDK sysroot's `50-AGL-media-role-nodes.conf`, WirePlumber's `rescan-media-role-links.lua` and `agl-service-audiomixer` at `b51d14b`. The configuration comes from `meta-agl-demo` and is not specific to a machine; it has not been read on the Pi 4.

**WirePlumber role policy (the `policy` instance).** Eight loopback sinks, one per role. A stream with no role is treated as Multimedia. Streams cannot be moved between sinks.

| Role sink | Roles | Priority | To lower-priority roles |
|---|---|---|---|
| multimedia | Music, Movie, Game, Multimedia | 25 | mix |
| speech-low | Speech-Low | 30 | cork |
| custom-low | Custom-Low | 35 | cork |
| navigation | Navigation | 50 | duck |
| speech-high | Speech-High | 60 | cork |
| custom-high | Custom-High | 65 | cork |
| communication | Communication | 75 | cork |
| emergency | Emergency, Alert | 99 | cork |

- Duck sets `Props.volume` to 0.2 (linear) on the role loopback's output node, not on the client's stream, and restores 1.0 on every rescan.
- Cork deactivates the link between the client's stream and its role sink. The client is not paused and is not told.
- Stream-volume restore is disabled in every AGL profile.

So the image already applies the conflict the first increment is about (a navigation prompt over radio), with a different duck level (0.2 against §7's 0.25), per role and not per stream, with no lease, expiry or confirmation, and with speech roles corking media silently.

**`agl-service-audiomixer`.** It has no API of its own; it follows KUKSA VSS signals only. It writes volume, mute, balance and fade on the default sink (the equalizer filter `eq-sink` in the image) and bass and treble on the equalizer, from `Vehicle.Cabin.Infotainment.Media.Volume`, the steering-wheel volume and mute switches and the `Media.Audio.*` signals. Its navigation volume and mute path looks for a control named `Playback: Navigation` while controls are named by node description (`Navigation`), so that path appears inert (read from source, not exercised).

**Writers for the first increment.**

| Property | Writer | What happens to the existing one |
|---|---|---|
| Per-stream policy gain and mute | IVX-AUD, on the client's own stream node | An IVX configuration fragment sets every role's lower-priority action to `mix`. WirePlumber still routes by role and still writes 1.0 on the loopback output nodes, which AUD never touches |
| Pause | IVX-AUD tells the client through its functional path, and mutes the stream node if the client cannot pause or does not within a bound | WirePlumber's cork is off by the same fragment |
| Master volume and mute | IVX-AUD, on the default sink (decided 22 December 2026) | `agl-service-audiomixer` is not started in the IVX image. Until AUD takes the steering-wheel volume and mute switches in as read-only observations, and owns balance, fade, bass and treble, those have no writer and the equalizer keeps its defaults |

Not yet shown on a graph (AUD-EXP-P07): that the property AUD writes on a stream node multiplies with the volume a client sets on its own stream instead of being overwritten by it, and what an unregistered stream does. With every role on `mix` and Multimedia as the default role, an unregistered stream is audible at full level unless AUD mutes it.

A new stream node is audible from the moment it appears until AUD's mute on it is confirmed. Closing that gap needs nodes that are created muted (a WirePlumber hook), which belongs to the PipeWire backend (AUD-EXP-P07).

**The hook's mute is the stream's birth (23 December 2026; ivx-hmi `8331b9f`).** The image has that hook (meta-ivx `mute-new-streams.lua`): it mutes every new stream some milliseconds after the node appears, so that a stream is silent until AUD answers and for as long as AUD is down. The rig's sound case showed what that costs when AUD is faster than the hook: in 10 of 12 emulator runs the hook's mute came after AUD's unmute of a granted stream, up to 0.275 s late, and the stream fell silent until AUD wrote again. The rule since then: there are two writers of a stream's mute and they never overlap. The hook writes once, at birth; the backend tells AUD of a new stream only when that mute is on the graph, and every write after it is AUD's. A stream nobody mutes within a second is announced all the same and AUD mutes it; the count of such births is a fault signal, zero on an image with the hook. Two cases were left open by that: a client that creates its stream already muted, and streams that exist when `ivx-audiod` connects, were announced at once, so a late hook could still follow AUD's write there.

**The hook marks what it has muted (23 December 2026; shown by `ivx-plugin` on the host and in a guest, not yet on main when this was written).** The hook writes a mark for each node it has muted: metadata object `ivx-aud`, key `muted`, subject the node's bound id, value its `object.serial`. The subject has to be the id, because PipeWire hands a metadata property only to a client that may see its subject. The backend waits for the mark and not for a value of mute, which closes both cases: a stream that is muted but not marked is not announced, and an unmarked stream is not in the snapshot `ivx-audiod` reads when it connects. In a guest the service was told of a stream 16 to 27 ms after it appeared with the new hook, and after 1.0 to 1.3 s (the timeout) with the old one. The hook and the `ivx-audiod` that waits for the mark go into an image together.

- **The fault signal** is now a log line of `ivx-audiod` for each stream that came without the mark. The image's test is that their count is zero after the rig's sound cases, on a run in which the session manager was not restarted.
- **A session manager that restarts does not visit the streams that exist, and that is the rule, not a gap.** The marks are gone with it, the sound goes on, and nothing is muted twice. A hook that muted the existing streams again would be the second writer that this rule removed, and a hook that marked them without muting would make the mark say something it does not know. So an `ivx-audiod` that connects after such a restart is told of those streams after the timeout and logs each one; those lines are true, since the streams are no longer covered by a birth the hook saw. A restart of the session manager is itself a fault to report: the backend logs once when the `ivx-audiod` metadata object disappears and once when it is back, so that the lines after it can be read.
- **Not shown yet:** the new `ivx-audiod` itself in a guest, the rig's sound case, and a machine under load.

## 15. Work packages for coding agents

| ID | Deliverable | Acceptance gate |
|---|---|---|
| AUD-WP01 | Pinned AGL/PipeWire/WirePlumber inventory | Actual image packages, graph policy, ownership, licenses |
| AUD-WP02 | Policy model and simulator | Exhaustive role-pair rules, deterministic lease/reconciliation tests |
| AUD-WP03 | IPC and identity contract | Authenticated registration, epochs, revisions, idempotency |
| AUD-WP04 | Backend adapter | Confirmed duck/pause/mute/routing, no competing policy writers |
| AUD-WP05 | Native media/radio integration | User intent preserved; source switching |
| AUD-WP06 | Capture arbitration | Enforced permission, privacy mute, reconnect |
| AUD-WP07 | Array and AEC investigation | Measured channel layout, reference alignment, barge-in feasibility |
| AUD-WP08 | Nina voice adapter | Wake/listen/think/speak, cancellation, degraded operation |
| AUD-WP09 | Navigation and notifications | Bounded prompts, stale discard, overlap policy |
| AUD-WP10 | Bluetooth and projection adapters | HFP/SCO, receiver role mapping, call preemption |
| AUD-WP11 | HMI integration | Confirmed volume/mute/capture indicators, contextual dial bindings |
| AUD-WP12 | Target and recovery validation | Pi 4/Q6A evidence, crash/hotplug/OTA tests |

Start WP01, WP02 and WP07 feasibility in parallel. Minimum prototype: simulated policy core plus Pi 4 PipeWire test graph with media, TTS and navigation streams; verify overlapping attenuation and owner death before integrating Nina. Then capture and acoustic tests, native clients, phone/projection. No live vehicle dependency. Each coding assignment identifies allowed files, interfaces, test evidence, licensing and non-goals.

## 16. Planned acceptance scenarios

All tests are proposed, not executed. Separate invariant contract tests from target-specific acoustic and performance results.

| ID | Scenario | Expected result |
|---|---|---|
| AUD-T01 | Media starts | Normal authorized playback |
| AUD-T02 | Nina TTS starts/ends | Duck and restore current base gain |
| AUD-T03 | Navigation overlaps TTS | Defined speech interruption; no uncontrolled overlap |
| AUD-T04 | Two duck leases end in either order | Remaining attenuation preserved |
| AUD-T05 | User changes volume while ducked | New base volume restored |
| AUD-T06 | User pauses during call | No automatic resume |
| AUD-T07 | User changes source during interruption | Old source not resumed |
| AUD-T08 | Wake detection during music | Permitted capture remains active |
| AUD-T09 | Thinking phase | Listening attenuation released when eligible |
| AUD-T10 | Barge-in | Buffered TTS canceled; valid ASR transition |
| AUD-T11 | TTS self-echo | No unintended wake/command |
| AUD-T12 | TTS process dies | Lease cleaned up |
| AUD-T13 | Lease expires / duplicate release | Idempotent reconciliation |
| AUD-T14 | Unauthorized client claims call role | Denied |
| AUD-T15 | Stale token after restart | Rejected |
| AUD-T16 | Ring during active and pending capture for each assistant separately, inject late grant | Both grants revoked, late callback fenced and zero call capture while ringing. The one exception while it rings: Nina's `Wake` route is ended with the reason `Ringing`, and she may ask for `CallWord` and for nothing else (§9; EXP-T50) |
| AUD-T17 | Hang-up, missed call or decline | Neither assistant regains capture without fresh activation and authorization. Preserve manual pause. |
| AUD-T18 | Answer with delayed backend release | Exclusive call capture only after verified release. Zero overlap. |
| AUD-T19 | Call route fails | No unintended audio leakage |
| AUD-T20 | Navigation prompt expires during call | Discard stale prompt |
| AUD-T21 | USB mic unplug | Capture revoked and honest status |
| AUD-T22 | Privacy mute | All affected capture blocked |
| AUD-T23 | External WebView requests microphone | Denied by default |
| AUD-T24 | PipeWire restart | Re-register and reconcile |
| AUD-T25 | WirePlumber restart | No stale graph policy |
| AUD-T26 | Audio daemon crash | Conservative capture state and native recovery |
| AUD-T27 | Nina offline | Native audio remains usable |
| AUD-T28 | Projection disconnect | Session grants removed |
| AUD-T29 | HFP/A2DP transition | Correct route and eligible restoration |
| AUD-T30 | Unsupported composite receiver stream | Documented fallback, no double duck |
| AUD-T31 | Package update | Quiesce/recover without stale grants |
| AUD-T32 | Invalid policy configuration | Rejected atomically |
| AUD-T33 | Rapid focus requests | Deterministic result, bounded queues |
| AUD-T34 | Simultaneous media and prompts | No clipping beyond validated limits |
| AUD-T35 | Array under cabin noise | Recorded ASR/AEC/barge-in metrics |
| AUD-T36 | Independent safety audio | IVX failure does not disable external mandatory warnings |

Numeric latency, acoustic quality and resource thresholds remain to be established from bench measurements. Record exact board, image, package revisions, device configuration and test method. No automotive safety certification is implied.

## 17. Architecture decision register

| ADR | Decision | Status |
|---|---|---|
| AUD-ADR-001 | Independent IVX audio authority | Foundational direction |
| AUD-ADR-002 | Six Android-inspired focus primitives | Previously agreed |
| AUD-ADR-003 | Separate playback, capture and FSTTM floor | Foundational direction |
| AUD-ADR-004 | PipeWire/WirePlumber reuse | Proposed integration |
| AUD-ADR-005 | Revocable focus leases | Proposed |
| AUD-ADR-006 | Pairwise deterministic interaction matrix | Proposed |
| AUD-ADR-007 | Independent base gain and attenuation | Proposed |
| AUD-ADR-008 | Minimum active duck gain; pause dominates | Proposed |
| AUD-ADR-009 | Manual intent authoritative | Previously agreed |
| AUD-ADR-010 | Fresh activation and authorization for each assistant after a call | Previously agreed |
| AUD-ADR-011 | Actual playback reference for AEC | Proposed |
| AUD-ADR-012 | Nina black-box audio client | Foundational direction |
| AUD-ADR-013 | Single-zone initial scope | Proposed |
| AUD-ADR-014 | Go policy core candidate | Under review |
| AUD-ADR-015 | Mandatory warning audio external | Consistent with system boundary |
| AUD-ADR-016 | Trusted role registration and graph enforcement | Proposed |
| AUD-ADR-017 | Semantic context cannot override deterministic policy | Foundational direction |

## 18. Open items and references

Open: the configuration and ownership of the audio stack in the pinned AGL 22.0.1 image (inspected on the emulator image, §14.1; not yet on the Pi 4, whose devices are also not inspected);  existing HAL and Perotheia IPC; audio output hardware; Sipeed array firmware/channel/DSP capabilities; Bluetooth telephony backend; projection receiver access; acoustic tuning; capture isolation; language selection; exact gain/priority/ramp/timeout values; process supervision and recovery; privacy policy and measurable acceptance thresholds.

References supplied in preliminary research and project discussions (not independently revalidated in this revision):
- [Android AudioFocusRequest](https://developer.android.com/reference/android/media/AudioFocusRequest)
- [Android Automotive audio focus](https://source.android.com/docs/automotive/audio/audio-focus)
- [PipeWire audio architecture](https://pipewire.pages.freedesktop.org/pipewire/page_audio.html)
- [PipeWire pw-top](https://pipewire.pages.freedesktop.org/pipewire/page_man_pw-top_1.html)
- [WirePlumber documentation](https://pipewire.pages.freedesktop.org/wireplumber/)
- [AGL UCB](https://www.automotivelinux.org/software/unified-code-base/)
- [IVX HMI v0.2](../IVX-HMI/IVX_HMI_Architecture_v0.2.md)

Revision 0.1 records the initial audio architecture and proposed contracts for subsequent engineering decomposition. No implementation or validation completion is claimed.


## 19. L8 Experience integration — initial executable increment

Owner direction, 22 December 2026: implement audio focus together with event wiring to [IVX Experience](../IVX-EXP/IVX_Experience_Foundation_v0.1.md), not as an isolated policy simulator. This increment retains the deterministic AUD policy and existing executable L8 reference. The future Metis composition described below is a proposed evolution, not a second active policy engine or an amendment to the native audio recovery requirement.

### 19.1 Ownership and semantic boundary

L8 owns coherent activity context, visual attention and contextual control binding; AUD owns playback/capture leases, authorized roles, actual graph state and enforcement. An activity may be visually foreground without audio focus, or audible without a visible panel. Home or Nina minimization does not implicitly release audio or grant capture. Functional clients request focus directly from AUD, and the System UI submits the user's volume and mute operations directly to AUD under the control binding L8 selected and L7 applied ([API §7](../IVX-API/IVX_Service_and_Interface_Contracts_v0.1.md#7-dynamic-control-protocol)). L8 is on neither path. L8 supplies context and consumes confirmed audio observations. Neither component writes the other's authoritative state.

```mermaid
flowchart LR
  D[Radio / Navigation / Phone / Nina adapters] -->|typed focus requests| A[IVX Audio Manager]
  D -->|activity observations| E[L8 Experience]
  E -->|activity context, observation only| A
  A -->|confirmed focus / route / gain / capture observations| E
  E -->|presentation decision and control binding| H[L7 System UI]
  H -->|experience intent, applied acknowledgement| E
  H -->|volume / mute under the applied binding| A
  A -->|confirmed base gain and mute| H
  A <-->|enforce / observe| W[AGL / WirePlumber / PipeWire]
  E -. future ontology ports .-> M[Experience composition of L8]
  A -. future audio domain ports .-> M
```

Future target: L8 contributes activity and attention rules; the audio domain contributes compatibility and resource semantics. Concrete observations are upcast through shared ontology ports and composed by L8's own linear-logic composition, which is not Nina's Director (owner, 24 December 2026; [IVX-EXP Foundation §6.2](../IVX-EXP/IVX_Experience_Foundation_v0.1.md#62-l8-is-a-composition-of-its-own-owners-decision-of-24-december-2026)). Admitted decisions are downcast into typed AUD requests, with confirmed outcomes returned as observations. Linear resources may represent exclusive conversational capture or bounded shared playback eligibility. The exact ontology, rule placement and authority handoff remain open. No duplicated semantic writer: migrate a covered decision only after equivalent contract tests and explicit ownership transfer. AUD retains independent identity checks, privacy, expiry, enforcement, reconciliation and native recovery; define Director outage behavior before migration. No semantic result constitutes an actual graph acknowledgement.

### 19.2 Initial event wiring contract

Logical names below are proposed, not frozen IDL. Inspect existing Artheia/Theia contracts and actual AGL integration first; reuse approved transport and types rather than introduce a parallel event bus. Host SITL may use typed in-process adapters with the same semantics. Separate commands, observed events and projections.

| Message | Producer → consumer | Meaning |
|---|---|---|
| ActivityContextChanged | L8 → AUD | Current activity identity/generation, selected presentation, context revision. An observation: in this increment AUD records it for trace correlation only and grants, revokes or changes no gain because of it. AUD behaves the same when it is absent or stale (AUD-EXP-P06) |
| RegisterStream / RequestFocus / RenewFocus / ReleaseFocus | Registered functional adapter → AUD | Existing §8 lease contract; role assigned by trusted registration |
| PlaybackIntentChanged (§8 `ReportPlaybackIntent`) | Functional service → AUD | Confirmed user play/pause/stop/source intent, not transient policy suspension |
| FocusStateChanged (§8 `FocusGranted`, `FocusDenied`, `FocusLost`, `FocusRestored`) | AUD → client and L8 | The §8 lease state (delayed, pending, active, suspended, released, revoked, denied); confirmed enforcement and reason |
| AudioStateChanged (§8 `StreamStateChanged`, `AudioDeviceChanged`, `CaptureRevoked`) | AUD → L8, L7 and relevant clients | Confirmed base gain, effective gain, mute, route, stream state and capture status as applicable |
| AudioControlIntent (§8 `SetUserVolume`, `SetUserMute`) | L7 → AUD | User volume/mute operation submitted by the System UI under the control binding L8 selected and L7 applied. It carries the binding identity and revision, and AUD admits it only under the binding that trusted policy last installed (API §7, service admission after a switch). L8 does not relay it, so volume and mute keep working while L8 is down, under the conservative native fallback (AUD-EXP-P06). In this increment the only control is the System UI's own master volume and mute; its binding is the fixed default, fenced by the AUD service epoch. Dial bindings (EXP §7) use the same fields later |
| AudioSnapshot (§8 `GetSnapshot`) | AUD → reconnecting consumers | Consistent current inventory, leases and observations with revision/cursor |

Carry authenticated source, service incarnation, activity/stream/session generation where applicable, correlation ID, monotonic observation/expiry and revision. Use independently scoped revisions; do not compare L8 and AUD counters as one clock. Snapshot plus deltas must have a consistent cursor or equivalent reconciliation; no ordering assumption across RPC streams. Fence stale replies, deduplicate requests, bound queues, reject unknown roles, do not replay commands on reconnect. Publish actual applied state only after backend confirmation; pending/failed/unknown distinct. Do not feed an observation back as a new command. L8 must not block presentation on audio event delivery; AUD must not block native playback on L8 availability. No PCM on the event interface.

### 19.3 First end-to-end slice

Implement a separately testable AUD policy component and backend adapter, integrate with the existing L8 reference and System UI host, and provide registered Radio/media and Navigation prompt clients (fixtures acceptable where real functional adapters are not ready). Use existing native feature registry and generation fencing; do not add feature-specific policy to QML. Recommended placement for this increment: a plain C++ policy library with no Qt, PipeWire or transport dependency, built and tested in the existing Bazel workspace beside `//experience` in ivx-hmi, with the backend behind an adapter interface (simulated first, PipeWire second). That matches the pinned C++ toolchain and the L8 reference, and it needs no new daemon. The `ivx-audio` repository and the daemon and IPC split of §3 and §8 follow once this contract has run. AUD-ADR-014 (Go policy core) stays under review and is not adopted by this increment. A host simulation backend is explicitly labelled simulated; then exercise actual PipeWire streams on the AGL virtual target or documented bench target. Inspect pinned AGL audio service and WirePlumber ownership before choosing graph control; do not run two policy writers.

Sequence: user starts Radio through its authorized functional path; Radio requests GAIN; AUD confirms grant and actual stream state; L8 observes audio state. User selects Navigation via launcher; L8 applies presentation through L7 without stopping Radio. Navigation requests GAIN_TRANSIENT_MAY_DUCK for a valid bounded prompt; AUD applies attenuation and confirms before prompt playback; L8 receives observation, retaining Navigation visual attention. Prompt completes or expires; AUD releases only that lease and recomputes from current user intent. Volume changes during ducking are applied to base gain and reflected in the control projection. Radio remains selected for audio independently of visual selection.

Add Nina TTS fixture as a second transient source to exercise overlap, cancellation and strongest attenuation; actual Nina voice integration and capture follow WP06–08. Do not open microphone access in this playback increment. Incoming call/capture revocation invariants remain mandatory before telephony/assistant capture is enabled.

### 19.4 Coding-agent acceptance and evidence

| ID | Gate (all NOT_RUN at authoring) |
|---|---|
| AUD-EXP-P01 | Independently build/test policy and L8; typed event adapter wired to real System UI host, no QML arbitration |
| AUD-EXP-P02 | Radio audible while Navigation visually foreground; Home and Nina toggle do not change playback intent |
| AUD-EXP-P03 | Bounded prompt requests duck, enforcement ack precedes prompt, release restores current base gain; show correlated trace |
| AUD-EXP-P04 | Change volume during duck, manual pause/source change, overlapping transient leases and cancellation; no stale restoration |
| AUD-EXP-P05 | Backend failure, owner death, expiry, duplicate release, stale epoch/generation and reconnect snapshot; no false active grant |
| AUD-EXP-P06 | L8 unavailable/restarted: native AUD path remains usable; reconcile observations without replay; stale control binding rejected |
| AUD-EXP-P07 | Actual PipeWire/AGL or documented bench graph: two playback streams, measured attenuation and release, graph evidence and no competing writer; distinguish from SITL |
| AUD-EXP-P08 | Document future Metis adapter seam and one-writer handoff; no live Metis or capture qualification claimed |

Start with AUD-WP01–04 and WP05/WP09/WP11 integration slice. Coding agent must inspect current repositories, choose implementation placement/build and existing contract reuse with rationale, deliver executable code plus tests and event trace, and record exact revisions, commands, environment and PASS/FAIL/BLOCKED/NOT_RUN. If target graph access is blocked, report it separately rather than marking simulation as target success. Defer exact production priorities, ontology schema, microphone/AEC, receiver and telephony integration, and physical qualification. This section is implementation assignment, not evidence of completed code.

### 19.5 State of the increment (22 December 2026)

**Process placement (decision of 22 December 2026).** The first increment linked the policy core and the PipeWire backend into the System UI. That ends with the first out-of-process client: a System UI crash would end every lease, and after the restart a playing stream stays muted until its client has registered again. The audio service becomes a process of its own (`ivx-audiod`, a unit of the image), as §5 always had it; the System UI is one of its clients, for master volume, mute and the snapshot L8 observes. The simulated in-process form stays for host tests. A registration distinguishes who asks (a plugin host) from whose stream it is (a system part such as the player). The audio service is a child of Theia's supervisor like every process IVX brings (PLT-002 §4). It identified a caller and a system part's stream by the systemd unit of the process; under the supervisor the same question, which named child a process is, is answered by the supervisor, in a way to be settled with Theia's maintainer. The rule does not change: identity comes from the platform, never from what a client says about itself.

Implementation: ivx-hmi `audio/` (policy core, simulated and PipeWire backends, `aud-graph-check`), `system-ui/AudioHost` (the typed in-process adapter) and the L8 observation in `experience/`, at `5a7e267`; meta-ivx `98aff5d` (WirePlumber fragment, audiomixer not started).

| Gate | Status | Evidence tier |
|---|---|---|
| AUD-EXP-P01–P06 | PASS | Host only: the real System UI host and L8 reference, offscreen, on the **simulated** backend. The Radio, Navigation-prompt and Nina-TTS clients are fixtures inside the test, not feature backends, and a Receiver presentation stands in for a navigation screen |
| AUD-EXP-P07 | PASS, emulator image only | QEMU x86-64, AGL 22.0.1, PipeWire 1.6.8, WirePlumber 0.5.14, three boots. `aud-graph-check` runs the policy core and the PipeWire backend in one process with two tone streams of its own; levels measured on the sink monitor and on the sound card's output recorded by QEMU. Not run on the bench Pi 4, and not through the System UI, which is not in the image yet |
| AUD-EXP-P08 | Documented below | No Metis code |

Measured on the emulator image: a stream at its own volume 0.5, ducked by AUD to 0.25, plays at 0.125 of the reference (0.126 on the monitor, 0.125 on the card's output) and returns to 0.5 on release. AUD writes `Props.volume` and `Props.mute` on the stream node and never `channelVolumes`, which stays the application's; the two multiply. The eight role loopbacks stayed at 1.0 with the fragment in place, and every change on both streams and the master was AUD's.

Open after this increment, in this order:

1. **A stream can undo what AUD writes on it.** AUD's duck and mute are properties of the application's own stream node, and its own volume is a multiplier AUD does not bound. An application that raises its own volume cancels a duck; one that writes its own mute or volume back is a second writer, and after two such changes inside the window AUD stops writing that property for the quiet period, which leaves the application audible. Sufficient among cooperating first-party features. Not sufficient for code IVX does not write (a projection receiver, a third-party player) or for the rule that a stream without focus is silent. Enforcement for those needs a point the application cannot write: its link, or a node in front of the sink that the session manager owns. To be shown on the image before a design is chosen. **Measured on the emulator image on 22 December 2026** (ivx-hmi `d055193`, `aud-graph-check --own-client`, two runs, levels on the sink monitor): a ducked stream that raises its own channel volumes to 4.0 goes from ×0.250 back to ×1.000 and the service does not notice; a stream without focus that writes its mute back every 100 ms is audible at ×1.000 and stays so after it stops writing; a ducked stream that writes its volume back to 1.0 does the same. All three bypass the service. The remedy is the next audio work after the service has its own process: what an application client is permitted to write in the graph is measured first, since moving enforcement to a node the application does not own helps only if it cannot write that node either.
2. **Applications in other processes cannot ask for focus.** The client interface is in-process. The Radio feature's own backend registering with AUD and asking for focus needs the IPC of §19.2.
3. **The System UI with the PipeWire backend has not run on a target.** On the host it runs without a daemon and grants nothing.
4. **Pause on a graph** (Nina over navigation) is tested on the host only.
5. **The emulator image is not reproducible from pushed commits.** Its meta-ivx tree carries uncommitted recipes, and meta-ivx-emu and the emulator scripts have no remote. The audio files in that tree are byte-equal to meta-ivx `98aff5d`.

**Order of enforcement for a grant.** Everything the new lease silences or ducks is confirmed first; only then is its own stream unmuted, and only when that is confirmed is the lease active. AUD does not rely on a client waiting for its grant before it plays, for the same reason it mutes streams nobody registered.

**Master volume steps.** A step from a dial or a button is relative to the value AUD is moving to, not to the last confirmed one, so two quick steps are two steps. The control shows the confirmed value.

**Service epoch.** A restarted AUD has a new epoch. It is taken from something that differs at every start, never a constant.

**The Metis adapter seam (AUD-EXP-P08).** Semantics are chosen in three places of the policy core and nowhere else: admission (granted, delayed or denied), the action a rule maps to (duck, pause, replace, delay, deny) and the suspension pass. Everything around them stays native and is never delegated: identity, token, epoch and binding checks, expiry, the confirmation and pause bounds, enforcement through the backend, reconciliation and the second-writer rule. On the L8 side the seam is the `Experience` interface, which already receives the audio observation.

Handing one decision to the experience composition (L8's own rules; "the Director" in the steps below means that composition, not Nina's Director) takes four steps, and the first candidate is the delay rule for a request into a paused role:

1. **Shadow.** The Director computes the same decision from the observations. AUD logs any disagreement; the native rule stays the writer.
2. **Equivalence.** The tests and mutations that cover the rule run against the Director-backed decision and still pass.
3. **Transfer.** A configuration revision names the Director as the owner of that one decision, and the snapshot shows it, so the decision never has two writers.
4. **Outage.** If the Director gives no answer within the confirmation bound, AUD decides that request by its native rule and reports that it did. A Director result is never a graph acknowledgement: a grant still waits for the backend.

