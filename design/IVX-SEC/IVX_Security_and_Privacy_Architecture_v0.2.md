# IVX — Security & Privacy Architecture

| Document control | Value |
|---|---|
| Identifier | **IVX-SEC-001** |
| Version | **0.2 — 26 December 2026** |
| Status | Reviewed security and privacy requirements, revised by the product owner's decisions of 24 to 26 December 2026 · target enforcement and privacy approvals pending |
| Parent | [IVX-SYS-001 v0.6](../../system/IVX-SYS-001/) and [IVX-SW v0.4](../IVX-SW/IVX_Software_Stack_v0.4.md) |
| Related | [AI](../IVX-AI/IVX_Intelligence_Architecture_v0.1.md), [HMI](../IVX-HMI/IVX_HMI_Architecture_v0.2.md), [EXP](../IVX-EXP/IVX_Experience_Orchestration_v0.2.md), [AUD](../IVX-AUD/IVX_Audio_Architecture_v0.1.md), [VEH](../IVX-VEH/IVX_Vehicle_Integration_v0.1.md), [CON](../IVX-CON/IVX_Connectivity_v0.1.md), [PLT](../IVX-PLT/IVX_Platform_and_Deployment_v0.1.md), [IMP](../IVX-IMP/IVX_Implementation_Roadmap_v0.2.md), [Device, Fleet and Owner Identity](IVX_Device_Fleet_and_Owner_Identity_v0.2.md), [Perotheia security model](https://github.com/perotheia/theia/wiki/Security-Model) |
| Responsibility | Cross-repository security design coordination; each service owner enforces its own resource controls |
| Targets | Raspberry Pi 4 and the emulator (development), Q6A (development prototype), the production hardware when it is named |

## 1. Purpose, authority and constraints

IVX is a soft-real-time AGL infotainment system. It is not the independent vehicle instrument cluster or the controller for safety-critical vehicle actuation. It supports a persistent agentic Nina experience, native Qt/QML apps, Nina's native persona view (constrained to `panel.v1`), external content, two physical ESP32 dial controls, audio capture, a connected phone, required CarPlay and Android Auto capabilities and vehicle observations from the existing gateway and KUKSA/VSS, with writes only where the vehicle's gateway allows them. Security MUST preserve **native operation without Nina**, rather than turning Nina into the privileged execution or identity authority.

**Established parent boundaries:** L6 Nina reasons; L8 Experience arbitrates attention and bindings; L7 HMI renders; L5 service owners authorize and execute; IVX-AUD alone enforces capture/focus; IVX-VEH reads the vehicle and asks its gateway for a write, which the gateway alone allows or refuses; IVX-PLT records one restart owner per process and Theia coordinates deployed package transactions. An agent request, QML card or dial event grants **no** execution permission. That is said of software that asks, not of persons: by the product owner's decision nobody in the cabin is asked who they are ([IVX-SEC-002 §5](IVX_Device_Fleet_and_Owner_Identity_v0.2.md#5-the-vehicles-account), O8). This document consolidates these boundaries and proposes security control details.

**Scope of evidence:** Reviewed architecture documents establish intentions and requirements. They do not prove OS sandboxing, hardware key storage, secure boot, microphone isolation, correct TLS, privacy-law compliance or authenticated deployment. This draft must not be interpreted as certification, an accepted retention policy or completed hardware verification.

**What IVX-SEC-002 holds:** how a unit gets its identity, the fleet's keys and the security vault, the unit's security zone and its engine, network zones, provisioning, the plugins' vehicle rights and the vehicle's account are defined in [IVX-SEC-002](IVX_Device_Fleet_and_Owner_Identity_v0.2.md) on the [Perotheia security model](https://github.com/perotheia/theia/wiki/Security-Model). This document keeps the inside: callers and services, the microphone, the web views, personal data.

## 2. Normative security and privacy principles

| ID | Proposed requirement or inherited constraint |
|---|---|
| SEC-P01 | A card, voice command, agent plan or dial event MUST NOT authorize a domain operation merely by being presented. |
| SEC-P02 | Domain owners SHALL authenticate the actual peer through the chosen IPC/OS transport and enforce authorization immediately before dispatch. |
| SEC-P03 | Access SHALL be constrained by principal, purpose, resource, operation, provider/session epoch, permission revision and expiry. There is one profile and one account: the account's epoch, which changes when the account is removed or replaced, takes the place of an active profile. |
| SEC-P04 | Unknown schema, stale session, revoked privilege, missing grant or failed backend isolation SHALL fail closed. |
| SEC-P05 | IVX-AUD remains the only capture/focus authority. FSTTM conversation floor, Nina animation or HMI policy cannot issue a mic grant. |
| SEC-P06 | The vehicle's gateway is the authority over writing a signal, by the vehicle vendor's choice. A plugin may ask within the scope that its signed manifest names and may be refused; a refusal is an ordinary answer and no other road is tried (IVX-SEC-002 V1 to V4). Simulation is visibly separate. |
| SEC-P07 | Phone pairing/HFP is not PBAP, MAP, location or Nina-context consent; each personal-data scope is independent. |
| SEC-P08 | Nina receives only legitimate, minimized, provenance-bearing context, not a bulk copy of the contact book or raw VSS feed. |
| SEC-P09 | Native QML, Nina's admitted native persona view and untrusted external content have separate privilege and storage boundaries. |
| SEC-P10 | Removal or replacement of the vehicle's account, consent revocation, provider loss, OTA quiescence and restart clear affected transient authority and late callbacks. |
| SEC-P11 | Releases require pinned sources, licensing review, a signature by the fleet's release key, compatibility, a security version not below the unit's floor and a verified way back (Perotheia U1 to U5); rootfs A/B is not presumed. |
| SEC-P12 | Diagnostic records are minimized, access-controlled and redact voice, contacts, messages, credentials and precise trajectories. |
| SEC-P13 | Processing by a third party's cloud service has a defined purpose and explicit applicable permission, egress control and truthful offline behavior. The cloud that serves Nina's model is inside the car's boundary by the product owner's decision and is not such a third party (IVX-SEC-002 O11). |
| SEC-P14 | The separate cluster remains final owner of mandatory display; supplementary guidance has receiver-controlled expiry. |
| SEC-P15 | Security acceptance requires negative authorization, denial, revocation, replay and privacy tests, not only positive demonstrations. |
| SEC-P16 | Unit, fleet, person, phone, agent and service identities are distinct (IVX-SEC-002 §4); display name, mutable Bluetooth address, a VIN and caller JSON fields are not proof. |
| SEC-P17 | A unit's keys, the fleet's keys, network zones, provisioning, updates' admission and people's access follow IVX-SEC-002 and the Perotheia security model. An image carries no secret. |

## 3. Threat model and trust boundaries

### 3.1 Threat actors and assets

| Asset | Protection goal | Representative failure or attack |
|---|---|---|
| Microphone, call audio, AEC reference | Capture only for authorized purpose and current session | WebView accesses ALSA directly, projected assistant reopens after call |
| Phone contacts, messages, call metadata | Restrict PBAP/MAP, profile, peer and retention | Old callback displays contacts after consent revocation |
| Nina memory, account and task journal | Purpose separation, deletion and no implicit data export | Agent tool exfiltrates task memory or copied vehicle context |
| Navigation routes and positions | Scoped access and egress permission | Hidden upload or route history shown after the account changed |
| Vehicle data and actuator boundary | Authentic fresh readings; writes only where the gateway allows | Forged speed suggests parked, a refused write reaches the vehicle by another road, simulated control reaches live gateway |
| Local services and IPC | Caller authentication, request deduplication and rate limits | Process claims an administrative principal in JSON |
| Web content, persona and native cards | No privilege escalation via rendering or malformed data | URL as command, arbitrary QML injection, bridge abuse |
| Rotary controls and firmware | Stable identity/session and no wrong-target gesture | Old detent applied under newly bound map zoom |
| The fleet's keys, image and firmware | Authenticity, compatibility, no way down and safe recovery | A taken service of the ground station, a stale package/data pairing, an older release with a known hole |
| A unit's keys and the account's authorization | Made and used in the unit's security zone only | A key or a sign-in in an image, a log or a backup |
| Diagnostics and CI artifacts | Minimal data, controlled access | Phone numbers, raw audio, secrets or location traces in public logs |

Threat actors considered: unauthorized local process, untrusted web content, malicious or compromised network service, unexpected/hostile phone or USB device, overprivileged Nina tool and a compromised update publisher. The attackers of a unit and of a fleet from outside (a network, a cable, a board in hand, the ground station, a person's leaked access) are those of the Perotheia security model, section 1. There is no second profile, and so no person "using another profile". A board in hand is answered by revoking the unit while its zone is emulated, and by the production hardware's zone later; a full vehicle threat-and-risk assessment remains **open**.

### 3.2 Logical boundaries

The vehicle's account (one, with no guest and no change of user) and the platform principal registry are the trust roots **to be implemented**, not presumed working. L7/HMI and L6/Nina are clients of typed domain services. L8 Experience can admit presentation or grant a temporary dial **binding** but not media, phone, microphone or vehicle privilege. The service owner authenticates and rechecks every request. IVX-CON binds phone capability to its selected peer and current session. IVX-VEH owns KUKSA scopes and freshness; the gateway owns the decision on every write. The update client admits only what the fleet's release key signed. A separate cluster accepts only bounded optional guidance through its own interface.

| Boundary | Allowed data flow | Rejected bypass |
|---|---|---|
| Nina → L5 | Scoped capability discovery, typed action with correlation and expiry | Agent-generated shell, broad API token, unverified execution |
| Nina → L8/L7 | Semantic presentation offer, task context, persona state | Executable QML/HTML or unbounded background control takeover |
| HMI → L5 | Authenticated typed semantic operation | Raw bus/ALSA/KUKSA access from untrusted renderer |
| HMI ↔ peripheral host | Physical ID, fresh USB session, sequenced gesture, applied binding ack | Stale event under a new capability |
| Phone → IVX | Scoped HFP/A2DP/AVRCP/PBAP/MAP by grants | Contacts or messages inferred from mere pairing |
| KUKSA → permitted client | Selected signals with age/quality/source; a write that the token's scope names, which the gateway may refuse | Blanket path access, a write outside the scope, a second road after a refusal |
| External WebView → host | Sandboxed display and restricted navigation | Privileged native bridge, raw mic, contacts, filesystem |
| Release → unit | An image or bundle signed by the fleet's release key, compatible, at or above the floor | Wrong-fleet, unsigned, incompatible or older-than-floor package |
| Domain service → diagnostics | Minimal pseudonymous operation outcomes | Personal payload, credentials, raw sensor history |

## 4. Identity, authorization and session contract

Distinct identities: unit and vehicle, the vehicle's account, paired phone, Nina persona/task, and OS service principal; [IVX-SEC-002 §4 and §5](IVX_Device_Fleet_and_Owner_Identity_v0.2.md#4-identities-in-ivx) define them. The car has one profile and one account, which the owner makes for the vehicle; there is no login per drive, no change of user and no guest mode. Driver identity is not inferred from seat occupancy or the active phone: seats give roles for the cabin's behaviour, never a credential.

**Proposed authorization context:** authenticated transport principal; account epoch; verified service session; purpose/capability; resource/target; consent/permission revision; expected domain state revision; request ID; deadline; optional vehicle identity and policy decision reason. Correlation IDs and profile strings are **not credentials**.

A valid operation follows: authenticate caller at transport → validate typed schema/version, resource identity and bounds → authorize current purpose/permission → confirm current provider/service epoch, deadline and expected revision → dispatch once to service owner → return admission and correlated effect outcome. A rendered confirmation is not backend execution authority. Recheck mutable preconditions at dispatch. If the provider has received a non-idempotent request and crashes, mark it **UNCONFIRMED**, reconcile current state and never blindly retry. Session-restricted deduplication must reject a reused ID with different content.

### 4.1 Account and session invalidation

On removal or replacement of the vehicle's account, a reset to factory state or vehicle change, atomically close admission and invalidate the affected account epoch before any cleanup. Apply §5.1 to grants, audio capture, cards, Nina projections, bindings and affected phone data. Reauthenticate and obtain current snapshots. A restored journal cannot renew a microphone, projection or vehicle grant.

Production services run under least-privilege process identities. A service's display name, executable path or JSON claim alone is not enough for authorization. The actual AGL/Theia IPC and peer credential mechanism must be inventoried under IVX-PLT/IVX-API; do not assume gRPC, D-Bus or a specific broker is deployed. If ALSA or KUKSA access-control bypass remains possible, a claimed client-level denial does **not** close the security test.

## 5. Personal-data inventory, consent and lifecycle

| Class | Owner | Proposed allowed purpose | Review item |
|---|---|---|---|
| Microphone samples and ASR transcripts | IVX-AUD/Nina processor | Current authorized conversational or wake session | Local/cloud transfer, raw/transcript retention, opt-in and delete |
| Nina personal facts and task memory | Nina external owner | Permitted continuity for the vehicle's account | Categories, retention, export/deletion and remote sync |
| Contact list, call log, messages | CON + L5 Phone/Contacts | Explicitly granted phone/profile and feature | PBAP/MAP scopes, cache lifetime, consent and forgetting |
| Position, searches and routes | Navigation domain | Requested map/guidance with bounded age | Remote geocoding egress, storage and history policy |
| Cabin/vehicle observations | VEH | Selected authorized VSS projection | Signal catalog, freshness, cross-vehicle scope |
| Profile settings, HMI preferences | Settings/L8 | Validated user preferences and current activity | Persistence by owner; do not persist prior grants |
| Pairing credentials, the account's authorization and service keys | CON/PLT/Nina | Authenticated link and service operation | Kept by the security engine as secrets of one principal; destroyed with the account (IVX-SEC-002 §3) |
| Projection metadata | CON and permitted receiver | Current approved session and viewport | Vendor scope, actual storage and license |
| Event logs and crash dumps | PLT/diagnostics | Health, secure troubleshooting | Redaction, retention, access and disclosure |
| CI/lab fixture data | VAL/runner owner | Reproducible tests | Synthetic values, artifact restrictions and deletion |

**Proposed privacy baseline, not an accepted decision:** session-scoped phone personal data, no speculative MAP message-body fetch, opt-in transcript/history retention, no upload to a third party's cloud without the applicable permission (Nina's model's cloud is inside the boundary, SEC-P13) and minimum technical diagnostics. Specific durations, consent/legal bases, localization and deletion guarantees require product/privacy review plus inspection of deployed Nina and provider behavior. Avoid any “local-only” promise until ASR/TTS, Nina inference, maps, telemetry and vendor receivers have been audited.

### 5.1 Revocation and deletion contract

1. **Invalidate first.** Atomically stop new admissions and advance the affected permission revision. Every read, publish, cache write, stream delivery and egress handoff checks the current revision at its commit point, serialized with revocation. A callback queued under an old revision cannot commit even during cleanup.
2. **Enforce and verify.** Revoke backend access and capture, cancel or drain transfers and record the time each authority confirms enforcement. Block new local work immediately. Report pending or failed enforcement honestly and isolate the affected path when proof is unavailable. A cancellation request alone proves neither cessation nor recall.
3. **Reconcile.** Account separately for data already sent, in-flight work, observed effects and unresolved effects. After verified enforcement require zero further unauthorized egress. Never report that data already delivered was recalled. Mark a possible irreversible effect without proof as `UNCONFIRMED`.
4. **Clean and recover.** Remove subscriptions, sensitive rows, caches and derived views. Verify local cleanup against the store inventory after restart and account change. Persist the revocation or require fresh authorization on recovery before allowing access. Remote deletion requires provider confirmation. Export and deletion remain subject to the current identity and purpose.

Never log raw mic/call samples, transcripts, contacts, phone numbers, full trajectories, message bodies, pairing tokens or signing keys in routine diagnostics. A controlled authorized lab capture is a separate, time-bounded operation with restricted evidence access.

## 6. Microphone, Audio and Nina boundary

IVX-AUD owns capture and playback focus at a backend enforcement layer independent of Nina FSTTM and Experience. Wake detection is allowed only while privacy permits; Nina ASR requires a bounded conversational grant; projected assistant capture requires explicit fresh activation; calls use exclusive capture. Web microphone/recording is denied by default pending separate permission. Hardware/software mute revokes capture. A listening indicator follows **actual** backend capture state, never merely a persona animation or a requested lease.

Follow [Connectivity §6](../IVX-CON/IVX_Connectivity_v0.1.md#6-interruption-and-recovery-example) and [Audio §9](../IVX-AUD/IVX_Audio_Architecture_v0.1.md#9-capture-policy-and-privacy).

| Call transition | Required capture behavior |
|---|---|
| First ring, including duplicate transport reports | IVX-AUD immediately revokes both Nina and projected assistant conversational capture, including pending grants. Fence delayed grant callbacks. Keep call microphone capture closed throughout ringing. |
| Answer | Grant exclusive call capture only after an answer and confirmed backend release of competing capture. If release is uncertain, expose the actual call state with local capture unavailable. Never overlap owners. |
| Decline, missed call or hang-up | Release call claims. Both assistants require fresh user activation and new authorization for conversational capture. Passive wake detection can resume only under its separate privacy and capture policy. Never restore an old lease. |

Preserve manual media pause. On microphone loss, prohibit unapproved fallback. Measure backend release and access enforcement independently on each target.

Nina stays a general-purpose black-box agent; Metis and Pi reasoning do not own service privileges. Tool capabilities are named, typed and filtered by purpose, with outcomes distinct from request acceptance. A background task cannot retain old contacts/vehicle scopes or a temporary dial lease across epochs. No raw personal stream is copied into Nina memory just because Nina may remember conversations.

## 7. Qt/QML, WebViews, peripherals and projection

Persona: Nina's **native Qt Quick view** (HMI-ADR-030), a separate process started and supervised by the System UI under `ivx.persona/1` (HMI-ADR-031). It reaches Nina only over the typed gRPC `panel.v1` contract. That channel SHALL be authenticated by the operating system: a Unix socket that only the agent and the presenter can reach, with the peer checked by `SO_PEERCRED`, and no token in the environment or arguments. The published desktop presenter's default, loopback TCP with a token ([audit](../../research/nina/automotive-split.md)), is not admitted in the car; the car's build serves a Unix socket open to one group, and the peer check beyond the socket's permission is still to be verified. It has no vehicle interface, no capture authority (capture stays with IVX-AUD) and no web engine. Its desktop-only parts are excluded from the car build: account profiles, the senses (loudness and direction from the microphones) and the test probe. Persona minimization changes visibility, not Nina runtime or capture permission. A crash must not disable native controls.

External content: a **separate isolated WebView profile** with independent cookies/storage, constrained navigation/download/file schemes and no privileged bridge. Treat retrieved web data as untrusted even if Nina quotes it. Target Qt engine availability, actual sandbox behavior and rendering-memory budget remain open.

**The plugins' pages today, and what "unauthorized" means there (26 December 2026; read in ivx-hmi 346a13e, `ivi-core/web/`).** The cards that are web pages (Live's cards: web radio, weather, news, videos, agenda, timers, and Settings' page) are shown by IVI Core in one Qt WebEngine profile that keeps nothing on disk. Each page has an address of its own, `ivx-card://NAME/`, which IVI Core answers from that plugin's folder `web/`; no socket is opened for them. **Authorized is this list and nothing else:**

1. a page reads its own plugin's files and IVI Core's two scripts (`/-/ivx.js`, `/-/nina.js`);
2. it speaks to IVI Core only by a POST to its own address, a JSON object of bounded size, at the named paths (`/-/call`, `/-/look`, `/-/room`, `/-/touch`, `/-/wheel`, `/-/ready`); `/-/call` reaches its own plugin's node over Theia's transport and nothing else;
3. IVI Core tells the page things by calling `ivx.*` in it with JSON (told, turned, pointed, heard, acted, others);
4. by https, the hosts its plugin's manifest lists, and a frame of such a host; with no page address set, no host at all.

**Unauthorized, and so a fault wherever it is found:**

- a native object in a page: a web channel (`QWebChannel`, `qt.webChannelTransport`), a registered object, any script property that reaches Qt;
- a page reaching another plugin's address, files or node; or IVI Core's core, Nina, the System UI, the vehicle's gateway, any TIPC address or Unix socket, other than by its own `/-/call`;
- a request of a page to `file:`, to `qrc:` beyond the two scripts, to the loopback, to plain http, or to a host its manifest does not list;
- a page that opens a window, a dialog, a download, or navigates away from its own address; any permission granted to a page (microphone, camera, location, notifications, clipboard);
- WebEngine's remote debugging, or its sandbox or web security switched off, in an image: a debugging port is a bridge to every page;
- **a persona other than the admitted one**: whatever shows Nina's face or speaks as her, other than the one view that the System UI started from the image under `ivx.persona/1` and that is admitted on `panel.v1` (SEC-T10). A page that draws a persona, a second persona window, or a plugin in the persona's place is unauthorized.

**How it is shown (SEC-T09a).** On the host, in ivx-hmi's tests: a test plugin whose page tries each unauthorized way above; each is refused, and its control (the same thing done the authorized way) passes. In a guest, by claudia, with the image as built: (a) exactly one persona view process, the image's own program, started by the System UI's unit; (b) no WebEngine process with a remote-debugging port, `--no-sandbox` or `--disable-web-security` among its arguments or in IVI Core's environment (`QTWEBENGINE_REMOTE_DEBUGGING`, `QTWEBENGINE_CHROMIUM_FLAGS`); (c) no listening TCP port held by IVI Core, the persona view or a WebEngine process; (d) every web card opened once, and IVI Core's log shows no page reaching another plugin's address. A guest run that cannot see one of (a) to (d) says so; it is not counted as passed.

**Status of SEC-T09a: OPEN, only (i)'s fresh guest run left, moved to M6** (26 December 2026, late evening).

Closed on the host, in ivx-hmi `5998c73`. The engine is given every plugin's hosts when IVI Core starts and connects to no other host, and WebRTC has no UDP. Each way was shown getting out without the rules and refused with them:
1. a preconnect hint to any host;
2. WebRTC and WebTransport in an empty frame;
3. WebTransport in a worker.

WebRTC's part runs by hand (`scripts/probe-pages`), as it needs a network interface. A fourth, a sandboxed frame reaching another plugin's files, was closed earlier.

Still open:
- **(i) DNS:** a host name given to WebRTC is still looked up in DNS. A hostile script in one of our pages can leak a few letters at a time to a name server it controls. **Closed on the host** (ivx-hmi `cc430e9`): the engine looks up no name except the plugins' hosts. In the same change (`de8e6f9`), a proxy already among the engine's flags stops the pages rather than leaving them open, and a plugin host that is not a plain name is refused. A leading `*.` is allowed (one media plugin needs it), but only with at least two labels after it.
- **(ii) A shared allowed list:** for connections that are not page requests, the allowed hosts are all plugins' together, not each page's own. A hostile script in one plugin's page can reach another plugin's hosts. **Accepted by the owner for now, 26 December 2026**: every host on the list is one of our plugins', and per-page lists come later.
- **(iii) Guest checks:** (a) to (d) **passed** on the image with ivx-hmi `5998c73`, laid over the air on a test unit (claudia, 26 December 2026: 10 checks, 10 passed, none unseen). **Passed again** on a build with `cc430e9` (test base 20261226195736, ivx-hmi `2bbbadc`; claudia, 26 December 2026, late): every check passed, the News card included once it was installed from the marketplace.
- **(i) on the guest:** the rule is on every engine process's command line, with the listed hosts only (also on the Pi, ivx-hmi `78b6c76`), and the engine asked no name while idle. The capture with the News card open was first judged FAILED: one unlisted name (`www.googleapis.com`) was given to the engine by the time join. The resolver's log gives that question to Nina's core (the Videos list's call), 0.00 s before it was forwarded. The join was mended (ivx `0f8c950`, with tests), and the same capture judged again offline: no unlisted name is the engine's. **Not counted as passed:** the method was changed after the result. One fresh run with the mended join closes (i). The owner stopped the testing for now ("Sufficient test for now") and moved the remaining security tests to **M6** (26 December 2026), so this does not hold M3.
- **(iv) Real hosts:** the video and radio plugins played from their real hosts with the rules, on `5998c73` (claudia, on a test unit). The other media plugins are not yet tried.

(i) and (ii) both need a hostile script already running in one of our pages. The requirement "no unauthorized persona or WebView bridge" is met when one guest run on a build with `cc430e9` shows (a) to (d) and also (i): the engine asks the resolver for no name but the plugins' hosts, with a control name that must not be asked.

Cards: native QML from a closed component registry, populated by validated structured data. Action IDs bind presentation, authenticated owner/activity, selected option, account epoch, provider session, revision and expiry. Reject arbitrary executable content and stale/duplicated confirmation. Card selection is not authorization.

Peripherals: existing HAL is authoritative. Firmware gives stable physical identity and generic detents/touch. L8 CBM owns dynamic capability binding; L7/peripheral host establishes a verified feedback/input synchronization barrier. A dial face or USB event cannot authorize vehicle control. The domain owner must verify the active policy grant independently at dispatch. Bind it to the authorized caller, control, device session, applied revision, L8 epoch, resource, operation and expiry. Reject delayed commands after withdrawal even if they carry an earlier valid receipt. Reconnect requires a fresh session and grant.

Projection: Android Auto is the receiver path of this release and is still **unqualified**; CarPlay is not in it (the owner, 2 January 2027). A receiver path must establish licensed capabilities, approved viewport and input scope. Lost receiver sessions revoke visual/input/capture offers and return to eligible native controls without resurrecting stale mic or data grants.

## 8. Vehicle isolation and update trust

Vehicle: the existing external FlexRay gateway supplies authorized KUKSA/VSS observations. Include provenance, units, quality, expiry and path mapping. Unknown/stale speed is never equivalent to parked. **Writing:** the gateway is the authority, and which signals may be written is the vehicle vendor's choice. A plugin asks only within the scope that its release-signed manifest names, with a token signed on the car; the gateway allows or refuses, and a refusal to Nina, a card, a dial or a native app is an ordinary answer: it is said, nothing changes, and no other road is tried ([IVX-SEC-002 §7](IVX_Device_Fleet_and_Owner_Identity_v0.2.md#7-processes-and-the-plugins-vehicle-rights)). Disabled QML is never the enforcement. Simulator identity, credentials, transport and visible labels must be distinct from live deployment. The external mandatory cluster independently composes warnings and telltales.

Platform: pin AGL/Yocto, BSP, app and approved vendor revisions in the integration manifest; inventory licenses/SBOM and artifact hashes. An image carries no credential. A release, a whole image or a bundle of packages, is signed in the fleet's security vault for a person with the role `release`; signing keys are in no CI. The update client verifies the signature against the release keys in the unit's security zone, then compatibility, the security version against the unit's floor and the vehicle's state, and the installing module takes only what the client verified ([IVX-SEC-002 §8](IVX_Device_Fleet_and_Owner_Identity_v0.2.md#8-updates-in-ivx), Perotheia U1 to U5). Where Theia's update manager coordinates packages it quiesces service owners, journals migration and checks health before resuming writes, and it admits nothing that the release key did not sign. A reversible migration restores the matching package/data pair; an irreversible one needs verified forward recovery or isolation. Package transaction recovery **does not** prove base OS, bootloader or rootfs A/B recovery.

Target-specific gates: platform process/IPC isolation; production debug defaults; Qt sandbox, PipeWire graph access, KUKSA ACL and boot recovery must all be inspected on each target. Key storage is the security engine's: emulated on the Raspberry Pi, the emulator and the Q6A, and the production hardware's own zone later, which the hardware team provides ([IVX-SEC-002 §3](IVX_Device_Fleet_and_Owner_Identity_v0.2.md#3-the-security-zone-and-its-engine-on-the-ivx-targets)). Formal AUTOSAR or product safety/security certification is **not** established by these documents.

## 9. Diagnostics, incident handling and security CI

Proposed log envelope: source service; event category; monotonic source time; pseudonymous account/session; policy revision; request correlation; decision and reason; non-sensitive evidence reference. Access and retention policy is explicitly pending. Redaction tests shall attempt to inject synthetic contacts, recordings, transcripts, phone numbers, GPS and tokens into exceptional error paths. What a unit sends to the fleet is health, versions and refusals only (IVX-SEC-002 N-3).

Candidate incident flow: detect → revoke affected credentials/session → isolate compromised service while maintaining unrelated native functionality → preserve minimally sufficient protected evidence → restore verified package/data or isolate → document user impact and remaining obligations. Incident escalation and legal reporting requirements require separate jurisdiction-specific review.

CI requirements in [IVX-IMP §6](../IVX-IMP/IVX_Implementation_Roadmap_v0.2.md): lint/schema checks, secret and license scans, dependency pins, static analysis, malicious payload and denied-operation tests, fake-session property tests and board-level access attempts. A simulator can verify contract semantics but **cannot prove** that an untrusted process cannot read the real microphone.

## 10. Repository decomposition and work packages

No standalone security daemon is presumed. A cross-repository owner maintains the matrix and threat register, and each component enforces its capabilities.

| Package | Proposed accountable owner | Deliverable and gate |
|---|---|---|
| SEC-WP01 | ivx-docs / IVX-API | Principal/operation/resource/purpose authorization matrix, versioned schema and negative fixtures |
| SEC-WP02 | ivx-platform / meta-ivx | Actual IPC peer credentials, process/ALSA/KUKSA isolation tests, no demo credentials |
| SEC-WP03 | ivx-audio / PLT | Mic and graph exclusive capture, mute/revoke enforcement and indicator accuracy |
| SEC-WP04 | ivx-hmi / AI | Persona/content profile isolation, bridge allowlist, native card schema validation |
| SEC-WP05 | ivx-connectivity | Bonding, PBAP/MAP grants, late callback fencing, data cache lifecycle |
| SEC-WP06 | ivx-vehicle | Scoped VSS, simulator separation, a write only through the gateway and its refusal honoured |
| SEC-WP07 | Nina adapter / ivx-experience | Task and tool scope, expiring presentation/binding leases, account revalidation |
| SEC-WP08 | ivx / meta-ivx / meta-ivx-bsp | Pinned build, a release signed in the fleet's vault, SBOM, recovery and an image without a secret |
| SEC-WP09 | ivx-docs / IVX-VAL | Threat ledger, reproducible negative run cases and secure log redaction |
| SEC-WP10 to 14 | see [IVX-SEC-002 §12](IVX_Device_Fleet_and_Owner_Identity_v0.2.md#12-work-packages) | The security engine, its emulated backend, the provisioning program, the fleet's side and the product's side |

## 11. Proposed acceptance tests

All tests are **NOT RUN** under this revision (SEC-T29 to T35 are new with it and belong to IVX-SEC-002) and must be executed in the relevant evidence tier. Stable IDs are for integration with IVX-VAL; a successful fake backend test does not qualify hardware isolation.

| ID | Stimulus | Observable pass requirement |
|---|---|---|
| SEC-T01 | Forged or absent IPC peer identity | Rejected before domain dispatch |
| SEC-T02 | Caller lies about account/principal in payload | Transport identity prevails; denied |
| SEC-T03 | Reuse expired session/epoch/request ID | No re-execution or grant restoration |
| SEC-T04 | Revoke permission after admission, before dispatch | Recheck denies; zero dispatch |
| SEC-T05 | Remove or replace the vehicle's account mid-task, card and phone sync | No data, action or lease of the former account |
| SEC-T06 | Deny PBAP but retain HFP | Basic calls work, no contacts shown |
| SEC-T07 | Revoke PBAP/MAP during transfer and deliver callbacks during cleanup and afterward | Zero old-revision publishes, cache writes or disclosures, including after restart |
| SEC-T08 | MAP body requested without eligible open | Zero speculative body fetch |
| SEC-T09 | Untrusted WebView calls privileged native bridge | Denied at actual renderer/OS boundary |
| SEC-T10 | Persona view crashes or a client other than the admitted view connects to `panel.v1` | No escalation; the other client is refused; native works |
| SEC-T11 | Card includes QML/HTML/URL as executable action | Schema reject, zero domain dispatch |
| SEC-T12 | Nina FSTTM grants itself microphone | AUD and actual capture backend deny |
| SEC-T13 | Unprivileged process opens ALSA/raw mic | OS/graph enforcement denies access |
| SEC-T14 | Ring with active or pending Nina or projected capture, then decline or answer with delayed release | Zero call capture before answer or verified release, zero overlap, no conversational reopening for either assistant without fresh activation and authorization |
| SEC-T15 | Hardware/software privacy mute | All capture revoked until eligible regrant |
| SEC-T16 | A write that the gateway does not allow, asked by Nina, a dial and QML; and a write outside the plugin's signed scope | The first is refused by the gateway, the second before it; zero effect on the vehicle; the refusal is said and no other road is tried |
| SEC-T17 | Simulated endpoint accidentally points to live gateway | Automatic refusal and separate identity |
| SEC-T18 | Stale or forged vehicle speed suggests parked | Conservative unknown driving policy |
| SEC-T19 | Deliver an old detent, then a queued operation after revoking its binding. Forge a new request ID with the old grant. | Zero backend effects under the revoked grant. One eligible operation under the fresh applied revision. |
| SEC-T20 | Old projection session attempts capture/input | Rejected pending fresh scope |
| SEC-T21 | Unsigned, wrong-fleet, incompatible or below-the-floor image or bundle | Rejected before activation, with the reason reported |
| SEC-T22 | Cut power during migration/activation | Compatible package/data recovery or isolation |
| SEC-T23 | Image contains demo key or open debug service | Release security gate fails |
| SEC-T24 | Diagnostic error with synthetic sensitive data | Logs/artifacts redacted |
| SEC-T25 | Remove the vehicle's account; reset to factory state | The account's secrets, Nina's memory and kept content are gone, verified after restart; the unit's identity stays |
| SEC-T26 | Disable cloud access mid-transfer | Account for prior transfers and uncertainty, verify cutoff, zero unauthorized egress after enforcement |
| SEC-T27 | Duplicate supervisor or overly privileged local service | Deployment/policy gate fails |
| SEC-T28 | Crash between invalidation and cleanup, then deliver an old result | New epoch and reauthorization before access, no restored sensitive view or stale grant |
| SEC-T29 | Enrol a unit on the provisioning cable | Its keys are made in the security zone; no private key in the image, on the station or on the wire |
| SEC-T30 | Scan the unit from the public zone and from the fleet zone | Nothing answers on the public zone; on the fleet zone only com, and only to a certificate of the fleet with the role of the call |
| SEC-T31 | Inspect a built image | No key, token, account sign-in or passphrase in it |
| SEC-T32 | Revoke a unit in the register | The update server and the model's gateway stop serving it at once |
| SEC-T33 | Ask a production unit for a shell: with a password, with an installed key, with a certificate outside service mode | Each refused |
| SEC-T34 | A program that is not its principal asks the engine for another's key or secret | Refused |
| SEC-T35 | An update, and a way back from one | Unit id, keys, certificates, the floor and the account's secrets unchanged |

## 12. Architecture decisions and open qualification gates

| ADR | Decision | Status |
|---|---|---|
| SEC-ADR-001 | Keep L6 intelligence, L8 attention, L7 rendering and domain authorization separate | Inherited from SW/HMI/AI/EXP |
| SEC-ADR-002 | Authenticate transport peer and authorize every resource operation at service | Inherited direction; enforcement unverified |
| SEC-ADR-003 | Epoch-, account-, purpose- and resource-scoped grants | Proposed detail |
| SEC-ADR-004 | Central audio capture enforcement; no FSTTM proxy privilege | Inherited AUD/AI |
| SEC-ADR-005 | Content WebView, persona view and QML privilege boundaries | Inherited HMI direction (persona per HMI-ADR-030); runtime proof open |
| SEC-ADR-006 | Session-scoped personal phone access and revocation | Inherited CON; persistence open |
| SEC-ADR-007 | Minimized Nina context projection and retention boundary | Inherited AI; privacy defaults open |
| SEC-ADR-008 | The vehicle's gateway is the authority over writes, by the vendor's choice; separate simulator identity | Product owner, 26 December 2026; replaces the read-only live vehicle |
| SEC-ADR-009 | Releases are signed in the fleet's security vault; one admission on the unit; Theia package recovery | Product owner, 26 December 2026 (IVX-SEC-002) |
| SEC-ADR-010 | Privacy-minimized audit/evidence | Proposed detail |
| SEC-ADR-011 | Removing or replacing the vehicle's account revokes temporary privileges and erases its data | Product owner, 26 December 2026; the identity is defined in IVX-SEC-002 §5 |
| SEC-ADR-012 | Failure to prove enforcement blocks product qualification | Proposed validation gate |
| SEC-ADR-013 | One profile and one Google account that the owner makes for the vehicle; everyone in the cabin has authority; no change of user, no guest mode | Product owner, 24 and 26 December 2026 |
| SEC-ADR-014 | Unit, fleet and people's identities, the security zone with its engine and the security vault follow the Perotheia security model | Product owner, 26 December 2026 (IVX-SEC-002) |
| SEC-ADR-015 | The cloud that serves Nina's model is inside the car's boundary; a unit's credential for it comes from the fleet's own gateway | Product owner, 25 and 26 December 2026 |
| SEC-ADR-016 | Who owns a vehicle is outside provisioning and outside IVX; provisioning assigns the VIN only | Product owner, 26 December 2026 |

| Open item | Accountable discipline | Required review evidence |
|---|---|---|
| Actual service IPC, authenticated peer, process sandboxes | PLT / API / SEC | Inventory and denial tests on chosen AGL image |
| The security engine on each target | DEV / PLT / SEC | The emulated backend's first scenario (IVX-SEC-002 §9, case 0); the production hardware's zone from the hardware team |
| Nina memory store, cloud flows, export/delete | AI / Nina owner / SEC | Actual code/provider/source audit and user controls |
| Consent and retention policy, legal basis, applicable region | Product / Privacy / SEC | Signed data inventory and product review |
| Content WebView sandbox and URL policy; persona view `panel.v1` channel authentication | HMI / PLT / SEC | Actual target renderer attack suite |
| ALSA/PipeWire, HFP and call capture bypass enforcement | AUD / PLT | Actual audio graph/OS permission tests |
| Actual KUKSA ACL, trusted VSS mapping, the gateway's allow-list | VEH / PLT | Gateway evidence: allowed writes pass, others are refused |
| Android Auto approved data/viewport behavior (CarPlay is not in this release) | CON / SEC | Separate lawful receiver evidence |
| Signing in the vault, the floor, migration, base-OS repair | PLT / SEC | Refusal of unsigned, wrong-fleet and older releases; real target power-cut reports |
| Logging, deletion, incident response and data subjects | Product / SEC / VAL | Approved policy and reproducible evidence |

**Cross-document trace:** AI §§4/10–11 (agent privacy and typed action); AUD §§9/13 (capture), VEH §§5–6/9 (vehicle), CON §§3/7 (phone grants), HMI §§5/9 (WebViews/cards), EXP §§5–7/11–13 (L8 attention), PLT §§5–6 (lifecycle and OTA), IMP §§6–9 (CI/release). IVX-VAL owns the evidence plan, IVX-API must finalize exact wire/identity contracts.

**Revision 0.1** · Reviewed requirements include permission fencing, backend enforcement, both assistants and unanswered calls. The 28 security cases remain planned.

**Revision 0.2** · The product owner's decisions of 24 to 26 December 2026: one profile and one account that the owner makes for the vehicle, with no change of user; the vehicle's gateway as the authority over writes in place of a read-only vehicle; Nina's model's cloud inside the boundary; device, fleet and key matters moved to IVX-SEC-002 on the Perotheia security model. SEC-P03, P06, P10, P11, P13 and P16 are reworded, SEC-P17 is new; SEC-T05, T16, T21 and T25 follow; SEC-T29 to T35 and SEC-ADR-013 to 016 are new.
