# IVX platform architecture investigation

**IVX-PLT · 19 December 2026 · Draft for architecture review**

**Use standards to define responsibilities and interoperability. Use Artheia to define IVX components, ownership and legal connections.** Time-sensitive paths use typed actor messages and the existing Theia transport where a process boundary requires it. The model introduces no SOAP layer or service-per-process rule.

**Review the changes in meaning at each boundary.** The existing FlexRay gateway feeds KUKSA. IVX starts with a VSS value, adds evidence about the sample, then binds it to a scoped Nina reading. Metis judges a requested action against the resulting world. The owning service reports what actually changed. The [worked example](models/nina/README.md) traces both directions using existing vocabulary. Vehicle ontology design stays open.

The platform has three separate responsibilities. **Vehicle and peripheral abstraction** distinguishes observations, physical input and authorized operations. **AGL UCB** supplies operating system and infotainment facilities. **Perotheia/Theia** describes managed processes, their interfaces, health and package lifecycle. The native console must remain usable when the vehicle feed or Nina is unavailable.

| Start here | Architectural decision to review |
| --- | --- |
| [Layer map and interface ownership](models/README.md) | Map the seven architectural bands to L0–L9 and trace calls across owners. |
| [Signal, meaning and action](models/nina/README.md) | Where does the meaning change, which data survives each step and which upstream contracts can we reuse? |
| [1. Vehicle and peripheral abstraction](models/vehicle.md) | Which facts belong in KUKSA/VSS, which events stay local and who may request changes? |
| [2. AGL UCB foundation](models/agl.md) | Which upstream services provide each platform contract and where does the HMI attach? |
| [3. Perotheia model](models/perotheia/README.md) | How do typed ports, execution, supervision and updates relate to AGL units? Includes a static Artheia example. |

The models are proposals for IVX-PLT v0.1. The source investigation below checks assumptions. No implementation, release, hardware deployment or HMI design is selected.

[Board constraints](boards.md) · [Component and API decisions](components.md) · [HAL, Theia and candidate layers](integration.md) · [Evidence](evidence/README.md) · [Package ledger](evidence/pi4-packages.csv)

## What is established

| Question | Finding | Architectural implication |
| --- | --- | --- |
| Can we start with a real image? | The downloaded Pi 4 WIC matched the published SHA-256. Its filesystem identifies Vimba 22.0.1. The manifest contains 4,150 packages from 415 recipes. | Use its service configuration as a reference. Boot, graphics acceleration and touch remain untested. |
| Can the cockpit use the existing display stack? | Qt 6.12.0, Wayland, AGL compositor and launch services are present. Both HDMI outputs request 90° rotation. The launcher requires the demo homescreen. | Verify a 1280 × 400 logical surface and touch mapping. Coordinate replacement of the demo shell with the HMI team. |
| Can we use the same build on Q6A? | AGL has no Q6A template in this release. Radxa has a Wrynose machine with a separate firmware mixin, kernel and EFI assumptions. | Test metadata and boot independently. Sharing the Yocto series makes integration plausible. It does not establish a working AGL BSP. |
| Is the native stack complete? | The demo dialer reaches disabled Qt wrapper methods. Radio has an RTL-SDR path. Mixer and HVAC use KUKSA. | Keep telephone and contacts open. Use simulated observations for bench checks. A demo writer has no authority on the live broker. |
| Can Theia run unchanged? | The Pi release uses RPM. Theia targets a Debian Pi sysroot and uses TIPC. The inspected module lists contain no TIPC entry. | Verify kernel support and ABI before integration. Keep the first native cockpit independent of Theia and Nina. |

## Release comparison

| Candidate | Evidence | Disposition |
| --- | --- | --- |
| [Unagi 21.0.4](https://download.automotivelinux.org/AGL/release/unagi/21.0.4/raspberrypi4/raspberrypi4_repo_default.xml) | Pi manifest pins the Scarthgap Raspberry Pi layer and Qt 6.8 series. | Fallback if a demonstrated dependency requires this combination. It would require a separate Q6A comparison. |
| [Vimba 22.0.1](https://download.automotivelinux.org/AGL/release/vimba/22.0.1/raspberrypi4/raspberrypi4_repo_default.xml) | Published 22.0 maintenance build, OE-Core Wrynose, BitBake 2.18 branch, meta-qt6 6.12 and Wrynose Pi layer. Radxa also publishes a Wrynose layer. | Preferred experiment. Preserve the exact build manifest and use the Qt image. Flutter and QEMU are separate artifacts. |
| [Walleye 22.91.0](https://download.automotivelinux.org/AGL/release/walleye/) | The inspected directory lists a 22.91 development build. | Revisit after a stable release or for a specific fix. Avoid a moving development baseline for initial comparison. |

The recommendation is based on [published builds](https://download.automotivelinux.org/AGL/release/) and matching metadata, without assuming a support lifetime. Recheck release maintenance and available fixes before deployment.

## Review boundary

Vimba is an evidence source for the model. The Pi [build settings](https://download.automotivelinux.org/AGL/release/vimba/22.0.1/raspberrypi4/deploy/images/raspberrypi4-64/agl-ivi-demo-qt-raspberrypi4-64-20261028160218.testdata.json) enable permissive root login and debugging. Treat the image as isolated bench material. No target was booted, no IVX image was built and no hardware test passed in this investigation.

The scope comes from [System Concept v0.6](../../system/IVX-SYS-001/), [Device Design v0.3](../../design/IVX-DEV/) and [Software Stack v0.3 §§2–4, 9–10](../../design/IVX-SW/IVX_Software_Stack_v0.3.md). The [PR #1 resolutions](../../design/IVX-SW/consistency-review-v0.3.md#resolution-of-the-architecture-review) remain available for final review. This investigation supplies evidence for a later IVX-PLT v0.1 specification. It makes no release, implementation or milestone commitment.

## Review disposition

Accepted as research evidence only. IVX-HMI v0.2 and IVX-PLT govern dynamic physical controls; fixed semantic rotary ports in the executable fixture are not production interfaces. Structural and finite checks do not establish runtime admission, journal durability, causal effects or authorization. Before implementation test consent revocation, duplicate restart, competing manual changes, receipts without revision, out-of-order state, source expiry and conflicting sessions. HAL identification, target TIPC, board boot, package recovery and scoped Nina world binding remain qualification gates. IVX-PLT owns the package responsibility and recovery contract; no A/B or base OS rollback is assumed.
