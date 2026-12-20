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

### Which AGL launcher?

The [Vimba 22.0.1 Pi 4 inventory](../../research/agl/evidence/pi4-packages.csv) and [offline unit inspection](../../research/agl/evidence/README.md) identify distinct components. The stock demo starts `launcher.service` with dependencies on `homescreen.service` and `applaunchd`. The demo homescreen in turn needs the compositor and launch daemon. The [upstream app template](https://git.automotivelinux.org/AGL/meta-agl/tree/meta-app-framework/recipes-core/applaunchd/applaunchd/agl-app@.service?id=ccb02d52238be73282b85e10099b3f4dd5b68467) runs a named application. Verify the actual unit graph on each built image.

| Component | Reference bring-up | Proposed IVX product profile |
|---|---|---|
| `agl-compositor`, its startup and socket units | Retain | Base. Provides the display and shell registration path. |
| `applaunchd`, `applaunchd-template-agl-app` and approved unit aliases | Retain | Base. Keep launch policy, service identity, application IDs and allowed entry points stable. |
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
| External or separately governed | Existing vehicle gateway, mandatory cluster, peripheral firmware, independently deployed Nina runtime and vendor-controlled receiver or firmware updates | Record owner and compatibility. No authority to flash or update these through the cockpit transaction. A separately packaged local adapter can qualify independently. |

**Third-party example.** An application with a private executable, bundled resources, an existing approved launch identity and a functional readiness probe can be a UCM payload even if systemd starts it. Verify redistribution rights, dependencies, stop behavior, state compatibility and rollback. A binary that replaces a shared library, installs a privileged service or needs an untracked post-install script stays out of that transaction. Support for supervising a prebuilt executable does not prove that it can be safely updated.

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

The signed compatibility record must bind a release to supported board and base IDs, runtime ABI, Qt plugins and imports, Artheia contracts, permitted activation targets, data versions and recovery requirements. Check actual dependencies and artifact digests as well as version labels. A security fix in an image-owned component requires a tracked base maintenance release and field service plan. Publish its supported base range and the last compatible product release.

### Storage contract

| Logical area | Required behavior |
|---|---|
| Base and boot | No UCM writes. The machine recipe selects the real layout and protection mechanism. |
| Release storage | Separate writable area for verified release directories, active and previous selections, staging and retained recovery assets. Keep selector replacement on one filesystem. |
| Durable transaction and data storage | Survives restart and release replacement. Persist the transaction journal, migration checkpoints, compatible snapshots and security version floors outside the switched tree. Protect credentials separately. |
| Disposable storage | Bound download, temporary extraction, caches and logs. Eviction cannot remove the active release, recovery assets or journal. |

Before staging, require free space per filesystem for the additional download, expanded candidate, migration workspace, data snapshot, durable records and reserve at peak overlap. Account for retained releases already on disk. Recheck before quiescing. Never delete the only recovery copy to make room. Record measured bytes and inodes per target. These are storage roles, with no requirement for another root partition.

## 3. Package transaction

Follow the [PLT-001 state model](IVX_Platform_and_Deployment_v0.1.md#61-transaction-state-model). The following rules specialize it for one device. The device must be able to recover after loss of power or network at any transition.

| Phase | Required action | Exit condition |
|---|---|---|
| Acquire | Download to isolated storage. Record device and base identity, campaign, transaction, artifact hashes and intended release. Leave the live selection untouched. | Complete bounded payload and metadata available. Interrupted downloads cannot start anything. |
| Verify and stage | Verify signatures, target, metadata freshness, anti-rollback policy, dependencies, storage, allowed paths and migration plan before exposing executable content. Check the recovery set independently. | Durable record identifies the old and candidate sets, schema versions, recovery choice and allowed fallback. Reject uncertain trust, time or compatibility before taking holds. |
| Quiesce | Require an authorized maintenance window and adequate power. Unknown vehicle state cannot imply parked. Hold all affected launch paths, including activation requests and restart triggers. Drain work, revoke grants and stop writers through their owners. Snapshot consistent data. | Every owner acknowledges the hold. Abort and release partial holds if any owner refuses. |
| Activate | Journal intent. Install the complete verified set, switch the release selector and migrate data with durable checkpoints. Record each completed step. | Observed selection, artifacts and data match the intended candidate. Normal traffic stays closed. |
| Prove health | Launch provisionally under the declared owners. Verify actual binary identities, fresh service sessions, dependencies, schema compatibility and release-specific tests. Exercise cockpit registration, frame, input and return home using isolated fixtures. | Bounded health window succeeds. If the campaign requires remote confirmation, persist its identity and deadline and wait only within the approved window. |
| Commit | Durably record the accepted release and matching data revision, then release holds and admit normal traffic. Retain the approved recovery set. | Record the first admitted write and report the result when connected. A lost report cannot trigger a second install. |

Theia is the sole commit authority. An optional Mender module may deliver or install artifacts under that transaction. Verify that only one component changes the selector and only at the authorized phase. Do not combine a module that activates during download or installation with a second independent switch by UCM. Keep signing keys outside image builds and PR CI. [SEC §8](../IVX-SEC/IVX_Security_and_Privacy_Architecture_v0.1.md#8-vehicle-isolation-and-update-trust) governs trust. Use [TUF metadata checks](https://theupdateframework.github.io/specification/latest/) and [Uptane vehicle update requirements](https://uptane.org/docs/2.1.0/standard/uptane-standard) as review references. No implementation or conformance claim follows.

### Reboot, rollback and repair

On each boot reconcile the durable journal, installed digests, selector, data version and authorization floor **before starting affected writers**. A selector change directs subsequent opens to a different release. Running processes can retain old binaries, libraries or QML resources, so stop the whole affected group and check the restarted identities. If the journal or trust evidence is unavailable, isolate affected packages and retain base diagnostics.

| Last durable evidence | Recovery decision |
|---|---|
| Download or staging incomplete, previous set verified and untouched | Discard or resume the staged download. Start the accepted set. |
| Hold acquired, switch or migration in progress | Reconcile actual files and data with the recorded intent. Resume only a verified idempotent step. Otherwise enter the recorded recovery strategy. |
| Candidate selected without healthy commit | Never infer success from the selector. Resume isolated verification within the remaining budget or recover. Loss of campaign confirmation cannot create indefinite provisional operation. |
| Reversible migration | Restore the authorized previous release **and matching data snapshot**. Verify schema and health before any normal write. |
| Irreversible migration or previous release revoked | Use a pre-staged signed compatible forward recovery set. Never lower the security floor. Isolate if no verified pair can start. |
| Commit durable, interruption before services reopen | Verify the committed pair and resume once. Do not replay actions, input, credentials or grants from the prior session. |
| No valid set, repeated failed recovery, corrupt base or unbootable device | Stop automatic cycling at the declared limit. Use a base diagnostic path when available. Escalate to authenticated, board-specific service recovery. |

**Worked example.** The active cockpit is C1 on base B1. C2 changes launcher QML and a private plugin. The compatibility check accepts B1. A power cut occurs after selection of C2 and before first-frame validation. On restart the base reads the journal and holds the cockpit unit. If C2 cannot load its imports within the permitted probes, restore C1 with matching data, verify launch and return home, then reopen. The compositor, `applaunchd` and unit definitions never changed. If C2 instead requires a new shared Qt ABI, reject it on B1 before quiescence. Deliver the matched base and seed through the service process.

**Base service procedure.** Identify the board and storage revision. Verify the signed repair bundle, supported starting state and approved data disposition. Export only authorized recoverable state. Enter the separately qualified board recovery mode, install and verify the matched base and seed, preserve or reprovision device identity under policy, and quarantine any incompatible retained release before first boot. Restore only compatible data, verify offline startup and recovery access, then record the new base and release. Pi 4 removable-media restoration and the Q6A vendor recovery path each require their own tested runbook. No unattended base repair or A/B fallback is assumed.

## 4. Upstream evidence and integration blockers

Source inspection at [Theia 6f4c4d99](https://github.com/perotheia/theia/tree/6f4c4d991d7e229252c1fc46a70fafd5f5419c7c) informs this proposal. Recheck the selected pin and actual build configuration before enabling OTA.

| Evidence | Implication for IVX |
|---|---|
| [UCM model](https://github.com/perotheia/theia/blob/6f4c4d991d7e229252c1fc46a70fafd5f5419c7c/system/services/ucm/package.art#L1-L78) and [release layout](https://github.com/perotheia/theia/blob/6f4c4d991d7e229252c1fc46a70fafd5f5419c7c/services/ucm/impl/release_dir.hpp#L112-L139) describe software and configuration packages, `releases/<version>`, `current` and `previous`. | Reuse the release-directory concept. The previous pointer update is best effort in this helper. Verify the recovery target and journal independently before switching. |
| [UCM install and validation](https://github.com/perotheia/theia/blob/6f4c4d991d7e229252c1fc46a70fafd5f5419c7c/services/ucm/impl/UcmGate_handlers.cc#L544-L575) delegates to Mender before the validation event. The direct verification hook is unfinished. The [module](https://github.com/perotheia/theia/blob/6f4c4d991d7e229252c1fc46a70fafd5f5419c7c/platform/runtime/ota/modules/theia-release#L139-L176) switches the selector at install. | Verify actual signature enforcement, ordering and holds end to end. A successful installer or FSM event alone cannot establish IVX acceptance. Block field activation until the chosen path passes the negative tests. |
| [Partial installation](https://github.com/perotheia/theia/blob/6f4c4d991d7e229252c1fc46a70fafd5f5419c7c/services/ucm/impl/UcmGate_handlers.cc#L663-L676) and [partial recovery](https://github.com/perotheia/theia/blob/6f4c4d991d7e229252c1fc46a70fafd5f5419c7c/services/ucm/impl/UcmGate_handlers.cc#L736-L745) record intent at this pin. [RDS](https://github.com/perotheia/theia/blob/6f4c4d991d7e229252c1fc46a70fafd5f5419c7c/system/services/rds/package.art#L1-L15) illustrates supervising a prebuilt third-party binary. | Require proof of actual stop, replacement, restart and restore for each supported lifecycle owner. Keep partial updates disabled until qualified. |
| [UCM activation marker](https://github.com/perotheia/theia/blob/6f4c4d991d7e229252c1fc46a70fafd5f5419c7c/services/ucm/impl/UcmGate_handlers.cc#L112-L129) uses PER. [PER initialization](https://github.com/perotheia/theia/blob/6f4c4d991d7e229252c1fc46a70fafd5f5419c7c/services/per/impl/PerClient_handlers.cc#L206-L261) can select a volatile backend. | Prove local durable recovery with remote services unavailable. A volatile write cannot satisfy the journal or commit requirement. If durability is unavailable, block activation. |

## 5. Acceptance and handoff

The following cases are planned. [IMP-WP08/09](../IVX-IMP/) own build inputs and board separation. IMP-WP16 and PLT-W04/05 own transaction and recovery integration. [VAL](../IVX-VAL/) separates model evidence, board behavior and the V7 fault lab. The M0 S08 simulation cannot qualify a deployed update.

| Case | Stimulus | Required evidence |
|---|---|---|
| PLT-OTA-T01 | Inspect the resolved product image and seed for each board | One delivery and lifecycle owner where applicable, no demo launch dependencies, no switched recovery dependencies, ABI and license inventory complete |
| PLT-OTA-T02 | Boot offline, then remove or corrupt the selected cockpit in an isolated test | Normal boot reaches usable native UI. Recovery entry remains runnable, selects a verified compatible set or isolates with diagnostics |
| PLT-OTA-T03 | Offer wrong-board, stale, unsigned, incompatible, oversized or base-modifying payload | Reject before quiescence or change of selection. Record reason and unchanged base and release digests |
| PLT-OTA-T04 | Force a launch request during a hold, fail the new cockpit before first frame, then fail a third-party health probe | No duplicate process or competing restart. Recover the matching group and verify native interaction before writes |
| PLT-OTA-T05 | Cut power across journal writes, selector change, reversible migration, health test and commit | Reconcile on boot and prove one compatible package/data pair and first permitted write. Cover VAL-IT19 |
| PLT-OTA-T06 | Interrupt an irreversible migration, then deny the old version or fail forward recovery | Resume a compatible signed forward set or isolate. No stale binary opens new data. Cover VAL-IT20 |
| PLT-OTA-T07 | Lose PER durability or connectivity at startup and during provisional activation | No volatile commit. Bounded offline recovery or isolation with reason, no duplicate execution |
| PLT-OTA-T08 | Restore serviced image and seed on disposable media for each target | Independent board record of identity handling, data disposition, first boot and recovery entry. No product rollback claim from base repair |

Archive the inventory, signed release references, versions and hashes, supervisor events, hold receipts, power-cut point, boot reconciliation decision, health output and first permitted write in the [run record](../../validation/run-record.md). Preserve PLT-T06/07, SEC-T21/22 and VAL-IT19–21. A passing document check verifies only case numbering.

## 6. Revision history

| Revision | Date | Change |
|---|---|---|
| 0.1 | 21 December 2026 | Proposed image boundary, launcher decision, third-party eligibility, transaction and recovery tests. |
