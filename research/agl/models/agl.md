# 2. AGL UCB foundation

[Layer map](README.md) · [Vehicle and peripherals](vehicle.md) · [Perotheia model](perotheia/README.md)

**Architecture rule.** A logical service is a responsibility and a typed interface. It need not become a network service or a separate executable. Keep the existing AGL processes behind adapters. Map IVX work to actors, ports and explicit process boundaries. Standards supply vocabulary and interoperability constraints where a real peer needs them.

The [reference image](../evidence/README.md) gives a concrete provider graph. Only the solid edges below represent installed dependencies or activation relationships. Dashed edges show the proposed IVX attachment points. The demo shell stays visible in the model so its dependencies survive review.

```mermaid
flowchart TB
  Session["graphical.target"] --> Compositor["agl-compositor.service"]
  Session --> Home["homescreen.service"]
  Session --> Launcher["launcher.service"]
  Launcher --> Home
  Home --> Compositor
  Home --> Launch["applaunchd.service"]
  Launcher --> Launch
  Launch -->|StartUnit| App["agl-app@.service"]
  Audio["pipewire.service"] --> WP["WirePlumber audio, policy and Bluetooth profiles"]
  Mix["agl-service-audiomixer"] --> Audio
  Client["IVX presentation boundary"] -.->|Wayland and shell roles| Compositor
  Client -.->|List, start, observe| Launch
  Volume["AudioAuthority"] -.->|Gain and confirmation| Audio
  Observer["VehicleObserver"] -.->|Read and subscribe| K["KUKSA Databroker"]
  Rotary["RotaryAdapter"] -.->|Device events and feedback| Peripheral["Existing HAL and device backend"]
```

## Boundary contracts

| Owner and consumer | Provided contract | Failure rule |
| --- | --- | --- |
| AGL compositor → IVX-HMI | Wayland surface lifecycle, actual outputs, activation and geometry. L8 supplies permitted layout. L7 enforces it. The shell adapter negotiates available protocol features. | Do not assume split support solely from XML. On loss discard surface IDs and rebuild mappings. No IVX layout decision may control mandatory cluster content. |
| AGL app launch → IVX-HMI | List applications, start by registered identity, observe state. The upstream daemon delegates launch to systemd. Starting a process and activating a surface are separate outcomes. | Revoked or unknown identities fail before launch. Report a launch failure separately from a missing surface. Keep one restart owner. |
| Audio owner → IVX clients | Receive semantic gain intent. Validate session and ownership, apply policy through the PipeWire graph, publish a confirmed value with revision and quality. | Audio failure invalidates gain feedback. Never infer the next absolute gain from a stale displayed value. A call revokes competing capture. |
| KUKSA → VehicleObserver | Authenticate an allowlisted read, validate schema and source age, normalize the observation once and publish SpeedFeed or AmbientFeed. [Nina’s port](nina/README.md) consumes the typed sample. | Invalidate on permission loss, stale sample, disconnect or schema mismatch. Local audio remains usable. |
| HAL → RotaryAdapter | Bind physical identity to one role and session. Emit presence and signed steps. Accept only role-specific feedback for that session. | Drop old-session events. A reconnect is a new binding. No persistent replay of gestures. |
| Theia → assigned IVX workers | Supervise explicit compositions, observe health and coordinate package transitions. AGL clients and the HMI receive availability changes through their service boundary. | Hold restarts during updates. Release stale grants on process loss. Never retry a user action merely because a worker restarted. |

## Ownership and timing

**System processes.** systemd owns the upstream compositor and launch daemon. The reference homescreen and launcher both use restart-on-failure. The generic agl-app template executes its instance as agl-driver. The proposed IVX session must replace or rebind both demo roles together, including startup readiness. Theia owns only explicitly assigned child processes. An application launch request cannot confer a second restart owner.

**Time-sensitive path.** A rotary delta goes to a typed actor input, then to the audio owner, with no synchronous broker read or assistant round trip. Preserve ordering within a session. Never collapse detents using last-value semantics. State observations may supersede older values of the same signal within a session. Under overload discard expired intent and refresh feedback. Log gaps, queue age and end-to-end delay. Numeric budgets and queue limits require measurement.

**Interoperability.** Existing AGL gRPC, D-Bus and Wayland interfaces terminate at their respective adapters. Their wire protocols do not define IVX internal composition. SOAP, a service-per-process layout and synchronous request chains are outside the model. The real-time design must still demonstrate latency and failure behavior on the target. IVX retains its soft real-time boundary.

See [pinned API definitions](../components.md#source-checks-for-integration) and [actual unit relationships](../evidence/README.md#service-configuration-observed).
