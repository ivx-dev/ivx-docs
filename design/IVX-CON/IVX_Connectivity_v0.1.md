# IVX — Connectivity

| Document control | Value |
|---|---|
| Identifier | IVX-CON-001 |
| Version | 0.1 · 19 December 2026 |
| Status | Reviewed preliminary design · phone, board and receiver validation pending |
| Parent | [IVX-SYS-001 v0.6](../../system/IVX-SYS-001/) |
| Related | [Software Stack v0.4](../IVX-SW/IVX_Software_Stack_v0.4.md) · [HMI v0.2](../IVX-HMI/IVX_HMI_Architecture_v0.2.md) · [Platform & Deployment v0.1](../IVX-PLT/IVX_Platform_and_Deployment_v0.1.md) · [Audio v0.1](../IVX-AUD/IVX_Audio_Architecture_v0.1.md) |
| Implementation | `ivx-connectivity` |

## 1. Scope and decisions

IVX connects a selected phone for hands-free calls, media, permitted personal data and projection. Projection is **not mandatory** (owner decision, 22 December 2026). Android Auto is planned as an IVX feature plugin around a receiver runtime that is available without a licence fee; name and pin that runtime and record its licence terms before building on it. CarPlay is not planned for now: it needs Apple's MFi programme, an authentication coprocessor that is not in the BOM, and for the wired case a USB port in device role (on the Pi 4 only the USB-C power port). Wherever this document says "both receivers", read it as each receiver that is built. The receiver's minimum video area may exceed what the 1280 × 400 panel offers; check it before treating an embedded viewport as possible. Establish wired USB first and evaluate wireless operation separately. Native infotainment remains available during negotiation, denial and disconnect.

The parent fixes these capabilities. This draft proposes the session, arbitration and integration contracts below. **SHALL** denotes a requirement for review. Protocol bindings, provider selection, timing and transport preferences require evidence.

| ID | Invariant |
|---|---|
| CON-01 | Device discovery, bonding, an active link, a connected profile and authorization to use its data SHALL be separate states. |
| CON-02 | Each operation SHALL name a current session and one authoritative target. A delayed result from an earlier phone or profile SHALL have no effect. |
| CON-03 | A call, media stream, input event or microphone route SHALL have one active owner for that function. |
| CON-04 | Revocation, profile change and session loss SHALL terminate affected access and discard outstanding transfers. |
| CON-05 | Each receiver SHALL demonstrate a permitted presentation, correct input and audio routing, disconnect cleanup and native return. |
| CON-06 | Phone, network or Nina loss SHALL leave independent native functions available. Reconnection SHALL never replay a user command. |

## 2. Component boundaries

```mermaid
flowchart LR
  Phone["Phone"] --> BT["L4 Bluetooth profiles"]
  Phone --> Link["L4 USB or wireless transport"]
  Link --> CP["CarPlay receiver"]
  Link --> AA["Android Auto receiver"]
  CP --> Projection["L5 Projection Service"]
  AA --> Projection
  BT --> Native["L5 phone, contacts and media"]
  Native <--> Projection
  Projection --> Audio["L5 audio focus and capture"]
  Native --> Audio
  Projection --> Policy["L8 Experience policy"]
  Policy --> HMI["L7 shell and input"]
  HMI --> Projection
  HMI --> Native
  Nina["L6 Nina"] --> Native
  Nina --> Policy
```

Arrows summarize requests and events. Calls and media stay under their L5 domain owners across transport changes. The common Projection Service manages receiver-specific sessions through L4 adapters. The diagram does not require separate processes for every box.

| Owner | Owns | Handoff |
|---|---|---|
| IVX-PLT, L0–L2 | Drivers, power, device discovery, permissions, service supervision and update holds | Publish capability availability and loss. Keep radio, USB and board details below L4. |
| IVX-CON, L4 | Device selection, bonding, reconnect, profile grants, network and receiver transports | Publish scoped snapshots, ordered transitions and negotiated capabilities. Translate only typed operations. |
| IVX-CON, common L5 Projection Service | Active receiver, decode lifecycle, viewport offers, input transport, stream and capture requests | Coordinate with native services, L8, L7 and IVX-AUD. Never allocate its own microphone grant. |
| L5 Phone, Media, Contacts and Notifications | User operations, correlated results, authoritative logical call and player state, permitted data views | Choose one eligible provider per function. Native clients and Nina use the same domain authorization. |
| IVX-AUD | Playback arbitration, gain, routing policy and exclusive capture | Grant and revoke by session. Receiver and Bluetooth adapters implement the selected routes. |
| L8 Experience and L7 HMI | L8 decides attention, activity and temporary bindings. L7 applies permitted geometry, focus and input transforms. | Keep native return reachable. Reject stale or unsupported input. |
| L6 Nina | Conversation and typed requests through service and presentation contracts | A conversational turn, card or visible persona confers no data or capture grant. |

## 3. Phone lifecycle and access

### 3.1 Independent state

Keep one record per locally known peer and a separate active selection for the current IVX profile. A display name, radio address alone or matching phone model cannot establish identity across transports. The initial proposal selects one phone for calls, media and projection. Cross-phone mixing and automatic takeover remain outside this revision.

| State axis | Values or transitions | Transition rule |
|---|---|---|
| Pairing | Unknown → discovered → pairing → bonded or rejected | Open pairing through explicit local interaction with a bounded discovery window. Match the pairing prompt to the selected device. Cancellation clears pending confirmation. |
| Connection | Disconnected → connecting → connected → lost | Allocate a fresh session on success. Rediscover services and grants before declaring any feature ready. |
| Profile | Unsupported, unavailable, negotiating, ready, failed | Track HFP, A2DP, AVRCP, PBAP and MAP independently. Partial availability is expected. |
| Data permission | Unknown, granted, denied, revoked | Require both phone permission and active IVX user scope. Default to no access. Check on each read and transfer completion. |
| Projection | Idle → negotiating → ready → presenting → releasing → idle | A receiver has its own generation within the phone session. Projection can end while Bluetooth remains available. |

**Reconnect.** Attempt only an eligible previously selected phone under current profile policy. Use bounded retries and backoff. Stop on explicit disconnect, user switch or repeated failure. Display the reason and allow manual retry. A second phone can be discovered without displacing an active call. Defer a switch during a call until a supported handoff or call completion.

**Forget and revoke.** Stop new reads, cancel transfers, invalidate grants and caches, remove affected views and subscriptions, then confirm local cleanup. Forget also removes the local bond and reconnect preference. Report any peer-side removal still needed. Suppress stale callbacks even if cancellation arrives late. Other independently granted functions remain available.

### 3.2 Typed interface proposal

| Exchange | Essential fields | Rules |
|---|---|---|
| `PeerSnapshot` | Opaque peer and profile references, session, revision, connection state and per-function status | Expose only authorized metadata. On a gap or new session discard incremental state and fetch a new snapshot. |
| `ProfileEvent` | Session, profile kind, sequence, grant revision, state and reason | Ignore duplicates and old sessions. On loss revoke affected routes and invalidate derived data. |
| `CallRequest` | Caller context, request ID, session, bounded operation, call reference or dial target, expected state revision and expiry | Resolve account and call before answer, reject or hang-up. Dial once. A missing result triggers reconciliation with the phone. |
| `MediaRequest` | Session, player reference, operation, expected revision and user intent revision | Route one command to the selected source. Track a manual pause separately from an interruption. |
| `ProjectionOffer` | Receiver, session, generation, permitted modes, input types, audio roles, return path | Bind the accepted mode to a surface and input revision. A stale offer cannot reactivate a receiver. |
| `OperationResult` | Request ID, session, status, reason and evidence revision when available | Report rejected, unavailable, pending, confirmed or unconfirmed. A transport receipt alone cannot establish call or playback state. |

Use authenticated service context for identity. Supplied IDs correlate work and grant no authority. Deduplicate commands by caller and request ID within a session. A retry of the same request returns its recorded outcome. After restart reconcile uncertain operations before accepting conflicting work. Never redial on transport timeout.

## 4. Bluetooth and network integration

The [pinned Pi research](https://github.com/ivx-dev/ivx-docs/blob/018260e7a78d5995aef9aedee662acb33d219b9f/research/agl/components.md) lists BlueZ 5.86, OBEX, oFono 2.19, PipeWire Bluetooth plugins, ConnMan and wpa-supplicant. The inspected [telephony](https://git.automotivelinux.org/src/libqtappfw/tree/telephony/telephony.cpp?id=352c84f60ff6e2a916443a7bb7c19dd704ffc727) and [PBAP](https://git.automotivelinux.org/src/libqtappfw/tree/pbap/pbap.cpp?id=352c84f60ff6e2a916443a7bb7c19dd704ffc727) Qt wrapper paths contain disabled methods. Inventory running objects and negotiate actual profiles before selecting providers. No call or data transfer has been demonstrated here.

| Profile | IVX behavior | Required evidence and failure behavior |
|---|---|---|
| HFP | Hands-free incoming and outgoing calls, answer, reject and hang-up | Verify call identifiers, progress, hang-up reconciliation and duplex SCO/eSCO audio. If call control works but audio fails, show the actual route and preserve handset recovery. |
| A2DP | Receive phone media as a sink | Verify stream start, focus changes, route loss and reconnect. Do not start playback solely because a link returns. |
| AVRCP | Control the selected phone player and receive supported metadata | Verify play, pause, skip, track change and player switch. Hide unsupported controls. Preserve A2DP when metadata is unavailable. |
| PBAP | Read permitted contacts and history with separate scope where available | Verify grant, partial import, revocation during transfer and deletion. Keep basic HFP calling available on refusal. |
| MAP | Present messages only if supported, granted and allowed by attention policy | Test sender/content redaction and revocation. No implicit sending or unrestricted assistant access. |

Use [BlueZ adapter](https://bluez.readthedocs.io/en/latest/adapter-api/), [device](https://bluez.readthedocs.io/en/latest/device-api/) and [OBEX](https://bluez.readthedocs.io/en/latest/obex-api/) interfaces as investigation points. Verify which backend actually registers each profile. Assign exactly one HFP control provider and coordinate its audio path with IVX-AUD.

| Transport | Responsibility | Failure rule |
|---|---|---|
| Wi-Fi | Manage approved network credentials, association and route selection. Evaluate receiver-specific wireless discovery and link requirements independently. | A projection link may lack internet. Test actual concurrency with infrastructure Wi-Fi before promising both. Preserve native offline operation. |
| USB | Detect attach, data capability, role negotiation and device removal through IVX-PLT. Identify eligible receiver transport separately from charging. | Handle charge-only cables, re-enumeration, contention and hub loss. Never route arbitrary USB endpoints into projection. |
| Ethernet | Report configured link, address, route and service reachability separately. Keep management and optional remote display traffic scoped. | A link cannot grant vehicle or administrative access. Loss clears dependent sessions without disturbing local HMI. |
| Internet-dependent services | Publish reachability changes for navigation, remote Nina features and package downloads. | Retain local controls, suspend affected network requests and require new user intent for expired operations. Theia owns update acceptance. |

## 5. Projection session contract

Evaluate each receiver against the same interface with a separate record of vendor, permitted implementation, licensing, certification, version, phone/OS matrix, wired and wireless capabilities, approved display geometry and exit mechanism. [Apple’s CarPlay information](https://developer.apple.com/carplay/) and [Android for Cars](https://developer.android.com/training/cars) provide entry points. App development documentation alone supplies no receiver approval. AAOS remains an architectural reference.

| Phase | Responsible transition | Failure outcome |
|---|---|---|
| Negotiate | Identify the peer, transport and receiver. Verify current permission and receiver availability before advertising a session. | Stay native and report unsupported, denied or unavailable distinctly. |
| Prepare | Receiver provides supported presentation modes, video parameters, input types and resource requests. L8 selects an eligible mode. L7 validates the transform and native exit. | Try another permitted mode. If none works, record a receiver blocker. |
| Present | Publish the first valid frame, then grant matching input focus. Route touch exactly once. Forward rotary events only with receiver support and current L8 binding. | On stale geometry, suspend input and renegotiate. Never redirect a partial gesture into native UI. |
| Interrupt | Reevaluate call, guidance, media and assistant claims independently of visibility. Preserve the previous native activity reference. | Suspend incompatible routes. A hidden surface cannot retain input by accident. |
| Release | Invalidate the receiver generation, stop forwarding input, revoke capture and playback claims, detach video and release transport resources. Rebuild native bindings from current state. | Cleanup is idempotent. Force expiry on receiver loss and ignore late callbacks. Reconcile any surviving call independently. |

**Display contract.** Test an approved embedded viewport beside Nina on the 1280 × 400 console. If unavailable, test permitted full-screen projection with an approved native return. Check orientation, aspect, insets, clipped regions, corner and center touch, interrupted gestures and resize. No arbitrary overlays on restricted surfaces. Preserve Nina’s running context when the persona is minimized or hidden. External web content stays isolated from projection, credentials and native service bridges.

**Audio stream negotiation.** Apply [IVX-AUD §12](../IVX-AUD/IVX_Audio_Architecture_v0.1.md#12-routing-telephony-and-projection) per receiver. Register distinct media, navigation, call and assistant roles only when exposed. For a combined stream, record which effects the receiver can enforce, select one attenuation owner and test for double ducking. If incompatible streams cannot be isolated, suspend the conflicting source. A playback grant cannot authorize capture. Verify backend enforcement of each revocation before admitting a competing stream.

**One phone, several transports.** When USB projection and Bluetooth describe the same call, L5 Phone correlates the peer and call using verified provider evidence. Select one command route and one audio path according to the receiver contract. Suppress duplicate notifications and commands. If correlation is ambiguous, hold the competing control and refresh the phone snapshot. A transport switch cannot create a second call or terminate the original implicitly.

## 6. Interruption and recovery example

Run separately with active and pending capture for Nina and the projected assistant while music is paused. An incoming call is observed on two transports.

1. On the first credible ring, L5 immediately asks IVX-AUD to revoke active and pending conversational capture for both assistants, fence late callbacks and keep call capture closed during ringing. Reconcile duplicate reports independently. L8 may offer a call surface. An active dial gesture keeps its valid target until completion or cancellation.
2. On answer, Phone issues one request over the selected route. Grant exclusive call capture only after confirmed answer and verified backend release. If capture cannot be secured, expose the actual call state and unavailable local route.
3. If USB disconnects, discard the projection generation and restore native input. Revoke all projection leases. Check whether a verified HFP call remains. Preserve it when supported using new route and capture grants. Never issue another answer or hang-up as a side effect of disconnect.
4. On hang-up, missed call or rejection release call claims. Both assistants need fresh capture authorization; conversational capture requires fresh user activation after call termination. Passive wake detection may resume only under the current privacy and capture policy. A manual pause persists. Resume other playback or speech only after rechecking current intent, policy and focus.

```mermaid
sequenceDiagram
  participant R as Projection
  participant B as Bluetooth
  participant P as Phone service
  participant A as Audio service
  participant H as Experience and HMI
  R->>P: Ring on receiver session
  P->>A: Fence both assistants and pending grants
  B->>P: Ring on HFP session
  P->>P: Correlate peer and logical call
  P->>H: Present one incoming call
  H->>P: Answer once for current call
  P->>R: Answer via selected route
  R-->>P: Active call observed
  A-->>P: Backend cutoff verified for both assistants
  P->>A: Request exclusive call capture
  R-->>P: USB session lost
  P->>H: Restore native call view
  P->>B: Read current call and route
  alt Verified surviving HFP call
    P->>A: Rebind to verified HFP route
  else No verified local route
    P->>A: Release obsolete call route
    P->>H: Show actual or unknown call state
  end
```

The example assumes the receiver is the selected answer route. Revoke capture on the first credible ring even if duplicate reconciliation is pending. The call view must tolerate either order of the capture acknowledgement and the active-call event.

Use the six focus primitives from IVX-SW §7 and [IVX-HMI §10](../IVX-HMI/IVX_HMI_Architecture_v0.2.md#10-projection-audio-and-independent-resources). Guidance may duck media. FSTTM governs the conversational floor. Final gain levels, arbitration timing and acoustic validation belong to IVX-AUD.

## 7. Packaging, privacy and acceptance

Proposed `ivx-connectivity` layout groups `contracts/`, `sessions/`, `adapters/{bluetooth,network,usb}/`, `projection/{service,carplay,android-auto}/`, `simulation/` and `tests/`. Keep restricted receiver artifacts behind reviewed distribution boundaries. IVX-PLT packages approved builds through `meta-ivx` and supplies board-specific configuration through `meta-ivx-bsp`. Record one lifecycle owner per process in the [platform deployment manifest](../IVX-PLT/IVX_Platform_and_Deployment_v0.1.md#5-startup-supervision-and-recovery).

Use platform-protected storage for approved bonds and credentials. Default to session-scoped personal data until retention, deletion and cross-profile rules are approved. Keep contacts, phone numbers, message contents, audio, pairing secrets and raw tokens out of diagnostics. Log pseudonymous session and request references, transitions, reasons, owner and timing. Quiesce before updates and veto routine activation while a call requires the service. Revalidate device and user permissions after recovery.

### Planned acceptance matrix

| Case | Stimulus | Pass evidence | Parent |
|---|---|---|---|
| CON-T01 | Pair, cancel, reconnect, introduce another phone, forget and switch profile | No takeover or leaked personal data. Old sessions ignored and automatic reconnect stopped after forget. | SW T3, HMI-T18 |
| CON-T02 | Exercise incoming, outbound, rejected and ended calls with contact access denied | Correlated state, one command path and verified two-way audio. No retry on an uncertain dial. | SW T3 |
| CON-T03 | Change tracks, interrupt streaming with guidance and a call, pause manually | Correct metadata, single active route and no unwanted resume | SW T3, HMI-T12, AUD-T29 |
| CON-T04 | Revoke PBAP during sync, deny MAP and replay old callbacks | Cleared views, denied reads and continued basic calling | SW T3 |
| CON-T05 | CarPlay over USB, then evaluate wireless separately | Receiver-specific approval record and complete §5 lifecycle including viewport and native return | SW T4, HMI-T13–14, AUD-T28, T30 |
| CON-T06 | Android Auto over USB, then evaluate wireless separately | Independent approval record and complete §5 lifecycle including viewport and native return | SW T4, HMI-T13–14, AUD-T28, T30 |
| CON-T07 | Ring during active or pending capture for each assistant, answer, miss or reject, lose USB mid-call | §6 trace with one call, exclusive capture and no silent assistant reopening | SW T5, HMI-T11, AUD-T16–19 |
| CON-T08 | Reuse an expired surface revision, inject an unsupported rotary event and crash the receiver | No misrouted input, leaked grant or stale video. Native controls recover. | HMI-T04, T08, T14 |
| CON-T09 | Drop Wi-Fi, Ethernet and Nina independently during local use | Accurate link and feature availability. Native media and controls continue. | SW T2, HMI-T02, T23 |
| CON-T10 | Suspend, restart or request an update during active sessions | Correct hold, release, reauthorization and fresh snapshots without replay | SW T1, T6, HMI-T22 |

Record board, image, phone and OS revision, negotiated profiles, receiver build, transport, permission decisions, viewport transform, route transitions, measured timings and redacted logs. Mark each case passed, failed or blocked. A simulator can verify orchestration. Only approved receiver tests can satisfy CON-T05 and CON-T06.

## 8. Proposed work packages

| Package | Scope in `ivx-connectivity` | Exit evidence |
|---|---|---|
| CON-W01 · Session model | Typed contracts, phone simulator, grant expiry and reconnect | Deterministic peer selection, callback rejection and profile cleanup traces |
| CON-W02 · Native phone | Bluetooth providers, audio routing and private data access | CON-T01–04 on recorded board and phone combinations |
| CON-W03 · Projection boundary | Common service, simulated receiver, approved-mode negotiation and forced disconnect | Repeatable native return and interruption traces with IVX-HMI and IVX-AUD |
| CON-W04 · CarPlay | Independent access, receiver and geometry assessment | Vendor disposition and CON-T05, T07 and T08 results |
| CON-W05 · Android Auto | Independent access, receiver and geometry assessment | Vendor disposition and CON-T06, T07 and T08 results |
| CON-W06 · Transport resilience | Simultaneous USB load, Wi-Fi coexistence, Ethernet loss, sleep and update | Per-board CON-T09–10 results and measured resource limits |

Start the two receiver access inquiries alongside W01. Do not wait for Bluetooth acceptance to identify viewport and licensing blockers. HFP provider selection, wireless coexistence, service timeouts, data retention and receiver approvals remain open.
