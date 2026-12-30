# IVX image composition and over-the-air updates

| Document control | Value |
|---|---|
| Identifier | IVX-PLT-003 |
| Version | 0.1 · 21 December 2026 |
| Status | Proposed image and release policy for review. Field updates remain unqualified. |
| Parent | [IVX-PLT-001 §§5–6](IVX_Platform_and_Deployment_v0.1.md#6-package-deployment-and-recovery) |
| Related | [PLT-002 §3](IVX_Communication_and_Process_Deployment_v0.1.md#3-logical-communication-and-lifecycle-ownership) · [SW §3.1](../IVX-SW/IVX_Software_Stack_v0.4.md#31-package-updates-and-recovery) · [SEC §8](../IVX-SEC/IVX_Security_and_Privacy_Architecture_v0.1.md#8-vehicle-isolation-and-update-trust) · [IMP](../IVX-IMP/) · [VAL](../IVX-VAL/) |
| Accountable repositories | `meta-ivx` product image · `meta-ivx-bsp` board and repair media · `ivx-platform` platform integration · `ivx` release inventory and evidence |

## 1. Decision for the first image

**Keep the service that starts applications in the base image. Ship the visible IVX launcher with the cockpit release.** Factory media contain both, so first boot works offline. Theia may replace a qualified cockpit release without replacing the service that starts it.

Ask one question for every dependency. *Can the device start, diagnose a failed update and restore a usable release with this dependency missing or broken?* If the answer is no, keep it in the base or provide and test an independent recovery path first. Apply the same rule to IVX code, upstream AGL software and third-party binaries.

| ID | Proposed decision |
|---|---|
| PLT-OTA-01 | A factory build supplies a board-specific base and a compatible, signed initial product release. Record both identities. |
| PLT-OTA-02 | The base owns the boot, trust, repair and activation mechanisms and their offline recovery dependencies. Changing these requires a serviced image release in this profile. |
| PLT-OTA-03 | Theia Update and Configuration Management (UCM) owns package transactions. A full update covers the managed software release. Neither full nor partial UCM updates switch root partitions. |
| PLT-OTA-04 | Each installed file has one delivery owner. Each process has one lifecycle owner. An update coordinator requests a hold or restart from that owner. |
| PLT-OTA-05 | Admit a release only against a compatible base, a declared data migration path and a locally available recovery set. Start provisionally and commit durably before admitting normal writes. |
| PLT-OTA-06 | Preserve mutable data, configuration and device identity under separate policies. An application release cannot replace boot policy, unit definitions, privileges, trust anchors or device credentials. |

### Development image and product image (measured 22 December 2026)

Every image built so far is AGL's `agl-ivi-demo-qt` with IVX added. Checked by `scripts/product_check.py` in the `ivx` repository, run after every image build, the emulator image of 22 December has 18 findings that no car may carry: a root login without a credential, AGL's publicly known KUKSA development keys (four packages), a media player daemon reachable beyond the device, and nine databroker tokens, one from each AGL demo application and service that reads the vehicle (audio mixer, HVAC, navigation, media player, dashboard, the VSS helper, the CAN provider's configuration) and one of IVX's simulator.

So the demo image cannot become a product image by removing a few packages: the demo applications bring their vehicle credentials with them. The consequences:

| Image | What it is | Rule |
|---|---|---|
| Development image (the emulator's, the bench board's) | The AGL demo image with IVX added | Built with `--development`; its record lists the findings it carries. Its plugins come from its fleet's depot, as every car's ([IVX-PLT-REL](IVX_Plugin_Release_v0.1.md)) |
| Product image | An image recipe of IVX's own, on AGL's platform packages without the demo applications | Must pass the product check with no finding. Not started: it follows the first board bring-up, and M0 and M1 are shown on development images |

### No Python on the device (owner's decision, 22 December 2026)

The head unit is short of memory and storage, and an interpreter with its library on the device is a tool for whoever gets in. So nothing that runs on the device is written in Python.

| Where | Rule |
|---|---|
| What IVX brings to any image: services, tools, plugin parts, the installer of plugins, update and repair helpers, unit hooks | Not Python, and no dependency on a Python package. C++ or Go |
| What a test puts into a running device or emulator guest: a client, a probe, a stand-in for another process | Not Python. A stand-in is built from the same sources as the real part or is a small compiled program |
| Product image | Carries no Python interpreter and no Python package. The product check reports each one as a finding |
| Development image | The AGL demo image brings Python with its demo tools (91 `python3` packages in the emulator image of 22 December). They stay until the product image recipe, and nothing of IVX's may use them |

Theia on the device, read from its code at `target/agl` `075a4025` by the `theia` agent and not yet run on an image without Python: the runtime and service packages hold compiled programs and shell only. Two update paths call Python: the Mender module `theia-app`, which overlays one application on a running release, and UCM applying a configuration package that carries `config/seed_defaults.json`. Neither is used: software arrives as a whole package through `theia-swp`, configuration through `theia-migrate`. `theia-framework` and the development packages belong to the build machine and are not installed on an image.

This rule is about the device. The checks that run on a build machine (the contract oracle, the emulator rig's runner, the register check) are not on the device and are outside it.

### Which AGL launcher?

The [Vimba 22.0.1 Pi 4 inventory](../../research/agl/evidence/pi4-packages.csv) and [offline unit inspection](../../research/agl/evidence/README.md) identify distinct components. The stock demo starts `launcher.service` with dependencies on `homescreen.service` and `applaunchd`. The demo homescreen in turn needs the compositor and launch daemon. The [upstream app template](https://git.automotivelinux.org/AGL/meta-agl/tree/meta-app-framework/recipes-core/applaunchd/applaunchd/agl-app@.service?id=ccb02d52238be73282b85e10099b3f4dd5b68467) runs a named application. Verify the actual unit graph on each built image.

| Component | Reference bring-up | Proposed IVX product profile |
|---|---|---|
| `agl-compositor`, its startup and socket units | Retain | Base. Provides the display and shell registration path. |
| `applaunchd`, `applaunchd-template-agl-app` and approved unit aliases | Retain | Base. Keep launch policy, service identity, application IDs and allowed entry points stable. The retained template runs every application as the one user `agl-driver`, so peer credentials and the Wayland, PipeWire and D-Bus sockets cannot tell the System UI, Nina's presenter and other applications apart. Per-application identity (a distinct user or security domain per unit) is required before any check relies on who the peer is (SEC §7). |
| `homescreen` and `launcher` from `agldemo` | Keep the pair on the unmodified reference image for comparison | Exclude both from the product after verifying the native replacement. Remove their enablement and dependencies together. Do not retain a competing shell or restart loop. |
| IVX cockpit unit and fixed startup entry point | Absent from upstream demo | Base. systemd owns the unit. Boot selects a verified release through the recovery mechanism independently of the cockpit UI. |
| IVX first frame, home surface, launcher UI, QML, private plugins and assets | Test as a candidate | Seed the complete cockpit in the factory release and update it as one compatible group. Keep a locally recoverable known-good set. |

If the IVX shell cannot register, accept input, launch an approved application and return home without the demo pair, retain the reference profile for bring-up. Block promotion of the product image. Do not silently use the demo UI for recovery. A launcher-only visual change belongs in the cockpit release. A new privileged launch rule, system unit or compositor ABI requires a base revision. A defect in the launch daemon itself is serviced with the base. Moving that daemon into OTA later requires an independent way to start, probe and restore it with the daemon failed.

## 2. Image bill of materials

Delivery here means **how installed bytes may change after provisioning**. Product builds must also record the initial source of those bytes. This table is the proposed allocation for image engineering. It does not assert package availability on Q6A.

| Delivery | Contents and boundary | Change route |
|---|---|---|
| Board and boot | Partition layout, boot firmware, bootloader, kernel, device tree, modules including TIPC support, board firmware and GPU drivers | Board-specific serviced image or vendor procedure. Record each artifact separately, including items outside the root filesystem. |
| Base OS and shared ABI | AGL/Linux, systemd, loader, libc, shared C++ runtime, common Qt and Wayland libraries, graphics plugins, device rules and shared HAL backends | Matched image rebuild. Pin Qt/QML import and plugin ABI against the cockpit. |
| Base infrastructure | Launch stack above, D-Bus policy, PipeWire/WirePlumber, core networking, BlueZ, required KUKSA broker and access policy on its assigned host | Image-managed initially. Replacing a shared service needs a reviewed migration of all clients and recovery dependencies. |
| Base update and repair | Stable boot reconciliation entry point, trust verifier, Theia supervisor, UCM, required health and state-management services, PER and its required storage dependencies, optional installer and transport if selected | Keep the executable recovery path outside the switched tree. Service these through the base image until an independent self-update and recovery design is qualified. |
| Product release | Cockpit group, L8 worker, domain services and adapters, local observer and eligible third-party payloads, with private libraries, translations and compatible assets | UCM signed release. Use one complete compatible release initially. Split individual components only after proving independent restart and recovery. |
| Configuration and state | Static deployment JSON, mutable configuration, user stores, cached content, credentials, update journal and recovery snapshots | Base owns deployment and privilege settings. Version release-private defaults with code. Use typed PER for mutable configuration. Migrate service data explicitly. Provision device secrets separately. |
| External or separately governed | Existing vehicle gateway, mandatory cluster, peripheral firmware and vendor-controlled receiver or firmware updates | Record owner and compatibility. No authority to flash or update these through the cockpit transaction. A separately packaged local adapter can qualify independently. |
| Nina (mandatory component) | Her core (`nina-car-core`, serving `panel.v1` on a Unix socket), her persona view (`nina-car`, the `ivx.persona/1` component the System UI starts) and the component manifest | **One release set** (decided 22 December 2026): Mender delivers it as one artifact, and UCM admits, activates and rolls it back as one transaction. Core and view are never updated separately, because `panel.v1` between them has no version negotiation. The set declares the `ivx.persona` contract version it speaks, and activation is refused when the System UI in the base does not offer it. Her data is not part of the set: a rollback restores the matching data or is refused (SEC §7). The user her core runs as is set by image policy, not by her package (see the launch-template row on shared identity). |

### Third-party application eligibility

The base launch policy maps each approved application ID to one lifecycle owner, unit or process group, permitted entry point, service identity, data owner and readiness probe. Resolve the entry point within the selected, verified release and check its executable and private dependency digests on each start. The launcher accepts only the stable ID. A payload cannot supply a new unit, command line, search path into another release or alternate activation route.

The owner must hold activation, drain work, stop the whole process group and verify that no descendant, helper, socket owner or writer survives. Check actual process identities and mapped libraries on restart. Require a functional probe through the application's normal interface and a compatible state restoration test. An app with a surviving helper, an independent updater, an inaccessible data store or no controllable restart path stays out of OTA until resolved. Verify redistribution rights separately.

### Example factory layout

The paths below are illustrative. Resolve actual names in the board inventory. The fixed entry point reads only an approved release selection and refuses unresolved transactions.

```text
Factory image B1
  base       systemd, compositor, applaunchd, IVX unit, recovery tools
  seed       verified product release C1, ready for offline startup
  storage    persistent journal, selectors, service data, recovery assets

After an accepted C2 update on B1
  base       B1 unchanged
  current    releases/C2   cockpit + UI assets + compatible managed services
  previous   releases/C1   retained with the matching recovery data
  storage    committed transaction and C2-compatible service data
```

On first installation there may be no previous selection. Preserve an independently verifiable copy of the factory seed or require authenticated service recovery if that seed is lost. A retained release is eligible only while authorized and data-compatible. Before a later campaign, retain the last approved recovery pair through commit.

### Image construction and release inventory

1. **`meta-ivx-bsp`** supplies machine overrides, recovery entry procedure and measured storage constraints. Keep Pi 4 and Q6A artifacts distinct even if both execute AArch64 code.
2. **`meta-ivx`** assembles the base package set and stable units. Inspect the resolved rootfs manifest, package-provided paths, presets, aliases, socket activation and launch descriptors. Removing a demo package from one image list is insufficient if a package group pulls it back in.
3. **Product build and release engineering** produce pinned native binaries and assets. Package the same tested release layout for factory seeding and subsequent OTA. Yocto installs or provisions the seed once. The image package manager must never independently upgrade files in the active UCM tree. No unattended DNF upgrade path.
4. **`ivx`** records the image digest, immutable release digest, board compatibility, actual installed file owners, runtime dependencies, lifecycle owner, unit or process ID, interface and schema versions, health probe, migration and recovery assets, SBOM, licenses and signing provenance. Fail the build review for unclassified executables, duplicate paths or a recovery dependency that resolves through the candidate.
5. Boot offline into the verified seed before publishing the image. Verify first frame, input, launch, return home and diagnostic access with Nina, the network and vehicle feed absent. Record the board, build IDs and actual execution paths.

Resolve the dependency graph in both directions. The base must boot and run recovery with the product release unavailable. Release binaries may depend only on declared base interfaces and their own complete, versioned dependency set. Include dynamically loaded Qt plugins, QML imports, shared objects and helper processes in that check.

**Recovery manifest per board.** Generate this from the resolved image and compare it with boot observations. Record each artifact's real path after link resolution, provider, digest, mount and unit ordering. Reject missing or release-dependent entries. Include the following groups.

| Group | Required entries and proof |
|---|---|
| Execution | Boot reconciliation executable, UCM, supervisor, loader, libraries, interpreters, plugins and helpers. Trace what actually loads with the candidate absent, then corrupt, and the network disconnected. |
| Storage | Filesystem drivers, mount and repair tools, local journal and checkpoint locations, protected security floor and required storage services. If recovery uses PER, include PER and its durable **local** backend. Remote etcd and fleet status may be unavailable throughout recovery. |
| Trust and control | Verification keys and rotation policy, trusted time source and outage behavior, power checks, watchdog, hold enforcement, diagnostic access and board repair entry. Verify these start before dependent applications or remain accessible when startup fails. |

The signed compatibility record must bind a release to supported board and base IDs, runtime ABI, Qt plugins and imports, Artheia contracts, permitted activation targets, data versions and recovery requirements. Check actual dependencies and artifact digests as well as version labels. A security fix in an image-owned component requires a tracked base maintenance release and field service plan. Publish its supported base range and the last compatible product release.

**Install confinement.** The signed manifest enumerates permitted relative paths, types, sizes, digests, modes, owners and approved migrator identities. The base policy remains an independent upper bound. Extract into a fresh private staging directory with enforced size and entry limits. Reject absolute or traversing paths, duplicate destinations, symbolic and hard links, special files, privilege or capability changes, undeclared files and unapproved hooks. Permit only regular files and directories in this profile. Do not execute package scripts during extraction. Verify the resulting tree against the manifest before publication.

Mount or otherwise enforce the base and accepted release trees as read-only to payloads and the extractor. Confine the extractor to staging. Only the base transaction service can publish a sealed tree or change selectors. Keep journals, recovery assets, unit policy and trust state outside the extractor's write access. Verify enforcement with a correctly test-signed but policy-invalid package.

### Storage contract

| Logical area | Required behavior |
|---|---|
| Base and boot | No UCM writes. The machine recipe selects the real layout and protection mechanism. |
| Release storage | Separate writable area for verified release directories, active and previous selections, staging and retained recovery assets. Keep selector replacement on one filesystem. |
| Durable transaction and data storage | Survives restart and release replacement. Persist the transaction journal, migration checkpoints, compatible snapshots and security version floors outside the switched tree. Protect credentials separately. |
| Disposable storage | Bound download, temporary extraction, caches and logs. Eviction cannot remove the active release, recovery assets or journal. |

Before staging, require free space per filesystem for the additional download, expanded candidate, migration workspace, data snapshot, durable records and reserve at peak overlap. Account for retained releases already on disk. Recheck before quiescing. Never delete the only recovery copy to make room. Record measured bytes and inodes per target. These are storage roles, with no requirement for another root partition.

Reserve recovery bytes and inodes independently of staging quotas. If either runs out during staging, abort without changing the accepted pair. During migration, stop at the last durable checkpoint and enter recovery under hold. On journal, floor or commit write failure, treat completion as unknown and reconcile from durable state. If progress cannot be recorded, isolate the affected group and preserve the recovery set for service.

## 3. Package transaction

Follow the [PLT-001 state model](IVX_Platform_and_Deployment_v0.1.md#61-transaction-state-model). The base-owned **Theia UCM** is the single transaction authority and the only writer of release and recovery selectors. Its boot reconciliation code runs under the same exclusive transaction lock. Installer, lifecycle owner, PER and fleet controller cannot independently declare success or select a release. Mender is the delivery path. Its update module only stages the artifact and calls UCM. Mender's client keeps its own persisted state machine (download, install, commit or rollback) and reports the result to its server itself, so the module's install, commit and rollback results SHALL be derived from UCM's journal, and after a reboot UCM reconciles before Mender resumes. A module that switches `current` independently is incompatible with this profile.

### 3.1 Holds, migration and provisional launch

Before any application auto-start, base startup closes admission for managed releases. UCM reconstructs the affected dependency graph and holds from the journal before opening any launch path. Include dependent consumers, shared writers, helpers, sockets, timers, D-Bus activation, launcher requests, watchdog restarts and supervisor respawn. A restarted owner starts closed and must reacquire the current decision. A hold suppresses ordinary launches even during a probe.

1. **Acquire holds.** Persist the transaction ID, affected set and required owners before asking them to drain. Record each acknowledgement. Revoke grants and verify the stopped process trees and writers. If an owner refuses, times out or restarts, stop the transition. Before any mutation, confirm the prior pair is intact, durably abort and release acquired holds through the owners. After mutation use recovery. An unacknowledged or ambiguous hold never permits activation.
2. **Restrict writes.** Only the identified, approved migrator for each data owner may write the declared migration target under UCM control. Prefer an isolated working copy. Fence all other writers. Persist idempotent checkpoints before advancing. An irreversible step requires an already verified forward recovery path. Ordinary services cannot write production data until durable commit.
3. **Probe under hold.** UCM grants the existing lifecycle owner a single-use startup permission bound to transaction, owner generation, exact release and executable digests, dependency set, checkpoint, purpose and deadline. Start only those verified dependencies and the designated candidate. Isolate synthetic inputs, disposable test data and service endpoints. Deny external effects, user traffic and production writes. Verify fresh process identities, schema, functional readiness and cockpit frame, input and return home. Revoke on expiry, restart, failure or completion. Stop the probe tree and verify cleanup before normal startup or recovery. Never promote a probe process with its test grants.

### 3.2 Durable transaction order

Keep one authenticated, ordered local journal outside switched content. Bind each record to the transaction, board, base, old and new digests, data checkpoints, security versions, holds, attempt counters and confirmation state. Preserve a last valid record through torn writes. **Volatile PER fallback is forbidden for journal, checkpoints, recovery authority and commit.** If the qualified local store cannot establish durable state, block the transition. A remote marker may report progress but cannot authorize local startup.

For every mutation, persist intent first, perform and persist the change, then record completion. Flush file contents and metadata, publish a same-filesystem replacement atomically where applicable and synchronize every affected parent directory. Check all write and sync results. Bind journal and checkpoint digests to the protected transaction generation and reject stale or conflicting records. Use the equivalent durable transaction barrier for databases and protected counters. Verify readback on the actual storage stack. A rename alone provides no power-loss proof. See [Linux fsync(2)](https://man7.org/linux/man-pages/man2/fsync.2.html).

| Order | Durable action | Condition to advance |
|---|---|---|
| 1 · Acquire and stage | Download without touching the live set. Verify signed metadata, freshness, target, manifest, sealed contents, space and available recovery material. Record plans and current floor. | Reject any failed check before quiescence. Require authorized maintenance and adequate power. Unknown vehicle state cannot imply parked. |
| 2 · Prepare recovery | Acquire all holds. Persist a consistent checkpoint of the accepted data and its matching release digest. Publish and verify the recovery pointer to that pair before touching the active selector. | Both the journal and actual recovery assets agree. Retain the prior recovery assets until the new reference is durable. Pre-stage authorized forward recovery if rollback could become ineligible. |
| 3 · Install and migrate | Record selector intent, switch to the sealed candidate, persist and verify the actual target. Execute only approved migration steps and persist the resulting data checkpoint and schema identity. | Recovery can identify the last completed step even if the selector and data temporarily differ. All normal admission remains closed. |
| 4 · Prove health | Probe under §3.1. Persist health evidence, candidate and checkpoint identities, and campaign confirmation if required. | The candidate passes within budget. Before a floor increase verify an independent recovery pair valid at the proposed floor or a signed forward recovery set with compatible data. |
| 5 · Decide and advance floor | Durably record the commit decision for the verified pair, recovery choice and intended security floor. This decision obliges forward completion. Only now may UCM request a monotonic floor advance. Persist and read back the protected floor and record the result, including an unchanged floor. | Never advance the floor during staging or provisional execution. Once the decision is durable, reconcile forward even if the floor still reads its old value. An unreadable or unexpected floor blocks admission. |
| 6 · Commit and reopen | Recheck actual floor, selection, compatible data and recovery eligibility. Persist the final committed pair, then release holds for normal startup under the owners. | Revalidate service identity and readiness before admitting writes. Record the first permitted write and report when connected. A lost report cannot trigger reinstall. |

**Rollback eligibility.** The floor is a minimum accepted security version per protected update scope. A release must meet the effective floor, retain valid authorization and have matching compatible data. An older functional version may qualify when its security version still meets the floor. Never lower the floor, revive revoked metadata or infer authorization from a retained pointer. After a durable decision, the intended floor is binding even before its hardware or storage update completes. Keep metadata freshness checks separate from the release floor. [SEC §8](../IVX-SEC/IVX_Security_and_Privacy_Architecture_v0.1.md#8-vehicle-isolation-and-update-trust), [TUF](https://theupdateframework.github.io/specification/latest/) and [Uptane](https://uptane.org/docs/2.1.0/standard/uptane-standard) inform this policy. No conformance is claimed.

### 3.3 Bounded recovery and repair

Pin finite per-board attempt limits, watchdog windows and confirmation deadlines in the approved profile. Charge each attempt durably **before** starting it. Preserve the remaining count and original deadline across process restarts and reboots. Missing limits block activation. Without trusted time, refuse new time-dependent authorization and treat any unprovable pending deadline as expired. Time comes from Theia's NTP service. A 12 V UPS (planned, not yet in the device BOM) carries the device through short supply interruptions, so the clock and a pending transaction survive them. The Raspberry Pi 4 has no battery-backed clock: after a longer power-off the device boots without trusted time until NTP has synchronized, and this rule applies for that period. Never restart its window. Use an already authorized offline recovery path only when its eligibility can still be established. Otherwise isolate. Exhausted budgets require service intervention.

At boot compare the last valid journal record with the actual selectors, digests, data checkpoints and protected floor. Resolve an incomplete intent by inspecting what persisted. Do not replay a non-idempotent step. If no trustworthy record survives, keep holds closed and retain base diagnostics.

| Last durable evidence | Recovery decision |
|---|---|
| Staging, partial holds or recovery-pointer publication only | Verify the unchanged accepted pair. Reconstruct the recovery reference from validated records if necessary. Abort and release holds only when the old pair is proven intact. |
| Selector change, migration or provisional launch before the commit decision | Resume isolated verification within budget or restore an eligible previous release **and matching data snapshot**. Recheck schema and health and persist the recovered pair before reopening. |
| Irreversible migration or prior pair ineligible | Resume the verified forward recovery plan from its last checkpoint or isolate. Never open newer data with an incompatible binary. |
| Commit decision durable, final record missing | Reconcile the intended floor with the actual protected value, finish any pending advance idempotently and verify the decided pair. If it cannot be restored, use authorized forward recovery or isolate. Never infer success from the selector. |
| Final commit durable, holds still present | Verify the committed pair and resume once. Require fresh sessions and grants. |
| No valid set, exhausted budget, corrupt base or unbootable device | Stop automatic cycling. Use base diagnostics where available and escalate to authenticated, board-specific service recovery. |

**Worked example.** The active cockpit is C1 on base B1. C2 changes launcher QML and a private plugin. The compatibility check accepts B1. A power cut occurs after selection of C2 and before first-frame validation. On restart the base reads the journal and holds the cockpit unit. If C2 cannot load its imports before the commit decision and C1 remains authorized, restore C1 with matching data, verify launch and return home, then reopen. The compositor, `applaunchd` and unit definitions never changed. If C2 instead requires a new shared Qt ABI, reject it on B1 before quiescence. Deliver the matched base and seed through the service process.

**Base service procedure.** Identify the board and storage revision. Verify the signed repair bundle, supported starting state, applicable security floor and approved data disposition. Block a seed below the floor, even on fresh media. Export only authorized recoverable state. Enter the separately qualified board recovery mode, install and verify the matched base and seed, preserve the protected security floor, preserve or reprovision device identity under policy, and quarantine any incompatible retained release before first boot. Restore only compatible data, verify offline startup and recovery access, then record the new base and release. Pi 4 removable-media restoration and the Q6A vendor recovery path each require their own tested runbook. No unattended base repair or A/B fallback is assumed.

## 4. Upstream evidence and integration blockers

Source inspection at [Theia 6f4c4d99](https://github.com/perotheia/theia/tree/6f4c4d991d7e229252c1fc46a70fafd5f5419c7c) informs this proposal. Recheck the selected pin and actual build configuration before enabling OTA.

| Evidence | Implication for IVX |
|---|---|
| [UCM model](https://github.com/perotheia/theia/blob/6f4c4d991d7e229252c1fc46a70fafd5f5419c7c/system/services/ucm/package.art#L1-L78) and [release layout](https://github.com/perotheia/theia/blob/6f4c4d991d7e229252c1fc46a70fafd5f5419c7c/services/ucm/impl/release_dir.hpp#L112-L139) describe software and configuration packages, `releases/<version>`, `current` and `previous`. | Reuse the release-directory concept. The previous pointer update is best effort in this helper. Verify the recovery target and journal independently before switching. |
| [UCM install and validation](https://github.com/perotheia/theia/blob/6f4c4d991d7e229252c1fc46a70fafd5f5419c7c/services/ucm/impl/UcmGate_handlers.cc#L544-L575) delegates to Mender before the validation event. The direct verification hook is unfinished. The [module](https://github.com/perotheia/theia/blob/6f4c4d991d7e229252c1fc46a70fafd5f5419c7c/platform/runtime/ota/modules/theia-release#L139-L176) switches the selector at install. | Verify actual signature enforcement, ordering and holds end to end. A successful installer or FSM event alone cannot establish IVX acceptance. Block field activation until the chosen path passes the negative tests. |
| [Partial installation](https://github.com/perotheia/theia/blob/6f4c4d991d7e229252c1fc46a70fafd5f5419c7c/services/ucm/impl/UcmGate_handlers.cc#L663-L676) and [partial recovery](https://github.com/perotheia/theia/blob/6f4c4d991d7e229252c1fc46a70fafd5f5419c7c/services/ucm/impl/UcmGate_handlers.cc#L736-L745) record intent at this pin. [RDS](https://github.com/perotheia/theia/blob/6f4c4d991d7e229252c1fc46a70fafd5f5419c7c/system/services/rds/package.art#L1-L15) illustrates supervising a prebuilt third-party binary. | Require proof of actual stop, replacement, restart and restore for each supported lifecycle owner. Keep partial updates disabled until qualified. |
| [UCM activation marker](https://github.com/perotheia/theia/blob/6f4c4d991d7e229252c1fc46a70fafd5f5419c7c/services/ucm/impl/UcmGate_handlers.cc#L112-L129) uses PER. [PER initialization](https://github.com/perotheia/theia/blob/6f4c4d991d7e229252c1fc46a70fafd5f5419c7c/services/per/impl/PerClient_handlers.cc#L206-L261) can select a volatile backend. | Prove local durable recovery with remote services unavailable. A volatile write cannot satisfy the journal or commit requirement. If durability is unavailable, block activation. |

## 5. Acceptance and handoff

All cases are planned. [IMP §9](../IVX-IMP/IVX_Implementation_Roadmap_v0.2.md#9-packaging-ota-security-and-supply-chain-guardrails) assigns owners. [VAL §9](../IVX-VAL/IVX_Integration_and_Validation_Strategy_v0.2.md#9-milestone-release-and-qualification-gates) controls promotion. M0 S08 supplies V1 model evidence only.

| Case | Stimulus | Required evidence |
|---|---|---|
| PLT-OTA-T01 | Resolve each board's image and release manifests. Trace actual mounts, executable paths, libraries, plugins, service dependencies and boot order. | One owner per path and process, no demo launch dependency, complete base recovery inventory and compatible ABI and license records. |
| PLT-OTA-T02 | Boot offline normally, then with the candidate missing and corrupt in separate runs. Disconnect all remote storage and fleet services. | Native seed reaches usable UI. The base independently reconciles before auto-start and restores a verified pair or isolates with local diagnostics. No candidate helper loads into the recovery path. |
| PLT-OTA-T03 | Offer stale, wrong-board, unsigned or incompatible sets. Use valid test signatures on payloads violating path, link, type, privilege, hook and size policy. | Reject before quiescence. Prove unchanged protected files, selectors, security floor and accepted data, with a durable rejection reason. |
| PLT-OTA-T04 | Refuse a partial hold, restart an owner during a hold, request alternate activation and replay an expired probe permission. Separately fail a cockpit first frame and a third-party readiness check with a surviving helper. | Prove release of partial holds only after safe abort, closed startup on restart, exact probe identity, isolated data, zero external effects and descendant cleanup. Verify each application independently restores the correct executable, dependencies and data or remains isolated. |
| PLT-OTA-T05 | Cut power immediately before and after each durable operation in §3.2, including recovery-pointer publication, migration checkpoint, selector, decision, floor advance, final commit and reopening. Test both unchanged and raised floors. | Record journal, observed floor, pointers, health and first normal write. Before decision restore only an eligible pair or complete verified recovery. After decision finish forward or isolate. No lower floor or mixed pair. |
| PLT-OTA-T06 | Interrupt an irreversible migration, then revoke the old version or fail forward recovery. | Resume an authorized signed forward set at a verified checkpoint or isolate. No incompatible binary opens newer data. |
| PLT-OTA-T07 | Fail PER durability, lose trusted time or confirmation, repeat reboots and exhaust bytes and inodes separately at staging, migration and journal commit. | No volatile commit, reset of the attempt budget, lost recovery copy or admission after unknown persistence. Record bounded offline recovery, safe abort or isolation at each point. |
| PLT-OTA-T08 | Restore serviced image and seed on disposable media through each target's independent repair entry with the installed base unavailable. | Separate board runbook and execution record for authorization, identity, data disposition, first boot and recovery entry. A package rollback cannot pass this case. |

Archive the inventory, signed release references, versions and hashes, supervisor events, hold receipts, power-cut point, boot reconciliation decision, health output and first permitted write in the [run record](../../validation/run-record.md). Preserve PLT-T06/07, SEC-T21/22 and VAL-IT19–21. A passing document check verifies case and gate references only.

## 6. Revision history

| Revision | Date | Change |
|---|---|---|
| 0.1 | 21 December 2026 | Proposed image boundary, launcher decision, third-party eligibility, transaction and recovery tests. |
| 0.1 review revision | 21 December 2026 | [PR #11 review](https://github.com/ivx-dev/ivx-docs/pull/11#pullrequestreview-6436439153) · Defined durable ordering, provisional launch, confinement, offline recovery and evidence gates. |
| 0.1 amendment | 22 December 2026 | Development image and product image; no Python on the device. |
