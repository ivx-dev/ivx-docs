# IVX architecture reconciliation · 20 December 2026

[Current designs](../README.md#document-baseline) · [Consolidated review in PR #8](https://github.com/ivx-dev/ivx-docs/pull/8) · [Validation procedures](../validation/)

**Disposition for review.** The proposed baseline resolves the written conflicts in PR #8. Keep the affected implementation contracts open until reviewers accept the policy choices and the owners demonstrate them at the required evidence tiers. No product gate changes to PASS.

## Review basis

I compared the 15 current families at [1a5bb29](https://github.com/ivx-dev/ivx-docs/commit/1a5bb29e74c4acdc362b3057d0e99ca6edbacbb1) by following physical input, call interruption, state changes, agent loss, profile changes and deployment through the owning designs. I also compared the executable profile to its service acceptance claims and checked the roadmap against each gate. This is a document and host review. No target, vendor receiver, privacy assessment or live vehicle was exercised.

The [system](../system/IVX-SYS-001/) and [device](../design/IVX-DEV/) conversions retain the source body and table content. Normalized Word and Markdown text comparisons accounted for heading and reference layout, added version text and image descriptions. Both embedded images match the [shared PNG](../assets/) byte for byte. All five procurement destinations match. The SW v0.3 body word sequence also matches its Word edition. This comparison excludes page layout. Historical costs and nominal dimensions remain unverified.

Markdown is the maintained edition. SW, EXP, VAL and IMP retain their prior files. Other families carry amendments against the versions at the source commit above. Cite both version and commit. Word files preserve the original snapshots, including the former rotary examples.

## Additional findings from the independent review

| Priority and observation | Resolution and evidence |
|---|---|
| P1 · The S02 trace ended at a typed message. Submitting the restored FM operation under 43 returned STALE because the fake only accepted 41. | [Service and S02](interfaces/v0.1/test_protocol.py) now check the active grant, input cut and consumed sequence. Loss fences prior work. Confirm the new effect and reject old grants in API-T07, SEC-T19 and VAL-IT31. Distributed grant propagation remains open. |
| P1 · After the first confirmed tune advanced 29 to 30, the dial reused 29. A second valid gesture failed. | Separate the state mirror from binding lifetime. The two-gesture test confirms successive effects and rejects a reused event with a fresh ID. API §7, INF §4.2, VAL-IT31. |
| P2 · Without any provider reply the host relied on a callback to expire active work. | An injected clock tick closes the outcome as unconfirmed, suspends the mirror and permits bounded eviction. The missing-callback test covers the host path. Prove actual timer scheduling under VAL-IT32. |
| P2 · HMI prioritized the user lock while EXP ranked calls first. The HMI example also allowed a climate command without identifying its simulator. | Separate presentation from dial ownership. Ringing cannot steal an eligible held gesture. Mark the adjustment simulator-only and require the live denial path. HMI §§6–7, EXP §§5–7, VEH-T11–15 and SEC-T16/17. |
| P2 · USB appeared as an assumed dial transport in tests while DEV left transport selection open. | DEV §04 and EXP §7 treat USB as the example. Physical identity, cut, face evidence and reconnect remain acceptance requirements on any link. PLT-T03 and VAL-IT16. |
| P2 · The validation script selected old files by family and could ignore a broken current revision. | [The checker](../validation/check_register.py) reads the master baseline and checks whole reference fields including SW and API. Temporary negative tests rejected a missing EXP case, unknown API ID, malformed list and unknown list member while prior revisions remained present. |

## Disposition of the consolidated review

The correcting commits are [host profile](https://github.com/ivx-dev/ivx-docs/commit/bc4a9bb73512f41b60941f6b260b32136bf46b00), [designs](https://github.com/ivx-dev/ivx-docs/commit/c9783bbe9c5bdea2debd7ec07460f4fe306a112d) and [registers](https://github.com/ivx-dev/ivx-docs/commit/95c92759034b8784312d008a3e1a19b128d1450b).

| ID | Owner and correcting change | Source and verification |
|---|---|---|
| CR-01 | AUD and Phone fence both assistants and pending grants at ringing. SW, AI, CON, INF, EXP and HMI follow the same transition. | [SEC §6](../design/IVX-SEC/), API §8, AUD-T16–19, VAL-IT07/09 |
| CR-02 | SYS, DEV and SW distinguish physical identity from contextual defaults. | [HMI §6](../design/IVX-HMI/), PLT-T03, EXP-T02–09 |
| CR-03 | L8 selects, L7 applies and submits, domain verifies and executes. | [API §7](../design/IVX-API/), [handoff](diagrams/#changing-a-dial-binding), API-T06/07, VAL-IT01/31 |
| CR-04 | EXP records arbitration inputs and ranks equal claims without comparing independent producer counters. | [EXP §5.1](../design/IVX-EXP/), EXP-T42, VAL-IT27 |
| CR-05 | EXP limits optional loss to dependent claims and separates L8 outage. | EXP §4, EXP-T12/32, VAL-IT35 |
| CR-06 | IMP pins reviewed API and SEC inputs. Deployed identity and limits remain open. | [IMP §§5, 8](../design/IVX-IMP/), IMP-WP03, API-T01–10, SEC-T01–28 |
| CR-07 | VAL owns gates. IMP G3 covers native domains. G4 requires M3 and M4 separately. | [VAL §9](../design/IVX-VAL/), IMP §7.2, VAL-IT07/09/11–16/24/25 |
| CR-08 | IMP schedules existing native work packages including navigation, settings, climate and notices. | [INF §§6–7](../design/IVX-INF/), INF-WP04/07, VAL-IT13/33/34 |
| CR-09 | IMP distinguishes three documentation workflows from the six other repository trees. | IMP §6 inventory and VAL-G0 candidate run records |
| CR-10 | Requirements links EXP, PLT and CON. VAL checks the current source cases. | [Source registers](../requirements/#source-registers), registration check |
| CR-11 | API owns the logical profile. VAL distinguishes its tests from open delivery qualifications. | [Interfaces](interfaces/), VAL §§11–12, API-T01–10 |
| CR-12 | VEH distinguishes merged research from the dynamic profile and physical proof. | [VEH §13](../design/IVX-VEH/), PLT-T03, VAL-IT16 |
| CR-13 | ADR index separates reviewed SEC and VAL requirements from proposed details. | [Decision registers](decisions/#decision-registers), SEC §12 and VAL §11 |
| CR-14 | INF, AI and EXP adopt bounded outcome recovery, independent refresh and no replay after eviction. | API §6, AI-T27, VAL-IT32, host expiry and eviction tests |
| CR-15 | IMP restores code, YAML and diagram fences. | IMP §§3–6, parsed YAML and rendered Mermaid |
| CR-16 | SYS and DEV retain scope, BOM and illustration. SW v0.4 supersedes v0.3. | Conversion comparison above, DEV §04, SW T1 and T2 pending |

## Evidence still required

The [API host profile](interfaces/v0.1/) and [radio model](../research/infotainment/) exercise selected behavior with synthetic inputs. The integration cases remain planned. Demonstrate the actual firmware cut and service fencing on both boards, verify backend microphone isolation, and collect provider, identity, software update and independent cluster evidence. CarPlay and Android Auto still require separate qualified receivers. Record results against the exact candidate using the [run record](../validation/run-record.md).
