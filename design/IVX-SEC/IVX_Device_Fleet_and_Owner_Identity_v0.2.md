# IVX — Device, Fleet and Owner Identity

| Document control | Value |
|---|---|
| Identifier | **IVX-SEC-002** |
| Version | **0.2 — 26 December 2026** |
| Status | Model with the product owner's decisions of 26 December 2026 (section 11) · states what must hold, not what is built |
| Parent | [IVX-SEC-001 v0.2](IVX_Security_and_Privacy_Architecture_v0.2.md) |
| Rules it stands on | [Perotheia security model v0.2](https://github.com/perotheia/theia/wiki/Security-Model), cited below by rule number (A, Z, I, P, N, U, B, H) |
| Targets | Raspberry Pi 4 and the emulator's guest (development), Q6A (development prototype), the production hardware when it is named |

## 1. What this document is for

IVX-SEC-001 covers the inside of the system: which caller may ask what of which service, the microphone, the web
views, personal data. It says nothing about how a unit gets its identity, which keys a fleet has, which network
may carry what, and who the owner of a car is to the system. This document covers those.

IVX runs on Perotheia. The rules for the fleet's keys and the security vault, the security zone and its engine,
provisioning, network zones, updates and people's access are Perotheia's and are **not repeated here**. This
document says what IVX chooses where Perotheia leaves a choice, what IVX adds (the vehicle's account, the
plugins' vehicle rights, the product's secrets), and how each provisioning case runs. IVX adds rules; it removes
none.

IVX-SEC-001 v0.2 was revised together with this document; section 10 lists what changed in it and by whose decision.

## 2. Fleets and stations

The ground station groups units into fleets. Each fleet has its own keys, kept in the ground station's security
vault, `/security-vault` (A1, A2), with its spare in `/security-vault-spare` (A7). A fleet's vault is kept by
the **fleet owner**: a rental company for its cars, or the representative who maintains a person's own car (A9).

| | development fleet | production fleet |
|---|---|---|
| members | the emulator's guests, the development boards | vehicles that leave the builder's hands |
| the security zone | emulated | hardware (Z9) |
| conveniences | a shell for developers, debugging calls | none (H5, H7) |

- **F1.** The fleets share no key. An image or a bundle signed for one is refused by a unit of another. No
  development unit is ever "promoted": it is flashed and enrolled anew (P5).
- **F2.** A release is signed in the vault, for a person who holds the role `release` and signs for it with their
  own key (A4). The ground station's services decide which unit gets which release; they cannot sign one.
- **F3.** An image carries no secret (Z6): no key, no token, no account's sign-in, no Wi-Fi passphrase. Whatever
  a unit needs of that kind reaches that one unit at enrolment or when its account is enrolled. An image is
  built for one fleet, whose public keys it carries (P3).
- **F4.** **The test account's workaround.** So that nobody signs in on every guest again and again, the build
  of a development fleet's image may copy the sign-in of a test account into it. This is a workaround and is
  bounded as one: a development fleet only, a test account only and never a person's own, and such an image is
  itself a secret of the machine that built it. It ends when enrolment can hand the test account's sign-in to
  each unit instead (case 1); no production image ever carries one.

## 3. The security zone and its engine on the IVX targets

Every IVX program reaches keys through the security engine (section 4 of Perotheia's model): PKCS#11 for keys
and operations, the platform trust interface for identity, lifecycle and the floor. No IVX program reads a key
file, and none knows which backend serves it.

| target | backend | promise |
|---|---|---|
| the emulator's guest, Raspberry Pi 4, the Q6A prototype | emulated: a software token (SoftHSM2) under `/security-zone`, files for lifecycle and counters; a software TPM when attestation and the counters are tested for real | the whole workflow is real and testable; a key does not resist someone who holds the board (Z7) |
| the production hardware | its secure zone and secure engine, provided and guaranteed by the hardware team | keys that cannot be taken, a floor that cannot go back, a verified start |

The Q6A is not the production target. IVX asks nothing of its hardware security and investigates none of it; the
production hardware arrives with its zone and engine, and IVX's software moves to it by changing the engine's
backend (section 4.3 there).

The platform's keys are Perotheia's (`device`, `update`, `host`, `vpn`). IVX adds:

| key or secret | what it is | made | may leave | the one principal that may use it |
|---|---|---|---|---|
| `ivx.vehicle.token-sign` | the car's own key that signs the plugins' vehicle tokens (section 7) | in the zone, at enrolment | never | the bundle module, to sign |
| `ivx.account.google` | the authorization of the vehicle's Google account (section 5) | when the account is enrolled | read by its principal only | Nina's core |
| `ivx.account.services` | further sign-ins of that account that a plugin needs | when they are added | read by its principal only | the one program the plugin's manifest names |
| `ivx.nina.model` | the unit's credential for Nina's model (O10) | given by the fleet's gateway to this unit | read by its principal only | Nina's core |

- **S1.** The `ivx.account.…` secrets are destroyed when the account is removed and at a reset to factory state
  (Z5). The platform's keys and `ivx.vehicle.token-sign` stay.
- **S2.** No file with a key or a sign-in lies outside the zone. The places that hold one today go.
- **S3.** The register records that a unit's zone is emulated (Z9). No emulated unit is ever in a production
  fleet.

## 4. Identities in IVX

| identity | in IVX it is | proven by | ends by |
|---|---|---|---|
| unit | the unit id from the engine, recorded at enrolment | the `device` key | retiring the unit |
| vehicle | the VIN that provisioning assigns to the vehicle | nothing: it is a name (I1) | the register |
| the unit towards the fleet | the board certificate, role `rig`, for the unit's life; renewable at a service station (P12) | the `device` key | the register (I3) |
| update client | the unit id with the `update` key, authorized before the first contact | the `update` key | the register |
| release | the fleet's release key's signature on an image or a bundle | the keys in `trust/release/` | the floor (U4) |
| services on the unit | operating system users (section 7) | the kernel | an update |
| a plugin towards the vehicle | its vehicle token, with the scopes of its manifest | the car's `ivx.vehicle.token-sign` key | the update that removes the plugin |
| operator, service technician, release | people's keys listed in the vault, and their short certificates | a key on the person's machine or token | running out (I4) |
| shell | a certificate for one person and one unit, in service mode (H5) | the same | running out, after hours |
| **the vehicle's account** | **one Google account that the owner creates for the vehicle** | Google's sign-in, done by the person | removing it, a new owner, a reset, or revocation at Google |

Two identities never stand in for each other. The board certificate proves the car to the fleet and opens
nothing personal. The account's authorization opens that account's data and nothing of the platform, the fleet
or the vehicle's functions.

## 5. The vehicle's account

The car has its own SIM and its own Google account. The owner creates that account for the vehicle and enrols
the vehicle with it; it belongs to the owner, beside their personal one. "The driver", wherever a document means
an identity and not a seat, is this account. There is no change of user in the car and no guest mode.

- **O1.** A car has one account at a time. Its id is the account's stable id from Google, not the e-mail address.
  The address may be shown on the screen; it is not used as an id and is written to no log.
- **O2.** **Enrolling the account** is done in the car, on its screen, while it is parked, at Google's own sign-in
  page. The car never receives the password, and nobody but the person signs in or consents. What the car
  receives is an authorization for the scopes the installed features need and no wider.
- **O3.** The authorization is kept by the engine as `ivx.account.google`. The short-lived access tokens made
  from it live in memory only. Neither appears in a log, a trace, a card, the configuration store, an update, a
  backup or anything the fleet receives.
- **O4.** IVX never asks for the owner's personal account. What the owner wants the car to know of their own
  life (a calendar, a list of music) they share with the vehicle's account at Google, and they end it there.
- **O5.** **Who owns which vehicle is outside provisioning and outside IVX.** Provisioning assigns the VIN to the
  vehicle and stops there (P7). The fleet's register holds units and vehicles and no person; the association of
  an owner with a VIN is not IVX's responsibility.
- **O6.** **A new owner** is never added beside the old one. Removing the account erases first: the
  `ivx.account.…` secrets, Nina's memory, the profile's named sets, the kept content of conversations and tool
  calls. Only then can another account be enrolled. A reset to factory state does the same. The unit's identity
  and its software stay (P10).
- **O7.** The owner can end the car's access from outside: revoking the car at the account's page at Google ends
  it at once. This is the answer when a car or a board is stolen, and it needs nothing from the fleet.
- **O8.** **Everyone in the cabin has authority**, by the product owner's decision: a voice or a touch is not
  asked who it is. What the account opens is open to whoever sits in the car. This is accepted, not overlooked:
  the account is the vehicle's and holds what the owner chose to give it (O4), and nothing reaches the car's
  personal functions from outside the cabin (section 6).
- **O9.** Seats give roles for the cabin's behaviour (driver's seat, front passenger, rear seats). A seat is
  never taken for a person, and no role is a credential.
- **O10.** **Nina's model.** The fleet's own gateway gives each unit a credential of its own for the model, to a
  unit that proves itself with its board certificate and that the register calls active. It is short-lived and
  the unit renews it; none is in an image, and revoking the unit ends it.
- **O11.** The cloud that serves Nina's model is, by the product owner's decision, inside the car's own boundary:
  private to the car's user and protected. The link to it crosses the public network inside TLS to named hosts
  and is treated as an internal link.

## 6. Network zones on the unit

Perotheia's five zones (section 7 there) with what IVX runs. The car's SIM and its Wi-Fi are the public zone.

| service | zone it serves | proof asked of the caller |
|---|---|---|
| vehicle data (the KUKSA Databroker) | board | TLS and a vehicle token |
| music daemon, audio graph | board | the operating system user |
| Nina's core and her panel | board (a Unix socket) | the socket's group |
| the System UI and the plugins' views | board | the operating system user |
| com (7700, 7710, 7711) | fleet, cable | a certificate of the fleet and the role of the call (N3) |
| diagnostics (13400) | cable, vehicle | role `service` and service mode for anything that changes (N6, H4) |
| shell | cable, in service mode | a shell certificate for this unit (H5); absent otherwise |
| the provisioning program | cable, in manufacturing and in service mode | a station (P2) |

- **N-1.** Nothing listens on the public zone. A service that binds to every interface is a fault even when the
  firewall would stop it: both must hold.
- **N-2.** Leaving on the public zone: the VPN's own traffic, time, Google's services for the vehicle's account,
  Nina's model, and what a plugin's manifest names. Everything to the fleet goes by the fleet zone: a VPN where
  the fleet serves remote units, otherwise the network the unit reaches its ground station on. The VPN is
  access, never authority (N1).
- **N-3.** What the fleet receives from a unit is health, versions and refusals (B5). It receives no content of a
  conversation, no tool's request or answer, no place and no account.
- **N-4.** **A passenger's own device.** A phone that shows its picture in the car (Android Auto and the like)
  is a device of a zone of its own, the guest device. It is given a window, the touches on that window and
  its sound, and nothing else: nothing of the vehicle's account, nothing of Nina's memory or log, no vehicle
  signal but those the product names for projection, and no road through the car to the board's services, the
  vehicle's network or the fleet. The car keeps nothing of it but the pairing, which a person in the cabin can
  remove. Which vehicle signals projection receives is the product owner's to decide before it is built.

## 7. Processes and the plugins' vehicle rights

| user | runs |
|---|---|
| root | the update client, the bundle module, the firewall's apply step, the provisioning program |
| the platform's user | Theia's supervisor and the platform services |
| the key service's user | the key service |
| Nina's user | Nina's core |
| the System UI's user | the System UI and the panel |
| the audio user | the audio service |
| the plugins' user | every plugin's programs; never the platform's user |

- **V1.** A plugin asks for the vehicle rights that the scope file in its own manifest names, and for no other.
  The scope file comes inside a bundle that the fleet's release key signed (U1), so what a plugin may ask is
  fixed by a release, not on the car.
- **V2.** The token that carries those scopes is made on the car when the bundle is installed, signed with the
  car's `ivx.vehicle.token-sign` key in the engine. A token is valid on one car only (Z6), and no image carries
  a token-signing key.
- **V3.** Two plugins never own the same vehicle signal for writing; the update refuses a bundle that would
  make it so.
- **V4.** **The vehicle's gateway is the authority over writing.** Which signals may be written is the vehicle
  vendor's choice, enforced by the gateway. A token lets a plugin ask; it does not make the gateway obey. A
  plugin may try and may fail, and must take a refusal as an ordinary answer: say so, change nothing, try no
  other road.
- **V5.** The packages of a car are fixed by its releases, by the product owner's decision: nothing is installed
  or removed from inside the car. Every plugin, the personality included, arrives by the one road of section 8.
  There are therefore no publishers' keys on a car, only the fleet's release keys.
- **V6.** **The screen is the person's.** Only a person changes the layout: IVI Core takes a layout step from
  the shell's and the compositor's own recognition of a gesture, and from Nina's panel for her own window; no
  other program's word moves a window, its own included. What gives a plugin force on the screen (it cannot be
  swiped away, it comes back by itself, it acts at once, it shows a picture while the car moves) is the
  product's choice and never the plugin's own statement; without that choice a picture is shown parked only.
  A plugin is told its own area and nothing of what else is shown. (IVX-HMI architecture, 20.11b and 20.11c.)

## 8. Updates in IVX

A whole image and a bundle of packages are both releases: signed in the vault with the fleet's release key,
checked on the car by Perotheia's five conditions (section 8 there), installed by the update client. The
bundle's own list with its checksums says that the bundle is whole; it does not say who made it, and the
signature does.

- **R1.** One road (U3). In a production unit a package is installed by a signed bundle or not at all.
- **R2.** Every image and every bundle carries a security version; the engine keeps the car's floor (U4).
- **R3.** The bundle module runs as root and is trusted for that reason (U5). On a production unit it installs
  only what the update client verified.
- **R4.** An update does not carry, read or change an `ivx.account.…` secret. A way back after a failed update
  restores the plugins' state and Nina's state together, so that neither is left ahead of the other.
- **R5.** The update client proves itself to the update server with the `update` key in the engine, through
  PKCS#11. The key is in no file that the client reads.

## 9. The provisioning cases

Each case names who holds which private key before and after. "The station" is the provisioning station.

**Case 0: the first scenario to run** (a Raspberry Pi with the emulated engine, the development fleet). It
exercises every step of the model once, and each line is a thing to check.

1. The Pi is flashed with the development fleet's image. The image carries the emulated engine, the update
   client and the fleet's public keys in `trust/`; its lifecycle is `manufacturing`; it holds no key.
2. On the cable the station starts the provisioning program.
3. The board makes `device`, `update`, `host` and `ivx.vehicle.token-sign` inside the engine.
4. The board sends the public halves and its certificate request; the station asks the development fleet's
   vault; the board certificate comes back.
5. The station enters the unit in the register as emulated, assigns the vehicle id, and authorizes the `update`
   key at the update server.
6. Provisioning is finalized: the station's access is closed and the lifecycle is `production`.
7. The update client reaches the update server with the key in the engine and is served without anyone
   accepting it by hand.
8. A signed bundle and a signed image are delivered and installed. An unsigned one, one signed for another
   fleet and one below the floor are each refused, with the reason reported.
9. After the update and a restart the unit id, the keys, the certificates and the floor are what they were.

**Case 1: a board on the provisioning cable** (the way for every board that can be reached; the only way in
production). Steps 1 to 7 of case 0. After: no private key of the board has ever been outside it.

**Case 2: a board or a guest that cannot be reached at enrolment** (flashed by a card, first started away from
the station; development fleet only). P6 holds in full: the station makes the keys, writes them to that unit's
medium, records the public halves, destroys its copies and can never make the same unit again. The unit's first
start imports the keys into the engine, makes `host` and `ivx.vehicle.token-sign` there and erases the medium's
copy. A medium lost before the first start means: revoke the unit, make a new one.

**Case 3: release to production.** After the end-of-line test the station closes the unit: the station's shell
key goes, debugging is off, provisioning is finalized, and the check of P5 passes or the unit stays in
manufacturing. The image's own gate (no open login, no development credential, no port on every interface) is
part of that check.

**Case 4: vehicle assembly.** Provisioning assigns the VIN: the unit is entered under it, and what it runs is
recorded as built (P7). An IVX vehicle with more boards than one gets its bus key here. No owner is recorded.

**Case 5: first contact in the field.** The unit joins the VPN, reports to the update server and is served
without anyone accepting it by hand (P8). It receives its credential for Nina's model (O10).

**Case 6: the owner enrols the vehicle's account.** In the parked car the person signs in with the account they
made for the vehicle (O2). The fleet learns nothing of it (O5).

**Case 7: an update.** Section 8. The account's secrets are not touched (R4).

**Case 8: service.** A technician with a `service` certificate opens service mode on the cable and works by
diagnostics (H3, H4, P13). A shell is the exception of H5: one person, one unit, hours, recorded.

**Case 9: renewal at a service station.** In service mode the board makes a new `device` key, or keeps its key
and asks for a new certificate; the station asks the vault; the register takes the new public half and the
former certificate is struck (P12). The account and the car's data are not touched.

**Case 10: a board is replaced.** The new board is enrolled as a new unit (case 1) and entered under the VIN;
the old unit is revoked in the same step (P9). The account is enrolled again on the new board; nothing of the
old board's zone is copied.

**Case 11: the car changes hands.** O6: erase, then the new owner enrols an account of theirs. The fleet is not
involved.

**Case 12: the car is retired or a board is scrapped.** P11, and O6's erasure before the board leaves.

## 10. What changed in IVX-SEC-001

| IVX-SEC-001 v0.1 said | v0.2 says | by |
|---|---|---|
| live vehicle writes are forbidden, comfort included (SEC-P06) | the vehicle's gateway decides which signals may be written, by the vendor's choice; a plugin may ask within its signed scope and may be refused (V4) | the product owner, 26 December 2026 |
| authorization per occupant profile (SEC-P01, SEC-P03, 4.1) | one profile, one account, everyone in the cabin has authority (O8) | the product owner, 24 December 2026 |
| login and multi-occupant policies are open (4) | one account that the owner makes for the vehicle; no change of user, no guest mode; seats are roles (section 5) | the product owner, 26 December 2026 |
| driver identity cannot be inferred from the seat or the phone (4) | unchanged, and stated as O9 | - |
| release signing and key storage are defined after board evidence (review gate 4) | the keys and who holds them are defined here and in Perotheia's model for every board; the hardware decides only how strong the zone is, and the production hardware brings its own (section 3) | the product owner, 26 December 2026 |
| data that goes to Nina's cloud model | the model's cloud is inside the car's boundary (O11) | the product owner, 25 December 2026 |

Everything else of IVX-SEC-001 stands. Its tests SEC-T05, T16, T21 and T25 follow these changes, and SEC-T29 to
T35 are new with this document.

## 11. Decisions

Taken by the product owner on 26 December 2026:

| | decision |
|---|---|
| 1 | The security zone is the directory `/security-zone` where a board has no hardware for it. |
| 2 | The ground station groups devices into fleets. Each fleet has its own signing key, kept in the ground station's security vault. |
| 3 | The board certificate is for the unit's life, and it can be renewed at a service station. |
| 4 | Who owns a vehicle is outside provisioning: provisioning only assigns the VIN, and the association of an owner with a VIN is not IVX's responsibility. |
| 5 | Nina's model: a credential per car, from the fleet's own gateway. |
| 6 | The vehicle's gateway is the authority that blocks or allows writing a signal, by the vendor's choice; a plugin may try and fail. |
| 7 | No guest switch and no change of user in the car. The owner makes a separate Google account for the vehicle; the vehicle has its own SIM and that account. |
| 8 | No investigation of the Q6A's hardware security: it is not the production target, and the hardware team guarantees the secure zone and the secure engine. Today's implementation gets a security engine interface with an emulated backend. |
| 9 | A production board changes by signed update only (H6, U3). |
| 10 | A shell certificate needs no second person's consent. People's shell public keys are kept in the security vault (H5). |
| 11 | A fleet's vault is kept by the fleet owner: it may be a rental company, or the representative who maintains a person's own car. |
| 12 | The spare key is kept in `/security-vault-spare`. |
| 13 | The gaps are not hidden: what is missing against this model is published with it (section 13). |
| 14 | The test account's sign-in is copied into a development image as a workaround, so that nobody signs in on each guest again and again (F4). |

## 12. Work packages

They continue the list of IVX-SEC-001 (SEC-WP01 to 09). Each is a hand-over to an implementer; none is begun.

| | work package | delivers | home |
|---|---|---|---|
| SEC-WP10 | Security engine | the platform trust interface (identity, lifecycle, service mode, floor, attestation) and PKCS#11 behind the key service, the update client and the shell server | Perotheia |
| SEC-WP11 | Emulated backend | SoftHSM2 in the image, its stores under `/security-zone` on a partition of its own, emulated lifecycle and counters, the zone's kind reported as emulated | the image layers |
| SEC-WP12 | Provisioning program | the enrolment transaction on the cable (board side and station side), release to production with its check, renewal at a service station | Perotheia's fleet tools, the image layers |
| SEC-WP13 | The fleet's side | the security vault and its signer, fleets, the people's list, the register, authorization at the update server | the ground station |
| SEC-WP14 | The product's side | enrolling and removing the vehicle's account with its erasure, the token-signing key made on the car, the unit's credential for Nina's model, an image without a secret | Nina's car, the image layers |

To be qualified, not assumed, before a work package relies on it: that the pinned update client authenticates
with a key behind PKCS#11, and with which algorithm; that the shell server takes its host key from there; that
SoftHSM2 builds in the image; the software TPM, when attestation and the counters are tested. Case 0 is the
acceptance scenario for SEC-WP10 to 13 together.

## 13. Today against this model

The gaps are published, by the product owner's decision. Perotheia's are on its page
[Security alignment](https://github.com/perotheia/theia/wiki/Security-Alignment), which is also the task list
for its fix. IVX's own, in the order to close them:

| | what is missing | rule |
|---|---|---|
| 1 | The image sets no key to verify an update with: the unit installs, as root, what the update server gives it. | U1, R1 |
| 2 | The development image allows a root login without a password, and the unit's firewall applies no rules: the shell, the music daemon, com, diagnostics and vehicle data answer on every network. | H5, N-1 |
| 3 | A build that is given a folder for it lays the test account's sign-in and a model key into the image. This is the workaround of F4, kept by the product owner's decision for the development fleet; what is missing is its end: enrolment that hands them to each unit. | F3, F4, O3 |
| 4 | The key that signs vehicle tokens is made once per image and kept in it: every unit of that image shares it. | Z6, V2 |
| 5 | The provisioning tool makes a unit's keys away from the unit and keeps every unit's pack. | Z2, P6 |
| 6 | The unit's keys and the account's sign-in are plain files; there is no security engine and no `/security-zone`. | section 3 |
| 7 | Every plugin runs as the platform's user. | section 7 |
| 8 | No floor: an older signed release installs. A way back restores the plugins' state without Nina's. | R2, R4 |
| 9 | No lifecycle and no release to production; the image's gate for open logins and development credentials exists and is not yet a step of provisioning. | P5, case 3 |
| 10 | The road to the ground station is not a zone of its own on the unit: nothing binds to it or filters by it. (A VPN is added when remote units are served; that there is none today is no gap.) | N-1, N-2 |
| 11 | Removing the account does not yet erase by one step, and a unit has no credential of its own for Nina's model. | O6, O10 |

Lines 2 (the open ports) and 10 come from a report on a running board and were not measured again for this
document; the others are read from the image's recipes and tools.

What already holds: a plugin's vehicle rights come from its scope file and two plugins cannot own one signal;
Nina's core runs as its own user in a hardened unit; the unit's first start moves its keys in and removes them
from the medium; the product check names open logins, development credentials and open ports.
