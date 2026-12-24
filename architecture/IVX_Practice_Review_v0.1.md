# IVX architecture checked against practice v0.1 — an AI agent on board

**Second iteration · 22 December 2026 · engineering review**

The [original report](https://github.com/ivx-dev/ivx-docs/blob/6c6c308f5da91432fb7ba6c228fdd48299701ffe/architecture/IVX_Practice_Review_v0.1.md) preserves the implementer's 9–22 December observations, recommendations and line references against `6aaf6c3`. This revision applies the [review handoff](https://github.com/ivx-dev/ivx-docs/blob/33873405d4174d5e4eae43c7bb185985ab1bf312/architecture/IVX_Practice_Review_v0.1.md#architecture-review--second-iteration-instructions-22-december-2026). It retains the finding IDs. Its dispositions supersede earlier recommendations. Existing baselines and release gates stand. [Docs #14](https://github.com/ivx-dev/ivx-docs/pull/14) at `9890f70` was a separate proposal at the time of this review; it merged on 22 December (`403f5c1`), as did ivx-hmi #4 (`b95941d`). A third, independent review on 22 December then corrected the normative documents in place; its contract findings are [D1–D10](interfaces/v0.1/README.md#defects-found-by-composing-the-traces--22-december-2026).

## Review result

**Hold release.** First demonstrate exclusive microphone authority, zero unauthorized vehicle writes and UCM admission before activation. In parallel, identify the automotive product artifacts and their licences. Then prove a compatible installation and actual surface placement in the AGL image. Host tests establish useful lifecycle behavior. They cannot close any of these target gates.

### Evidence and its limits

| Ref | Evidence | What it establishes |
|---|---|---|
| H3 | [ivx-hmi #3](https://github.com/ivx-dev/ivx-hmi/pull/3), [host CI](https://github.com/ivx-dev/ivx-hmi/actions/runs/50916858342) at [d551f13](https://github.com/ivx-dev/ivx-hmi/commit/d551f133a9ace85b040466fd5fb167d3925da552), identical tree merged at [75d179e](https://github.com/ivx-dev/ivx-hmi/commit/75d179e9b1d2de25859dc1b431cc8794e77c584a) | Offscreen Qt System UI, C++ Reference L8 and IVI Core in one process. Trusted feature libraries with Core-managed backend processes. UI-P01–05 and L8-P01–05 are host evidence. L8-P07 is structural. Nina region is a placeholder here. |
| H4 | [ivx-hmi #4](https://github.com/ivx-dev/ivx-hmi/pull/4), [initial review](https://github.com/ivx-dev/ivx-hmi/pull/4#pullrequestreview-6456561463) at `1c5e943`, [follow-up source](https://github.com/ivx-dev/ivx-hmi/commit/f1dac026773de2bebe7c04bdc58cbcfc90ff8ee9) and [passing host CI](https://github.com/ivx-dev/ivx-hmi/actions/runs/51024149556) | Candidate System UI starts a separate presenter via `ivx.persona/1`. The follow-up validates visibility and the visible rectangle, adds timeouts and delays backoff reset until healthy. Host fixture and child reports cannot attest Wayland placement, trusted identity or real capture isolation. |
| N | [Pinned Nina audit and build evidence](../research/nina/automotive-split.md) | Published car Qt presenter and manifest, five host tests with fixture coverage, client/server schema comparison, historical and current Live packaging. Common core, car agent, composed ontology and target package set remain unverified. |
| D | Implementer's nested X demo, `nina-kiosk/qt` at `a0ffdda`, fake panel | Reported window 370×336 at (910,64) below a 64 px header. Same PID across minimize/restore, visible and hidden restarts, Radio unaffected. Screenshots unavailable. Earlier `6d6b49b` drew tool cards over the face. Neither run tested Director loss. |
| Q | Implementer's local `meta-ivx-emu` and `ivx-emu/emu` report | AGL 22.0.1 amd64 QEMU, 1280×400@60, RPM, Mender, Theia, development PKI, ivx-shell and `nina-core` 0.7.1. KUKSA 0.7.1 with 1291 VSS 6.0-agl leaves, simulator and two 240×240 Godwit dials. Layer revisions, image digest and run artifacts unavailable. Q findings require reproduction. |
| G3 | Implementer's `ivx-qml-grpc-check` through QEMU NAT | 150/150 delivered, roughly 45% of stream events before unary replies. Evidence of reordering only. Only the server can establish which events the snapshot already contains. |
| B | Board and vehicle | No new evidence on panel wiring, GPU, touch, acoustic behavior, radio links, gateway validity, timing or physical effect. |

### Ten cross-cutting findings

| ID | Observed fact or reported evidence | Architecture gap and disposition | Register links |
|---|---|---|---|
| X1 | H3, H4 and N describe different revisions and artifacts. | Keep one mandatory logical Nina. The earlier conclusion of exactly two deployables is superseded. Identify runtime dependencies and supervision independently of source and package count. | HMI-R01–05, AI-R01–02/20, PLT-R05–06, EXP-R05/12/19 |
| X2 | Q reports the older Live package and obsolete kiosk. N verifies the staged presenter. Live reverted its tagged server build to HTTP only. | Deployment blocker. Reproduce the target build, endpoint, startup and upgrade before removing kiosk dependencies. | AI-R03–04, HMI-R06 |
| X3 | Q reports ivx-shell binding v4 fullscreen. H4 validates a client reply. | Placement blocker. Prefer System UI as sole shell client. Verify protocol, compositor and focus on the pinned target. No sufficiency claim for v9 or v11. | HMI-R02, PLT-R03–04, EXP-R08, SEC-R07 |
| X4 | Live panel methods can change screen state. | Restrict persona content. Screen-local state cannot authorize cards, media or service actions. L8 admits offers without writing the desktop screen record. | EXP-R01–03/09, AI-R08–09, HMI-R07–08, PLT-R16, API-R05, SEC-R10 |
| X5 | Reported desktop capture and graph manipulation can compete with IVX-AUD. | **Release blocker.** One capture grant, graph and AEC owner. Prove denial, revocation and truthful indicators. | AUD-R01–03, AI-R06–07, EXP-R10, HMI-R13, SEC-R09 |
| X6 | Q reports direct RPM and Theia activation paths. | **Release blocker.** Independent delivery can preserve a compatible installed group. Mender delivers. UCM controls admission, activation and recovery. | PLT-R01–02/07–12/14, API-R01/04, AI-R11, SEC-R03 |
| X7 | H3 uses a Bazel host SDK. N uses a separate CMake build with QtGrpc. | Qualify both against shared sources and contracts. Prove target ABI, modules, paths and reproducibility beyond matching a Qt minor. | HMI-R10, PLT-R13, IMP-R02, VAL-R02 |
| X8 | H3 exercises reentrancy, generation fencing and measured layout. G3 demonstrates transport reordering. | Require session identity, stable gesture targets, currency after callbacks, actual application and consistent replay. | EXP-R06–08/13–14, API-R06, AI-R16, HMI-R18, PLT-R15 |
| X9 | Q reports actuator providers, v1 target storage and development credentials. | **Release blocker.** Maintain read-only operation. Isolate simulator providers, deny both API paths and remove development trust. Echo cannot prove effect. | VEH-R01–06, HMI-R16–17, SEC-R04–05, AI-R14, VAL-R03 |
| X10 | H3 is merged. H4, D and Q have different evidence quality. | Track host, AGL virtual target and board runs separately. Never advance a gate based on a report alone. | VAL-R01/04–05, IMP-R01/03–06, PLT-R17–18, EXP-R17–18, HMI-R19 |

## Owner direction and decisions

**Established direction.** Native Qt persona in a separately supervised window, mandatory with L8, independently deliverable through Mender. IVI Core loads card plugins. No cards over the face. IVX owns the Nina automotive product profile, ontology, domain composition, adapters and release policy. Shared source reuse does not require a fork.

| View | Boundary |
|---|---|
| Logical | Nina supplies conversation, semantic context and proposals. L8 owns experience decisions. Services own authorized execution and observed state. |
| Source | The new `nina-car` repository currently builds the presenter named `nina-car`. The older `nina-core` Linux package originates in `nina-live`. See N for the separate common repository, ontology and plugin study. |
| Process | H3 embeds L8 and Core in System UI. H4 supervises the presenter as a child. Q reports a user service for the older agent. Proposed target assigns platform supervision to the host and agent, Core to feature backends and System UI to the presenter. Pin actual process placement before qualification. |
| Update | Describe each delivered artifact, the running processes it affects, compatible neighbors and the recoverable installed set. The manifest, QML, agent, ontology and host contracts may change together even when only one artifact arrives. |

**Decisions 1–7 for owner review.** Directions already given above stand. The following mechanisms and closure tests are proposed.

1. **Presentation.** Keep face, conversation and associated interaction local. Admit all other content through L8 and registered presentations. A typed offer carries request, activity, session, expiry, priority and allowed actions. Return admission or denial. Bind confirmation to actor, current profile, selected action and expiry. Reauthorize at execution. Cancel stale offers. Closing a card cannot implicitly stop a service.
2. **AGL.** Prefer System UI as the single `agl_shell` client under the native compositor. Inspect advertised version, XML and implementation for activation, float, position, split, resize and focus. Associate the surface with the supervised client. Require compositor evidence of actual geometry, visibility, stacking, focus and input routing. If the pinned stack cannot confirm these, keep UI-P06–09 and L8-P06 open.
3. **Audio.** IVX-AUD alone controls the graph, AEC and capture. Deliver only an authorized stream to the automotive agent. Deny direct devices, capture sockets and graph changes to the presenter and unauthorized clients. Derive indicators from AUD. Revoke on calls, profile changes, expiry or loss of authority. Restore UI without restoring capture.
4. **Updates.** Mender stages verified artifacts. UCM checks trust, versions, device compatibility, persistence and recovery set before activation. Hold restarts and new admissions, revoke leases, drain or cancel outstanding work, then switch under one transaction. Bound retries and require sustained health across agent, authenticated panel, presenter and required services. On failure quarantine and reconcile, or recover an admitted compatible set under UCM. A crash loop alone never authorizes rollback.
5. **Mandatory Nina.** Preserve one authoritative L8 decision writer. Metis remains the intended semantic implementation, as a composition of L8's own and not through Nina's Director (owner, 24 December 2026; IVX-EXP Foundation §6.2). H3 is a reference. Reject a permanent duplicate deterministic implementation of every semantic rule. Use the fault model below.
6. **Panel.** Leave HDMI versus DSI unresolved until the actual board, panel, wiring and mode are validated. An emulator output name cannot select a connector.
7. **Distribution.** Reopen the assessment against [source and asset notices](../research/nina/automotive-split.md#decision-7-remains-open). Require the actual dependency graph and release inventory before a licence conclusion.

### Fault model for decision 5

| Lost capability | Continue while independently authorized | Withhold and recover |
|---|---|---|
| Presenter | Native functions and a healthy agent may continue. Show truthful unavailable state. | Remove stale focus and bindings. Restart within budget and revalidate the new surface before acknowledging placement. |
| LLM | Existing locally decidable controls and Director policy | Decline requests needing inference. Expire unfinished requests without replay. |
| Pi loop | Service-owned state and independently healthy policy paths | Suspend agent planning and delegation. Cancel affected tasks and reconcile receipts before new requests. |
| Director | Enforced revocation, expiry, observation and already authorized independent service behavior | Fail closed on new semantic decisions. Fence in-flight decisions. Restore one writer from current snapshots before readmission. |
| Entire agent runtime | Platform supervision, revocation, reconciliation and independently authorized native paths | Withdraw agent offers and capture. Apply Director-loss rules wherever co-hosted. Reauthenticate, establish a fresh session and resynchronize without replay. |

A process being alive cannot by itself establish capability health. If authority is unknown, withhold the dependent operation. No row above qualifies the proposed runtime.

## Findings registers

Each row retains its original location against `6aaf6c3`. **Fact** denotes pinned source or host evidence, **Report** an implementer observation, **Gap** a missing guarantee, **Proposal** a candidate change and **Direction** an owner constraint. The final column groups the disposition by work package below. A recorded correction does not close an implementation gate.

### IVX-HMI

| ID | Original severity | Original location | Assessment | Package |
|---|---|---|---|---|
| HMI-R01 | blocker | Prototype §6 L138 | **Direction** — Separate native persona window under System UI supervision. Host placement D does not qualify Wayland. | A |
| HMI-R02 | major | Prototype §6 L138-140 | **Gap** — Verify the actual agl-shell version, binding owner and supported roles. Propose UI-P10 for expand, minimize and projection coexistence. | C |
| HMI-R03 | major | Prototype §1 L11 | **Direction** — One mandatory component. Drop the assumption that the Pi loop, Director and view must share a plugin or fixed package pair. | A |
| HMI-R04 | major | HMI §4 L88-90; Prototype §3 L101-109 | **Gap** — Define parent death, orphan cleanup and restart ownership separately for the H3 host, feature children, agent and H4 presenter. | A |
| HMI-R05 | major | Prototype §4 L117-126 | **Fact** — H4 exercises readiness, revision, visibility, geometry and timeout handling. Require restart during a pending placement and rejection of previous-session replies. | B |
| HMI-R06 | major | Prototype record | **Report** — D used the older presenter with a fake panel. N verifies a successor host build only. | A |
| HMI-R07 | major | HMI §5 L96, §13 L273/288; INF §5 L182 | **Direction** — IVI Core loads card plugins. Route typed data to registered presentations without overlays on the face. | B |
| HMI-R08 | major | HMI §5.2 L122 | **Gap** — Separate local screen revision from authorized presentation requests under decision 1. | B |
| HMI-R09 | major | HMI §6.1 L148, §7.2 L219 | **Gap** — Translate dial input through a current binding or confirmed focus. Do not rely on synthetic Tab/Return to identify the recipient. | B |
| HMI-R10 | major | Prototype §1 L9; HMI §13 L288 | **Proposal** — Test common contracts, target ABI, QML imports, QtGrpc, plugins and runtime search paths in target CI. | C |
| HMI-R11 | major | Prototype §1 L11; HMI §12 L267 | **Gap** — Qualify the independently delivered view against the admitted composition. | E |
| HMI-R12 | minor | Prototype §2 L33, wireframes | **Report** — D reserves the top 64 px above the 370×336 window for System UI. H3 measured a full-height placeholder. | B |
| HMI-R13 | minor | HMI §5.1 L104 | **Gap** — Define authorized lip-sync level and direction metadata, expiry and unavailable state. No presenter capture. | D |
| HMI-R14 | minor | HMI §12, §17 L392; INF §1 L16 | **Fact** — N uses QtGrpc, Protobuf and image plugins. Verify the deployed module set separately for AGL services. | C |
| HMI-R15 | minor | INF §5 L184 | **Proposal** — Distinguish the native presenter from a separately constrained on-demand content WebView. | B |
| HMI-R16 | major | INF-01 L20, §2 L55, §4.5 L163, INF-T13 | **Report** — Q identified six HVAC and audio actuator claims and a separate v1 Set path. Verify denial for both. | F |
| HMI-R17 | minor | INF §3.2 L85 | **Proposal** — On provider restart distinguish stale ownership from conflicting principals. Bound retries and never issue writes to probe ownership. | F |
| HMI-R18 | minor | Prototype §8 | **Proposal** — Preserve gesture identity across list updates. Pin target and generation on press, recheck on release and cancel on replacement. In-place updates alone are insufficient. | B |
| HMI-R19 | minor | Prototype L165, L186 | **Fact** — H3 merged with a placeholder. H4 and N supply separate candidate evidence. | G |

### IVX-EXP

| ID | Original severity | Original location | Assessment | Package |
|---|---|---|---|---|
| EXP-R01 | blocker | ORCH L79, L506 (EXP-ADR-006); FND L48 | **Gap** — Keep L8 as sole experience writer. Restrict panel SetScreen to allowed internal state. | B |
| EXP-R02 | major | ORCH L193-197, L336-337; IFR L18 | **Proposal** — Map panel requests to typed offers, admission, user confirmation and service outcomes. A free-form Do action cannot convey authority. | B |
| EXP-R03 | major | ORCH L63, L333-337; IFR L14/L18; DGR L13 | **Proposal** — Register panel.v1, ivx.persona/1 and Experience.h separately and show placement feedback in the diagram. | B |
| EXP-R04 | major | FND L72; ORCH L40, L382 | **Gap** — Distinguish layout-only success while restarting from a live visible persona. Surface loss and recovery explicitly to L8. | B |
| EXP-R05 | major | FND L13, L15 vs ORCH L28 | **Gap** — Presenter loss does not imply Director loss. Apply decision 5 according to actual dependencies. | B |
| EXP-R06 | major | ORCH L352 | **Proposal** — Subscribe and buffer, obtain a snapshot at a server cursor, replay only the later contiguous suffix and deduplicate. Resnapshot on gaps, overflow or session change. Require equivalent consistency if no cursor exists. | B |
| EXP-R07 | major | FND L96 | **Fact** — H3 permits reentrant submission. Recheck pending session, decision, identity and generation after Core, QML or sink callbacks before committing effects. | B |
| EXP-R08 | major | FND L96; ORCH L189 | **Fact** — H4 checks visibility and the visible rectangle. Independent compositor confirmation and the external fixture path remain open. | C |
| EXP-R09 | major | ORCH L283-285 (P08) | **Proposal** — Deny stage media or guest pages without admission. Test unknown driving state. | B |
| EXP-R10 | major | ORCH L29, L38, L201, L291 | **Proposal** — Use AUD snapshots for actual capture. Panel preferences and hearing status are requests or observations only. | D |
| EXP-R11 | major | ORCH L209, L222, L230-263 | **Report** — Godwit hidraw testing is separate from L8 binding and focus navigation. Test press through focus loss. | B |
| EXP-R12 | minor | ORCH L88, L404 | **Proposal** — Give the supervised presenter one launcher. Test presenter crash, agent loss and whole-session loss separately. | A |
| EXP-R13 | minor | ORCH L96 | **Fact** — H3 allocates process-local epochs. Require unique incarnations across process restarts within the same boot. Neither boot ID alone nor wall time suffices. | B |
| EXP-R14 | minor | ORCH L97; FND L69-70 | **Fact** — H3 separates registry revision, projection revision and decision ID. Keep feature generation and session distinct. | B |
| EXP-R15 | minor | ORCH L31, L142 | **Gap** — Define task-to-activity correlation beyond the host `activity:<feature>` identity. | B |
| EXP-R16 | minor | ORCH L155-160, L230, §12.2 | **Gap** — H3 does not demonstrate the full arbitration schedule, binding descriptor or complete EXP test suite. | G |
| EXP-R17 | minor | ORCH L486-491 | **Proposal** — Track host fixture, AGL virtual target and board evidence separately. | G |
| EXP-R18 | minor | EXR L154; FND L132-135 | **Fact** — Record d551f13 under H3 and the H4 candidate separately with exact pins. | G |
| EXP-R19 | minor | ORCH L20 | **Direction** — Replace historical WebView or ambiguous hosting language with a supervised native process and window. | A |
| EXP-R20 | minor | ORCH L201 | **Fact** — H3 measures two layout states. General dynamic layout remains open. | B |

### IVX-AI

| ID | Original severity | Original location | Assessment | Package |
|---|---|---|---|---|
| AI-R01 | major | components.md L51; models/README L11; AI-P03 L27 | **Report** — Q installs an older Live package. Mandatory Nina is owner direction independent of that package name. | A |
| AI-R02 | major | AI §6; L227; WP05 L235 | **Proposal** — Document the persona child and the agent separately. ivx.persona/1 is the view control protocol. | A |
| AI-R03 | major | PR #14 §6 | **Gap** — Published meta-ivx does not establish a car recipe. Verify the reported legacy WebEngine kiosk and remove its startup only with a proven replacement. | A |
| AI-R04 | major | research/nina L22, L34 | **Fact** — Live v0.7.1 lacked the grpc tag. Live 514072b added it and 4b01d5d removed it. Verify the gRPC server in the automotive agent itself. | A |
| AI-R05 | major | AI L92; research/nina L72 | **Proposal** — Require authenticated local transport and peer checks. Eliminate shared secrets in command lines and ambient environments. | D |
| AI-R06 | major | AI-P09 L33, §8 L188, L58, L88 | **Report** — Desktop capture via parec or arecord and graph changes via pactl conflict with AUD authority. Prove the car profile denies them. | D |
| AI-R07 | minor | AUD L210; AI §6 L168 | **Gap** — Omitting senses does not supply authorized lip-sync or direction data. | D |
| AI-R08 | major | models/README L22; research/nina L7; AI §4.2, ADR-005 | **Direction** — Keep cards in Core and define typed choice and confirmation actions. | B |
| AI-R09 | major | AI §6 L168, L139 | **Gap** — Gate desktop screen changes and video using decision 1, including AI-T13. | B |
| AI-R10 | major | AI L79, L206, L212 | **Proposal** — Report panel, agent, Pi loop, model and Director health independently. A process restart or Status.mind alone cannot prove readiness. | A |
| AI-R11 | major | AI L223, ADR-015; integration L32; PLT-003 L53 | **Fact** — H4 checks a non-empty version. Require a compatibility decision before activation. | E |
| AI-R12 | major | models/nina L42 | **Gap** — N publishes a car presenter. A car agent profile excluding desktop media, guests and home defaults remains unverified. | A |
| AI-R13 | major | AI §10 L202 | **Gap** — Bind occupant, account and credential lifetime to a profile session. Revoke on change. | D |
| AI-R14 | major | ADR-010 L292, L194 | **Proposal** — Exercise AI-T11 against v1 Set and v2 actuation with the actual Nina principal. | F |
| AI-R15 | minor | research/nina L7, L34, L46, L73 | **Fact** — The pinned typed panel schema covers selected operations. Inventory remaining HTTP-only functionality before assuming parity. | B |
| AI-R16 | minor | AI §4 L90 | **Proposal** — Apply EXP-R06 to the car adapter. A screen revision cannot order all event kinds. | B |
| AI-R17 | minor | AI §15 L302, L306 | **Report** — Separate earlier view and emulator probes from the pinned N host job. | G |
| AI-R18 | minor | integration.md L22, L27, L50-69 | **Report** — Q reports Theia, Mender and TIPC. Publish layer and kernel revisions before changing inventory. | G |
| AI-R19 | minor | integration.md L38-44 | **Gap** — Audit the old Live package, proposed shared core, models and assets separately under decision 7. | A |
| AI-R20 | major | AI-P06 L30, ADR-003 L285; FND L15/L28 | **Direction** — Mandatory installation does not grant authority during dependency loss. Apply the decision 5 fault model. | B |

### IVX-PLT

| ID | Original severity | Original location | Assessment | Package |
|---|---|---|---|---|
| PLT-R01 | blocker | PLT-003 L37, L51, L53 | **Gap** — Independent delivery is consistent with one compatible installed group. Block activation that bypasses UCM. | E |
| PLT-R02 | major | PLT-003 L98; PLT-COM-07 L23 | **Proposal** — Version each interface including contracts outside Artheia. Record owner, compatibility range, refusal and recovery behavior. | E |
| PLT-R03 | blocker | SW L102; PLT-001 L115; PLT-003 L33 | **Report** — Q uses a fullscreen v4 shell client. Establish exclusive shell ownership before attempting placement. | C |
| PLT-R04 | major | PLT-002 L70; PLT-001 L121 | **Proposal** — Require shell or compositor confirmation for placement and focus. | C |
| PLT-R05 | major | PLT-002 L56-62 | **Fact** — H3 co-locates the host, L8 and Core. H4 adds a presenter child. Q's user service is separate evidence. | A |
| PLT-R06 | major | SW L66-74; PLT-001 L112-117; PLT-003 L57 | **Gap** — H4 caps restart delay, not total attempts. Protect launch policy and bound restarts independently of the payload. | E |
| PLT-R07 | major | PLT-003 L123-127 | **Proposal** — Add a quiescence handshake with each supervisor. Fence pending callbacks before switching. | E |
| PLT-R08 | major | PLT-003 L50 | **Report** — Q locates the supervisor inside the switched tree. Prove a recovery path independent of that tree. | E |
| PLT-R09 | major | PLT-001 L129; PLT-003 L119 | **Report** — Q reports theia-swp switching current before UCM and theia-app overlaying the live release. Require staging and admission first. | E |
| PLT-R10 | major | PLT-003 | **Report** — The development Mender rpm path lacks rollback. Do not approve it as a production delivery class. | E |
| PLT-R11 | major | PLT-003 L100, L88 | **Report** — Audit setcap, useradd and skipped dependency checks against the actual package contents. | E |
| PLT-R12 | major | PLT-003 L86, L96 | **Gap** — Demonstrate provisioning and recovery before device certificates allow normal supervision. | E |
| PLT-R13 | major | PLT-002 L88 | **Proposal** — Keep Bazel as application entry point. Verify target SDK/sysroot and BitBake packaging with identical source and contract pins. | C |
| PLT-R14 | major | PLT-003 L48 | **Proposal** — Requalify Qt consumers on base changes. Update incompatible members as a matched set. | E |
| PLT-R15 | major | PLT-COM-03 L19, L32, L72 | **Fact** — N verifies a QtGrpc client. Apply G3 ordering tests to each deployed binding. | B |
| PLT-R16 | major | PLT-002 L70 | **Gap** — Desktop SetScreen must not bypass L8 admission. | B |
| PLT-R17 | major | SW L32-43; SYS L59-70 | **Proposal** — Align L6 intelligence, L7 HMI/Core, L8 Experience and mandatory Nina composition. Show Mender delivery separately from UCM authority. | G |
| PLT-R18 | major | SW L140; README L17; PLT-001 L10 | **Fact** — H3 locates reference L8 in ivx-hmi/experience. N supersedes the Live plus kiosk source assumption. Keep local layers distinct from published repositories. | G |
| PLT-R19 | major | SW L102; SYS L40; DEV L212 | **Gap** — Resolve HDMI versus DSI under decision 6. | C |
| PLT-R20 | minor | SW L109-110, L122; DEV L213; PLT-003 L47 | **Report** — Validate Godwit USB HID, HIDRAW and TIPC on the board. Keep any UHID test facility isolated. | C |
| PLT-R21 | minor | PLT-001 L82 | **Gap** — Assess the actual OTA contents and installation obligations under decision 7. | A |

### IVX-AUD

| ID | Original severity | Original location | Assessment | Package |
|---|---|---|---|---|
| AUD-R01 | blocker | AUD L41/56, L61, L76, L216; SEC L17/29 | **Report** — Q's desktop-style capture and second AEC risk require negative capture and graph-mutation tests for both processes. | D |
| AUD-R02 | major | AUD L210; SEC-T13 L195 | **Proposal** — Enforce device and session policy independently of package exclusions. Verify no presenter recording even with a capture client available. | D |
| AUD-R03 | major | AUD L150, L210; SEC L119 | **Fact** — H3 restores the panel without capture. Use actual grant state for the indicator and require fresh authorization for any activation. | D |
| AUD-R04 | minor | AUD L173 | **Proposal** — Evaluate authenticated local lease IPC with peer identity, expiry and denial tests. | D |

### IVX-SEC

| ID | Original severity | Original location | Assessment | Package |
|---|---|---|---|---|
| SEC-R01 | major | #14 SEC §7, SEC-T10 | **Gap** — N still exposes configurable endpoint and token inputs. Fail closed without peer authentication and restrict endpoints. | D |
| SEC-R02 | major | SEC §7-8 | **Fact** — H4 checks absolute exec, manifest fields and NINA_* keys, and scopes credentials away from feature children. Require trusted provenance, minimal explicit keys and negative inheritance tests. | D |
| SEC-R03 | major (release) | SEC-P11 L35, L149, SEC-T21 L203; CON L111 | **Report** — Q lacks verified artifacts and a UCM gate on the direct RPM path. Reject unauthorized or unsigned updates before mutation. | E |
| SEC-R04 | major | SEC-WP02 L168, SEC-T23 L205 | **Report** — Exclude simulator tokens, development broker keys, fleet CA and console credentials. Inspect the built release image. | F |
| SEC-R05 | major | SEC L147, SEC-T16 L198 | **Proposal** — Deny both write paths and isolate providers from a live bus. Replace simulated completion claims with evidence-qualified status. | F |
| SEC-R06 | major | SEC L141, L70 | **Report** — Generic USB identifiers do not authenticate the dial. Validate device identity, port restrictions and test injection isolation. | C |
| SEC-R07 | major | SEC §7; CON L122 | **Proposal** — Verify the surface belongs to the supervised client independently of self-claimed app_id. Remove focus when hidden. | C |
| SEC-R08 | minor | SEC L89 | **Gap** — Record transport and authentication by tested endpoint. One gRPC client does not establish fleet deployment. | G |
| SEC-R09 | minor | SEC L48, SEC-WP04 L170 | **Proposal** — Cover direct capture and graph access by both agent and presenter in the threat model. | D |
| SEC-R10 | minor | SEC-P01 L25, L68, SEC-T11 L193 | **Gap** — Typed transport does not authorize Do or SetScreen. Deny implicit functional effects on card dismissal. | B |
| SEC-R11 | minor | SEC L79, L232 | **Gap** — Specify device identity issuance, storage, rotation, revocation and recovery. | D |

### IVX-CON

| ID | Original severity | Original location | Assessment | Package |
|---|---|---|---|---|
| CON-R01 | major | CON §4 L106-111 | **Proposal** — Exclude remote microphone, guest tickets and public panel listeners from the car profile pending explicit CON and AUD admission. | D |
| CON-R02 | minor | CON L110; SEC-T17 | **Report** — The optional unauthenticated simulator listener belongs only in isolated test deployments. Verify absence from release images. | F |

### IVX-API

| ID | Original severity | Original location | Assessment | Package |
|---|---|---|---|---|
| API-R01 | major | API §3 L67, L74 | **Fact** — Current whole-model digest matching is strict. Define compatible evolution explicitly before accepting additive differences. | E |
| API-R02 | major | API §5 L106-110, API-T04 | **Gap** — Only Radio Snapshot is exercised. Register the manifest ui block and track absent Navigation, Vehicle and delta routes. | B |
| API-R03 | major | API §8 L186 | **Proposal** — Map Experience.h intent, generation and measured feedback to the reviewed interface model before changing the decision implementation. | B |
| API-R04 | major | API-01 L20, §2 | **Gap** — Record the persona control and backend handshake protocols separately from service RPC. | B |
| API-R05 | major | API §8 L187 | **Proposal** — Register panel.v1 with explicit scope. This binding does not select gRPC for all services. | B |
| API-R06 | major | API-T04 L222, §9 | **Proposal** — Seed stream-before-reply, duplicate, gap and reconnect cases in API-T04 and VAL-IT28 on each binding. | G |

### IVX-VEH

| ID | Original severity | Original location | Assessment | Package |
|---|---|---|---|---|
| VEH-R01 | blocker | VEH L71, P02 L26, T11/T12 | **Report** — Q reports six claimed actuators and independent v1 target storage. Require zero stored targets and zero dispatch on both APIs. | F |
| VEH-R02 | major | VEH L71 | **Proposal** — Restrict provide permissions by path and principal. Test competing publishers and stale ownership. | F |
| VEH-R03 | major | VEH-T02 L223, §4 L77 | **Gap** — Propagate source validity through the mapper. Fresh relay timestamps cannot hide frozen source data. | F |
| VEH-R04 | major | VEH L73 | **Report** — Q injects at the VSS seam. Add separate gateway-format injection to exercise the mapper. | F |
| VEH-R05 | major | VEH-P10 L34, §9 L195, T13 | **Proposal** — Bind simulation provenance to deployment and broker identity. Never infer it from data values. | F |
| VEH-R06 | major | VEH §9 L197 | **Proposal** — Treat VAL-IT29 and SEC-T23 as release checks against the built image. | F |
| VEH-R07 | minor | VEH §4.2 L116 | **Gap** — Preserve short switch edges independently of latest-value snapshots. | F |

### IVX-VAL

| ID | Original severity | Original location | Assessment | Package |
|---|---|---|---|---|
| VAL-R01 | major | VAL §3 L62-73 | **Proposal** — Add an AGL QEMU tier for compositor, broker, packages and updates. Reserve GPU, panel, acoustic, timing and RF proof for hardware. | G |
| VAL-R02 | major | VAL V2 L66 | **Fact** — H3 is offscreen software rendering. N separately exercises QtGrpc serialization. Neither qualifies a target shader or physical rendering. | G |
| VAL-R03 | major | VAL §4.2 L102, L108 | **Report** — Q echoes actuator targets by default. Disable echo and count target changes, provider dispatch and gateway writes independently. | F |
| VAL-R04 | major | VAL §5 | **Proposal** — Reserve VAL-IT36 for persona lifecycle and VAL-IT37 for reordered stream/unary delivery after checking register allocation. Record the stimulus driver. | G |
| VAL-R05 | minor | VAL §1 L17, §12 L344; validation/README L5 | **Gap** — Reconcile the VEH test range and link UI-P and L8-P records before reporting coverage. | G |

### IVX-IMP

| ID | Original severity | Original location | Assessment | Package |
|---|---|---|---|---|
| IMP-R01 | major | IMP §2 L28-37, §6 L212, IMP-R11 | **Fact** — H3 now has host CI. Record unpublished emulator sources as pending inventory. | G |
| IMP-R02 | major | M0-AC02 L187 | **Proposal** — Preserve M0-AC02 and one maintained application build. Document target adaptation and external CMake inputs behind the integration entry point. | C |
| IMP-R03 | major | M1 L171, WP04 L334, §2 L44 | **Proposal** — Separate logical ivx-experience ownership from H3 source location and report each acceptance criterion independently. | G |
| IMP-R04 | major | §4/§5, §9 L380, IMP-R08 | **Report** — Q reports a booted image. Require a reproducible virtual-target checkpoint before promoting roadmap status. | G |
| IMP-R05 | major | M3 L175, WP15 L344, IMP-R05 L406 | **Proposal** — Reconcile M3 and WP15 with the mandatory persona and the still-open automotive agent boundary. | A |
| IMP-R06 | minor | §10 L400-415, §9 L374 | **Proposal** — Track build parity, transport ordering, broker permissions, development credentials and Mender/UCM integration as separate risks. | G |

## What practice confirms

| Original ID | Bounded conclusion |
|---|---|
| C1 | H3 demonstrates trusted Qt libraries and generation-fenced backend lifecycle. Native plugin faults still share the host address space. |
| C2 | H3 confirms a single decision writer and measured embedded acknowledgement. L8-P06 stays open. Cross-process restart identity and compositor evidence are additional work. |
| C3 | H3 confirms restore without capture. D reports a surviving presenter PID. No live microphone grant was tested. |
| C4 | D observed native continuity through presenter loss only. The original general Nina-crash conclusion is withdrawn. See decision 5. |
| C5 | N and H4 establish distinct panel and window protocols. Neither establishes an authenticated installed system. |
| C6 | Q reports VSS discovery and gateway-loss tests. Source validity and physical gateway mapping remain open. |
| C7 | G3 justifies ordering tests. Subscription before snapshot alone cannot establish lossless replay. |
| C8 | Q reports the asymmetric fixture, RPM and no A/B root filesystem. Board wiring and recovery are unqualified. |
| C9 | The implementer's historical `go version -m bin/nina` identified Pi, Metis and semantic-world in the Live build. Recheck the future automotive artifact independently. |

## Disposition and proposed affected documents

For owner review before normative changes. Each package groups related findings and has one coordinating owner. Keep the existing acceptance criteria until the owning designs and registers change together. G collects evidence throughout.

| Order / package | Coordinating owner and affected documents | Closure evidence |
|---|---|---|
| 1 · D — Audio and security | IVX-AUD with IVX-SEC, IVX-CON and IVX-AI | Negative direct-capture and graph tests under both identities. Show one AEC, authorized stream, revocation on call/profile change, correct indicators and no credential leakage. |
| 1 · F — Read-only vehicle | IVX-VEH with IVX-SEC, IVX-INF, IVX-AI and IVX-VAL | Release image scan and distinct simulator deployment. Run v1/v2 denials with echo disabled, verify zero target mutations and dispatch, then prove stale data becomes unavailable. |
| 1 · E — Update compatibility | IVX-PLT-003 with PLT-001/002, IVX-API, IVX-SEC and IVX-CON | Demonstrate staging without activation, mismatch and signature refusal, hold/restart coordination, interruption recovery and bounded unhealthy-set handling. |
| 2 · A — Automotive Nina and ontology | IVX-AI with IVX-SW, IVX-PLT, IVX-IMP and Nina/AGL research | Pin core, car profile, shared and automotive ontology imports and release notices. Produce the recipe, installed-file manifest, verified agent handshake and single-launcher migration. |
| 2 · B — L8 and presentation | IVX-EXP with Foundation, IVX-HMI, System UI prototype, IVX-INF, IVX-API, interfaces and diagrams | Exercise all five faults, typed offer denial, replay gaps, restart in one boot, reentrant replacement, stale feedback and press/release across registry changes. Prove one writer. |
| 2 · C — Native AGL | IVX-PLT-001/002 with IVX-HMI, IVX-SW, IVX-SYS, IVX-DEV and IVX-IMP | Rebuild from locked inputs, compare target runtime dependencies, run UI-P06–09 and L8-P06 with compositor traces. Proposed UI-P10 tests the persona window. Record board evidence separately. |
| Throughout · G — Validation and inventory | IVX-VAL with IVX-IMP, validation records, requirements, ADR index, research and root README | Link each run to a commit, command, environment, expected and actual outcome, logs and limits. Add layer locks, image digest and protocol versions for QEMU, board/panel IDs for hardware. |

**Review history.** First iteration at `6c6c308`. Architecture disposition at `3387340`. Second iteration in [docs #15](https://github.com/ivx-dev/ivx-docs/pull/15) reconciles the registers, revisits C1–C9 and records the proposed package scope. No production qualification or approval of the remaining choices is implied.
