# Architecture diagrams

[Documentation](../../README.md) · [Decisions](../decisions/) · [Interfaces](../interfaces/)

These views connect the subsystem designs. They show logical ownership and proposed event order. A box may share a process with other components. The diagrams make no timing or deployment guarantees.

## Cockpit responsibilities

[Native Infotainment §2](../../design/IVX-INF/IVX_Native_Infotainment_Architecture_v0.1.md#2-component-and-interface-ownership) expands the L5 service boundary. The [FM sequence](../../design/IVX-INF/IVX_Native_Infotainment_Architecture_v0.1.md#42-fm-radio) traces pending state, provider evidence and playback eligibility.

```mermaid
flowchart TB
  Nina["L6 Nina"] -->|Presentation request| Exp["L8 Experience"]
  Exp -->|Activity and bindings| HMI["L7 native shell"]
  HMI -->|Typed request| Service["L5 domain services"]
  Nina -->|Same operation checks| Service
  Service -->|Confirmed state| HMI
  HMI <-->|Events and feedback| Peripheral["Host peripheral service"]
  Peripheral <--> Dial["Left and right dials"]
  Phone["Phone"] <--> Conn["L4 profiles and receivers"]
  Conn <--> Service
  Gateway["Existing FlexRay gateway"] --> K["KUKSA / VSS"]
  K --> Vehicle["L3 vehicle observations"]
  Vehicle -->|Scoped context| Nina
  Vehicle -->|Freshness and state| Exp
  Vehicle -->|Read only| Service
  Service -->|Focus and capture requests| Audio["Audio authority"]
  Audio --> Graph["PipeWire / WirePlumber"]
```

The native request path stays available when Nina stops. Vehicle observations travel toward consumers. The model exposes no live write route. For lower layers and the independent cluster boundary, see [Software Stack §2](../../design/IVX-SW/IVX_Software_Stack_v0.4.md#2-logical-architecture) and [Vehicle §3](../../design/IVX-VEH/IVX_Vehicle_Integration_v0.1.md#3-layer-ownership-and-system-context).

## Changing a dial binding

```mermaid
sequenceDiagram
  participant D as Dial and host
  participant H as L7 shell
  participant E as L8 binding manager
  participant R as Radio
  participant M as Map
  E->>H: FM binding 41, right session 5
  H->>D: Apply frequency face
  D-->>H: Face applied, cut through 10
  H-->>E: BindingApplied 41
  D->>H: RawTurn 11, step +1
  H->>R: TuneStep ID 1001, binding 41, state 29
  R->>R: Check current grant, cut, permission and state
  R-->>H: Confirm ID 1001 and publish state 30
  E->>H: Offer map zoom, revision 42
  alt Tuning gesture still valid
    H-->>E: Defer until gesture ends
  else Radio target invalidated
    H-->>D: Cancel gesture and discard pending steps
  end
  H->>D: Apply zoom label and confirmed map value
  D-->>H: Face applied, session 5, revision 42, cut through 14
  H-->>E: Binding active
  D->>H: Delayed RawTurn 14
  H->>H: Discard stale event
  D->>H: New RawTurn 15
  H->>M: Zoom one step
```

The revision numbers illustrate the [HMI binding contract](../../design/IVX-HMI/IVX_HMI_Architecture_v0.2.md#7-context-binding-manager-cbm). A disconnect invalidates the session even when the dial reconnects with the same physical identity. See [HMI-T04, T08 and T09](../../validation/#changing-context-during-rotation).

## Call during projection

```mermaid
sequenceDiagram
  participant P as Phone service
  participant A as Audio authority
  participant R as Nina and projected assistant
  participant B as Audio backend
  P->>A: Incoming call
  A->>R: Revoke both active and pending grants
  A->>B: Fence delayed callbacks and close competing routes
  alt Closure confirmed and call answered
    B-->>A: Capture stopped
    P->>A: Request exclusive call capture
    A->>B: Apply authorized call route
    B-->>A: Route active
    A-->>P: Capture active
    P->>A: Call ended, release
  else Rejected or route cannot be confirmed
    A-->>P: No call capture grant
  end
  Note over A,R: Each assistant needs fresh activation and a new grant
```

A ringing call preempts assistant capture before the answer. Restoring a visible application never reopens its microphone. Compare the [audio lease state machine](../../design/IVX-AUD/IVX_Audio_Architecture_v0.1.md#8-lease-lifecycle-and-api) and [call interruption test](../../validation/#call-during-assistant-capture).

## Detailed views in the designs

- [HMI ownership and input routing](../../design/IVX-HMI/IVX_HMI_Architecture_v0.2.md#4-logical-architecture-and-responsibility-boundaries)
- [Audio policy and processing graph](../../design/IVX-AUD/IVX_Audio_Architecture_v0.1.md#3-logical-architecture)
- [Nina, Experience and service ownership](../../design/IVX-AI/IVX_Intelligence_Architecture_v0.1.md#3-layer-ownership-and-diagram)
