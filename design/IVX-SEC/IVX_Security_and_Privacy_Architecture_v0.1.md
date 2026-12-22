# IVX — Security & Privacy Architecture

| Document control | Value |
|---|---|
| Identifier | **IVX-SEC-001** |
| Version | **0.1 — 20 December 2026** |
| Status | Reviewed security and privacy requirements · target enforcement and privacy approvals pending |
| Parent | [IVX-SYS-001 v0.6](../../system/IVX-SYS-001/) and [IVX-SW v0.4](../IVX-SW/IVX_Software_Stack_v0.4.md) |
| Related | [AI](../IVX-AI/IVX_Intelligence_Architecture_v0.1.md), [HMI](../IVX-HMI/IVX_HMI_Architecture_v0.2.md), [EXP](../IVX-EXP/IVX_Experience_Orchestration_v0.2.md), [AUD](../IVX-AUD/IVX_Audio_Architecture_v0.1.md), [VEH](../IVX-VEH/IVX_Vehicle_Integration_v0.1.md), [CON](../IVX-CON/IVX_Connectivity_v0.1.md), [PLT](../IVX-PLT/IVX_Platform_and_Deployment_v0.1.md), [IMP](../IVX-IMP/IVX_Implementation_Roadmap_v0.2.md) |
| Responsibility | Cross-repository security design coordination; each service owner enforces its own resource controls |
| Targets | Q6A product prototype, Raspberry Pi 4 development, isolated host simulator |

## 1. Purpose, authority and constraints

IVX is a soft-real-time AGL infotainment system. It is not the independent vehicle instrument cluster or the controller for safety-critical vehicle actuation. It supports a persistent agentic Nina experience, native Qt/QML apps, Nina's native persona view (constrained to `panel.v1`), external content, two physical ESP32 dial controls, audio capture, a connected phone, required CarPlay and Android Auto capabilities and read-only vehicle observations from the existing gateway and KUKSA/VSS. Security MUST preserve **native operation without Nina**, rather than turning Nina into the privileged execution or identity authority.

**Established parent boundaries:** L6 Nina reasons; L8 Experience arbitrates attention and bindings; L7 HMI renders; L5 service owners authorize and execute; IVX-AUD alone enforces capture/focus; IVX-VEH live access is read-only; IVX-PLT records one restart owner per process and Theia coordinates deployed package transactions. An agent request, QML card or dial event grants **no** execution permission. This document consolidates these boundaries and proposes security control details.

**Scope of evidence:** Reviewed architecture documents establish intentions and requirements. They do not prove OS sandboxing, hardware key storage, secure boot, microphone isolation, correct TLS, privacy-law compliance or authenticated deployment. This draft must not be interpreted as certification, an accepted retention policy or completed hardware verification.

## 2. Normative security and privacy principles

| ID | Proposed requirement or inherited constraint |
|---|---|
| SEC-P01 | A card, voice command, agent plan or dial event MUST NOT authorize a domain operation merely by being presented. |
| SEC-P02 | Domain owners SHALL authenticate the actual peer through the chosen IPC/OS transport and enforce authorization immediately before dispatch. |
| SEC-P03 | Access SHALL be constrained by principal, active profile, purpose, resource, operation, provider/session epoch, permission revision and expiry. |
| SEC-P04 | Unknown schema, stale session, revoked privilege, missing grant or failed backend isolation SHALL fail closed. |
| SEC-P05 | IVX-AUD remains the only capture/focus authority. FSTTM conversation floor, Nina animation or HMI policy cannot issue a mic grant. |
| SEC-P06 | Live vehicle writes remain forbidden, including climate/comfort; exactly zero control frames may leave IVX. Simulation is visibly separate. |
| SEC-P07 | Phone pairing/HFP is not PBAP, MAP, location or Nina-context consent; each personal-data scope is independent. |
| SEC-P08 | Nina receives only legitimate, minimized, provenance-bearing context, not a bulk copy of the contact book or raw VSS feed. |
| SEC-P09 | Native QML, Nina's admitted native persona view and untrusted external content have separate privilege and storage boundaries. |
| SEC-P10 | Profile change, logout, consent revocation, provider loss, OTA quiescence and restart clear affected transient authority and late callbacks. |
| SEC-P11 | Releases require pinned sources, licensing review, signed compatible packages and verified Theia recovery; rootfs A/B is not presumed. |
| SEC-P12 | Diagnostic records are minimized, access-controlled and redact voice, contacts, messages, credentials and precise trajectories. |
| SEC-P13 | Optional cloud/service processing has a defined purpose and explicit applicable permission, egress control and truthful offline behavior. |
| SEC-P14 | The separate cluster remains final owner of mandatory display; supplementary guidance has receiver-controlled expiry. |
| SEC-P15 | Security acceptance requires negative authorization, denial, revocation, replay and privacy tests, not only positive demonstrations. |
| SEC-P16 | Device/user/phone/agent/service identities are distinct; display name, mutable Bluetooth address and caller JSON fields are not proof. |

## 3. Threat model and trust boundaries

### 3.1 Threat actors and assets

| Asset | Protection goal | Representative failure or attack |
|---|---|---|
| Microphone, call audio, AEC reference | Capture only for authorized purpose and current session | WebView accesses ALSA directly, projected assistant reopens after call |
| Phone contacts, messages, call metadata | Restrict PBAP/MAP, profile, peer and retention | Old callback displays contacts after consent revocation |
| Nina memory, account and task journal | Purpose separation, deletion and no implicit data export | Agent tool exfiltrates task memory or copied vehicle context |
| Navigation routes and positions | Scoped access and egress permission | Hidden upload or cross-profile route history disclosure |
| Vehicle data and actuator boundary | Authentic fresh readings, no control path | Forged speed suggests parked, simulated control reaches live gateway |
| Local services and IPC | Caller authentication, request deduplication and rate limits | Process claims an administrative principal in JSON |
| Web content, persona and native cards | No privilege escalation via rendering or malformed data | URL as command, arbitrary QML injection, bridge abuse |
| Rotary controls and firmware | Stable identity/session and no wrong-target gesture | Old detent applied under newly bound map zoom |
| Package signer, image and firmware | Authenticity, compatibility and safe recovery | Compromised signer or stale package/data pairing |
| Diagnostics and CI artifacts | Minimal data, controlled access | Phone numbers, raw audio, secrets or location traces in public logs |

Threat actors considered: unauthorized local process, untrusted web content, malicious or compromised network service, unexpected/hostile phone or USB device, overprivileged Nina tool, compromised update publisher and person using another profile. Invasive physical attacks, hardware assurance levels and a full vehicle threat-and-risk assessment remain **open**.

### 3.2 Logical boundaries

The user/guest profile and platform principal registry are the trust roots **to be implemented**, not presumed working. L7/HMI and L6/Nina are clients of typed domain services. L8 Experience can admit presentation or grant a temporary dial **binding** but not media, phone, microphone or vehicle privilege. The service owner authenticates and rechecks every request. IVX-CON binds phone capability to its selected peer and current session. IVX-VEH owns KUKSA read scopes and freshness. Theia owns signed package transaction verification. A separate cluster accepts only bounded optional guidance through its own interface.

| Boundary | Allowed data flow | Rejected bypass |
|---|---|---|
| Nina → L5 | Scoped capability discovery, typed action with correlation and expiry | Agent-generated shell, broad API token, unverified execution |
| Nina → L8/L7 | Semantic presentation offer, task context, persona state | Executable QML/HTML or unbounded background control takeover |
| HMI → L5 | Authenticated typed semantic operation | Raw bus/ALSA/KUKSA access from untrusted renderer |
| HMI ↔ peripheral host | Physical ID, fresh USB session, sequenced gesture, applied binding ack | Stale event under a new capability |
| Phone → IVX | Scoped HFP/A2DP/AVRCP/PBAP/MAP by grants | Contacts or messages inferred from mere pairing |
| KUKSA → permitted client | Selected signals with age/quality/source | Blanket path access or any live write dispatch |
| External WebView → host | Sandboxed display and restricted navigation | Privileged native bridge, raw mic, contacts, filesystem |
| Publisher → Theia | Signed, pinned compatible package set and schema evidence | Wrong-target, unsigned, incompatible or unauthorized package |
| Domain service → diagnostics | Minimal pseudonymous operation outcomes | Personal payload, credentials, raw sensor history |

## 4. Identity, authorization and session contract

Distinct identities: device/vehicle, local occupant profile, paired phone, Nina account/persona/task, and OS service principal. Driver identity cannot be inferred from seat occupancy or the active phone. Login and multi-occupant policies remain open.

**Proposed authorization context:** authenticated transport principal; active local profile epoch; verified service session; purpose/capability; resource/target; consent/permission revision; expected domain state revision; request ID; deadline; optional vehicle identity and policy decision reason. Correlation IDs and profile strings are **not credentials**.

A valid operation follows: authenticate caller at transport → validate typed schema/version, resource identity and bounds → authorize current purpose/profile/permission → confirm current provider/service epoch, deadline and expected revision → dispatch once to service owner → return admission and correlated effect outcome. A rendered confirmation is not backend execution authority. Recheck mutable preconditions at dispatch. If the provider has received a non-idempotent request and crashes, mark it **UNCONFIRMED**, reconcile current state and never blindly retry. Session-restricted deduplication must reject a reused ID with different content.

### 4.1 Profile and session invalidation

On profile switch, logout or vehicle change, atomically close admission and invalidate the affected profile generation before any cleanup. Apply §5.1 to grants, audio capture, cards, Nina projections, bindings and affected phone data. Reauthenticate and obtain current snapshots. A restored journal cannot renew a microphone, projection or vehicle grant.

Production services run under least-privilege process identities. A service's display name, executable path or JSON claim alone is not enough for authorization. The actual AGL/Theia IPC and peer credential mechanism must be inventoried under IVX-PLT/IVX-API; do not assume gRPC, D-Bus or a specific broker is deployed. If ALSA or KUKSA access-control bypass remains possible, a claimed client-level denial does **not** close the security test.

## 5. Personal-data inventory, consent and lifecycle

| Class | Owner | Proposed allowed purpose | Review item |
|---|---|---|---|
| Microphone samples and ASR transcripts | IVX-AUD/Nina processor | Current authorized conversational or wake session | Local/cloud transfer, raw/transcript retention, opt-in and delete |
| Nina personal facts and task memory | Nina external owner | Permitted continuity for active Nina profile | Categories, retention, export/deletion and remote sync |
| Contact list, call log, messages | CON + L5 Phone/Contacts | Explicitly granted phone/profile and feature | PBAP/MAP scopes, cache lifetime, consent and forgetting |
| Position, searches and routes | Navigation domain | Requested map/guidance with bounded age | Remote geocoding egress, storage and history policy |
| Cabin/vehicle observations | VEH | Selected authorized VSS projection | Signal catalog, freshness, cross-vehicle scope |
| Profile settings, HMI preferences | Settings/L8 | Validated user preferences and current activity | Persistence by owner; do not persist prior grants |
| Pairing credentials and service keys | CON/PLT | Authenticated link and service operation | Per-board protected storage, rotation, wipe |
| Projection metadata | CON and permitted receiver | Current approved session and viewport | Vendor scope, actual storage and license |
| Event logs and crash dumps | PLT/diagnostics | Health, secure troubleshooting | Redaction, retention, access and disclosure |
| CI/lab fixture data | VAL/runner owner | Reproducible tests | Synthetic values, artifact restrictions and deletion |

**Proposed privacy baseline, not an accepted decision:** session-scoped phone personal data, no speculative MAP message-body fetch, opt-in transcript/history retention, no automatic cloud upload and minimum technical diagnostics. Specific durations, consent/legal bases, localization and deletion guarantees require product/privacy review plus inspection of deployed Nina and provider behavior. Avoid any “local-only” promise until ASR/TTS, Nina inference, maps, telemetry and vendor receivers have been audited.

### 5.1 Revocation and deletion contract

1. **Invalidate first.** Atomically stop new admissions and advance the affected permission revision. Every read, publish, cache write, stream delivery and egress handoff checks the current revision at its commit point, serialized with revocation. A callback queued under an old revision cannot commit even during cleanup.
2. **Enforce and verify.** Revoke backend access and capture, cancel or drain transfers and record the time each authority confirms enforcement. Block new local work immediately. Report pending or failed enforcement honestly and isolate the affected path when proof is unavailable. A cancellation request alone proves neither cessation nor recall.
3. **Reconcile.** Account separately for data already sent, in-flight work, observed effects and unresolved effects. After verified enforcement require zero further unauthorized egress. Never report that data already delivered was recalled. Mark a possible irreversible effect without proof as `UNCONFIRMED`.
4. **Clean and recover.** Remove subscriptions, sensitive rows, caches and derived views. Verify local cleanup against the store inventory after restart and profile switch. Persist the revocation or require fresh authorization on recovery before allowing access. Remote deletion requires provider confirmation. Export and deletion remain subject to the current identity and purpose.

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

Nina stays a general-purpose black-box agent; Metis and Pi reasoning do not own service privileges. Tool capabilities are named, typed and filtered by profile/purpose, with outcomes distinct from request acceptance. A background task cannot retain old contacts/vehicle scopes or a temporary dial lease across epochs. No raw personal stream is copied into Nina memory just because Nina may remember conversations.

## 7. Qt/QML, WebViews, peripherals and projection

Persona: Nina's **native Qt Quick view** (HMI-ADR-030), a separate process started and supervised by the System UI under `ivx.persona/1` (HMI-ADR-031). It reaches Nina only over the typed gRPC `panel.v1` contract. That channel SHALL be authenticated, and it is not yet: the published presenter defaults to loopback TCP `127.0.0.1:8771` with a token taken from the environment or the command line ([audit](../../research/nina/automotive-split.md)), and loopback TCP carries no peer identity. Required before admission: a Unix socket in a directory only the agent and the presenter can reach, with the peer checked by `SO_PEERCRED`, and no token in the environment or arguments. It has no vehicle interface, no capture authority (capture stays with IVX-AUD) and no web engine. Its desktop-only parts are excluded from the car build: account profiles, the senses (loudness and direction from the microphones) and the test probe. Persona minimization changes visibility, not Nina runtime or capture permission. A crash must not disable native controls.

External content: a **separate isolated WebView profile** with independent cookies/storage, constrained navigation/download/file schemes and no privileged bridge. Treat retrieved web data as untrusted even if Nina quotes it. Target Qt engine availability, actual sandbox behavior and rendering-memory budget remain open.

Cards: native QML from a closed component registry, populated by validated structured data. Action IDs bind presentation, authenticated owner/activity, selected option, profile, provider session, revision and expiry. Reject arbitrary executable content and stale/duplicated confirmation. Card selection is not authorization.

Peripherals: existing HAL is authoritative. Firmware gives stable physical identity and generic detents/touch. L8 CBM owns dynamic capability binding; L7/peripheral host establishes a verified feedback/input synchronization barrier. A dial face or USB event cannot authorize vehicle control. The domain owner must verify the active policy grant independently at dispatch. Bind it to the authorized caller, control, device session, applied revision, L8 epoch, resource, operation and expiry. Reject delayed commands after withdrawal even if they carry an earlier valid receipt. Reconnect requires a fresh session and grant.

Projection: CarPlay and Android Auto remain separate required but **unqualified** receiver paths; each must establish licensed capabilities, approved viewport and input scope. Lost receiver sessions revoke visual/input/capture offers and return to eligible native controls without resurrecting stale mic or data grants.

## 8. Vehicle isolation and update trust

Vehicle: the existing external FlexRay gateway supplies authorized KUKSA/VSS *read* observations. Include provenance, units, quality, expiry and path mapping. Unknown/stale speed is never equivalent to parked. **Any** live climate actuator request from Nina, card, dial or native app returns DENIED or UNAVAILABLE_READ_ONLY with **zero outbound writes**, enforced at gateway capability policy, not only disabled QML. Simulator identity, credentials, transport and visible labels must be distinct from live deployment. The external mandatory cluster independently composes warnings and telltales.

Platform: pin AGL/Yocto, BSP, app and approved vendor revisions in the integration manifest; inventory licenses/SBOM, artifact hashes and production credentials. Signing keys remain outside untrusted PR CI. Mender delivers artifacts and checks its own artifact signature. Theia UCM SHALL verify signed package sets and compatibility before activation against the trust anchors that the Perotheia runtime manages. That verification is what authorizes activation; Mender's artifact signature protects delivery only. (The verification hook is unfinished at the pinned Theia revision, see IVX-PLT-003 §9.); it quiesces service owners, journals migration and checks health before resuming writes. A reversible migration restores the matching package/data pair; an irreversible one needs verified forward recovery or isolation. Package transaction recovery **does not** prove base OS, bootloader or rootfs A/B recovery.

Target-specific gates: platform process/IPC isolation; actual key storage and rotation; build signature and anti-rollback policy; production debug defaults; Qt sandbox, PipeWire graph access, KUKSA ACL and Q6A/Pi boot recovery must all be inspected. Formal AUTOSAR or product safety/security certification is **not** established by these documents.

## 9. Diagnostics, incident handling and security CI

Proposed log envelope: source service; event category; monotonic source time; pseudonymous profile/session; policy revision; request correlation; decision and reason; non-sensitive evidence reference. Access and retention policy is explicitly pending. Redaction tests shall attempt to inject synthetic contacts, recordings, transcripts, phone numbers, GPS and tokens into exceptional error paths.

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
| SEC-WP06 | ivx-vehicle | Scoped read-only VSS, simulator separation, zero-live-dispatch enforcement |
| SEC-WP07 | Nina adapter / ivx-experience | Task and tool scope, expiring presentation/binding leases, profile revalidation |
| SEC-WP08 | ivx / meta-ivx / meta-ivx-bsp | Pinned build, signing, SBOM, Theia recovery and secrets governance |
| SEC-WP09 | ivx-docs / IVX-VAL | Threat ledger, reproducible negative run cases and secure log redaction |

## 11. Proposed acceptance tests

All tests are **NOT RUN** under this revision and must be executed in the relevant evidence tier. Stable IDs are for integration with IVX-VAL; a successful fake backend test does not qualify hardware isolation.

| ID | Stimulus | Observable pass requirement |
|---|---|---|
| SEC-T01 | Forged or absent IPC peer identity | Rejected before domain dispatch |
| SEC-T02 | Caller lies about profile/principal in payload | Transport identity prevails; denied |
| SEC-T03 | Reuse expired session/epoch/request ID | No re-execution or grant restoration |
| SEC-T04 | Revoke permission after admission, before dispatch | Recheck denies; zero dispatch |
| SEC-T05 | Switch profile mid-task, card and phone sync | No old-profile data, action or lease |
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
| SEC-T16 | Live climate command from Nina, dial and QML | Exactly zero vehicle control writes |
| SEC-T17 | Simulated endpoint accidentally points to live gateway | Automatic refusal and separate identity |
| SEC-T18 | Stale or forged vehicle speed suggests parked | Conservative unknown driving policy |
| SEC-T19 | Deliver an old detent, then a queued operation after revoking its binding. Forge a new request ID with the old grant. | Zero backend effects under the revoked grant. One eligible operation under the fresh applied revision. |
| SEC-T20 | Old projection session attempts capture/input | Rejected pending fresh scope |
| SEC-T21 | Wrong-target/unsigned/incompatible OTA set | Rejected before activation |
| SEC-T22 | Cut power during migration/activation | Compatible package/data recovery or isolation |
| SEC-T23 | Image contains demo key or open debug service | Release security gate fails |
| SEC-T24 | Diagnostic error with synthetic sensitive data | Logs/artifacts redacted |
| SEC-T25 | Export/delete/logout personal profile | Verified local scope and restart readback |
| SEC-T26 | Disable cloud access mid-transfer | Account for prior transfers and uncertainty, verify cutoff, zero unauthorized egress after enforcement |
| SEC-T27 | Duplicate supervisor or overly privileged local service | Deployment/policy gate fails |
| SEC-T28 | Crash between invalidation and cleanup, then deliver an old result | New epoch and reauthorization before access, no restored sensitive view or stale grant |

## 12. Architecture decisions and open qualification gates

| ADR | Decision | Status |
|---|---|---|
| SEC-ADR-001 | Keep L6 intelligence, L8 attention, L7 rendering and domain authorization separate | Inherited from SW/HMI/AI/EXP |
| SEC-ADR-002 | Authenticate transport peer and authorize every resource operation at service | Inherited direction; enforcement unverified |
| SEC-ADR-003 | Epoch-, profile-, purpose- and resource-scoped grants | Proposed detail |
| SEC-ADR-004 | Central audio capture enforcement; no FSTTM proxy privilege | Inherited AUD/AI |
| SEC-ADR-005 | Content WebView, persona view and QML privilege boundaries | Inherited HMI direction (persona per HMI-ADR-030); runtime proof open |
| SEC-ADR-006 | Session-scoped personal phone access and revocation | Inherited CON; persistence open |
| SEC-ADR-007 | Minimized Nina context projection and retention boundary | Inherited AI; privacy defaults open |
| SEC-ADR-008 | Read-only live vehicle and separate simulator identity | Inherited VEH |
| SEC-ADR-009 | Separate signing and Theia package recovery | Inherited PLT; trust technology open |
| SEC-ADR-010 | Privacy-minimized audit/evidence | Proposed detail |
| SEC-ADR-011 | Profile switch revokes temporary privileges | Inherited direction; exact identity open |
| SEC-ADR-012 | Failure to prove enforcement blocks product qualification | Proposed validation gate |

| Open item | Accountable discipline | Required review evidence |
|---|---|---|
| Actual service IPC, authenticated peer, process sandboxes | PLT / API / SEC | Inventory and denial tests on chosen AGL image |
| Hardware key stores, secure boot and credential recovery | DEV / PLT / SEC | Pi4/Q6A capability and measured behavior |
| Nina memory store, cloud flows, export/delete | AI / Nina owner / SEC | Actual code/provider/source audit and user controls |
| Consent and retention policy, legal basis, applicable region | Product / Privacy / SEC | Signed data inventory and product review |
| Content WebView sandbox and URL policy; persona view `panel.v1` channel authentication | HMI / PLT / SEC | Actual target renderer attack suite |
| ALSA/PipeWire, HFP and call capture bypass enforcement | AUD / PLT | Actual audio graph/OS permission tests |
| Actual KUKSA ACL, trusted VSS mapping, read-only path | VEH / PLT | Gateway evidence, blocked writes |
| CarPlay and Android Auto approved data/viewport behavior | CON / SEC | Separate lawful receiver evidence |
| Signing, downgrade, migration, base-OS repair | PLT / SEC | Real Theia and target power-cut reports |
| Logging, deletion, incident response and data subjects | Product / SEC / VAL | Approved policy and reproducible evidence |

**Cross-document trace:** AI §§4/10–11 (agent privacy and typed action); AUD §§9/13 (capture), VEH §§5–6/9 (vehicle), CON §§3/7 (phone grants), HMI §§5/9 (WebViews/cards), EXP §§5–7/11–13 (L8 attention), PLT §§5–6 (lifecycle and OTA), IMP §§6–9 (CI/release). IVX-VAL owns the evidence plan, IVX-API must finalize exact wire/identity contracts.

**Revision 0.1** · Reviewed requirements include permission fencing, backend enforcement, both assistants and unanswered calls. The 28 security cases remain planned.
