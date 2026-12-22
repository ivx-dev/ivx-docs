# 1. Vehicle and peripheral abstraction

[Layer map](README.md) · [AGL providers](agl.md) · [Perotheia example](perotheia/README.md)

**IVX begins at KUKSA.** The existing FlexRay gateway already feeds the broker. Its bus mapping, decoding and transport belong upstream. KUKSA Databroker distributes authorized vehicle state using VSS semantics. The peripheral service owns local device sessions. A capability gateway evaluates requests for vehicle operations. A rotary step is a transient event and cannot safely be recovered by rereading the latest vehicle value.

```mermaid
flowchart LR
  Sim["Simulator"] --> VSS["KUKSA Databroker and VSS"]
  FR["Existing gateway · upstream"] --> VSS
  VSS -->|Get or Subscribe| State["Authorized observation adapter"]
  State -->|Speed and validity| Client["Native client"]
  State -->|Ambient sample| Port["Nina vehicle port"]
  Port -->|Scoped reading| World["Semantic world"]
  Device["ESP32 and USB endpoints"] --> HAL["Existing HAL and peripheral service"]
  HAL -->|Presence and steps| Input["Input router"]
  Input --> Service["Owning IVX service"]
  Client -->|Typed request| Service
  Service -->|Local media| Audio["Audio policy and PipeWire"]
  Service -->|Vehicle intent| Gate["Capability gateway"]
  Gate -->|Read-only mode| Denied["Unavailable, zero dispatch"]
  Service -->|Confirmed feedback| HAL
```

## Model inputs verified in the Pi image

The installed [AGL overlay recipe](https://git.automotivelinux.org/AGL/meta-agl-demo/tree/recipes-connectivity/vss/vss-agl_6.0.bb?id=d7e72dd3a7905254d1a2b0a0977686b99d919d13) produces multiple catalogs. The inspected image selects `/usr/share/vss/vss_6.0-agl.json` through `vss.json`. These entries were read from that file. Its SHA-256 is `a06f49829d9df90a0c9aa0f9ed5a72ed002839828e0744d0fd2acfb3822ac34f`. A catalog entry does not prove a live provider, an approved vehicle mapping or write authority.

| Exact path | VSS type and unit | IVX interpretation |
| --- | --- | --- |
| Vehicle.Speed | sensor, float, km/h | Native context observation. Set freshness from the actual provider contract. |
| Vehicle.Cabin.HVAC.AmbientAirTemperature | sensor, float, Celsius | Measured cabin air. [Example read-only projection](nina/README.md) into a scoped Nina reading. |
| Vehicle.Powertrain.Transmission.CurrentGear | sensor, int8 | Preserve signed value. Validate vehicle-specific interpretation before use. |
| Vehicle.Cabin.SteeringWheel.Switches.VolumeUp | sensor, boolean | A steering wheel observation. Never synthesize this value from an ESP32 step. |
| Vehicle.Cabin.Infotainment.Media.Volume | actuator, uint8, 0–100 percent | Possible view of confirmed media gain. The audio service owns local gain. Prevent feedback loops between VSS and the mixer. |
| Vehicle.Cabin.HVAC.Station.Row1.Driver.Temperature | actuator, float, Celsius | Distinguish observed state from a requested setpoint. Read-only until separately authorized. |
| Vehicle.Cabin.HVAC.Station.Row1.Driver.FanSpeed | actuator, uint8, 0–100 percent | Preserve percent. Do not equate it with a physical knob step count. |

The [broker recipe](https://git.automotivelinux.org/AGL/meta-agl/tree/meta-agl-kuksa-val/recipes-connectivity/kuksa-val/kuksa-databroker_git.bb?id=ccb02d52238be73282b85e10099b3f4dd5b68467) pins Databroker 0.7.1. Its [VAL v1 service](https://github.com/eclipse-kuksa/kuksa-proto/blob/28bf76ae57085dad425eedd95bc7bd442e1314a7/kuksa/val/v1/val.proto) supports Get and Subscribe. The [data model](https://github.com/eclipse-kuksa/kuksa-proto/blob/28bf76ae57085dad425eedd95bc7bd442e1314a7/kuksa/val/v1/types.proto) separates value, actuator_target and metadata. Select observed values for state. Never display a target as confirmation. VAL v1 is a verified upstream client path. The public IVX binding remains open.

## Proposed logical interfaces

| Interface and authority | Payload and result | Failure and ordering rule |
| --- | --- | --- |
| VehicleState · IVX-VEH | Read a permitted snapshot or subscribe to changes. Return path, typed value, unit, source timestamp if available and local receive time. Add source, quality, session and sequence at the adapter. | Deny ungranted paths. On loss, invalidate state. Reject replay and out-of-order updates within a session. Require a new authorized snapshot on reconnect. |
| PeripheralPresence · IVX-PLT | Physical ID, connection session, present flag, sequence and discovered capabilities. Reconnect starts a new session. | Clear cached actions on disconnect. An idle control stays present. Silence alone supplies no presence information. |
| RotaryInput · IVX-PLT to IVX-HMI | Stable physical left/right ID, generic detent or touch gesture, monotonic receive time, session and sequence. L8 resolves the current binding revision and emits a typed operation; no fixed semantic role is assigned by the HAL. | Accept an event once in the current session. Discard duplicates and old sessions. On a gap report lost input and refresh confirmed state without inventing steps. |
| PeripheralFeedback · owning service through IVX-HMI | Physical ID, session, binding revision, state revision and confirmed value or unavailable indication. | Discard older revisions and previous-session feedback. Do not echo display updates as input. |
| VehicleCapability · IVX-VEH | Named operation, typed parameters, request ID, deadline and verified caller context. Return denied, unavailable or invalid in the current model. | No dispatch in read-only mode. Future authorization must check caller, state, freshness and bounds. An acknowledgement alone cannot change observed state. |

**Time and authority.** Use a local clock that keeps counting across suspend for expiry (`CLOCK_BOOTTIME` on Linux; `CLOCK_MONOTONIC` stops while suspended, so a lease would outlive a sleep) and retain the original timestamp separately. Reject untrusted or stale source data even when newly received. IVX-VEH must set freshness per mapping. A source change resets the session and requires an authorized snapshot. Use separate simulation and live provenance. No automatic replay of operations after recovery.

**Open binding.** Confirm which paths the live broker exposes, its VSS release, read grants, source identity, timestamp semantics and per-signal validity window. Keep broker metadata in the adapter and publish only the evidence each consumer needs. The HAL revision and ESP32 transport remain open.
