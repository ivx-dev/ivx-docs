# IVX — Vehicle Integration Architecture

| Document control | Value |
|---|---|
| Identifier | IVX-VEH-001 |
| Version | 0.1 |
| Status | Preliminary design; safety and interface contracts for review |
| Parent | [IVX-SW-001 v0.4](../IVX-SW/IVX_Software_Stack_v0.4.md) §§2, 4, 5, 8, 9–10; IVX-SYS-001 v0.6 |
| Related | [IVX-HMI-001 v0.2](../IVX-HMI/IVX_HMI_Architecture_v0.2.md), [IVX-AUD-001 v0.1](../IVX-AUD/IVX_Audio_Architecture_v0.1.md), IVX-PLT, IVX-AI, IVX-DEV |
| Intended implementation home | `ivx-vehicle` (planned) |
| Targets | Q6A product prototype; Raspberry Pi 4 development and validation |

## 1. Scope, authority and starting point

IVX is a soft-real-time infotainment and personal-assistant platform, not the vehicle's safety-critical controller. Reuse the existing **FlexRay gateway** for acquisition and decoding; deploy the gateway and KUKSA integration alongside IVX in the vehicle. The existing gateway-to-KUKSA feed and reusable mapper must be verified at their actual revisions. IVX does not replace that gateway, own FlexRay bus scheduling, assume any arbitrary OEM signal database or require raw bus access by applications. Read-only integration is the initial deliverable. Actuation, if ever approved, requires an explicit separately reviewed capability and a suitable external adapter.

The initial vehicle function is **reliable, authorized observation**: describe what is measured, where it came from, how fresh it is, whether it is valid, and which applications may use it. It is not to convert a read into an implicit command. Native media, radio, phone and the HMI shell remain operational when vehicle connectivity is absent. Independent instrument cluster composition, speedometer, mandatory telltales, external vehicle warnings and ADAS/control remain outside IVX.

This is a proposed contract architecture. It does not assert that a real vehicle's signal catalog, gateway version, VSS release, authentication scheme or installed HAL interface has been inspected.

## 2. Foundational vehicle principles

| ID | Requirement |
|---|---|
| VEH-P01 | Reuse the existing gateway; IVX starts at KUKSA/VSS, not raw FlexRay frames. |
| VEH-P02 | Live integration SHALL be read-only until specific capabilities pass an additional approval gate. |
| VEH-P03 | Every observed value SHALL have explicit type, unit, source identity, validity and freshness semantics. |
| VEH-P04 | Missing, stale, unauthorized, malformed and unknown data SHALL not be treated as valid or as zero. |
| VEH-P05 | Clients SHALL receive only granted signals, with least-privilege subscriptions and data minimization. Among IVX's own processes the grant is held by the layer's model check at build time (a receiver without a grant fails it); toward the Databroker it is held by the token's scope at run time. |
| VEH-P06 | UI, Nina and rotary input SHALL use semantic service operations; none gains raw bus write access. |
| VEH-P07 | A request, transport acknowledgement and independently observed effect SHALL be separate evidence. |
| VEH-P08 | Vehicle command authorization SHALL be deterministic, state-aware and independent of agent reasoning. |
| VEH-P09 | Vehicle feed failure SHALL not prevent native infotainment and calling. |
| VEH-P10 | Simulated data SHALL be visibly distinguishable from live data and never promoted silently. |
| VEH-P11 | Independent cluster and mandatory functions SHALL survive loss, restart and update of IVX. |
| VEH-P12 | Existing HAL and AGL/Perotheia boundaries SHALL be retained; do not create an unverified parallel HAL. |
| VEH-P13 | Q6A and Pi 4 SHALL conform to common contracts while reporting target-specific availability. |
| VEH-P14 | Reconnect and recovery SHALL invalidate sessions and reject replay, duplicate commands and stale observations. |
| VEH-P15 | No hard-real-time performance, homologation or formal AUTOSAR conformance is claimed for IVX. |
| VEH-P16 | One IVX component, the Vehicle Observer, is connected to KUKSA; every other IVX process receives vehicle state from it on typed ports. No IVX process uses the Databroker to tell another IVX process anything. A direct reader beside the observer is a named exception (owner's decision of 23 December 2026). **Changed for vehicle management plugins on 25 December 2026 (owner):** a plugin that owns a domain of signals, Climate first, is connected itself for that domain, reading and setting; the observer stays the one source of the car's state and of Nina's picture of the car; the second sentence of this rule stands unchanged. See [IVX-VEH-002](IVX_Vehicle_Management_Catalog_v0.1.md) §2. |

## 3. Layer ownership and system context

L0: existing HAL/BSP and gateway interface. L1: AGL UCB and Linux networking/security. L2: Perotheia/Theia execution, state, health, diagnostics, persistency and package transactions for assigned workers. L3: KUKSA/VSS, vehicle observation and *future* capability gateway. L5: native climate/vehicle/settings service clients consume observations and permitted operations. L6: Nina consumes scoped observations and requests typed capabilities. L7: HMI presents measured and unavailable state. L8: Experience governs attention, activity and driving-context presentation, independently of Nina. L9: vehicle and comfort apps. Do not equate these logical boundaries with one daemon per layer.

```mermaid
flowchart LR
  G[Existing FlexRay gateway] --> M[KUKSA provider / mapper]
  M --> K[KUKSA Databroker / VSS]
  SIM[Explicit simulator] -. lab only .-> K
  K --> O[IVX Vehicle Observation Adapter]
  O --> Q[Authenticated read and subscription API]
  Q --> UI[Native Vehicle / Climate HMI]
  Q --> X[L8 Experience policy]
  Q --> N[Nina vehicle observation adapter]
  UI --> C[Typed capability gateway]
  N --> C
  C --> D{Read-only / permitted?}
  D -->|No| DENY[Denied / unavailable; zero dispatch]
  D -. future approved operation .-> A[Approved external operation adapter]
  A -. observed result .-> O
```

The gateway is an upstream dependency. The capability gateway is not a gateway to arbitrary CAN/FlexRay writes. Native applications may own local infotainment state (e.g. audio volume), which is controlled by its domain service and not by a VSS write. The physical ESP32 dial peripheral is an HMI input source, **not** a synthetic vehicle signal.

## 4. Observation pipeline and schema boundaries

### Vehicle-platform independence and mapper contract

KUKSA/VSS is a required vehicle abstraction boundary, not an optional adapter. COVESA VSS is the canonical signal model; Artheia models IVX component interfaces, not vehicle signal semantics. The KUKSA integration comprises a provider/mapper and Databroker; the broker is not assumed to implement arbitrary bus mapping itself. Reuse an existing mapper if its gateway format and version are compatible; otherwise implement only the missing provider adaptation. The current vehicle deploys the existing FlexRay gateway alongside infotainment. A future Theia-based vehicle platform may replace the provider without changing the IVX-facing VSS contract.

The mapper SHALL allowlist signals, map source IDs to pinned VSS paths, convert units/types, preserve source timestamp and validity, reject malformed or unmapped values, and mark lost/stale sources unavailable. Version the mapping and verify it against the catalog. Only the provider principal may publish approved actual observations; IVX consumers have read/subscribe grants only, no actuator targets or raw bus access. The IVX Vehicle Observer translates authorized KUKSA gRPC observations to generated Artheia interfaces using local mailboxes or RemoteCodec/Protobuf over AF_TIPC across processes. No second authoritative signal store. Static deployment JSON is separate from mutable configuration through typed PER, which owns etcd access. Apply PLT-002 §5.1 durability, revision and fail-closed rules for mappings and permissions. Never restore telemetry from configuration. Pin gateway format, mapping revision, VSS catalogue, broker/API revision and per-path writer scope. If gateway already publishes compliant VSS observations, reuse that logical mapper and prevent duplicate publishers.

SITL shall exercise a synthetic gateway feed through the same mapper, pinned VSS catalog, KUKSA Databroker and production Vehicle Observer before live integration. Test valid mapping, unit conversion, unknown/denied signals, stale data, provider restart and read-only enforcement. A fake broker alone does not qualify the mapper. Live vehicle tests remain separate.

**Gateway → KUKSA:** Frame decoding and acquisition belong to the existing gateway. Vehicle-specific filtering and VSS mapping belong to the KUKSA provider/mapper subsystem, outside IVX application logic. KUKSA exposes signals through its versioned VSS catalog and approved client protocol. A VSS path names a value; it does not prove that the underlying provider exists, data is current, or a request is authorized.

**KUKSA → Vehicle Observer:** Maintain an allowlist of paths and read grants. Validate full path, data kind (actual value versus actuator target), VSS type, units, source and trust configuration. Preserve actual source timestamp if supplied, add local receive time and a monotonic session/sequence. Expiry is evaluated against the source's supported time semantics; newly delivered old data is still stale. All value consumers see the same measured versus requested distinction.

**Observer → consumers:** Publish a typed `VehicleObservation` envelope and update stream. Consumers identify a logical signal, not a bus identifier. Unknown, unsupported, denied, disconnected and stale are explicit states. A vehicle speed observation may inform conservative interaction policy; unknown speed must **never** imply parked or safe-to-interact.

**One connection to the Databroker (owner's decision of 23 December 2026; changed by him on 25 December 2026, see VEH-P16).** Until 25 December 2026 the Vehicle Observer was the only IVX component with a connection to KUKSA. Since then a vehicle plugin that owns a signal domain (Climate first) connects itself for that domain, one owner for each domain, and the Vehicle Observer stays the one source of the car's state; the rest of this paragraph holds for every other process. What it reads goes into the car's semantic world (Nina's world, L8's driving context, a plugin's view of the cabin) as typed observations on the ports of the model; the System UI, the audio service, a plugin's node and Nina's tools do not open a client of their own. The reason is control: a Databroker that every process may read and write becomes the place where processes synchronise with each other, through values whose writer, order and freshness nobody owns, and that is the disorder this rule prevents. AGL's own demo applications work that way (its mixer and its HVAC application share state through VSS paths); IVX does not copy it: a volume, a focus or a selection is never a VSS value.

| Case | Rule |
|---|---|
| A component needs a vehicle value | It declares a `receiver` port on the observer's interface for that value and gets the typed observation with its evidence; it does not get a Databroker credential |
| A component needs to tell another one something | A port between the two in the model. Never a write to the Databroker that the other one subscribes to |
| A consumer that needs a signal at the source's own rate and volume, for which the observer would only be a relay (position for navigation is the example) | A direct read-only client, as a named exception: listed here with its VSS paths, with a read grant for exactly those paths, and with no write |
| A request toward the vehicle (a comfort setting) | Through the capability gateway (§6), which is the only writer of a target value; read-only on a live vehicle until its gate. From 25 December 2026: by the plugin that owns the domain, over its own connection (IVX-VEH-002 §2); the gateway keeps no path that a plugin writes |
| The simulated gateway in a test | A provider of the Databroker on the build machine or in the emulator's rig; outside this rule, as the real gateway is |

Exceptions granted: none yet. Navigation's position is the expected first one and is granted when a navigation component exists.

On a target the rule is enforced, not only written: the Databroker's authorisation gives the observer its read grant and the gateway its provider grant, and no other IVX process holds a token. Until the image does that, a check of the image counts the Databroker's clients.

**What the image does today (measured by ivx-image in a guest of emulator image `…20261222215849`, one boot, 23 December 2026; `notes/databroker-215849.md` on s-e069938d).** Databroker 0.7.1 with the VSS 6.0 catalogue of AGL (1291 leaves), TLS on, and no answer at all without a token.

| Found | What it means for IVX |
|---|---|
| The tokens in the image are AGL's published development tokens, readable by every user; one of them may write and actuate everything | The Databroker enforces nothing here. IVX's images get a signing key of their own, tokens with an allowlist of paths readable by one user each, and AGL's tokens are neither installed nor trusted |
| Four clients are connected: AGL's HVAC service, AGL's `agl-vss-helper`, AGL's CAN provider, and our simulated gateway. The System UI and the audio service are not | Three of the four are AGL's demonstration parts and leave IVX's images |
| `agl-vss-helper` writes start values after every start of the Databroker, among them `Vehicle.Speed` 0 and the gear in park, each with a fresh time | **A fresh speed of 0 on this image is not evidence that the car stands still.** It is fabricated vehicle state (against VEH-P04 and VEH-P10) and is removed from every IVX image |
| A value keeps standing with its old time when its provider goes away, and nothing says the provider is gone | Freshness cannot be read from the Databroker's presence of a value; the observer judges age itself and learns of a provider's silence another way |
| A reader sees the Databroker's time of receipt, not the source's time; a provider that sends an old value again makes it look new | The source's time and session travel in a way of their own, from the gateway's mapper, or the observation says that it has no source time |
| The Databroker keeps no values over its restart | After a restart every observation is unknown until its provider has sent again |

Not tried there: what a subscriber sees when a provider ends or the Databroker restarts, and the board.

**Consumer → service:** UI and Nina can request future typed vehicle capabilities, but the live default always denies writes. Requests are not silently redirected to a simulator. Simulation requires an explicit environment/identity and provenance label.

### 4.0 The observer as a node (design s-e069938d, passed 23 December 2026)

The design, its models and the allowlist with its check are on that subject (`notes/vehicle-observer.md`, `models/`). Nothing of it is built yet. Where a sentence of this document says otherwise, the table at the end of this section says which, and this section holds.

| Point | Decision |
|---|---|
| Shape | One process with two nodes: the Vehicle Observer reads, the capability gateway is the way back. They share one connection to the Databroker; a plugin that owns a signal domain has its own for that domain (VEH-P16, as changed on 25 December 2026) |
| What is published | One message type for each kind of fact, because an event goes to everyone who joined its type and the type is therefore the unit of a grant: the source (whose data, and whether it is up), the cabin's air (measured values and reported settings as two types), who sits where (presence only). A kind exists only where a consumer is named |
| The car's state | Told by the observer to Theia's State Management and published on no port of ours: parked, started, driving or not known live in one place, and everyone reads them there. Speed, gear and the park lock leave the observer in no other form; a lock that depends on driving follows the car's state, never a speed in the System UI |
| When the car stands | Only with every input valid, the speed zero, no drive gear and the park lock engaged. A fresh speed of zero alone is never "parked". Anything not valid is "not known", which behaves as driving |
| A value that is not valid | Carries no number: the number's field is empty on the wire, and quality zero means unknown, so nothing can be read as zero or as live. Stale, unavailable, denied, invalid and unsupported are qualities of their own; simulated is a provenance in every message, not a quality |
| Freshness | A value is new evidence when the Databroker's time of receipt for its path advanced since the observer's last read; it counts for the path's age limit and then is not known, whether a message said so or not. No wall clock is compared. This follows from the three measurements above |
| Reading | The observer subscribes to its allowlisted paths, keeping only the latest value of each, and each message renews the age of its path. Measured by ivx-image on 23 December 2026 (`notes/subscription-232518.md` on s-e069938d, Databroker 0.7.1, one guest): a value published again is delivered each time with a new time of receipt, about 3 ms after it was sent; a provider may publish "no value" and subscribers get it; when the provider's connection closes nothing arrives and the last value stays; when the Databroker is killed the stream ends at once, when it is restarted in order the stream ends without an error, and it never comes back by itself; a Databroker that hangs says nothing at all. So an ended stream, with or without an error, is a lost source and a new session; and since a silent provider and a hanging Databroker look alike, the observer's own age limit covers both, with one read under a deadline about once a second to tell which it is |
| The allowlist | One data file: each path with type, unit, what it is read as and its age limit; who may receive each kind; who may call the gateway; the exceptions. The observer's table, its token's scope and the layer's check are made from it. A check holds it against the image's catalogue and the model (it found two wrong rows in its author's first list) |
| The way back | The gateway answers every request: on a live vehicle with a denial "read only" before anything is sent, and a product build has the dispatch compiled out, so that zero dispatch is a property of the binary. On a simulated vehicle: admitted, dispatched, acknowledged, and confirmed only when the observer's feed shows the vehicle reporting the setting after the dispatch in the same session |
| An exception | One entry in the allowlist: who, exact paths, why the observer would only be a relay, a read token for those paths, when it ends. Navigation's position is the worked example and is not granted |
| Simulated data | The Databroker cannot say who published a value, so provenance is the deployment's statement and travels in one package with the observer's token; a live token does not verify where a simulation's key is trusted. Every feed, view, module input and gateway outcome carries it; the System UI labels everything that is not live; Nina's tool results and log carry it and she does not speak of it unasked |
| Where it runs | Not a boot component: the machine's start does not wait for a vehicle. While it is down State Management says "not known" after 3 s and everything behaves as driving; radio, calls and volume have no port on it |

What the gateway's mapper is asked for, in its contract: every allowlisted path published again in each cycle while its source lives; "no value" for a signal whose source is lost, never the last value; a session and a counter of its own, since nothing else shows a provider that sends old data again. The first two already cover a provider that is gone.

Answered by the `theia` agent from the code (23 December 2026): the vehicle's state goes to State Management as an addressed message from one node, about once a second; the model can say that route with Artheia's branch `fix/wiring-faults-are-reported` (`8446b48`, not merged), and until then the node's code names the address. One sender is intended, since the message is a full statement of the state; State Management cannot hold that itself, because the wire carries no sender, so the layer's check holds it and a bench fixture never ships in an image. **Every child of the supervisor runs as the supervisor's user**: there is no way to start one as another user. So a token readable by one user separates the vehicle's process from programs outside the supervisor, not from its other children; a user for each child would be new design in the supervisor and is the owner's to decide.

Tokens (ivx-image, meta-ivx `scripts/mint-vehicle-tokens`, 23 December 2026): a package brings a scope file, for the observer the output of the allowlist's check, and when an image is put together each scope becomes a token. The signing key is made for that one image and is not kept, so nothing can be minted for an image later and another image's token is refused; AGL's published tokens fail under it (run in a guest). Tokens run 15 years, because a car has no sure clock and nothing renews them; that is right for these images and is decided again for a product together with trusted time. A fault found on the way and carried as a patch of ours: Databroker 0.7.1's pattern for a scope's path takes only the digits 0 and 1, so a token naming a path with `Row2` is refused whole.

Not tried in that measurement: a C++ client, several providers for one path, an expired token, hundreds of paths, the board. One more rule for a provider came out of it: it sends one path's values one after the other, because concurrent publications of one path can overtake each other.

| Sentence in this document | Superseded by |
|---|---|
| §3 diagram, "Authenticated read and subscription API" | Consumers have receiver ports on typed feeds; there is no subscribe call |
| §4, "Preserve actual source timestamp if supplied" | The Databroker hands on its time of receipt; freshness is a new publication inside the age limit |
| §4, "Publish a typed `VehicleObservation` envelope and update stream" | One message type for each kind of fact |
| §4.1, the JSON example | The model is the schema; no VSS path reaches a consumer |
| §4.2, speed and gear as signals for consumers | No port carries them; their one use is the car's state |
| §4.2, seat occupancy | The path is `OccupancyStatus` in VSS 6.0 |
| §5, the six statuses | Seven: unsupported is its own |
| §6, `ACCEPTED` | `ADMITTED`, as the contract profile; confirmed means the vehicle reports the setting |
| §8, `VehicleCatalog`, `VehicleState`, `VehicleHealth`, `VehicleContextProjection` | No catalogue interface; state is the three feeds and State Management; health is the source's feed |
| §11 T09, "Unauthorized subscription: Denied" | A receiver without a grant fails the layer's check |
| §13, "trusted clock semantics" open | Answered for freshness: the boot clock only |

### 4.1 Illustrative observation schema (not a frozen wire format)

```json
{
  "schemaVersion": 1,
  "logicalSignal": "cabin.ambient_temperature",
  "vssPath": "Vehicle.Cabin.HVAC.AmbientAirTemperature",
  "kind": "observed_value",
  "value": 26.5,
  "unit": "Celsius",
  "quality": "VALID",
  "provenance": "read-only-gateway",
  "sourceId": "vehicle-gateway-1",
  "sourceTimestamp": "example-timestamp",
  "receivedMonotonicNs": 1234567000,
  "vehicleSession": "session-7",
  "sequence": 42,
  "validUntilMonotonicNs": 2234567000
}
```

The example path reflects a possible VSS catalog; validate it against the deployed catalog and actual gateway. The source timestamp format and illustrative expiry are placeholders. Do not invent a timestamp or quality guarantee if upstream does not provide it. A measured cabin temperature does **not** represent the requested HVAC setpoint.

### 4.2 Candidate signals, not an installed mapping

| Signal / example VSS concept | Consumption | Open validation |
|---|---|---|
| Vehicle speed | Conservative presentation/availability decisions | Source trust, units, validity, stale timeout |
| Transmission gear | Optional context | OEM interpretation, unknown/neutral states |
| Ambient cabin temperature | Vehicle readout and scoped Nina observation | Sensor availability, source validity |
| Driver/passenger temperature setpoint | Readback of existing configured target, if available | Distinguish target from measured effect; read-only |
| Fan speed | Readback only | Physical percentage versus UI levels |
| Vehicle power/energy | Optional status | Whether present on actual vehicle |
| Seat occupancy, per position | Who is where for Nina's cabin rules (presence only, never who), through the projection like any observation | Whether the vehicle reports it at all and for which seats; taken, empty and not known kept apart; a sensor that blinks |
| Steering-wheel media keys | Input only if actual mapped interface exists | Never synthesize from ESP32 detents |
| Media volume | Local audio service state | Do not create a VSS/mixer feedback loop |

Speed, gear and the drive's readiness have one more consumer: the vehicle observer sets the car's state in the platform's State Management from them (IVX-EXP §9), on every change and at least once a second, and says nothing when it cannot stand by an observation. No other consumer works the car's state out from speed or gear.

Build an actual vehicle signal matrix with exact VSS revision/path, provider, type/unit, read grant, age limit, mapping evidence, default state and responsible owner. No mapping is accepted solely because a VSS catalog defines it.

## 5. State, identity, authorization and privacy

Separate **vehicle identity**, **user identity**, **device identity** and **service identity**. An authenticated KUKSA connection alone does not grant blanket signal access. Profiles may read only granted signals, and Nina receives a minimized scoped projection rather than the entire telemetry feed. Do not mix cabin measurements into Nina's home context or another vehicle's world.

Proposed statuses: `VALID`, `STALE`, `UNAVAILABLE`, `DENIED`, `INVALID`, `UNKNOWN`. On startup, use UNKNOWN until an authorized snapshot is obtained. On gateway disconnect or permission loss, invalidate current values and notify subscribers. On reconnect establish a new session and revalidate the path catalog, identity and grants before accepting updates. Drop out-of-order sequences within the session; do not replay operations. If the gateway cannot provide sequence numbers, the adapter must define its own ordering and clearly document the weaker guarantees.

State persistence is intentionally limited. Store configuration and grants according to IVX-PLT policy; never restore a stale sensor reading as current, an ephemeral operation grant or a pending command. Logging should avoid location traces, contact-linked telemetry and unnecessary vehicle history. Exact retention, user consent and deletion policy are owned across IVX-VEH/IVX-AI and require review.

## 6. Capability gateway: read-only now, extensible later

A future capability is a **named, typed and scoped operation**, such as `comfort.setTemperature(zone, setpoint)` if supported and approved. It is not a string containing a bus path or raw frame. Every operation requires authenticated caller, target/resource identity, request ID, expiry, parameter schema, authorization, valid context and a specific backend. Recheck all mutable preconditions at execution. Disallow unknown operations by default.

Illustrative request:

```json
{
  "requestId": "req-93",
  "capability": "comfort.setTemperature",
  "target": "driver",
  "arguments": {"celsius": 23},
  "expectedStateRevision": 18,
  "deadlineMonotonicNs": 9999999999
}
```

**Current live result:** `UNAVAILABLE_READ_ONLY` or `DENIED`; exactly zero outbound control operations. A simulator can demonstrate the UI flow only when explicitly selected. A granted operation in any future phase must still distinguish `ACCEPTED` (request admitted), `DISPATCHED`, `ACKNOWLEDGED`, `CONFIRMED` (observed intended effect), `REJECTED`, `UNCONFIRMED` and `TIMED_OUT`. An echo of a target is not evidence that the measured value changed. Do not automatically retry potentially non-idempotent operations after reconnect.

**First capability (24 December 2026).** The owner asked for the car's climate to work with Nina as in Nina Live. The capability gateway now exists as a second node in the Vehicle Observer's process (the ledger's `0xD0495202`; ivx `b589f95`, ivx-hmi `618432d`), so the rule of one connection to the Databroker holds. It writes a target value for exactly three paths: the driver's and the front passenger's temperature and the driver's fan. It does so with a token that may actuate those paths; without one it reads, and every zone is reported as fixed. What can be set is read from the gateway, never listed in the plugin; no answer is "not known" and is refused as such. A request is settled by what the vehicle then reports (asked, confirmed, refused, not seen, overtaken by a hand), never by the echo of the target.

**Where this runs (owner, 24 December 2026).** "VM is a live vehicle image, there is no difference, and certification and other stuff we will handle after. The unit will not be installed on live vehicle but on the rig inside the lab with FlexRay to the rig and will be tested there. Live vehicle will involve much more work and we shouldn't worry about it right now." So there is one image: what runs in the emulator is what the unit carries to the lab rig, the capability and its token included; only the stand-ins for hardware that a VM lacks (the simulated gateway, the vehicle's stand-in) differ, and on the rig the FlexRay gateway takes their place. The paragraph "Current live result" above and the entry gate below describe a live vehicle, which is later work and is not planned now; they hold nothing back on the emulator or the rig.

**Future actuation entry gate:** explicit scope change, approved capability inventory, source and safety assessment, external controller authority model, operation-specific permissions, confirmation semantics, simulator-to-vehicle test plan and reviewed failure behavior. This document does not approve any vehicle actuation.

## 7. End-to-end examples and negative paths

### 7.1 “Nina, how warm is it inside?”

1. Gateway publishes an actual cabin temperature to KUKSA.
2. Observer accepts an allowlisted fresh value and emits an observation.
3. Nina vehicle adapter associates the value with the current vehicle-scoped subject and permitted sensor.
4. Nina may respond conversationally: measured temperature is 26.5 °C (if the source remains valid).
5. If stale, denied or absent, Nina says current vehicle data is unavailable; she must not invent a temperature, infer one from a remembered value or report a climate setpoint as measured ambient temperature.

### 7.2 “I'm cold — make it warmer”

Nina interprets user preference and may offer a climate card; it does not gain a write grant. Under current live read-only integration, a vehicle command returns unavailable, with zero dispatch. A test simulator may accept a typed setpoint change, return a pending state and confirm simulated state distinctly. The HMI and rotary dials must not falsely show the simulated change as applied in the real vehicle.

### 7.3 Rotary climate manipulation

Physical detents/touch arrive via the **peripheral service** and HMI Context Binding Manager, not KUKSA. The binding is dynamic: in climate context both dials may target driver/passenger zone; in navigation the right dial may zoom; in radio it may tune. The service validates the currently bound semantic operation. Live vehicle climate remains read-only. Keep raw detents, contextual binding revision and service-level permission separate.

### 7.4 Vehicle signal freezes while the HMI is open

A stale signal transitions to STALE/UNAVAILABLE even if its numerical value is unchanged. The UI displays unavailable rather than holding a plausible-looking live reading. Nina's semantic projection is invalidated. If speed freshness is lost, driving-context policy uses its conservative unknown-state branch, not “parked”.

### 7.5 Disconnect and vehicle change

Disconnect gateway, revoke read grant, then reconnect under a different vehicle/profile. The old session, values, subscription grants, Nina subject mapping and pending confirmation are invalidated. Fresh authorized discovery and snapshot are required. The system does not automatically resubmit previous commands.

### 7.6 Optional cluster navigation

Navigation service may send **supplementary** route/maneuver information to a receiving independent cluster. That receiving system owns placement, expiry/removal and final composition; IVX cannot draw over mandatory speed/telltales. When IVX crashes, updates or disconnects, optional content disappears or is marked unavailable while the cluster continues its mandatory functions. Interface and transport are open.

## 8. Proposed public interfaces

| Interface | Owner | Methods/events (provisional) |
|---|---|---|
| `VehicleCatalog` | IVX-VEH | List available/authorized paths, units, metadata and source validity |
| `VehicleState` | IVX-VEH | ReadSnapshot, Subscribe, Unsubscribe; ObservationUpdated, ObservationExpired, SourceChanged |
| `VehicleCapability` | IVX-VEH | ListPermittedCapabilities, RequestOperation; OperationDenied/Accepted/Confirmed/Unconfirmed |
| `VehicleHealth` | IVX-VEH/PLT | SourceStatus, ConnectionLost, RecoveryState, MappingVersion |
| `VehicleContextProjection` | IVX-VEH → IVX-AI/L8 | Grant-scoped typed observations and explicit invalidations |
| `RemoteGuidance` | Navigation/CON/HMI, not core vehicle observation | Optional guidance publication with expiry to independent cluster |

Choose concrete transport from existing KUKSA protocol, HAL and Perotheia communication evidence. Do not implement multiple transport façades without an identified consumer. Schema versioning must define forward/backward compatibility, unknown enum treatment and unit conversion. Use source-authoritative types and a single normalization point.

## 9. Deployment and security

Use AGL UCB and the existing HAL. Q6A and Pi 4 share service contracts but not assumed physical hardware capabilities. Assign one supervisor per process in IVX-PLT; Perotheia/Theia coordinates signed package updates and compatible recovery. Vehicle services lose all transient permissions on restart. Read-only real data and simulation must use distinct identities, credentials, endpoints and visual labels.

Credentials must be provisioned per device and role; never ship AGL demo credentials or certificates into a connected vehicle. Verify broker access control independently of application checks. Restrict process privileges and device access. Audit denied and allowed operations without recording full private trajectories. Security reviews must include forged samples, revoked subscriptions, stale authorization, session impersonation and cross-profile data leakage.

## 10. Repository decomposition and implementation work packages

Proposed `ivx-vehicle` organization: `contracts/`, `catalog/`, `observers/kuksa/`, `policy/`, `adapters/simulation/`, `context/`, `tests/{unit,contract,integration,failure}/`, `examples/`, `docs/`. Do not add a new bus-decoding project. Preserve the existing gateway and avoid an alternative HAL.

| WP | Proposed deliverable | Acceptance evidence |
|---|---|---|
| VEH-WP01 | Actual gateway/KUKSA/VSS inventory | Exact source revisions, VSS paths, clients, trust, permissions and endpoint evidence |
| VEH-WP02 | Read-only observation contract | Typed envelope, units, quality, expiry and provenance tests |
| VEH-WP03 | Simulator and replay fixtures | Explicit simulated provenance, deterministic disconnected/reordered data |
| VEH-WP04 | Vehicle identity and access policy | Allowlist, revocation, per-profile scoping, denied tests |
| VEH-WP05 | Native and Nina projection adapters | Same valid state, no cross-domain contamination |
| VEH-WP06 | Capability gateway read-only stub | All writes denied; prove zero dispatch |
| VEH-WP07 | HMI context and rotary integration | Dynamic control binding, correct unavailable feedback |
| VEH-WP08 | Independent cluster supplementary guidance contract | Receiving cluster timeout/removal and crash isolation |
| VEH-WP09 | Target integration | Pi 4/Q6A contract tests, device capabilities and release evidence |
| VEH-WP10 | Fault, security and recovery validation | Gateway loss, stale data, profile switch, invalid permissions and update |

## 11. Proposed acceptance tests

All tests are **unexecuted**; the table supplies expectations, not evidence.

| ID | Scenario | Expected behavior |
|---|---|---|
| VEH-T01 | Fresh authorized temperature | Correct type, unit, quality, provenance |
| VEH-T02 | Sensor value frozen past freshness | STALE/UNAVAILABLE; no silent old-value display |
| VEH-T03 | Signal missing at startup | UNKNOWN/UNAVAILABLE, never numeric zero |
| VEH-T04 | Wrong unit, type or VSS path | Rejected or explicitly unsupported |
| VEH-T05 | Out-of-order/duplicate session events | No regression or duplication |
| VEH-T06 | Gateway disconnect | All affected observations invalidated; native services continue |
| VEH-T07 | Reconnect | New session and authorized snapshot |
| VEH-T08 | Cross-vehicle/profile switch | No leaked values or permissions |
| VEH-T09 | Unauthorized subscription | Denied |
| VEH-T10 | Actual temperature versus setpoint | Never conflated |
| VEH-T11 | Read-only write attempt from app | Zero dispatch; explicit denial |
| VEH-T12 | Read-only write attempt from Nina | Zero dispatch; explicit denial |
| VEH-T13 | Simulation mode | Clearly indicated; no path to live gateway |
| VEH-T14 | Stale speed | Conservative unknown driving-context state |
| VEH-T15 | Rotary climate adjustment in read-only mode | No vehicle write or false confirmation |
| VEH-T16 | Service restart | No old grants, pending operations or current sensor assumptions |
| VEH-T17 | Cluster loses IVX navigation | Mandatory cluster instrumentation unaffected |
| VEH-T18 | Update interrupts vehicle adapter | Safe invalidation and revalidated reconnect |
| VEH-T19 | Malformed/forged observation | Rejected and audit event |
| VEH-T20 | Q6A/Pi 4 contract suite | Same API semantics; hardware results recorded separately |
| VEH-T21 | Nina unavailable | Native climate/vehicle observation UI remains independent |
| VEH-T22 | One downstream observer is slow | Bounded queues; no stale state silently accepted |
| VEH-T23 | Pre-M4 synthetic gateway through production mapper, real broker and generated Observer | Verify units, type, provenance, source age and quality; reject unmapped signal and unauthorized publisher |
| VEH-T24 | Provider restart with plausible retained broker value | Unavailable until new valid source evidence; receive time cannot refresh old sample |
| VEH-T25 | Mapping/catalogue revision mismatch | Reject incompatible values; zero actuator or raw-bus dispatch |

VEH-T23–25 are pre-M4 SITL gates owned by ivx-vehicle (IMP-WP14), with pinned fixture, mapping/catalogue, broker and API revisions and recorded trace. M0 S06 and generic gRPC smoke remain independent; neither qualifies this path.

**Where they stand, 2 January 2027.** None of the three is a test yet.

- VEH-T23: no test. A part of it: ivx `integration/emu/ivxemu/tests/test_vehicle.py`, `test_can_route_through_the_images_mapper` (a CAN signal through the image's mapper to the Databroker; no Observer).
- VEH-T24: no test. The test that would be it: ivx-hmi `//vehicle/link:broker_test`, against a real Databroker, where VO-01 (what the broker held is not taken) and VO-02 (a silent provider leaves no number) show the rule in the link library; it restarts no provider and has no Observer.
- VEH-T25: no test.

## 12. Architecture decisions

| ADR | Decision | Status |
|---|---|---|
| VEH-ADR-001 | Existing FlexRay gateway is the acquisition source; required KUKSA provider/mapper and VSS Databroker form the vehicle-independent abstraction | Agreed direction; implementation verification pending |
| VEH-ADR-002 | Live read-only first | Agreed |
| VEH-ADR-003 | VSS-based normalized typed observations | Agreed direction |
| VEH-ADR-004 | Source freshness/quality and invalidation are mandatory | Agreed direction |
| VEH-ADR-005 | Typed capability gateway with zero writes initially | Agreed direction |
| VEH-ADR-006 | Distinguish dispatch, receipt and observed confirmation | Proposed detailed contract |
| VEH-ADR-007 | Simulated/live provenance isolation | Proposed |
| VEH-ADR-008 | Nina vehicle context scoped by vehicle/profile | Proposed |
| VEH-ADR-009 | Dynamic rotary binding owned by HMI/Experience | Agreed (HMI v0.2) |
| VEH-ADR-010 | Independent cluster retains safety-critical composition | Agreed |
| VEH-ADR-011 | Reuse HAL and platform lifecycle without duplicate owners | Agreed |
| VEH-ADR-012 | Future actuation requires independent approval | Agreed scope boundary |
| VEH-ADR-013 | Common Pi4/Q6A contract, separate capabilities | Agreed |

## 13. Open questions and traceability

Open: exact live VSS version and mapping, current FlexRay gateway contract, real KUKSA credentials/ACLs, source timestamps and freshness limits, vehicle identity discovery, trusted clock semantics, approved future operations, existing HAL API, optional cluster transport, logging/retention, selected AGL release and Q6A BSP. No live-vehicle command or safety-case claim can be made from this document.

**Software Stack anchors:** [SW §§2, 8](../IVX-SW/IVX_Software_Stack_v0.4.md) (L3 and read-only access); SW §4 (main console/peripherals/cluster); SW §5 (native and Nina semantic service operations); SW §9 (inventory); SW §10/T7 (vehicle and cluster acceptance). [HMI v0.2 §§6–7](../IVX-HMI/IVX_HMI_Architecture_v0.2.md) and SW v0.4 govern contextual binding. Live climate remains observation-only.

**Research.** [Merged PR #2](https://github.com/ivx-dev/ivx-docs/pull/2) records the AGL, Perotheia and vehicle investigation. The [API reference profile](../../architecture/interfaces/v0.1/) supersedes its fixed rotary example for FM and zoom. Neither fixture qualifies physical acknowledgements, a live VSS mapping or vehicle actuation.

**Revision 0.1:** Establishes read-only observations, policy boundary and the validation/decomposition path. Does not assert completed integration, exact live mappings or formal conformance.
