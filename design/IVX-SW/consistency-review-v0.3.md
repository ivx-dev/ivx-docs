# IVX design consistency review

19 December 2026 · IVX-SW-001 v0.3 review package

**Recommendation.** Keep System Concept v0.6 as the scope baseline and Device Design v0.3 as the prototype reference. Review [Software Stack v0.3](IVX_Software_Stack_v0.3.md) before replacing v0.2. The largest differences concern who owns experience policy, which boards must run the software, and who updates deployed packages.

## Basis and limits

- **SYS** means [System Concept & Reference Architecture v0.6](../../system/IVX-SYS-001/IVX_System_Concept_v0.6.docx). The repository designates it as the accepted concept baseline. Its cover still says “Concept baseline for review”. Align that label at the next controlled revision.
- **DEV** means [Device Design v0.3](../IVX-DEV/IVX_Device_Design_v0.3.docx). Its scope is the physical console and prototype integration.
- **SW** means [Software Stack v0.2](IVX_Software_Stack_v0.2.docx). References to the draft below point to v0.3. Test IDs refer to draft §10.

This review compares the text, tables and cockpit illustration in the three documents at commit `0e4ee53`. It evaluates agreement with SYS, without verifying upstream software, procurement, certification, installed hardware or runtime behavior.

## Differences affecting the architecture

| ID | Evidence and consequence | Draft response | What remains open |
| --- | --- | --- | --- |
| G01 | SYS §03 separates L9 Applications and L8 Experience. SW §2 puts applications at L8 and orchestration under intelligence. SW §4.3 recognizes the resources but leaves their ownership open. Losing Nina could otherwise leave interaction policy without an owner. | §§2, 5 separate policy, presentation, reasoning and service authorization. T2 and T5 exercise independent native operation. | IVX-HMI and IVX-AI must agree how to enforce attention and distraction rules when Nina stops. |
| G02 | SYS §§02, 04, 06 require Pi 4 reference bring-up in parallel with Q6A integration. SW §§3.1, 6, 7.3 allow a development target but specify only Q6A acceptance. The existing HAL is missing from the portability plan. | §§2–3 add both targets, common HAL contracts, isolated BSPs and inference fallback. T1 requires separate evidence. | IVX-PLT must identify the actual HAL interfaces, select the AGL image and verify each backend. |
| G03 | SYS §04 assigns package OTA to Perotheia/Theia. SW §§2, 7 group OTA with the OS and §6.1 leaves it open. This leaves package activation and recovery ambiguous. | §3 separates Yocto builds from L2 deployed updates and excludes A/B root filesystem switching. T6 covers rejection, interrupted migration and recovery. | IVX-PLT must specify migration reversibility, rollback storage, recovery after power loss and restart ownership. |
| G04 | SYS §§01, 04 place critical displays outside IVX. SW §§3.2, 5.1 omit the independent cluster boundary and refer broadly to safety warnings. DEV §02 keeps hazards independent. | §§1, 4, 7–8 limit remote content to optional guidance. The cluster controls placement and removal. T7 exercises link, restart and update failures. | IVX-HMI and IVX-VEH must select remote transport and agree freshness and removal behavior with the receiving system. |
| G05 | SYS §§01, 05 require both receivers. SW §§1, 7.2, 7.4 call them targets and condition demonstration on access. A single demonstration could obscure an unmet product requirement. | §6 separates L4 receivers from L5 session management. T4 requires one result per receiver, including permitted embedded or full-screen behavior and native return. | IVX-CON needs access, licensing, certification route and 1280 × 400 viewport evidence for each receiver. A blocked receiver remains an open requirement. |

## Missing detail and validation

| ID | Evidence and consequence | Draft response | What remains open |
| --- | --- | --- | --- |
| G06 | SYS §04 calls for AGL layout reuse, selective Neptune 3 UI reuse and peripheral rotary displays. SW §3.2 names an Input Manager but leaves rendering and reuse ambiguous. DEV §§02, 04 leave transport open. | §4 distinguishes host input routing from ESP32 feedback and preserves default knob roles. T2 checks feedback without Nina. | IVX-HMI and IVX-DEV must verify the firmware protocol, mode indications, Qt dependencies and component licenses. |
| G07 | SYS §05 distinguishes focus, conversational floor and microphone access. SW §5 covers the first two but lacks capture arbitration with phone assistants. DEV §04 leaves channel and firmware support open. | §7 proposes exclusive capture, nested interruption handling and user-controlled restoration. T3–T5 cover call, assistant and projection transitions. | IVX-AUD must measure the installed array, verify full duplex and settle simultaneous call, navigation and assistant behavior. |
| G08 | SYS §05 and SW §4.2 agree on read-only first and typed requests. The documents lack explicit stale-state and gateway-loss checks. DEV §04 leaves the host transport open. | §8 adds negative tests, state freshness and zero-write expectations. T7 preserves the read-only boundary. | IVX-VEH must approve VSS mapping, freshness limits, caller identity and permissions before any actuation. |
| G09 | SYS §§01, 05 and SW §§3–4 agree on native survival. SW §6.1 leaves offline behavior, privacy and handling of pending operations undefined. | §5 proposes native fallback, release of abandoned claims and permission checks before resuming tasks. T2 and T5 exercise outages. | IVX-AI and IVX-CON must define identity, consent, data retention and offline task policy. |
| G10 | SYS §§04, 06 and SW §§3.1, 7.4 require actual release and package evidence. SW §7 lists candidates only. SW §3.1 identifies two supervisors but omits AGL launch behavior. | §§3, 9 give proposed ownership, inventory fields and a replacement procedure. T1 checks process restart and the build record. | IVX-PLT must attach separate manifests, service lists, versions, licenses, API checks and process owners. These cannot be inferred from design documents. |
| G11 | SYS §§01, 06 defer cabin and exterior cameras. SW §6 gives no explicit exclusion. DEV §03 contains no camera purchase. | §§1, 10 keep cameras outside initial acceptance and retain the conditions for future assessment. | Revisit only with a future scope change. No camera pipeline or hardware selection is needed now. |
| G12 | SYS §06 calls for basic navigation and both phone paths. SW §6 omits those milestones even though §§3.3 and 7 describe them. | §§5–6 and T2–T4 add navigation, Bluetooth permissions, call audio, reconnect and receiver checks. | IVX-SW and IVX-CON must select navigation and GNSS providers and record a phone interoperability matrix. |

## Device cross-check

- **Physical agreement.** SYS §§01–02 and DEV §§01–02 embed the same cockpit image. The single 7.9-inch 1280 × 400 display, left native and right Nina layout, two rotary displays, central 6+1 array and independent hazard control agree. DEV leaves exact pixel allocation open. Projection must be evaluated against the actual usable region.
- **Target versus purchase.** DEV §03 lists the Q6A prototype. SYS §02 explicitly excludes Pi 4 from historic procurement totals. Add a separate development setup record once its accessories and cost are known. The second software target does not require a second board in the console.
- **Selection versus proof.** DEV §03 marks the SDR as proposed while §04 and SYS §02 select the RTL-SDR approach. Record the model and antenna after testing. Keep FM first and treat stereo, RDS and DAB+ as conditional. The Sipeed selection likewise establishes no channel or processing guarantee.
- **Arithmetic.** DEV §03 line totals give €112.36 + €89.74 + €178.27 = €380.37. Adding €16.69 and €30–45 gives €427.06–442.06, matching SYS §02. The two-knob line already includes quantity two. Supporting parts, additional shipping, taxes and the second target are outside this figure.
- **Bench dependencies.** DEV §04 still needs measurements of connector fit, thermal and power margins, USB capacity, acoustic paths, RF reception and the audio output route. These remain hardware work even when the software contract is agreed.

## Questions for the draft PR

1. **G01 and G10.** Can the proposed L8 policy and AGL application lifecycle operate independently of Nina, with a single restart owner per process? Identify any process for which §3 assigns overlapping responsibility.
2. **G03.** What rollback and migration evidence should T6 require if the candidate package changes persistent data?
3. **G05 and G07.** When a projected assistant owns capture and a call is answered, should the interrupted assistant require a fresh user request after hang-up? The draft releases its grant and preserves manual playback choices.
4. **G02.** Which capability tests must pass identically on both boards, and which hardware-specific results should be reported separately?
