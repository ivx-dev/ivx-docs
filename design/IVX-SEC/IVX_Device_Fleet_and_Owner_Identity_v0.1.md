# IVX — Device, Fleet and Owner Identity

| Document control | Value |
|---|---|
| Identifier | **IVX-SEC-002** |
| Version | **0.1 — 26 December 2026** |
| Status | Proposed model · the owner's decisions of section 11 are open · states what must hold, not what is built |
| Parent | [IVX-SEC-001 v0.1](IVX_Security_and_Privacy_Architecture_v0.1.md) |
| Rules it stands on | [Perotheia security model](https://github.com/perotheia/theia/wiki/Security-Model), cited below by rule number (A, Z, I, P, N, U, B, H) |
| Targets | Q6A product prototype, Raspberry Pi 4 development, the emulator's guest |

## 1. What this document is for

IVX-SEC-001 covers the inside of the system: which caller may ask what of which service, the microphone, the web
views, personal data. It says nothing about how a unit gets its identity, which keys a fleet has, which network
may carry what, and who the owner of a car is to the system. This document covers those.

IVX runs on Perotheia. The rules for keys, the security zone, provisioning, network zones, updates and people's
access are Perotheia's and are **not repeated here**. This document says what IVX chooses where Perotheia leaves
a choice, what IVX adds (the owner, the plugins' vehicle rights, the product's secrets), and how each
provisioning case runs. IVX adds rules; it removes none.

Where this document and IVX-SEC-001 differ, section 10 says which holds and by whose decision.

## 2. The fleets and the stations of IVX

| | development fleet | production fleet |
|---|---|---|
| members | the emulator's guests, the bench boards, the development Pi | vehicles that leave the builder's hands |
| root, issuers, release key | its own, on the development machines | its own; root and release key offline (A2) |
| conveniences | shell for developers, debugging calls | none (H5, section 10 of the Perotheia model) |

- **F1.** The two fleets share no key (A1). An image or a bundle signed for development is refused by a
  production unit, and the other way round. There is no production fleet before the first vehicle is built; no
  development unit is ever "promoted", it is flashed and enrolled anew (P5).
- **F2.** Three stations exist per fleet, and they may be one machine only in the development fleet: the
  **provisioning station** (makes a unit a member), the **release station** (signs images and bundles), the
  **ground station** with the update server (decides which unit gets which release).
- **F3.** An image carries no secret (Z6): no key, no token, no account's sign-in, no Wi-Fi passphrase. Whatever
  a unit needs of that kind reaches that one unit at enrolment or at the owner's binding.

## 3. The security zone on the IVX targets

| target | the zone | what it keeps from someone who holds the board |
|---|---|---|
| the emulator's guest, Raspberry Pi 4 | emulated: the directory `/security-zone` | nothing (Z7); the unit is revoked instead |
| Q6A prototype | emulated until the board's hardware is proven: its secure boot ownership, key generation inside the secure world, attestation and the OpenSSL path to it | as above, until then |

The platform's slots are Perotheia's (`device`, `update`, `host`, `vpn`). IVX adds product slots:

| slot | holds | made | may use it |
|---|---|---|---|
| `vehicle-token` | the car's own key that signs the plugins' vehicle tokens (section 7) | at enrolment, on the car | the key service, for the update module only |
| `owner-google` | the owner's Google authorization (section 5) | at the owner's binding | Nina's core |
| `owner-model` | the credential for Nina's model, where the car has one of its own | at the owner's binding | Nina's core |
| `owner-services` | other sign-ins the owner adds for a plugin | when the owner adds them | the one program that the plugin's manifest names |

- **S1.** `vehicle-token` is a key slot: it signs, and nobody reads it. The `owner-…` slots are secret slots:
  exactly one operating system user may read each, and nothing else may.
- **S2.** Every `owner-…` slot is erased when the owner changes and at a reset to factory state (Z5, section 5).
  The platform's slots and `vehicle-token` stay.
- **S3.** No file with a key or a sign-in lies outside the zone. The places that hold one today become links
  into the zone or go.

## 4. Identities in IVX

| identity | in IVX it is | proven by | ends by |
|---|---|---|---|
| unit | the unit id the provisioning station records | the `device` key | retiring the unit |
| vehicle | the vehicle id in the fleet's register; a VIN where there is one | nothing: it is a name (I1) | the register |
| the unit towards the fleet | the board certificate, role `rig` | the `device` key | the register (I3) |
| update client | the unit id with the `update` key, authorized before the first contact | the `update` key | the register |
| release | the IVX release key's signature on an image or a bundle | the keys in `trust/release/` | the floor (U4) |
| services on the unit | operating system users (section 7) | the kernel | an update |
| a plugin towards the vehicle | its vehicle token, with the scopes of its manifest | the car's `vehicle-token` key | the update that removes the plugin |
| operator, service technician | people's certificates of the operations issuer | a key on the person's machine | running out (I4) |
| shell | a certificate of the shell key for one person and one unit, issued at the release station (H5) | a key on the person's machine | running out, after hours |
| **owner** | **one Google account, bound to the car's one profile** | Google's sign-in, done by the person | unbinding, a new owner, a reset, or the owner's revocation at Google |

Two identities never stand in for each other. The board certificate proves the car to the fleet and opens
nothing personal. The owner's Google authorization opens the owner's own data and nothing of the platform, the
fleet or the vehicle's functions.

## 5. The owner: a Google account bound to the car

The car has one profile. Its owner is a person, and to the system that person is a Google account. "The driver",
wherever a document means a person and not a seat, is this owner.

- **O1.** A car has one owner at a time. The owner's id is the account's stable id from Google, not the e-mail
  address. The address may be shown on the screen; it is not used as an id and is written to no log.
- **O2.** **Binding** is done in the car, on its screen, while it is parked, at Google's own sign-in page. The
  car never receives the password, and nobody but the person signs in or consents. What the car receives is an
  authorization for the scopes the installed features need and no wider.
- **O3.** The authorization lives in the slot `owner-google`. The short-lived access tokens made from it live in
  memory only. Neither appears in a log, a trace, a card, the configuration store, an update, a backup or
  anything the fleet receives.
- **O4.** The fleet does not know the owner. The register of section 2 holds units and vehicles; which account
  owns which car is known to the car alone.
- **O5.** **A new owner** is never added beside the old one. Unbinding erases first: the `owner-…` slots, Nina's
  memory, the profile's named sets, the kept content of conversations and tool calls. Only then can another
  account be bound. A reset to factory state does the same. The unit's identity and its software stay (P10).
- **O6.** The owner can end the binding from outside the car: revoking the car at their Google account ends its
  access at once. This is the answer when a car or a board is stolen, and it needs nothing from the fleet.
- **O7.** **Everyone in the cabin has authority**, by the product owner's decision: a voice or a touch is not
  asked who it is. What the binding opens is therefore open to whoever sits in the car. This is accepted, not
  overlooked; O5 and O6 bound it, and nothing reaches the car's personal functions from outside the cabin
  (section 6).
- **O8.** Seats give roles for the cabin's behaviour (driver's seat, front passenger, rear seats). A seat is
  never taken for a person, and no role is a credential.
- **O9.** The cloud that serves Nina's model is, by the product owner's decision, inside the car's own boundary:
  private to the car's user and protected. The link to it crosses the public network inside TLS to named hosts
  and is treated as an internal link.

## 6. Network zones on the unit

Perotheia's five zones (section 7 there) with what IVX runs:

| service | zone it serves | proof asked of the caller |
|---|---|---|
| vehicle data (the KUKSA Databroker) | board | TLS and a vehicle token |
| music daemon, audio graph | board | the operating system user |
| Nina's core and her panel | board (a Unix socket) | the socket's group |
| the System UI and the plugins' views | board | the operating system user |
| com (7700, 7710, 7711) | fleet, cable | a certificate of the fleet and the role of the call (N3) |
| diagnostics (13400) | cable, vehicle | role `service` for anything that changes (N6, H4) |
| shell | cable, fleet | a shell certificate for this unit (H5); absent otherwise |
| the provisioning hook | cable, in manufacturing only | the provisioning station (P2) |

- **N-1.** Nothing listens on the public zone (Wi-Fi, mobile data). A service that binds to every interface is a
  fault even when the firewall would stop it: both must hold.
- **N-2.** Leaving on the public zone: the VPN's own traffic, time, Google's services for the owner's account,
  Nina's model, and what a plugin's manifest names. Everything to the fleet goes through the VPN (N2).
- **N-3.** What the fleet receives from a unit is health, versions and refusals (B5). It receives no content of a
  conversation, no tool's request or answer, no place and no account.

## 7. Processes and the plugins' vehicle rights

| user | runs |
|---|---|
| root | the update client, the bundle module, the firewall's apply step |
| the platform's user | Theia's supervisor and the platform services |
| the key service's user | the key service |
| Nina's user | Nina's core |
| the System UI's user | the System UI and the panel |
| the audio user | the audio service |
| the plugins' user | every plugin's programs; never the platform's user |

- **V1.** A plugin has the vehicle rights that the scope file in its own manifest names, and no other. The scope
  file comes inside a bundle that the release station signed (U1), so a right is granted by a release, not on
  the car.
- **V2.** The token that carries those rights is made on the car when the bundle is installed, signed with the
  car's `vehicle-token` key through the key service. A token is valid on one car only (Z6), and no image carries
  a token-signing key.
- **V3.** Two plugins never own the same vehicle signal for writing; the update refuses a bundle that would
  make it so.
- **V4.** A plugin may write a comfort signal that its scope names (section 10). No token gives a right over what
  moves or stops the vehicle; the vehicle's own gateway refuses that whatever a token says.
- **V5.** The packages of a car are fixed by its releases, by the product owner's decision: nothing is installed
  or removed from inside the car. Every plugin, the personality included, arrives by the one road of section 8.
  There are therefore no publishers' keys on a car, only the release keys.

## 8. Updates in IVX

A whole image and a bundle of packages are both releases: signed at the release station with the IVX release
key, checked on the car by Perotheia's five conditions (section 8 there), installed by the update client. The
bundle's own list with its checksums says that the bundle is whole; it does not say who made it, and the
signature does.

- **R1.** One road (U3). In a production unit a package is installed by a signed bundle or not at all.
- **R2.** Every image and every bundle carries a security version; the car keeps its floor in the zone (U4).
- **R3.** The bundle module runs as root and is trusted for that reason (U5). On a production unit it installs
  only what the update client verified.
- **R4.** An update does not carry, read or change an `owner-…` slot. A way back after a failed update restores
  the plugins' state and Nina's state together, so that neither is left ahead of the other.

## 9. The provisioning cases

Each case names who holds which private key before and after. "The station" is the provisioning station.

**Case 1: an emulator's guest** (development fleet). The station makes the unit's keys (P6), writes them to the
guest's medium, records the public halves, enters the unit in the register and authorizes its update client.
The guest's first start moves the keys into `/security-zone`, makes its `host` and `vehicle-token` keys there
and erases the medium's copy. After: the keys are in the guest only. A guest that is thrown away is retired
(P11).

**Case 2: a board flashed by a card** (the Pi). The same as case 1, and P6 holds in full: the card is a secret
from the moment it is written until the board has started once; the station destroys its copies when it writes
the card and cannot make the same unit again. A card that is lost before the first start means: revoke the
unit, make a new one.

**Case 3: a board on the provisioning cable** (the way for every board that can be reached; the only way in
production). The board starts in `manufacturing`, makes all its keys itself (Z2) and sends the public halves and
its certificate request over the cable. The station checks it against the production list, has the device
issuer sign, records, enters the unit in the register, authorizes its update client and hands it a VPN key for
one use (P4). After: no private key of the board has ever been outside it.

**Case 4: release to production.** After the end-of-line test the station closes the unit: the station's shell
key and the provisioning hook go, debugging is off, `id/lifecycle` becomes `production`, and the check of P5
passes or the unit stays in manufacturing. The image's own gate (no open login, no development credential, no
port on every interface) is part of that check.

**Case 5: vehicle assembly.** The unit is entered under its vehicle id, and what it runs is recorded as built
(P7). An IVX vehicle with more boards than one gets its bus key here.

**Case 6: first contact in the field.** The unit joins the VPN, reports to the update server and is served
without anyone accepting it by hand (P8).

**Case 7: the first owner.** In the parked car the person binds their Google account (O2). The car makes
nothing known to the fleet (O4).

**Case 8: an update.** Section 8. The owner's slots are not touched (R4).

**Case 9: service.** A technician with a `service` certificate works by diagnostics on the cable (H3, H4). A
shell is the exception of H5: one person, one unit, hours, recorded.

**Case 10: a board is replaced.** The new board is enrolled as a new unit (case 3) and entered under the
vehicle; the old unit is revoked in the same step (P9). The owner binds again on the new board; nothing of the
old board's zone is copied.

**Case 11: the car changes hands.** O5: erase, then the new owner binds. The fleet is not involved.

**Case 12: the car is retired or a board is scrapped.** P11, and O5's erasure before the board leaves.

## 10. Where IVX-SEC-001 is replaced

| IVX-SEC-001 v0.1 | holds now | by |
|---|---|---|
| live vehicle writes are forbidden, comfort included (SEC-P06) | a plugin may write the comfort signals its signed scope names; nothing that moves or stops the vehicle (V4) | the product owner's decisions on the cabin and climate plugins, to be confirmed as decision 6 |
| authorization per occupant profile (SEC-P01, SEC-P03, 4.1) | one profile, one owner, everyone in the cabin has authority (O7) | the product owner, 24 December 2026 |
| login and multi-occupant policies are open (4) | one owner account; no login per drive; seats are roles (O1, O8) | this document |
| driver identity cannot be inferred from the seat or the phone (4) | unchanged, and stated as O8 | - |
| release signing and key storage are defined after board evidence (review gate 4) | the keys and who holds them are defined here and in Perotheia's model for every board; the board's hardware decides only how strong its zone is (section 3) | this document |
| data that goes to Nina's cloud model | the model's cloud is inside the car's boundary (O9) | the product owner, 25 December 2026 |

Everything else of IVX-SEC-001 stands, and its tests SEC-T01 to T28 stay as they are.

## 11. Decisions that are the product owner's

1. The directory's name and place: `/security-zone`, on its own partition where the board has partitions.
2. Where the production fleet's root and release key will live, and who approves a release (A2, U2).
3. The board certificate for the unit's life with the register deciding (I3), as Perotheia's model proposes, or a
   short certificate that the unit renews by itself.
4. Whether the fleet may ever know the owner (O4). Features that reach the car from the owner's phone would need
   it; nothing today does.
5. Nina's model: a credential per car that the fleet's own gateway gives a unit against its board certificate,
   or a credential the owner brings at binding. In both, none is in an image (F3).
6. Vehicle writes: confirm V4 as the rule that replaces SEC-P06.
7. A guest switch (the owner hides what the binding opens while someone else uses the car): wanted, or not now.
8. The Q6A's hardware zone: the investigation of the board's secure boot and key storage, and who does it.
