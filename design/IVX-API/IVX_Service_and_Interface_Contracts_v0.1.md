# IVX — Service & Interface Contracts

| Document control | Value |
|---|---|
| Identifier | IVX-API-001 |
| Version | 0.1 · 20 December 2026 |
| Status | Reviewed common contract · logical protocol and host reference profile |
| Parent | [System Concept v0.6](../../system/IVX-SYS-001/) · [Software Stack v0.4](../IVX-SW/IVX_Software_Stack_v0.4.md) |
| Engineering gate | [Implementation Roadmap v0.2](../IVX-IMP/IVX_Implementation_Roadmap_v0.2.md) · IMP-WP03, M0–M1 |
| Review artifacts | Profile v0.2: [Artheia types](../../architecture/interfaces/v0.2/package.art) · [composition](../../architecture/interfaces/v0.2/component.art) · [contract checks](../../architecture/interfaces/v0.2/). [Profile v0.1](../../architecture/interfaces/v0.1/) is kept unchanged with the defects found in it and the rulings that v0.2 applies |

## 1. Contract authority

The first consumer of this specification is a desktop cockpit with a fake dial, a deterministic L8 policy, a native HMI and a simulated radio. Both ends of each exchange must agree on who can send it, how long it remains valid and what proves the requested effect. Moving a service across a process boundary must preserve those answers.

**SHALL** identifies a contract requirement. The protocol rules in sections 2–9 apply across repositories. The executable profile covers a smaller set of messages for the first native interaction. Its addresses and test values are local to the example. Approval of a contract does not qualify a transport, board, provider or access policy.

| ID | Invariant |
|---|---|
| API-01 | Each state, capability, decision and effect SHALL have one named authority. A typed connection SHALL constrain both direction and message set. |
| API-02 | Establish caller identity, current scope and compatible versions before exposing data or admitting a command. Recheck at dispatch. Missing evidence SHALL fail closed. |
| API-03 | Receivers SHALL check generation and ordering before mutating state, including on loss, cancellation and timer expiry. |
| API-04 | A client SHALL establish event delivery, then read a scoped snapshot that names the last event it includes, then apply only the contiguous later events (§3). A broken delta chain SHALL suspend dependent operations until reconciliation. |
| API-05 | A logical request SHALL produce at most one dispatch within its deduplication scope. An uncertain effect SHALL never trigger automatic replay. |
| API-06 | Admission, acknowledgement, confirmation and current state SHALL be independently observable. A terminal outcome SHALL remain immutable. |
| API-07 | Relative inputs SHALL cross an applied binding barrier and retain their gesture target. Invalid or uncertain input SHALL never be reinterpreted. |
| API-08 | Every binding SHALL declare finite limits, overload behavior, a recovery path and compatibility evidence. Live vehicle access remains read-only. |

## 2. Stack and protocol boundaries

```mermaid
flowchart TB
  Apps["L9 native apps"] --> HMI["L7 typed service clients"]
  Nina["L6 Nina boundary"] -->|"presentation"| Exp["L8 policy and bindings"]
  Exp <-->|"decisions and applied receipts"| HMI
  HMI <-->|"physical input and feedback"| Host["PLT peripheral service"]
  HMI <-->|"actions, snapshots and outcomes"| Owner["L5 domain owner"]
  Nina <-->|"scoped actions and projections"| Owner
  Owner <-->|"provider-specific operations"| Providers["AGL adapters and L4 connectivity"]
  Veh["L3 vehicle observer"] -->|"authorized state"| HMI
  Veh -->|"scoped facts"| Nina
  Broker["KUKSA and VSS"] --> Veh
  Gateway["Existing FlexRay gateway"] --> Broker
  Host --> HAL["Existing HAL and BSP"]
```

L2 supplies execution, communication and lifecycle mechanisms across these owners. A logical interface is an Artheia port, a typed operation or an event family. The binding selects a delivery mechanism. The application considers a service ready only after discovery, authorization and synchronization.

| Boundary | Binding to evaluate first | Semantics preserved at the adapter |
|---|---|---|
| Within a composition | Typed Theia actor mailbox. In-memory host double for M1. | Serialize authoritative state changes. Use asynchronous messages for input, effects and updates. Bound synchronous queries and keep them off the render and audio paths. |
| Between managed compositions | Existing Theia RemoteCodec, generated protobuf types and TIPC multiplexing after target qualification | Verify message registration, endpoint identity, queue limits, loss behavior, ABI and kernel support. Keep the application request ID across any transport correlation change. |
| Existing AGL and Linux services | Use their native protocols at the adapter, including D-Bus for inspected phone candidates and the [AGL radio protocol](../../research/agl/components.md) for tuner evaluation | Translate scoped handles, units, error codes, service restarts and provider evidence. No universal RPC gateway. |
| Vehicle and device edges | Authorized KUKSA VAL client with a pinned VSS catalogue. Existing HAL or peripheral host for device input. | Keep vehicle path resolution in IVX-VEH. Keep physical side, device generation and input ordering in IVX-PLT. No bus decoding in apps. |
| Audio, display and projection data | PipeWire graph, Wayland surfaces and licensed receiver transports under their respective owners | Pass scoped stream, surface and session references through control messages. Keep PCM, IQ samples, graphics buffers and maps on their data paths. |
| Platform management | Theia supervisor, state, health, persistence and update ports under [IVX-PLT](../IVX-PLT/IVX_Platform_and_Deployment_v0.1.md) | Management commands have a distinct admission policy. Health, package activation and a service outcome cannot substitute for one another. |

**What Theia's transport gives today.** Read from the code generated for profile v0.2 (Artheia `d210760`) and the runtime at Theia `6f4c4d9` by Theia's maintainer on 22 December 2026. Measured on an x86-64 host, two processes, two types alternating on one port, 2,000 messages, three runs: the generated broadcast delivered all of them with 69, 48 and 71 out of order; one connected reference delivered all in order. With the receiver killed and restarted mid-stream, the connected send reported failure for every later message and the old reference never recovered, while a new one connected at once; the broadcast sender learned nothing of the gap. The other rows are code readings; a full receiver queue was not tested.

| Fact | Consequence for a contract |
|---|---|
| Dispatch is by message type, not by port, and a broadcast group is named by the type alone | A message type is carried by one connection only. The same type on two routes reaches both receivers, and neither can tell the route |
| A sender port generates a broadcast. A broadcast is best effort: non-blocking, the result ignored, a new datagram socket per send, no order between two types even on one port | Use broadcast for state that the next message replaces. A stream that needs order is one message type with a sequence the receiver checks |
| A connected reference (one connection into one mailbox) is ordered, but it is chosen in handwritten node code, not in the model. Its send blocks when the receiver is full, reports only that the local kernel took the frame, and does not reconnect by itself | A control route that uses it keeps its sequence, treats a failed send as loss, reconnects and resynchronises. A receiver that stops reading can stall its sender's thread: an authority that must still be able to withdraw other grants cannot depend on it alone |
| Only a call, an operation with a reply and a timeout, confirms that the receiver handled a message | Grants and withdrawals to a service are candidates for a call; a timeout is treated as loss of the service |
| A call's reply returns on the connection the call came in on and is matched to the waiting call by its correlation; it is never dispatched by type (read at Theia `6f4c4d9` and tested between two processes: 2,000 calls with the reply's type also a cast type on both nodes, no reply reached a cast handler). A call's request is dispatched by type through the same table as a cast | The one-connection rule counts every cast type and every call's request type, and does not count a reply. A type may be a cast and also a call's reply; it may not be a cast and also a call's request at one receiver |
| A receiver gets broadcasts only after it joins the group in its own code, the producer has to watch the group, and a late joiner gets no last value | Snapshot first (§5): after joining, a consumer reads the current state by a call before it trusts the stream |

Which connection of the profile uses which of these is decided with the transport evidence of M0; selecting the transport in the model, a connected send that cannot stall its sender, and a group per port are improvements put to Theia's maintainer.

[First-round Perotheia model](../../research/agl/models/perotheia/) defines the actor and deployment vocabulary. Adaptive AUTOSAR informs the responsibility split. IVX uses Artheia to express permitted connections. An existing external protocol remains local to its adapter. A new inter-process binding needs an identified consumer and a measured gap.

## 3. Discovery and compatibility

**Owner registration.** The integration manifest pins the interface family, major version, producer, allowed consumers, generated descriptor revision, endpoint binding, trust configuration, resource scope and limits. Static composition resolves local peers. An adapter may watch an existing service registry or owner-change event for a dynamic provider. An advertisement alone conveys no grant. If two owners claim the same active target, fence both routes until the conflict is resolved.

| Client state | Transition | Allowed behavior |
|---|---|---|
| Detached | Resolve an approved endpoint and verify its peer | No cached grants or command replay |
| Negotiating | Send `Describe` for a family, major, highest supported minor and active profile. Receive the selected version, service epoch, provider session, catalogue revision, target, limits and expiry. | Unknown major or no compatible intersection returns `UNSUPPORTED`. Reject incomplete or ambiguous offers. |
| Synchronizing | Establish event delivery, buffer a bounded suffix, request an authoritative snapshot | Apply the snapshot and only contiguous newer events from the same scope. Discard buffered duplicates. Restart on overflow. |
| Ready | Check catalogue validity, required permissions and state revision on each operation | An unavailable capability disables only its affected functions. |
| Invalidated | Peer loss, expiry, revocation, unresolvable gap or quiescence | Withdraw affected controls and grants. Reconcile uncertain work. Obtain a fresh snapshot after a gap, renegotiate after ownership or scope change. |

The review profile names the family through the `Catalog` interface. `DescribeRadio(major=1, max_minor=0, profile_session=2)` selects protocol 1.0, independently of document revision 0.1. In this profile minor support is contiguous from zero. The server chooses the highest common minor. A successful `RadioOffer` requires `OK`, nonzero identities and revision, a future expiry, positive step and an aligned inclusive band. `can_step=false` permits observation only. A changed band plan invalidates affected bindings and pending previews. A client cannot infer a capability from a version alone.

**Evolution.** Append optional fields only when an older peer can safely ignore them and a missing value cannot authorize behavior. Change the major for changed units, semantics, required fields, ordering or authority. Keep prior readers available during a planned rolling transition or reject the combination before activation. Test old reader/new writer and new reader/old writer. Refuse an unknown command, unrecognized control enum or required feature. Preserve unknown observational values as unavailable.

Artheia assigns field tags by position. Preserve displaced slots with `reserved` and retain retired names in the review record. Never reorder fields or reuse numbers. Check the [generator](https://github.com/perotheia/artheia/blob/d210760983964d32170952e872aa094625d49aa0/artheia/generators/proto_package.py#L132-L152) and [protobuf field-number rules](https://protobuf.dev/programming-guides/proto3/#assigning-field-numbers). A schema-compatible change can still break authority or ordering. Review the [contract lock](../../architecture/interfaces/v0.1/contract.lock) and semantic traces together.

## 4. Message identity and time

The following is a field dictionary. Include each field where its scope applies. Never require a raw device producer to know an L8 decision. The [profile](../../architecture/interfaces/v0.2/package.art) uses snake_case, explicit enums and fixed-width logical integer ranges. Application names below follow the existing designs.

| Field group | Type and issuer | Rule |
|---|---|---|
| Principal, delegated actor and grants | Verified channel context plus current service policy | Never derive identity or role from a request field. Check actor, on-behalf-of scope, purpose, permitted operation and target. |
| `serviceEpoch`, `providerSession`, `profileSession` | Opaque nonzero generation references issued by service, provider adapter and identity owner | Replace on restart, reconnect or profile change respectively. Invalidate dependent generations. Compare equality only. |
| `target`, `catalogRevision` | Owner-scoped resource handle and catalogue generation | Resolve aliases once inside the current generation. Never retarget pending work after a foreground change. |
| `requestId`, `eventId`, `correlationId` | Unique operation ID, event identity or causal reference | Preserve logical request identity through adapters. Transport correlation, trace IDs and display strings confer no authority. |
| `streamSequence`, `stateRevision`, `outcomeRevision` | Unsigned 64-bit counters for a scoped feed, resource state and one operation respectively | Sequences detect holes. Revisions identify versions. Rotation before wrap creates a new generation. Zero represents uninitialized state. |
| `experienceEpoch`, `experienceRevision`, `activityId`, `bindingRevision` | Assigned by L8 | A policy revision cannot advance a service revision. Bind acknowledgements to the exact decision, control and device session. |
| `deviceSession`, `controlId`, `sequence` | Peripheral host, physical side and per-device event counter | Count ordered events within that device and side. An applied cut of zero means no earlier input. Never infer left/right from connector order. |
| Observation, receive, deadline and validity times | Unsigned 64-bit nanoseconds on `CLOCK_BOOTTIME` of the host that owns the value (it keeps counting through suspend, so a grant cannot outlive one unnoticed), plus source time and quality where available | Use half-open validity, with `now >= deadline` expired. Fail closed if freshness cannot be established. |
| Units and values | Typed by capability | FM Hz and gain steps are different types. Preserve Celsius, measured versus requested kind and source quality. Convert units once at the owner boundary. |

**Request namespace.** Each authenticated caller allocates logical request IDs across all of its controls, modalities and reconnects. A device sequence is only a physical event identifier. Two controls can both emit sequence 11. The caller must allocate distinct operation IDs and keep them stable on retries. **IDs increase.** A caller has one allocator and one ordered send path for all of its controls, and each new operation takes an ID above every ID it has submitted in that scope, refused ones included. The service keeps the highest ID it has seen per caller and scope; an ID at or below it that is not a retained record is refused as `STALE`, and that refusal is recorded like any other. Outcome lookup uses the original caller, profile, service epoch, provider session, target and operation ID. A caller restart must not permit reuse within a surviving scope.

The binary profile uses nonzero uint64 handles even where an outer API uses opaque strings. A converting adapter maintains a reversible, scope-bound mapping for the lifetime of in-flight and retained operations. Reject unknown or colliding aliases. Never truncate values through a QML or JavaScript number. Keep handles opaque in views and use decimal strings for 64-bit [ProtoJSON values](https://protobuf.dev/programming-guides/json/). The JSON illustrations in sibling documents are logical examples.

**Clocks.** Check deadlines at receipt, dequeue, dispatch and completion. An operation's deadline is the earlier of its send time plus the operation's budget and the expiry of the grant it runs under; the lease expiry alone is not a deadline, or an unanswered request would hold its slot for the life of the lease. On another host use an explicitly verified conversion including uncertainty and transit cost. Otherwise refuse time-sensitive work. A retry or queue hop cannot renew a deadline. Invalidate transient grants across suspend and recovery. A newly delivered old sample stays old.

**Fencing.** Check identity before changing the local mirror, timer state, leases or cache. A provider loss identifies the current service epoch and provider session independently of any request. A profile-scoped notification additionally names its profile and target. A timeout identifies the exact pending request and timer generation. Rearming a timer invalidates its prior generation. An old callback must not even advance a fake clock.

## 5. Snapshots and streams

Use one authoritative state stream per scoped resource. [Experience §12](../IVX-EXP/IVX_Experience_Orchestration_v0.2.md#12-public-logical-interfaces-and-consistency-contract) calls the public view `DomainSnapshot`. The provider may use another representation.

1. Establish a subscription cursor or buffer while reading. The producer captures value, validity, revision and last included event sequence atomically. Reject an old snapshot reply after a scope change or superseding refresh.
2. Replace the view only from a matching, sufficiently fresh snapshot. A valid unknown or unavailable snapshot clears the old displayed value. Never treat missing data as zero.
3. For a delta check scope, sequence, base revision, resulting revision and sample validity. Discard old generations and duplicates. Require `sequence = last + 1` and `baseRevision = current`. A conflicting duplicate, gap or invalid base suspends dependent work and triggers a new read.
4. An invalidation on the current scope takes precedence over queued data. On privacy revocation remove affected caches, cards, subscriptions and derived views before reporting cleanup. Suppress stale completions.
5. High-rate telemetry has a separate cursor from command-relevant state. Coalesce only replaceable **complete** snapshots for the same scope. Never merge deltas, input events, grants, revocations or terminal outcomes into a latest-value slot.

**Example.** A radio snapshot at sequence 70 and state revision 29 receives sequence 72 with base 30. Hold the controls and refetch. A fresh snapshot at sequence 72 replaces the view. A later sequence 71 is obsolete. A request previously closed as `UNCONFIRMED` stays closed even if the snapshot now reports its requested station.

## 6. Operations and evidence

```mermaid
stateDiagram-v2
  [*] --> Received
  Received --> Denied: no admission
  Received --> TimedOut: deadline already elapsed
  Received --> Admitted: authorized and recorded
  Admitted --> Canceled: suppression proved
  Admitted --> TimedOut: expired before dispatch
  Admitted --> Denied: failed final guard
  Admitted --> Dispatched: one provider attempt
  Dispatched --> Acknowledged: receipt only
  Dispatched --> Confirmed: matching effect
  Acknowledged --> Confirmed: matching effect
  Dispatched --> Rejected: proven no effect
  Acknowledged --> Rejected: proven no effect
  Dispatched --> Unconfirmed: uncertainty or expiry
  Acknowledged --> Unconfirmed: uncertainty or expiry
  Denied --> [*]
  TimedOut --> [*]
  Canceled --> [*]
  Rejected --> [*]
  Unconfirmed --> [*]
  Confirmed --> [*]
```

**Admission.** Authenticate and resolve authority before looking up a result. Key the request record by principal, profile session, service epoch, provider session, target and request ID. Compare the entire normalized operation, including target, parameters, preconditions and deadline. Same key and content returns the recorded phase to an eligible caller. Different content returns `CONFLICT` without altering the first record. **An ID is spent once its authorized caller submits it, whatever the answer** (authority is checked before any record is read, so a sender outside the scope can neither collide with the caller's IDs nor spend them)**:** a refused request is not corrected and sent again under its ID; the corrected request is a new operation with a new ID. A duplicate after a successful update must be recognized before rejecting its now-old expected revision.

**Active versus retained work.** A terminal transition releases the active slot and keeps the original request and outcome available for authorized lookup. Reject conflicting work while an effect is uncertain. Require a verified snapshot for the same scope with a fresh sample, a new cursor and a newer revision before resuming. Never restore the old confirmed frequency on uncertainty. Historical outcomes remain unchanged.

**Dispatch.** Serialize conflicting changes per resource. Check capability, target, catalogue, version, current state, permission, binding or confirmation, deadline and capacity. Reserve a result slot before admission. Recheck at the dispatch boundary. Record intent before a non-repeatable external effect. If a crash can leave dispatch uncertain, recover the record and reconcile the provider before accepting conflicting work. A volatile fake may reset its epoch and block on a new snapshot. Never redial, reapply a delta or repeat a capture request on reconnect.

**Outcome.** The service emits increasing outcome revisions. A terminal operation cannot reopen. An acknowledgement may be skipped. `CONFIRMED` requires a matching post-dispatch effect on the right target and generation, an evidence ID and an effect revision. Matching a value by coincidence is insufficient. A known refusal after dispatch is `REJECTED`. Loss, cancellation races or deadlines after possible dispatch yield `UNCONFIRMED` unless stronger evidence already established the outcome. A client-side deadline cannot prove that the server timed out before dispatch.

| Existing vocabulary | Common interpretation |
|---|---|
| AI `ActionOutcome`, EXP `DomainOutcome`, CON `OperationResult` | Views of the same owner record. Carry request and scope, phase, reason, outcome revision and applicable evidence. |
| VEH `ACCEPTED`, provider acknowledgement, L8 presentation `ACCEPTED` | Respectively `ADMITTED`, `ACKNOWLEDGED` and presentation eligibility. None proves an effect. |
| `UNAVAILABLE_READ_ONLY`, permission denied, stale plan, busy, malformed or unsupported | No dispatch. Use `DENIED` and an explicit reason. Preserve the domain-specific detail where authorized. A refusal is a terminal outcome like any other: it is sent to the caller on the outcome stream and retained for lookup. Refusals are retained in a bounded store of their own per caller, so a burst of refused requests cannot evict the record of an admitted one |
| Query result `NOT_FOUND` | No retained result visible to this caller. The fixture uses `PHASE_UNKNOWN` only with a failed query, never as success or retry permission. |

**Recovery.** Provide a scoped outcome lookup by request ID. Retain the identity and outcome through at least the request validity horizon and the negotiated reconciliation window. If storage is full, reject new work before dispatch. Eviction cannot make an old ID eligible for fresh execution. On an uncertain effect mark dependent current state unknown until independently refreshed. An authoritative snapshot may update the display without changing the historical outcome.

## 7. Dynamic control protocol

[HMI §7](../IVX-HMI/IVX_HMI_Architecture_v0.2.md#7-context-binding-manager-cbm), [Experience §7](../IVX-EXP/IVX_Experience_Orchestration_v0.2.md) and [Platform §4.1](../IVX-PLT/IVX_Platform_and_Deployment_v0.1.md#41-contextual-rotary-input) assign distinct duties. L8 resolves the binding. L7 applies it and emits a typed operation under the active decision. The peripheral service establishes which physical events belong to the displayed face. The domain service remains authoritative for effects.

| Step | Message and check | Result |
|---|---|---|
| 1 | L8 offers `BindingDescriptor` for right device session 5, experience epoch 18, revision 41, mode FM step. | L7 freezes affected input and requests feedback. The full descriptor includes the signifiers and constraints specified by EXP. |
| 2 | The host proves the face applied and the input queue cut through sequence 10. `FaceReceipt` matches the offered tuple and arrives in the same ordered stream as the turns of that device session. | L7 atomically installs the association and reports `BindingApplied` to L8. A write completion, old receipt or timeout cannot activate the binding. A receipt that names no cut is invalid; one whose cut lies before a turn already seen is stale. |
| 3 | `RawTurn` sequence 11 begins a gesture. A map foreground change proposes revision 42. | Latch 41 for the still-valid gesture and answer the offer `DEFERRED` at once, so that L8 can tell a deferred offer from a lost one. Sequence 12 still produces `TuneStep`. Reject immediately if the old authority disappears. |
| 4 | Gesture ends. Revision 42 enters application. Event 13 arrives during the transition. | Discard it. A matching receipt through 14 fences delayed frames up to and including 14. Do not assign them to the new function. |
| 5 | Fresh sequence 15 arrives under the synchronized map decision. | Only `ZoomStep` can reach the map camera. A duplicated 15 has no effect. A missing sequence suspends the binding until resynchronized. |

**Revocation overrides the gesture latch.** L7 verifies the current service epoch, provider session, target, catalogue, profile and permission revision before accepting a binding that L8 offers. When the authority changes, invalidate held, active, applying and deferred bindings together before the next event. Ignore old receipts, including those for a previously deferred switch. Re-enable input only through a fresh authorized decision and applied receipt. The service rechecks authority independently.

**Service admission after a switch.** The trusted binding owner fences the previous grant before enabling a replacement. The service must have the applied control, device session, L8 epoch, binding revision, capability, target, cut and expiry from trusted policy before dispatch. A caller repeating those values cannot install a grant. Delayed operations below the cut or under withdrawn bindings have no effect. The grant reaches the service on a typed route of its own from L8 (`ServiceGrant` when a binding is applied, `BindingWithdrawn` when it is replaced or revoked), never through the caller; profile v0.2 carries that route, and a composition without it fails its check with the service refusing every request. A distributed deployment must qualify delivery, loss and fencing independently.

**Who waits for what.** L7 runs the gesture's idle timer and reports `DEFERRED`. L8 owns the timeout for applying an offer and, after `DEFERRED`, a bound on how long a gesture may hold an offer; when either passes it withdraws the offer with `BindingWithdrawn`, and L7 drops it. A zoom step is fenced by the binding revision and the device session only; it does not carry the radio's service epoch, provider session or catalogue revision, which are no part of the map's authority.

**Successive relative operations.** L7 reads the current state from the synchronized radio subscription independently of the applied binding. A confirmed change from 29 to 30 requires the next new turn to use 30. A stale snapshot blocks progress until refreshed. Never edit or retry a previously dispatched delta with a new revision. L5 independently checks the expected state and serializes effects.

**One request in flight per caller and service.** L7 is one caller with one ordered send path (§4), and it keeps at most one relative step in flight to a service, whichever of its controls it came from. While one is in flight L7 does not send the turns that arrive: it sums them per control. When the terminal outcome comes (`CONFIRMED`, `UNCONFIRMED` or `DENIED`, not an acknowledgement) it sends the next control's sum as one request, with the first and last event sequence of the turns it covers and the expected revision read at that moment; controls with turns waiting are served in the order their first waiting turn arrived. So while the binding holds and the state is current, no turn is lost, and the person's own turning is never answered `BUSY`, on one dial or on two. Turns are still dropped on purpose: on a gap in the sequence, a detent out of range, an expired lease, a withdrawn or replaced binding, or a missing or stale mirror at send time. `BUSY` remains the answer to contention between callers (the dial against Nina, say); it is terminal, the turns it refuses are not replayed, and the person is shown that the step was not taken. Dropping the expected revision from relative steps instead would let a step apply to a state the person never saw.

The cut requires an ordered host boundary that accounts for buffered events. If the device cannot prove it, demonstrate an equivalent flush, quiescence and feedback procedure before enabling a new target. If neither mechanism is available, keep affected input disabled. On reconnect start with fresh identity, value and binding. On Nina loss revoke her temporary offers, cards and active leases. Re-evaluate the eligible native binding and repeat application. Native touch controls remain available during remapping.

For radio, the service resolves `radio.tuneStep` against the advertised plan and current revision. Preserve signed detents until the owner computes a checked target in integer Hz. A UI preview cannot commit it. An explicit preset recall or direct tune is a separate typed operation. The [native infotainment design](../IVX-INF/IVX_Native_Infotainment_Architecture_v0.1.md) defines provider evidence, including the distinction between tuned frequency, reception and playback. The bounded profile demonstrates the step path only.

## 8. Cross-repository contracts

Each row names the minimum message family to agree before implementing an adapter. Use the same context and outcomes for native, touch, rotary and authorized voice operations. Keep origin as audit context. No caller may elevate a service grant by invoking another modality.

| Owner and interfaces | Required payload and lifecycle | Failure rule |
|---|---|---|
| [EXP](../IVX-EXP/) ↔ [HMI](../IVX-HMI/) · `ActivityOffer`, `AttentionDecision`, `PresentationDecision`, `PresentationApplied` | Activity, source session, profile, epoch, decision revision, permitted surface, class and expiry. L7 acknowledges actual application. | Reject obsolete revisions. On L8 loss withdraw dependent grants and enter the agreed conservative native fallback. |
| [AI](../IVX-AI/) ↔ EXP/HMI · `PresentationRequest`, `InteractionResult`, `TaskLifecycle` | Closed schema, presentation ID, activity and owner session, stable option ID, rendering revision, modality, confirmation and lifetime. Keep L6 internals opaque. | Only the registered initiator submits. Selection is distinct from service admission. Busy preserves a still-valid choice. A changed scope requires a new presentation. An uncertain submission requires lookup before reuse. |
| L5 native owner ↔ clients · `CapabilityCatalog`, `DomainSnapshot`, `ActionRequest`, `ActionOutcome` | Named operation, typed arguments, scoped handle, expected revision, deadline and separate evidence. Navigation includes route revision, manoeuvre ID and expiry. | Invalidate stale search, playback, preset or route references. End optional remote guidance independently of local operation. |
| [AUD](../IVX-AUD/) ↔ registered clients · `RegisterStream`, `RequestFocus`, `RequestCapture`, renewal, release and revocation | Stream, trusted role, session, resource class, zone, opaque lease, policy revision, audio epoch and expiry. Confirm backend enforcement. | Never derive capture from focus, visibility or FSTTM floor. On ringing revoke active and pending conversational capture for Nina and the projected assistant. Call capture requires answer and verified backend release. After decline, missed call or hang-up each assistant needs fresh user activation and authorization. Passive wake follows separate policy. Preserve manual pause. |
| [CON](../IVX-CON/) ↔ L5 · `PeerSnapshot`, `ProfileEvent`, `CallRequest`, `MediaRequest`, `ProjectionOffer` | Peer, profile, grant revision, provider session, receiver generation, call or player and intent revision. One verified route for the logical operation. | Correlate HFP and projection before controlling a call. Block ambiguity. Ignore late PBAP/MAP data. Reconcile surviving HFP independently of USB loss. |
| [VEH](../IVX-VEH/) → scoped clients · `VehicleCatalog`, `VehicleState`, `VehicleContextProjection` | Logical signal, VSS version/path, actual versus target kind, value, units, quality, provenance, source and receive time, sequence, vehicle session and expiry. | Unknown speed never means parked. Expiry withdraws derived facts. `VehicleCapability` rejects live changes before dispatch. Simulation needs separate identity, endpoint and labels. |
| [PLT](../IVX-PLT/) ↔ lifecycle owners · health, hold, quiesce, activate, reconcile, release | Operation generation, package set, schema/data versions, assigned supervisor, journal phase and health evidence. | Stop admission and drain or mark uncertain work. Restore compatible software and data before enabling writes. Never persist active leases or buffered input. |

Follow [IVX-SEC §§5–6](../IVX-SEC/IVX_Security_and_Privacy_Architecture_v0.1.md#51-revocation-and-deletion-contract) for data and capture revocation. Atomically invalidate the permission revision before cleanup. Check it at publication, storage and egress. Separate cancellation intent, verified cutoff and already-transmitted data. Apply [IVX-VAL §8](../IVX-VAL/IVX_Integration_and_Validation_Strategy_v0.2.md#8-evidence-format-trace-retention-and-reports) to the exact candidate build and evidence tier. Host traces do not qualify production controls.

**Vehicle and Nina example.** The gateway feeds KUKSA. IVX-VEH reads the authorized actual value for a supported cabin signal, retains the evidence envelope and projects a bounded fact to the agent port. The [Nina Car manifest](https://github.com/nina-ai-dev/nina-car-plugin/blob/25c063635697bab85320c69df4eaa3a149546a49/plugin.yaml) exposes cabin readings and advice inputs. The [first-round delegation model](../../research/agl/models/nina/) separates an admitted intention from a recorded request and observed effect. A quieter-music suggestion can yield a distinct, authorized volume action at IVX-AUD. No sensor observation, inferred preference or Metis judgement grants execution permission. The existing study plugin has no actuation tool.

## 9. Delivery limits and observability

Every deployable binding must declare maximum encoded size, item count, queue capacity, timeout, freshness, retry budget, result retention and overload policy. Reject unsupported limits at negotiation. Keep large payloads on bounded, owner-managed data paths. Use cancellable pages with a pinned snapshot cursor for large catalogues. Never silently truncate a command, unit, identifier or list.

| Traffic | Overload and recovery |
|---|---|
| Requests and outcomes | Reserve admission and result capacity together. Report busy before side effects. On a missing outcome use scoped lookup and snapshot reconciliation. |
| Input and ordered deltas | No silent overwrite. On loss stop relative input or invalidate the affected mirror and resynchronize. |
| Complete telemetry | A later valid replacement may supersede an earlier one for the same key. Never conflate independent devices or targets. |
| Revocation, expiry and lifecycle | Reserve processing capacity independent of telemetry. On loss of the authority channel fail closed, withdraw affected grants and require a fresh session. |

The [reference profile](../../architecture/interfaces/v0.2/) caps encoded control payloads at 4,096 bytes, models one in-flight radio operation per caller with later turns summed per control, and retains four refusals per caller. These are host constraints. Determine actual queue depths, latency budgets and scheduling by measuring burst traffic and overload on Pi 4 and Q6A. No hard real-time claim follows.

[IVX-SEC](../IVX-SEC/) owns trust provisioning, delegation proofs, personal data and retention. Bind each IPC endpoint to a verified principal and narrowly scoped grants before enabling privileged operations. Reject untrusted surfaces or missing peer evidence. Never pass a generic execution tool to a WebView. Log interface revision, opaque scoped correlation, phase, cause, queue and elapsed times, dropped sequences and recovery count. Exclude credentials, grant tokens, message bodies, raw speech, locations and contact data. Keep simulation evidence visibly separate.

## 10. Acceptance and implementation handoff

The [host profile](../../architecture/interfaces/v0.2/) checks selected rules: one named regression test per ruling, each shown to fail when the ruling is reverted, and the defects shown on v0.1. It is a host oracle; it says nothing about Theia's delivery order, a socket or a board. Product tests remain planned. Follow the [validation register](../../validation/) for reproducible evidence by build, profile and target.

| Case | Requirement and stimulus | Pass condition |
|---|---|---|
| API-T01 | API-01 · swap a tuning port with a zoom port or add a new route | Generation fails or the reviewed connection inventory differs. |
| API-T02 | API-02, 08 · change a tag, type, enum or minor requirement | Undeclared change fails review. Incompatible majors execute zero commands. Known compatible readers preserve meaning. |
| API-T03 | API-02, 03 · duplicate provider claim, forged role, revoked grant or old callback | Zero unauthorized dispatches, private rows or mutations to the live generation. |
| API-T04 | API-04 · attach during an update, skip a sequence, inject a bad base then a fresh snapshot | One consistent mirror. No dependent command during the gap. |
| API-T05 | API-05, 06 · duplicate a command, conflict on its ID, reorder receipt and evidence, then expire | At most one dispatch. A receipt never confirms. A late state refresh cannot reopen the terminal outcome. |
| API-T06 | API-07 · IMP S01, missing face receipt, stale receipt, delayed input or device reconnect | Zero wrong-target operations. Only events beyond a proven new cut can zoom. |
| API-T07 | API-03, 07 · IMP S02 and S07, Nina loss or profile switch | Zero old grants or accepted stale choices. Valid native interaction recovers with a fresh binding. Reject delayed 41 and confirm one native effect under 43. |
| API-T08 | API-05, 06 · IMP S03–05, dual ring, manual pause, interrupted volume change | One call, zero call capture before answer and release, zero overlap, no automatic assistant reactivation, media resume or false confirmation. |
| API-T09 | API-02, 08 · IMP S06, expire a cabin observation then request a live adjustment | Withdraw the reading and report explicit denial with zero live writes. |
| API-T10 | API-03, 08 · overflow a queue, drop an outcome, interrupt activation under IMP S08 | Detect loss, reconcile without replay, recover compatible contracts and data, one restart owner. |

| Work package | Owner and deliverable |
|---|---|
| API-WP01 | `ivx-docs` owns approved semantics, Artheia review fixtures, compatibility baseline and positive and negative traces. Record changing owners and migration implications on every contract PR. |
| API-WP02 | `ivx` pins producer, consumer, generator and descriptor revisions. Run the same traces against fake, in-process and candidate IPC bindings. Fail promotion on an unresolved version or missing evidence. |
| API-WP03 | `ivx-experience` and `ivx-hmi` implement the reducer, acknowledgement barrier and typed client. `ivx-platform` proves device ordering. `ivx-infotainment` supplies the authoritative radio adapter. |
| API-WP04 | Domain owners add their own typed ports, codecs, grants, fixtures and overload tests. IVX-SEC reviews the peer and delegation model before enabling protected routes. |

## 11. Decision and revision register

| Contract decision | Implementation gate |
|---|---|
| API-ADR-001 · Typed Artheia connections for internal control and existing protocols at adapters | Confirm the owner and measured need for each process crossing. No new system-wide bus is selected. |
| API-ADR-002 · Scoped discovery and snapshot-first synchronization | Demonstrate concurrent subscribe, provider replacement and authorization withdrawal. |
| API-ADR-003 · One operation record with independent observation history | Verify durable recovery for non-repeatable effects and a bounded result lookup window. |
| API-ADR-004 · Ordered, acknowledged handoff for dynamic input | Prove firmware or host barrier semantics on actual peripherals. |
| API-ADR-005 · Generated descriptor and route review before integration | Qualify both codec directions, endpoint identities and payload limits on each selected image. |

| Revision | Date | Change |
|---|---|---|
| 0.1 | 20 December 2026 | Reviewed protocol and executable native control profile with scoped IDs, revocation, snapshot recovery and bounded outcome retention. |
| 0.1, amended | 22 December 2026 | Rulings D1 to D10 from composing the traces, as applied in profile v0.2: refusals are recorded outcomes; an ID is spent once submitted; IDs increase per caller; the service's grant comes from L8 on its own route; one request in flight per caller and service with later turns summed per control; the face receipt travels in the turn stream; a deferred offer is reported and bounded; one name for the binding descriptor; `CLOCK_BOOTTIME` and a deadline from the operation's budget; zoom fenced by binding and device session only. |
