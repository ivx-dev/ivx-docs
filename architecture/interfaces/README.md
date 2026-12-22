# Interface specifications

[Documentation](../../README.md) · [Diagrams](../diagrams/) · [Validation](../../validation/)

This register identifies the authoritative owner, consumers and failure behavior for each logical exchange. Names and fields below follow the cited design revisions. IVX-API v0.1 establishes shared logical semantics. Each implementation must still qualify transport, compatibility and timing.

Review [IVX-API v0.1](../../design/IVX-API/IVX_Service_and_Interface_Contracts_v0.1.md) for shared semantics and the executable Artheia profile for the radio-to-map handoff: [v0.2](v0.2/) is current; [v0.1](v0.1/) is kept unchanged because gate evidence pins its lock, and its README records the defects found by composing the traces and the rulings v0.2 applies.

## Contract register

| Producer → consumer | Exchange | Boundary and source |
|---|---|---|
| Service caller ↔ domain owner | Authenticated principal, operation/resource/purpose, permission revision, deadline and denial | [SEC §4](../../design/IVX-SEC/IVX_Security_and_Privacy_Architecture_v0.1.md#4-identity-authorization-and-session-contract) requires a transport-authenticated authorization context. API v0.1 defines the logical contract. Production transport and identity binding remain open. |
| L8 Experience ↔ L7 HMI, Nina and services | `ExperienceSnapshot`, `ActivityOffer`, `AttentionDecision`, `PresentationDecision`, `BindingDescriptor`, `BindingApplied` | [Experience v0.2 §12](../../design/IVX-EXP/IVX_Experience_Orchestration_v0.2.md#12-public-logical-interfaces-and-consistency-contract) defines proposed epoch, revision, admission, applied-ack and recovery semantics; the reference profile covers dynamic radio and map bindings. |
| L5 native services ↔ apps, L8 and Nina | `CapabilityCatalog`, `DomainSnapshot`, `ActionRequest`, `DomainOutcome` | [Native Infotainment §3](../../design/IVX-INF/IVX_Native_Infotainment_Architecture_v0.1.md#3-shared-service-contract) covers per-resource revisions, duplicate suppression, provider replacement and proof of effect. |
| Peripheral service ↔ L7 shell ↔ L8 Experience | Physical input, binding descriptor and synchronized feedback | [HMI §§6–7](../../design/IVX-HMI/IVX_HMI_Architecture_v0.2.md#7-context-binding-manager-cbm) assigns meaning to the active binding. A dial cannot invoke raw operations. |
| Nina ↔ services | `CapabilityCatalog`, `ActionRequest`, `ActionOutcome` | [Intelligence §4](../../design/IVX-AI/IVX_Intelligence_Architecture_v0.1.md#4-nina-external-integration-contract) separates admission from authorization, dispatch and evidence of effect. |
| Nina ↔ Experience and HMI | `PresentationRequest`, `InteractionResult`, `PersonaState` | L8 determines eligibility. L7 renders [Nina's native persona view, native cards and an isolated content WebView](../../design/IVX-AI/IVX_Intelligence_Architecture_v0.1.md#6-persona-native-cards-and-content-webview). Expired selections cannot trigger an action. |
| Audio clients ↔ IVX-AUD | Register stream, request or release playback focus, request or release capture | [Audio §8](../../design/IVX-AUD/IVX_Audio_Architecture_v0.1.md#8-lease-lifecycle-and-api) binds grants to role, stream, client and service epoch. Revoke on loss or expiry. |
| IVX-VEH → permitted consumers | `VehicleCatalog`, `VehicleState`, `VehicleHealth`, `VehicleContextProjection` | [Vehicle §8](../../design/IVX-VEH/IVX_Vehicle_Integration_v0.1.md#8-proposed-public-interfaces) scopes subscriptions, units, quality, provenance and invalidations. |
| App or Nina → IVX-VEH | `VehicleCapability` | [Vehicle §6](../../design/IVX-VEH/IVX_Vehicle_Integration_v0.1.md#6-capability-gateway-read-only-now-extensible-later) requires a denial with zero live writes. Simulation needs a separate explicit context. |
| L4 phone and receiver adapters ↔ L5 services | Connection and profile state, call control, media, projection lifecycle | [Software Stack §6](../../design/IVX-SW/IVX_Software_Stack_v0.4.md#6-phone-and-projection) separates link state, data grants and session ownership. |
| Theia ↔ lifecycle owners | Update hold, quiescence, migration, health, admission and recovery | [Software Stack §3.1](../../design/IVX-SW/IVX_Software_Stack_v0.4.md#31-package-updates-and-recovery) requires a compatible package and data set before normal writes resume. |

## Rotary input and feedback

The following example uses [HMI §7.1](../../design/IVX-HMI/IVX_HMI_Architecture_v0.2.md#71-proposed-semantic-contract) and the [handoff diagram](../diagrams/#changing-a-dial-binding). Values are illustrative. The hardware transport and the firmware’s synchronization mechanism remain open.

| Field | Assigned by | Interpretation |
|---|---|---|
| `controlId` | Device discovery | Stable physical left or right identity |
| `sessionId` | Host peripheral service | Connection lifetime, replaced on reconnect |
| `bindingRevision` | L8 binding manager | Version of the capability, target and associated feedback |
| `sequence` | Input producer | Ordered event within the device session |
| `kind`, `delta` | Peripheral | Physical event and signed step count for rotation |
| `stateRevision` | Owning domain service | Version of the confirmed value presented to the user |

For the right dial in session 5, L8 selects FM at revision 41. L7 applies it through a verified cut at 10 and submits turn 11 once. The service checks the active grant independently. After confirmation L7 uses the refreshed state revision on the next new turn. Keep a valid held gesture on FM. Apply map revision 42 only after the gesture ends and the host proves its face and cut through 14. Reject delayed frame 14. Fresh 15 can produce one zoom. An unprovable cut disables affected input. Reconnect starts a new session.

## Action and observation

A voice or touch request to lower music can name the same operation and expected state revision. The service derives the caller from the authenticated channel, verifies the capability, compares current state and evaluates the deadline.

| Service evidence | Client behavior |
|---|---|
| Request denied before dispatch | Show the reason, preserve confirmed state and issue no backend operation. |
| Backend acknowledged a request | Keep it pending while awaiting the matching observation. |
| Matching effect observed for the current session and command | Publish the confirmed value and revision to all eligible clients. |
| Manual change wins, service restarts or the deadline passes without proof | Preserve the latest authoritative state. Report an unconfirmed outcome where dispatch may have occurred. Never repeat a relative adjustment blindly. |

For a signal such as cabin air temperature, preserve the [observation envelope](../../design/IVX-VEH/IVX_Vehicle_Integration_v0.1.md#41-illustrative-observation-schema-not-a-frozen-wire-format) through projections. An HVAC setpoint cannot confirm a sensor measurement. On expiry withdraw the reading from the UI and Nina’s context.

## Open integration work

[Platform](../../design/IVX-PLT/) and [Connectivity](../../design/IVX-CON/) define lifecycle and phone exchanges. Before freezing a binding, identify the actual HAL or service revision, security principal, supported schema versions, ordering scope, clock, timeouts, retry rules and behavior under loss. Test both producer and consumer against the same examples. Keep transport-specific code and generated bindings with the implementation.
