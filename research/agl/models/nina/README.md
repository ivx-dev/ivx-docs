# From a VSS signal to Nina, and from a request to an observed result

[Layer ownership](../README.md) · [Vehicle boundary](../vehicle.md) · [Artheia composition](../perotheia/component.art) · [Binding under review](binding.yaml)

**Make each translation small.** A signal acquires a name and unit, then evidence about its validity, then a subject and a meaning. The reverse path starts with an intention and progressively narrows it to one permitted operation on one resource. Keep the observations that explain the decision separate from the permission to act.

This study reuses the [Nina architecture](https://github.com/nina-ai-dev/nina-narratives/blob/5a4359147f7c34b58da06edc82b77356c3139dd1/docs/ARCHITECTURE.md). It adds no vehicle ontology, bus decoder or alternative agent runtime. The two examples are independent. Cabin temperature illustrates sensing. Local music illustrates delegation without opening a vehicle write path.

```mermaid
flowchart TB
  K["KUKSA · VSS observed value"] --> V["VehicleObserver"]
  V -->|AmbientSample| P["VehiclePlugin"]
  P -->|CabinReading| W["SemanticWorld"]
  U["NinaClient"] -->|QuieterRequest| W
  W -->|QuieterFrame| D["MetisDirector"]
  D -->|Withheld| W
  D -->|AdmittedQuieter| J["CommandJournal · same stream"]
  J -->|RecordedLowerMusic| M["MusicBinding"]
  M -->|LowerMusic| A["AudioAuthority"]
  A -->|AudioReceipt| W
  A -->|MusicObservation| W
  W -->|QuieterOutcome| U
```

Artheia specifies which messages may cross each boundary. The nodes above represent roles in the [review model](../perotheia/package.art). Nina already owns the semantic world, its stream and the director. The two audio return messages enter the world adapter directly. Copying them into another pair of identical messages would add no information.

## Observation path

Follow one illustrative sample through the stack. The [catalog](../vehicle.md#model-inputs-verified-in-the-pi-image) establishes the signal definition. Availability on the live gateway remains unverified.

| Owner | Representation after this step | Responsibility and reuse |
| --- | --- | --- |
| Existing FlexRay gateway | A decoded cabin measurement published to KUKSA | Reuse the existing acquisition and conversion. No frame identifiers enter IVX. |
| KUKSA and COVESA VSS | `Vehicle.Cabin.HVAC.AmbientAirTemperature`, `FIELD_VALUE`, float, 26.5 °C | Subscribe to one allowed value. A driver setpoint is a different quantity even when the unit and number match. |
| IVX VehicleObserver | `AmbientSample` with 26.5 °C, source, session 7, sequence 42, receive time and quality | Check schema, permission, source age and ordering once. Keep the source timestamp and binding details at this boundary. |
| Vehicle plugin port | `CabinReading` retains those fields and adds `vehicle_ref` from trusted discovery. The port names the sensor `cabin_air_c`. | Resolve identity once per source session. A change of vehicle starts a new session. No weather or comfort judgement here. |
| Nina semantic world | A reading event with event time and identity, folded to the latest valid value per vehicle and sensor | Append once to the incarnation’s ordered stream. At settle, project only known, current evidence to allowed consumers. |
| Nina vocabulary | `reads_as(cabin_air_c, temperature, here)` | Reuse the existing numeric quality. A statement that the person feels hot is separate evidence. Neither input authorizes HVAC. |

**Two contracts meet at the plugin.** The [world contract](https://github.com/nina-ai-dev/nina-narratives/blob/5a4359147f7c34b58da06edc82b77356c3139dd1/interfaces/README.md) describes events, expiry, allowed consumers and receipts. The [domain port](https://github.com/nina-ai-dev/nina-narratives/blob/5a4359147f7c34b58da06edc82b77356c3139dd1/ontology/PORTING.md) says what a reading means. [port.llp](port.llp) and its generated [rows](port.rows) exercise that vocabulary only. [binding.yaml](binding.yaml) is a review table used by the checker, outside Nina’s configuration.

**Scope is still open.** Nina’s current [provider table](https://github.com/nina-ai-dev/nina-narratives/blob/5a4359147f7c34b58da06edc82b77356c3139dd1/ontology/provides.yaml) routes `temperature, here` through a home thermometer. The example requires a vehicle-scoped subject and isolated world context. Until a suitable carrier and consumer are agreed, stop at the typed reading. Never inject a cabin sample into the home thermometer. Likewise, keep speed in its native context until a consumer has a defined meaning for it.

**Loss of evidence.** Ignore a repeated sequence 42. On a logged expiry tick, permission loss or disconnect, withdraw the current reading. An undiscovered key supplies no fact. A known sensor can be explicitly unavailable. Neither implies zero degrees. Reject late events from session 7 after reconnect. Replay rebuilds evidence from recorded events and times without issuing commands.

## Delegation path

For “make the music quieter”, reuse the existing [music port](https://github.com/nina-ai-dev/nina-narratives/blob/5a4359147f7c34b58da06edc82b77356c3139dd1/devices/music/port.llp). It maps `QUIETER` to the deed `lower` on a music player. The [Nina loop](https://github.com/nina-ai-dev/nina-narratives/blob/5a4359147f7c34b58da06edc82b77356c3139dd1/ontology/LOOP.md) distinguishes a direct request from a report or wish. “It’s noisy” supplies context and leaves the choice of remedy open.

| Step | Illustrative trace | Rule at this boundary |
| --- | --- | --- |
| Understand | Request 17 names an authenticated person and a discovered player in session 3, with an expiry. | Resolve the intended player or ask. The request carries no service permission. |
| Settle | At world revision 80, the player is at 40%, audio revision 9. | The frame references the settled world and carries only the relevant audio state. Cabin evidence is independent. |
| Judge | Metis may withhold, ask or admit this particular request. | Only fresh, valid audio state can enter an admission. A question returns to the person. An answer must resolve the same unexpired request with current evidence. Missing judgement, refusal and timeout produce zero calls. |
| Record | Consume request 17 and its admission once. Append command 31 with the observed 40% and its revision to the same stream before calling the adapter. | If recording fails, stop. A replay, duplicated ticket or recovered pending entry cannot cause another call. |
| Bind | The music binding maps the admitted relative change to a proposed absolute player level, for example 30%. | Use the player’s volume convention exactly once. Preserve identity, deadline, command ID and expected revision. Leave call, guidance and warning channels alone. |
| Apply | AudioAuthority compares session 3 and revision 9 with current state. | Recheck permission, focus and bounds. Reject stale or non-decreasing targets. A manual change wins. Native controls remain usable without Nina. |
| Reconcile | An accepted receipt for command 31 identifies effect revision 10. An independent player observation reports 30% at revision 10. | Confirm only when the player, session, command association, revision and fresh lower value agree. Receipt and observation may arrive in either order. |

A receipt without an effect revision, an unrelated knob change or a matching value alone leaves the effect unconfirmed. On expiry record the missing evidence and return an unconfirmed outcome. A late observation can refresh state without retrying the command.

**Two integration gaps matter.** The existing [music backend](https://github.com/nina-ai-dev/nina-live/blob/ce17c0e62b8e737acfad473794f409fa8d86ec92/music/backend.go) accepts a normalized player volume and returns an error status. [Host.Step](https://github.com/nina-ai-dev/nina-live/blob/ce17c0e62b8e737acfad473794f409fa8d86ec92/music/music.go) already computes a step. Reuse that responsibility once, with a binding to confirmed state and an agreed player scale. A saved preference cannot confirm backend gain. The backend still needs a way to associate a command with an observed revision. Also, [Nina’s plugin deed path](https://github.com/nina-ai-dev/nina-live/blob/ce17c0e62b8e737acfad473794f409fa8d86ec92/core/deed.go) can return without a refusal when its gate or world is absent. IVX requires a positive, correlated admission. Disable the operation when that evidence is unavailable.

## What the model checks

[delegation.llp](delegation.llp) is a finite Metis example of resource use. It takes the director’s admission and the service’s causal association as **inputs**. A pending request and its matching admission are consumed together. The current state is read with `$current(T)` and remains available. A later feedback step requires both acceptance and a matching observation. The standalone linter flags the two terminal facts as unconsumed. They are the test outputs queried by the checker. The example defines no consent policy.

Run the [Artheia checks](../perotheia/README.md#static-verification) first. In that same shell, set `NARRATIVES` to the [published source](https://github.com/nina-ai-dev/nina-narratives/tree/5a4359147f7c34b58da06edc82b77356c3139dd1), `METISC` to the absolute path of the compiler pinned by [its workflow](https://github.com/nina-ai-dev/nina-narratives/blob/5a4359147f7c34b58da06edc82b77356c3139dd1/.github/workflows/catalog.yml) and `VSS` to the extracted AGL catalog. Use Python 3 with PyYAML and protobuf.

```sh
export METISC
python3 -B ../nina/check_bridge.py "$NARRATIVES" "$VSS" "$out/graph.json" "$out/model.pb"
```

The [checker](check_bridge.py) joins the VSS definition, generated message descriptors, typed routes and Nina’s port reader. It checks both ports against their sources and runs nine finite cases covering missing or mismatched evidence, duplicate admission, acknowledgement alone and correlated confirmation. These checks cover model consistency. They leave discovery, stream ordering, freshness limits, runtime enforcement and hardware behavior for integration review.
