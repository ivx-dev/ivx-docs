# IVX — Native Infotainment Architecture

| Document control | Value |
|---|---|
| Identifier | IVX-INF-001 |
| Version | 0.1 · 20 December 2026 |
| Status | Reviewed draft baseline · provider and target qualification pending |
| Parent | [IVX-SYS-001 v0.6](../../system/IVX-SYS-001/) · [IVX-SW v0.4 §§2–8](../IVX-SW/IVX_Software_Stack_v0.4.md) |
| Implementation | `ivx-infotainment` proposed for native L5 services and their provider contracts |
| Evidence | [Neptune 3 UI · N1–N6](../../research/neptune3/) · [Godwit · G1–G8 and host runs](../../research/godwit/) · [AGL component inventory](../../research/agl/components.md) |

## 1. Scope and invariants

A user can select an FM preset on a card, expand Radio, turn the dial and ask Nina what is playing. Each step must refer to the same tuner, station and confirmed state. This design defines where that state lives, how an action reaches a provider and what evidence lets a client show success. The same rules apply to navigation, media, phone, comfort and settings.

The parent fixes product scope. **SHALL** marks a requirement proposed for review. Operation names, schemas, component paths and test values are design proposals. Source reviews and host test results are recorded separately. No provider, IPC binding or production package is selected.

| ID | Invariant |
|---|---|
| INF-01 | Each resource SHALL have one authoritative domain owner and at most one command route at a time. Native interaction SHALL remain available without Nina or projection. |
| INF-02 | The owner SHALL authenticate and authorize every request, check target, scope, capability, revision and expiry, and reject invalid requests before dispatch. |
| INF-03 | Only correlated evidence SHALL confirm an effect. Pending intent, observed state, provider health and audio eligibility SHALL remain distinguishable. |
| INF-04 | Clients SHALL invalidate affected operations, private data and controls on loss of authority. Reconnection SHALL start with discovery and a fresh snapshot, with zero automatic command replay. |
| INF-05 | A page, card, dial and voice request SHALL use the same domain semantics. Resizing, focus changes and list reordering SHALL produce no commands. |
| INF-06 | Playback and capture SHALL follow IVX-AUD. Live comfort interaction SHALL issue zero vehicle writes. Optional remote guidance SHALL expire independently of local navigation. |

## 2. Component and interface ownership

```mermaid
flowchart TB
  UI["L9 native apps via L7 QML and typed clients"] <-->|"requests, state and results"| INF["L5 native domain services"]
  Nina["L6 Nina"] <-->|"scoped observations and actions"| INF
  Nina -->|"presentation request"| Exp["L8 Experience and binding manager"]
  Exp -->|"activity, attention and controls"| UI
  INF -->|"availability and scoped events"| Exp
  INF <-->|"route and capture leases"| Aud["IVX-AUD"]
  INF <-->|"logical call and stream correlation"| Proj["L5 Projection Service"]
  INF <-->|"selected peer and profile operations"| Conn["L4 IVX-CON"]
  Proj --> Conn
  INF <-->|"provider ports"| Local["FM, media, position, search and routing adapters"]
  Local --> PLT["AGL, HAL and managed resources"]
  Veh["L3 IVX-VEH"] -->|"scoped observations"| INF
  UI -->|"typed comfort request"| Veh
  Nina -->|"same capability checks"| Veh
```

The arrows show logical exchanges. A typed port can be a local call within a process. Use existing AGL interfaces behind provider adapters. At a process boundary evaluate the [Artheia component model and Theia transport](../../research/agl/models/perotheia/) under [IVX-PLT](../IVX-PLT/IVX_Platform_and_Deployment_v0.1.md). Assign one supervisor per process. No service-per-process requirement follows from this diagram.

| Component | State it owns | Boundary it consumes or exposes |
|---|---|---|
| L5 Navigation | Active route, route preview, fix validity, progress, ETA, manoeuvres | Position, search and routing providers. HMI owns map camera and rendering. |
| L5 Radio | Band plan, selected tuner, tune progress, station metadata and profile presets | One FM adapter and an IVX-AUD stream. Media may display radio status by reference. |
| L5 Media | Source selection, player identity, queue, transport intent and reported playback | Local player or a scoped phone player. IVX-AUD enforces one foreground entertainment stream across native, web and projection. |
| L5 Phone, Contacts and Messaging | Logical call and command route, separately scoped data views | [IVX-CON §§3–6](../IVX-CON/IVX_Connectivity_v0.1.md) owns pairing, L4 profiles, grants and receiver sessions. Audio owns routes and capture. |
| Climate and Vehicle views | Selection and pending UI only. A read model may group authorized observations by zone. | [IVX-VEH §§6–8](../IVX-VEH/IVX_Vehicle_Integration_v0.1.md) owns observation validity and capability decisions. No second climate controller. |
| L5 Settings and Notifications | Profile preferences, settings catalogue, notices and dismissal state | Delegate subsystem changes to their owner. L8 schedules presentation and attention. |
| L9 apps, L7 HMI, L8 Experience and L6 Nina | Visible state, activity, bindings and conversation according to their respective designs | Domain snapshots, capability discovery and actions. Nina receives only granted projections of state. |

## 3. Shared service contract

### 3.1 State and discovery

Follow [Experience §12](../IVX-EXP/IVX_Experience_Orchestration_v0.2.md#12-public-logical-interfaces-and-consistency-contract) for ordering. Map the records below to its `DomainSnapshot` and `DomainOutcome` without creating a parallel event stream. On owner loss publish `ServiceHealth` and `SessionInvalidated`. Use the [Nina external contract](../IVX-AI/IVX_Intelligence_Architecture_v0.1.md#4-nina-external-integration-contract) for both native and assistant clients. The following records specialize its semantics for IVX-INF. [IVX-API](../IVX-API/) defines common semantics, with production transport open. [IVX-SEC](../IVX-SEC/) governs identity, credentials and retention.

| Exchange | Minimum information | Consumer rule |
|---|---|---|
| `CapabilityCatalog` | Schema version, owner epoch, provider session, resource ID, supported operations, typed bounds, units, availability and reason | Offer only compatible operations in scope. Unsupported, absent, denied and temporarily unavailable are distinct. |
| `Snapshot<T>` | Resource identity, scope, epoch, session, state revision, stream sequence, source, observation time, validity and typed value | Replace the previous view atomically. Show simulated, stale, unavailable and pending status explicitly. Do not initialize unknown values to zero. |
| `Changed<T>` or `Invalidated` | Identity and stream sequence, base revision, resulting revision and changed fields or invalidation reason | Drop duplicates and old sessions. On a gap or mismatched base, suspend dependent actions and obtain a new snapshot. |
| `ActionRequest` | Request ID, capability, target, typed arguments, expected state revision, epoch, session and monotonic deadline. Attach scoped confirmation evidence where required. | Resolve the caller from authenticated transport. A label, claimed role, actor name or card grants no authority. |
| `ActionOutcome` | Same request and resource identity, phase, reason, evidence reference and resulting revision when known | Render status independently of the snapshot. Never synthesize observed state from an acknowledgement. |

Subscribe with a snapshot cursor or buffer changes while obtaining the snapshot. Apply only contiguous events after its cursor. Keep command-relevant revisions per target separate from high-rate telemetry such as elapsed playback time. Use monotonic deadlines in the owner's clock domain. Convert at boundaries using a bounded remaining lifetime or reject when validity cannot be established.

### 3.2 Admission and completion

1. Negotiate the schema and allowed profile, provider session and resource. Fail closed on unknown commands, units, enum values affecting control, malformed payloads or expired evidence. Impose finite size and rate limits at the adapter.
2. Scope deduplication to authenticated principal, profile, service epoch, provider session and request ID. For an identical retry return the existing outcome after checking current access. Reject reuse with different content. Follow [API §6](../IVX-API/) for recovery. Reserve outcome capacity before dispatch or return busy. Retain the scoped request ID and outcome through request validity plus the negotiated reconciliation window. After uncertainty, look up the outcome and refresh dependent state independently. A missing or evicted record never authorizes replay. Preserve the terminal outcome even when a later observation changes the display. Reject stale epochs after restart.
3. Serialize competing changes per resource. Recheck permission, expected revision, capability and deadline immediately before the provider call. If the operation requires focus or confirmation, wait only within its lifetime. Reject a conflicting request as busy or stale. Never silently route it to a new target.
4. Publish `ADMITTED → DISPATCHED → ACKNOWLEDGED` where observable. A provider may supply effect evidence before an acknowledgement. Only a matching operation, session, target and post-dispatch observation can yield `CONFIRMED`. A value seen earlier or an unrelated actor reaching the same value proves no causal link.
5. Reject before dispatch with a reason such as `DENIED`, `STALE`, `UNAVAILABLE` or `TIMED_OUT`. A proven negative provider result yields `REJECTED`. After possible dispatch with no proof of outcome, return `UNCONFIRMED` and refresh. Record cancellation only if suppression is known. A late observation may refresh current state without changing the terminal outcome or replaying the action.

**Loss and expiry.** Check service epoch and provider session before applying a loss to that provider, independently of any command. A timer must match the pending operation, profile and timer generation before it can advance the model clock or change state. Discard delayed events from previous scopes. After an uncertain retune, withdraw the old confirmed station until a fresh, verified snapshot arrives. Require the current epoch, provider and profile, a newer revision and an unexpired sample taken after the uncertainty boundary. A snapshot can change the observed frequency while leaving the old outcome `UNCONFIRMED`.

**Provider replacement.** Stop admission, detach old subscriptions, invalidate the old generation, release affected leases and discard pending UI targets. A newly discovered provider gets a fresh session. Publish its capabilities and snapshot before accepting input. If two providers claim the same device, hold competing control until ownership is resolved. Preserve unrelated resources.

## 4. Native domains

### 4.1 Navigation

| Port | Data or operation | Validity rule |
|---|---|---|
| `Position` | Fix ID, latitude and longitude in degrees, accuracy in metres, heading when available, source and sample time | Reject invalid coordinates. Expire the fix independently of map availability. A last-known marker must be labelled. |
| `Search` | `search(query, area, locale)` → bounded results with stable IDs, provider generation and coordinates | A new query invalidates prior results. Cancel on profile change. An authorized online query requires current connectivity and data policy. |
| `Routing` | `plan(originFix, destinationId, options)` → preview ID, route geometry, distance in metres, duration in seconds, data version | Check origin freshness, coordinate order, coverage and bundle consistency. Discard superseded replies. A preview never starts guidance. |
| `Guidance` | `start(previewId)`, `cancel(routeId)`, route progress, ETA, next manoeuvre, distance, prompt ID and expiry | A current plan and usable fix allow guidance. On lost fix suspend advancing progress and suppress invalid prompts. On reroute replace the route revision and invalidate older prompts. |

Keep **browsing**, **preview** and **guiding** distinct. An async search or new preview can coexist with the current route. Replace active guidance only after explicit start and provider confirmation. Pan disables automatic centering until follow is restored. Zoom changes the map view locally. A dial zoom never replans a route.

Evaluate the [Godwit G4](../../research/godwit/#source-and-destination) offline split first. Test MapLibre Native Qt with local tiles, a Valhalla worker and an independent search index against the AGL navigation demo. Measure coverage, storage, memory, first fix, first result, reroute time and map frame times on each target. Compare local Photon with a lighter regional index if memory is constrained. Missing search must still allow map display and valid guidance. Treat traffic as an optional expiring input. No silent online fallback or location upload.

Submit short-lived prompts through [IVX-AUD](../IVX-AUD/IVX_Audio_Architecture_v0.1.md). Drop expired or superseded prompts even if focus returns. For optional `RemoteGuidance` publish only authorized current navigation content with route revision and expiry. HMI and CON own presentation and transport. Clear on cancellation, loss or expiry. Local guidance continues without the remote surface. The independent cluster controls placement and removal.

### 4.2 FM radio

**Provider interface.** `describeBand()` returns a plan ID, min/max/step in integer Hz, supported de-emphasis and capabilities. `tune(frequencyHz)`, `seek(direction)`, `cancelSeek`, `savePreset(slot, stationRef)` and `recallPreset(slot)` operate on one tuner session. Check bounds and step alignment at the owner. Save only a confirmed station against its band plan and profile. A plan change invalidates incompatible presets. Clear earlier station metadata when retuning. Reception quality, stereo lock and RDS text have independent validity.

**Input path.** The peripheral service delivers a signed delta with session and sequence. L7 accepts events only after `BindingApplied` for the current device session and binding revision. L7 translates its local `BoundInteraction` once into `radio.tuneStep` with a unique request ID and fresh expected state revision. Preserve signed steps and their sequence range: the API v0.2 profile carries the first and last event sequence of the turns a request covers. L8 resolves `foreground-fm` to a concrete tuner in the binding descriptor, so L5 Radio receives the tuner handle and never retargets (API §4). L5 Radio computes the absolute Hz target from the current revision and plan, and validates it through the same path as `radio.tune`. L7 keeps one request in flight to the service. Turns that arrive meanwhile are summed per control, and sent as one request when the prior outcome is terminal, with the expected revision read at that moment; while the binding holds and the state is current none is dropped and none is answered `BUSY` (API §7). L5 Radio accepts a request only under a grant it received from L8 on its own route, never one a caller repeats. Preserve the binding through the gesture or cancel it if invalidated. Never replay a relative turn on a different resource.

```mermaid
sequenceDiagram
  participant UI as L7 Radio model
  participant R as L5 Radio
  participant P as FM adapter
  participant A as IVX-AUD
  UI->>R: tune(targetHz, expectedRevision, requestId)
  R->>R: Validate plan, scope, session and revision
  R-->>UI: ADMITTED, show pending target
  R->>P: Set frequency with operation token
  P-->>R: Command acknowledgement
  alt Checked retune and correlated fresh samples
    P-->>R: Applied target, token, sample boundary
    R-->>UI: New snapshot and CONFIRMED
    R->>A: Request playback if still selected
  else Failed, disconnected or evidence expired
    R-->>UI: REJECTED or UNCONFIRMED, refresh state
  end
```

An applied tuning configuration can produce static. Report station reception separately. During a retune gate old audio and metadata. Reuse an existing valid playback lease or acquire a new one before unmuting. If tuning fails, restore the last verified value only while it remains valid. Otherwise mark frequency unknown. Never report audible playback from a tune result alone.

**Provider comparison.** Start with [AGL Radio 2.0](../../research/agl/components.md) using `SetBand`, `SetFrequency`, `ScanStart` and `GetStatusEvents`. Check whether events can establish the request and actual applied configuration. Run the same tests against [Godwit G1–G3](../../research/godwit/#source-and-destination) in isolation. Its early `tuned` event cannot establish this. Evaluate USB RTL-SDR IQ capture with an external antenna, sample loss, regional settings, audio routing and unplug recovery. One owner opens the dongle. FM is first. Stereo, RDS and DAB+ require separate evidence and capability flags.

### 4.3 Media and playback

`listSources` returns source ID, provider session, availability, supported controls and current track reference. `browse(parentId, cursor)` returns a bounded page tied to a library revision. `selectSource`, `play(itemId)`, `pause`, `next`, `previous` and `seek(positionMs)` target a specific player. Validate seekability and duration. Route volume adjustments to IVX-AUD against the current role. Track identity, artwork reference, metadata, position sample time and buffering state can update without granting playback.

| Event | L5 transition | Evidence required |
|---|---|---|
| Select local or removable media | Bind to a current library generation. Restore a valid queue reference only. | Mounted and permitted source, decodable item and provider readiness. Removal invalidates open handles, queues and artwork for that mount. |
| Select phone media | Bind A2DP playback to the selected phone and AVRCP to the selected player when available. | A stream may exist without metadata or transport controls. Disable unsupported controls. Unsolicited phone audio cannot seize the source. |
| Switch to radio, web or projection | Coordinate relinquishing the old playback path with IVX-AUD. Keep the last media selection separately. | Confirm old route suppression before admitting competing audio. Projected controls stay with the receiver when required by IVX-CON. |
| Interruption | Preserve user intent separately from provider state, focus suspension and effective mute. | Resume only the same valid session if intent is still play, content is current and audio policy grants it. A user pause or source change wins. |
| Stream or provider loss | Mark unavailable and release affected resources. | Offer explicit retry when eligible. Do not fetch arbitrary URLs from card data or resume just because connectivity returns. |

Evaluate Qt Multimedia and a bounded local index using [G5](../../research/godwit/#source-and-destination). Verify actual PipeWire stream roles under WirePlumber on each image. If AVRCP reports playing while output is suppressed, present both facts. Use the same rule for authorized network streams where supported.

### 4.4 Phone, contacts and messaging

Phone maintains a logical call ID, peer session, provider call references, active command route, call revision and independent local audio status. Proposed states are `incoming`, `dialling`, `active`, `held` when supported, and `ended`. On uncertain transport loss mark state unknown until reconciled.

- `dial(recipientRef)` requires a permitted, resolved destination and applicable confirmation bound to recipient, peer, profile and expiry. Re-resolve on change. `answer(callId)` and `reject(callId)` require a still-ringing call. `hangUp(callId)` requires a current eligible call. Completion follows correlated call state. Never retry a dial after ambiguous failure.
- Correlate HFP and projection events using verified peer and provider evidence. Emit one logical ring and choose one command and audio route. If identity is ambiguous, block competing commands and refresh. On the first credible ring AUD revokes active and pending conversational capture for Nina and the projected assistant and fences late grants. Exclusive call capture requires confirmed answer and verified backend release. After decline, missed call or hang-up each assistant needs fresh user activation and new authorization. Passive wake follows separate privacy and capture policy. Report an active call with unavailable local audio if routing fails.
- USB loss invalidates the receiver generation. Preserve a verified surviving HFP call with freshly granted routes. Do not answer or end the call again. Call completion releases leases. Conversational capture requires fresh user activation and authorization.
- `searchContacts`, `recentCalls`, `listMessages` and `openMessage` each check supported profile, grant, active IVX identity and result generation. PBAP refusal leaves basic HFP available. Treat MAP body access as potentially changing read state. Never fetch message bodies to populate previews. On revoke, cancel transfers, invalidate references, remove sensitive rows and caches, and suppress late callbacks including results queued for Nina.

Use [G6](../../research/godwit/#source-and-destination) to compare D-Bus operations with the actual IVX-CON profiles. The [inspected AGL demo wrappers](../../research/agl/components.md) contain disabled telephony and PBAP methods. Validate HFP, SCO, A2DP, AVRCP, PBAP and MAP independently. CarPlay and Android Auto remain separately required and qualified under IVX-CON.

### 4.5 Climate and vehicle observations

Read `VehicleCatalog` and `VehicleState` through the selected IVX-VEH identity. Group only supported measurements by zone. Preserve source, units, quality, observation time, mapping version and expiry. Distinguish measured cabin temperature, reported setpoint, user preference and pending requested value. Missing and stale data must be visible. No inference of passenger identity follows from seat occupancy.

The existing gateway supplies KUKSA/VSS. Native clients do no bus decoding. A live `climate.setTemperature` request reaching `VehicleCapability` returns `UNAVAILABLE_READ_ONLY` or `DENIED` with zero outbound writes. Disable adjustment and withdraw invalid bindings. Never redirect a denied action to simulation. An explicitly selected simulator uses separate identity, endpoint, credentials and visible provenance. A simulated setpoint acknowledgement cannot confirm a measured cabin temperature. Use [N6](../../research/neptune3/#source-and-destination) and [G8](../../research/godwit/#source-and-destination) only for presentation experiments.

### 4.6 Settings and notifications

Use a typed settings catalogue keyed by owner and stable key. Each entry declares scope (device, profile or session), type, valid range or choices, revision, effective value, change eligibility and persistence owner. For a profile preference, `set(key, value, expectedRevision)` confirms only after validated, atomic persistence. On storage failure retain the previous value. On profile switch invalidate old requests and rebuild the permitted catalogue.

Forward pairing, privacy grants, volume, radio presets and map bundle selection to their respective authorities. Display confirmed effective values and any pending change. No arbitrary configuration writes or credentials in QML models. Preserve compatible data across [platform package recovery](../IVX-PLT/IVX_Platform_and_Deployment_v0.1.md).

Publish notices with trusted producer, notice ID, deduplication key, profile, expiry, sensitivity and permitted action references. L8 can defer or suppress presentation. Recheck validity before display. `dismiss(noticeId)` removes the eligible notice once. Dismissing a ring notice cannot reject a call. Opening a notice requires a valid activity and a fresh service check.

## 5. Native templates and cards

Follow [HMI §§5, 9 and 13](../IVX-HMI/IVX_HMI_Architecture_v0.2.md). Compose **QML View → observable Presentation Model → typed Service Client → Domain Service**. L7 selects locally installed QML from a closed registry. L8 supplies activity, surface and binding policy. A service publishes data and permitted operations. It cannot supply components, layout code or executable URLs.

| Local template in `ivx-hmi` | Required data and allowed interactions | Origin |
|---|---|---|
| `IVX.Templates.ApplicationPage` with `IVX.Components.NowPlaying` | One source reference, title, playback and pending state. A compact view exposes eligible transport controls. A page adds queue and seeking. | [N1–N2](../../research/neptune3/#source-and-destination), G5 |
| `IVX.Components.ChoiceList` | Stable option IDs, bounded labels, selection revision and explicit select/cancel. Used for destinations, stations and permitted contact results. | N3, G8 |
| `IVX.Components.Observation` | Zone, value, unit, source and freshness. A read-only observation has no adjustment action. | N6, G8 |
| `IVX.Intelligence` confirmation or progress card | Activity, current target reference, approved summary, expiry and eligible confirm/cancel controls. | [IVX-AI §4.2](../IVX-AI/IVX_Intelligence_Architecture_v0.1.md#42-structured-presentation-request) |

The card host resolves source identity from the authenticated channel. Bind each presentation ID to the activity, profile, provider session, options revision, freshness and permitted actions. Limit payload size, option count, label length and lifetime under the negotiated schema. Reject malformed or unknown kinds. Nina's persona view and the on-demand content WebView have no role in rendering native controls.

**Worked example.** Nina offers a choice from the current radio preset list. The following AI choice payload travels in the trusted activity and session envelope. L8 assigns a distinct presentation ID on admission and sets a bounded expiry, capped by activity end. L7 acknowledges the applied rendering revision.

```json
{
  "schemaVersion": 1,
  "requestId": "presentation-8",
  "source": "nina",
  "kind": "choice",
  "activityId": "choose-station",
  "title": "Choose a station",
  "options": [
    {"id": "p1", "label": "Preset 1"},
    {"id": "p2", "label": "Preset 2"}
  ],
  "expiry": "activity-end",
  "actions": ["select", "cancel"]
}
```

1. L7 records the selection by ID. Expanding the card reuses the same model. Sorting rows preserves the ID. Replacing the list revision invalidates the choice.
2. On the Nina path L7 returns one `InteractionResult` for the admitted presentation ID to the activity owner via L8. Include option `p2`, owner session, activity, rendering revision, modality and confirmation status. Only that activity's designated initiator submits the action. On the native path the application submits directly. L7 never submits a second command in parallel.
3. Radio resolves `recallPreset(p2)` against its own current profile, preset revision and plan and checks authority again. A target change invalidates confirmation. The equivalent direct tune is shown below for comparison. Only one of these operations is submitted. Values are synthetic. Deadlines are relative to the example owner's monotonic clock.

```json
{
  "schemaVersion": 1,
  "requestId": "tune-17",
  "capability": "radio.tune",
  "target": "fm0",
  "arguments": {"frequencyHz": 101100000},
  "expectedStateRevision": 29,
  "serviceEpoch": 4,
  "providerSession": 7,
  "deadlineMonotonicNs": 9000000000
}
```

4. The model shows 100.9 MHz confirmed and 101.1 MHz pending. Acknowledgement leaves revision 29 intact. Matching evidence advances the confirmed value to 101.1 MHz at revision 30. The [executable fixture](../../research/infotainment/) checks selection after reordering and rejects changed scope. A client seeing an event gap refreshes before re-enabling controls. On Nina loss remove its cards and temporary bindings. Retain the native tuner state and any valid native controls.

**Selection lifecycle.** A visible choice is consumed only when the owner admits the operation or returns its existing admitted record. While waiting, prevent a second submission. On `BUSY` let the user retry explicitly if the same presentation and scope remain eligible. On stale state or permission denial dismiss the card and require a fresh eligible presentation. On ambiguous delivery, query the existing request before offering another action. Never convert a selection or a retry into evidence of an effect.

## 6. Implementation map and decisions

Follow the [IVX-IMP v0.2 roadmap](../IVX-IMP/IVX_Implementation_Roadmap_v0.2.md). M1 can run in-memory fakes in the `ivx` integration harness before the proposed service repository exists. M2 and IMP-WP11 introduce real radio and media adapters. M3 adds the actual Nina client and M4 qualifies phone and read-only vehicle integration.

The first engineering slice is **one FM preset from a native list to a confirmed snapshot**. Start with a fake provider and fake clock. Use the same operation fixtures for a touch action, a simulated authorized Nina action and a synchronized rotary gesture. Add real providers one at a time. The [source inventory](../../research/godwit/) and [Neptune review](../../research/neptune3/) pin each origin for review.

| Package | Proposed location and concrete output | Origin and qualification |
|---|---|---|
| INF-WP01 | `ivx-infotainment/contracts`, `src/radio`, `tests/contract` · typed records, deterministic fake, revision and expiry fixtures | IVX-AI §4, [FM reference model](../../research/infotainment/), INF-T01–04 |
| INF-WP02 | `ivx-hmi/modules/IVX.Models`, `IVX.Components` and `apps/radio` · compact and expanded radio with the same client | N1–N4, G7, INF-T05–06. Peripheral and firmware owners qualify the physical protocol. |
| INF-WP03 | `ivx-infotainment/adapters/radio` · compare AGL adapter and isolated peer DSP, document gaps and one proposed provider | AGL Radio, G1–G3, INF-T04 and INF-T07. IVX-PLT packages only the selected backend after review. |
| INF-WP04 | `src/navigation` and `adapters/navigation` in `ivx-infotainment` · typed fix, search, route, guidance replay. `ivx-hmi/apps/navigation` owns the map. | N5, G4, INF-T08–09 |
| INF-WP05 | `ivx-infotainment/src/media` and `adapters/media` · local player, scoped phone player, interruption fixtures | G5, IVX-AUD §§7–8, INF-T10 |
| INF-WP06 | `ivx-infotainment/src/phone`, `contacts` and `messaging` · call correlation and revoked-data cases against IVX-CON doubles | G6, IVX-CON §6, INF-T11–12 |
| INF-WP07 | `ivx-hmi/apps/climate` and `settings`, `ivx-infotainment/src/settings` and `notifications` · read-only observations, persistence failure and expiry fixtures | N3, N6, G8, INF-T13–15 |

For each adapter record source revision, exact files, local changes, dependencies, licenses, target measurements, failure behavior and fallback. Compare both boards with the same fixtures. Unsupported functions stay explicitly unavailable. Require review of observed gaps before adding a second implementation. Keep provider credentials and raw contact, route and message data out of traces.

| Decision | Status | Review question |
|---|---|---|
| INF-ADR-001 · A single domain model for native and Nina actions | Proposed | Can IVX-API carry the revision, authorization, deduplication and outcome semantics in §3 through existing ports? |
| INF-ADR-002 · Locally composed pages and typed cards | Proposed under HMI-ADR-002 | Which Neptune controls justify adaptation after dependency, licensing, focus and rendering checks? |
| INF-ADR-003 · One FM owner with independently verified tuning and playback | Proposed, provider open | Can AGL meet the evidence contract directly, or does an isolated decoder close a measured gap? |
| INF-ADR-004 · Independent position, map, search and routing capabilities | Proposed, providers open | Which offline data and renderer combination fits both boards with acceptable coverage, update cost and rights? |

## 7. Acceptance cases

All IVX cases are planned. Use a controllable clock, scoped synthetic identities, ordered provider traces and counters for calls, writes, grants and outcomes. Run deterministic cases on the desktop first. Repeat applicable cases separately on Pi 4 and Dragon Q6A. Record image, provider revision, capability catalogue, timing and evidence in a [run record](../../validation/run-record.md). A host model or upstream test cannot close a target case.

| ID | Invariants | Exercise | Required result |
|---|---|---|---|
| INF-T01 | INF-01 | Stop Nina, disconnect phone and network, open Radio and local Media | Both native controls remain accessible. Available local sources work. Zero remote requests or substituted demo data. |
| INF-T02 | INF-02 | Send one tune twice, then reuse the ID with different arguments and submit a stale revision | One dispatch, duplicate returns the recorded status, conflicting and stale requests cause zero further calls. |
| INF-T03 | INF-03, INF-04 | Acknowledge, expire, then deliver late matching evidence and a prior-session event | Old loss and unrelated timers change nothing. A valid late snapshot can restore the displayed station with zero retries and no change to the terminal outcome. |
| INF-T04 | INF-03, INF-04 | Reject a retune, then unplug during a second tune and reconnect | No premature success. Pending display clears, old metadata disappears, new session takes a snapshot before input. |
| INF-T05 | INF-02, INF-04, INF-05 | Reorder choices, expand, collapse, change profile and select the expired card | Stable selection across layout changes, zero hidden actionable controls, zero stale or duplicate dispatches. |
| INF-T06 | INF-05 | Begin FM rotation, switch to map and deliver duplicated or old detents | No zoom from the tuning gesture. Only a synchronized new binding permits zoom. Check main and dial feedback against the same revision. |
| INF-T07 | INF-03 | Test band endpoints, off-grid frequency, silence, weak signal and stream loss on each FM candidate | Zero invalid tunes. No stale station text or false reception. Report RF setup, sample drops, CPU, first audio and recovery time. |
| INF-T08 | INF-04 | Issue searches A and B, finish A last, plan offline, then lose the fix | Only B can start a current preview. Zero unsolicited network calls. Expired fix stops guidance progression. |
| INF-T09 | INF-06 | Reroute while a prompt waits for focus, then remove the remote display | Zero obsolete prompts or expired remote cues. Local guidance continues with the new route. |
| INF-T10 | INF-01, INF-06 | Play local media, interrupt, pause manually, remove storage, reconnect phone | At most one foreground entertainment stream and zero automatic restarts. Removed mount references cannot play. |
| INF-T11 | INF-01, INF-06 | Report one verified call over HFP and projection, answer once, then disconnect USB | One ring, one answer, at most one capture route. A surviving HFP call receives no duplicate command. Ambiguous correlation blocks dispatch. |
| INF-T12 | INF-02, INF-04 | Revoke PBAP and MAP mid-transfer, then deliver cached results | Zero private rows, stale callbacks exposed or message body prefetches. Basic permitted HFP calls remain possible. |
| INF-T13 | INF-02, INF-06 | Attempt live climate change and separately repeat with an explicit simulator | Zero live writes in both runs. Only the simulator can acknowledge its labelled setpoint. |
| INF-T14 | INF-02, INF-04 | Fail a settings save, switch profiles and inject an old completion | Prior committed value survives. Zero cross-profile changes or disclosures. |
| INF-T15 | INF-04 | Defer a notice past expiry and dismiss a current ringing notice twice | Zero expired presentations, one effective dismissal, zero call control operations. |

## 8. Revision history

| Revision | Date | Change |
|---|---|---|
| 0.1 | 20 December 2026 | Reviewed draft baseline. Fences provider and timer events and separates card admission from refreshed state. Defines native service ownership, card integration, candidate origins, an FM contract example and acceptance cases. |
