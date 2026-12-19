# Foundation models and interface ownership

[Investigation](../README.md) · [Vehicle and peripherals](vehicle.md) · [AGL](agl.md) · [Perotheia](perotheia/README.md)

**Review proposal.** Use seven bands for the system view and retain the ten logical responsibilities of [IVX-SW-001 §2](../../../design/IVX-SW/IVX_Software_Stack_v0.3.md). A band groups responsibilities. Calls only cross the boundaries they actually need. L8 remains available without L6. AGL provides facilities across bands, and Perotheia supervises only assigned workloads.

```mermaid
flowchart TB
  Apps["Applications · L9<br/>Navigation, Media, Radio, Phone, Nina, Settings"]
  HMI["HMI framework · L8 policy and L7 presentation<br/>Qt Quick, windows, app activation, input"]
  AI["L6 Nina and Metis<br/>Optional runtime dependency"]
  Services["Infotainment · L5 services and L4 connectivity<br/>Audio, media, navigation, calls, notifications, Bluetooth, Wi-Fi"]
  Vehicle["Vehicle service interface · L3<br/>Observations, Vehicle API, capability gateway"]
  Middleware["Perotheia / Theia · L2<br/>Execution, state, communication, health, diagnostics, persistency, updates"]
  OS["AGL UCB and Linux · L1<br/>systemd, Wayland, PipeWire, networking, security"]
  HW["Existing HAL, BSP and hardware · L0<br/>SoC, GPU, audio, Ethernet, USB, gateways"]
  Apps --> HMI
  Apps --> Services
  HMI --> Services
  AI -->|Same authorized requests| Services
  AI -->|Proposed cards| HMI
  Services -->|Observation or typed request| Vehicle
  Services -->|Media and connectivity| OS
  HMI -->|Display and input| OS
  Vehicle -->|Broker and gateway adapters| OS
  Middleware -.->|Lifecycle of assigned workers| Vehicle
  Middleware -.->|Lifecycle of assigned workers| Services
  Middleware --> OS
  OS --> HW
```

Arrows show a caller or controller and its dependency. Events may travel in reverse. The diagram does not require every call to traverse the middleware. Independent cluster composition, mandatory telltales, hard real-time control and ADAS stay outside IVX.

| Band | Owns | Public boundary | Must remain outside |
| --- | --- | --- | --- |
| Applications | Native intent, display of confirmed state, visible Nina | Semantic service requests and subscriptions | Direct hardware access, arbitrary VSS writes and restart control |
| HMI framework | L8 activity and attention policy, L7 presentation and input enforcement | Allowed activity, surface role, selected input target and session | Service authorization or reliance on Nina for essential controls |
| Infotainment | L5 service state, focus, calls and guidance. L4 sessions, profiles and transports. L6 is a peer client for conversation. | State snapshots, changes, typed operations and explicit results | Treating a displayed prompt as a grant |
| Vehicle service interface | VSS mapping, freshness, permissions, capability and adapter selection | Read and subscribe. Future vehicle operations require separate approval. | Bus frames in clients, arbitrary signal mutation or direct safety control |
| Automotive middleware | Perotheia process models, state, health, diagnostics, logs, persistency and package transactions | Management ports available only to assigned services and operators | Duplicate supervision and an assumption of certified Adaptive AUTOSAR or ara::com interoperability |
| AGL and Linux | Boot, Linux drivers, system services, Wayland, audio graph, networking and security | Installed upstream interfaces and IVX adapters | A competing product OTA coordinator or HMI policy engine |
| Hardware and BSP | Physical endpoints, firmware, board configuration and existing HAL backends | Discovered capabilities and device events | Board-specific APIs in application code |

## Three end-to-end decisions

| Trigger | Path and authority | Observable outcome |
| --- | --- | --- |
| Vehicle speed arrives | Simulated provider or future read-only FlexRay adapter → KUKSA → authorized state adapter → interested service or L8 policy. | An invalid or expired sample becomes unknown. Policy cannot treat unknown speed as stationary. |
| Right knob turns | ESP32 → peripheral adapter → input routing → audio service → PipeWire policy and device. | Feedback uses confirmed gain. Duplicate detents are ignored. Vehicle signal availability and Nina are independent. |
| Left knob turns | Input routing → comfort service → capability policy. The current vehicle boundary is read-only. | A simulator may return clearly identified simulated state. A live request returns unavailable and dispatches no vehicle operation. |

The common rule is that observations describe state, gestures express intent, and the owning service authorizes and reports results. The [Perotheia example](perotheia/README.md) models observation, local input, audio feedback, comfort denial and availability.
