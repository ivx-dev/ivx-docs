# IVX consolidated architecture consistency review v0.1

**Baseline:** [0ea5d6dab4a61b6f22710675c0f6f8e1458072b2](https://github.com/ivx-dev/ivx-docs/commit/0ea5d6dab4a61b6f22710675c0f6f8e1458072b2). 20 December 2026. PRs #5, #6, #7 verified merged. Review findings, not new normative decisions.

## Scope and method

All 15 families inventoried. Current 13 Markdown specifications retrieved at the pinned revision and inspected for headings, ownership and selected cross-cutting clauses; supporting indexes, historical HMI and research Markdown retrieved and selectively inspected. SYS v0.6 and DEV v0.3 are Word-only: their indexes were read, but binary bodies and SW Word parity were not verified. A full automated link sweep exceeded connector call limits; no claim of complete link validation. No generator, Python, CI or target tests rerun. This is a targeted cross-document audit, not exhaustive line-by-line certification. P1 blocks freezing affected implementation contracts; P2 requires reconciliation before relevant milestone; P3 editorial. No confirmed P0 runtime failure established.

## Findings register

| ID | Priority | Evidence at pinned baseline | Required disposition / owner |
|---|---|---|---|
| CR-01 | P1 | [SW §7 L186](../design/IVX-SW/IVX_Software_Stack_v0.3.md#7-audio-focus-and-conversation), AUD §6 L112, AI §8 L186, EXP §10 L296, HMI §7 L169 and INF §4 L153 describe projected assistant capture explicitly, while API §8 L185 and SEC §6 L125 require both assistants and pending grants revoked. CON §6 L138 requires fresh activation for both. | SW/AUD/AI/EXP/HMI/INF: adopt API/SEC wording; ringing closes active and pending conversational capture, call capture only after answer and verified release; decline/missed/hang-up require fresh activation and authorization for each assistant. Passive wake separate. Update ADR index and validation call procedure to run each assistant independently. |
| CR-02 | P1 | SW §4 L107–108 assigns comfort left and volume/media right defaults. HMI §7 L151 and EXP §7 L210 supersede these with dynamic bindings and normally left volume. PLT §4 L99 confirms no permanent domain role. | SW v0.4: replace defaults with HMI matrix and explicit exceptions, stable physical identity, generic gestures, applied barrier; verify SYS/DEV illustrations and firmware contract. |
| CR-03 | P1 | EXP §7 L242 assigns semantic resolution to L8 and dispatch to L7 or adapter; §12 L321 lists RawPeripheralEvent/BoundInteraction as PLT → L7 → service, omitting L8. API §7 is shared dynamic-control contract. | EXP/HMI/API: specify one authoritative binding interpretation and one dispatch owner per route; diagram physical event, binding cut, semantic operation, unique request ID and result. Test no duplicate dispatch and no stale revision crossing. |
| CR-04 | P1 | EXP §5 L146 compares trusted sequence within session then source ID for equal rank. Source-local sequence is not comparable across independent producers; VAL §4 L82 requires causal partial-order comparisons. | EXP: define canonical arbitration batch/order and cross-source tie-break independent of local counters; distinguish deterministic replay of same ordered trace from permissible concurrent outcomes. Test competing producers, reset and duplicate. |
| CR-05 | P2 | EXP §4 L125 transitions Active → ConservativeNative on Nina or optional-service loss; L131 says Nina can be offline while L8 remains fully usable. | EXP: separate optional capability degradation from L8 policy failure; update state chart and recovery tests. |
| CR-06 | P2 | IMP §5 L166 and §8 L298 still describe API/SEC drafts as future work; API v0.1 is reviewed common contract and SEC merged. | IMP v0.2: distinguish completed document deliverable from remaining transport/identity/limits qualification and implementation. Reference API-T01–10 and SEC tests. |
| CR-07 | P2 | IMP §5 L171–174 separates Nina M3, phone/vehicle M4 and projection/OTA M5; IMP G4 L284 covers Nina alone, VAL G4 L256 includes phone and vehicle. | IMP/VAL: publish explicit milestone-to-gate mapping, required evidence for phone/vehicle, and dependencies for M6; avoid interpreting G4 as completion of M4 from Nina alone. |
| CR-08 | P2 | IMP M2–M6 roadmap emphasizes radio/media, Nina, phone, vehicle and projection; INF §4 defines native navigation, climate and settings too. | IMP/INF: assign explicit work packages and acceptance gates for navigation provider/offline route, settings persistence, climate read-only and unavailable controls; retain mandatory receiver scope. |
| CR-09 | P2 | IMP §6 L188 states seven existing repositories have no workflows. Current merged docs include host checks from PRs #5–7; historical inventory did not inspect docs workflow tree. | IMP: date and scope historical inventory to inspected implementation repos, re-inventory current CI, distinguish docs host checks from implementation CI and hardware. |
| CR-10 | P2 | requirements/README source register omits EXP, PLT and CON; gaps section refers to PR #3 as proposing additional IDs despite merge. | Requirements: add owner registers EXP-T01–46, PLT-T01–09, CON-T01–10; reconcile integration rows with actual source definitions and existing validation/check_register.py. |
| CR-11 | P2 | architecture/interfaces/README first row says final schema belongs to API; introduction already recognizes API v0.1. VAL §11 L304 still lists final schema/transport and test IDs under API as open. | API/VAL: distinguish reviewed logical schema/profile and existing API test IDs from unqualified transport and remaining production message coverage. |
| CR-12 | P2 | VEH §13 L260 says PR #2 is an unmerged research branch; research model README correctly labels fixed routes historical. | VEH/research: update merged status without promoting research to runtime proof; link API executable dynamic profile as successor for its covered slice, retain physical ACK qualification. |
| CR-13 | P2 | Root README labels SEC/VAL reviewed; architecture/decisions register labels them draft. | ADR owners: synchronize review status while preserving individual proposed decisions and unresolved implementation evidence. |
| CR-14 | P2 | API §6 L156 defines bounded retained outcomes and eviction cannot re-enable old ID; EXP and earlier domain contracts predate this reviewed common rule. | API/EXP/INF/AI: map each operation lifecycle to API, including uncertain state refresh, retention horizon, overload and no replay after eviction. This is a harmonization task, not evidence that the corrected API model fails. |
| CR-15 | P3 | IMP contains 230 literal backslash-backtick pairs, including inline identifiers and fenced examples. | IMP: normalize Markdown escapes, render Mermaid/code fences, verify links and examples. |
| CR-16 | P2 | SYS and DEV are binary-only and SW has parallel Word/Markdown revisions; content parity not verified in this review. | SYS/DEV/SW owners: extract canonical text and figures, compare hardware and scope against HMI/PLT/VEH/API; publish explicit source-of-truth and synchronized revisions. Open verification task, not a confirmed contradiction. |

## Family coverage and disposition

| Family | Review disposition |
|---|---|
| SYS v0.6 | Index verified; body review blocked (CR-16). Preserve product scope. |
| DEV v0.3 | Index verified; body and figures pending (CR-02/16). |
| SW v0.3 | Revise rotary and capture policy; reconcile Word copy (CR-01/02/16). |
| HMI v0.2 | Dynamic mapping direction consistent; align capture and dispatch (CR-01/03). |
| AUD v0.1 | Update capture lifecycle to API/SEC (CR-01). |
| VEH v0.1 | Read-only boundary retained; research status stale (CR-12). |
| AI v0.1 | Preserve opaque Nina and domain authority; capture and outcomes (CR-01/14). |
| PLT v0.1 | One supervisor, target qualification, no assumed A/B retained; hardware barrier open. |
| CON v0.1 | Both-assistant activation rule is reconciliation reference; receivers remain unqualified. |
| INF v0.1 | Provider evidence direction consistent; capture, roadmap and outcomes (CR-01/08/14). |
| EXP v0.1 | Binding, arbitration, optional-service mode and capture (CR-01/03/04/05/14). |
| API v0.1 | Common logical reference; map older contracts and qualify transport, not a new middleware selection. |
| SEC v0.1 | Corrected both-assistant rule is reference; OS enforcement and privacy approval remain open. |
| VAL v0.1 | Evidence tiers retained; gate mapping, API status and register completeness (CR-07/10/11). |
| IMP v0.1 | Rebaseline roadmap, CI inventory and native coverage; formatting (CR-06–09/15). |

## Reconciliation authority and implementation gates

Proposed precedence for review: SYS product scope; DEV physical facts verified against actual hardware; HMI/EXP interaction semantics; domain owners authoritative resource policy; API shared logical envelope and lifecycle; SEC trust and privacy constraints; VAL evidence rules; IMP delivery sequencing. SW summarizes rather than silently overrides these. Conflicts require explicit ADR disposition, not blanket latest-document-wins. Research fixtures are nonnormative; Perotheia/Theia is AUTOSAR-inspired, not certified Adaptive AUTOSAR. No parallel HAL, arbitrary new IPC, live vehicle writes, independent cluster takeover or assumed A/B recovery.

1. Resolve CR-01–04 before freezing affected contracts. Add source-linked regression cases.
2. Publish SW v0.4 and targeted subsystem amendments; verify SYS/DEV Word bodies before deciding whether revisions are needed.
3. Align requirements, ADR, interface, diagram and validation indexes; run register checks and a full Markdown path/anchor audit.
4. Publish IMP v0.2 with explicit native-domain gates and actual CI inventory.
5. M0 source locking, host harness and CI may proceed in parallel where not dependent on unresolved semantics. Target acceptance remains separate.

## Review closure

Each finding needs owner, disposition, correcting commit, source clause and test/evidence reference. Do not mark hardware or privacy qualification passed on documentation merge. This PR adds findings only; no existing design or implementation changed.
