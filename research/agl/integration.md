# Integration boundaries and proposed layer layout

[Investigation](README.md) · [Component decisions](components.md) · [Board constraints](boards.md)

## Existing HAL

**UNRESOLVED — IVX-PLT.** System Concept §04 and Software Stack §§2–3 require the existing hardware abstraction. Neither supplies a repository, version, header set or service endpoint. The IVX repository directory, AGL release inputs and inspected Theia tree did not identify a definitive implementation. No HAL compatibility claim follows from finding operating system providers.

Before proposing a binding, obtain the source revision, license, generated interfaces, build dependency list, existing backends, deployment model and contract tests. Keep the existing API authoritative. This table describes evidence to compare, without inventing method names.

| Capability | Candidate evidence below the existing interface | What must match |
| --- | --- | --- |
| Display and touch | DRM/KMS, EGL/GBM, Wayland output roles, libinput | Logical coordinates, input identity, availability and reconnect. Keep surface policy in IVX-HMI. |
| Playback and capture | ALSA endpoints, PipeWire graph, WirePlumber profiles | Channel layout, format negotiation, route changes and loss events. Services retain focus policy. |
| USB and peripherals | udev enumeration, rtl-sdr access, ESP32 transport pending device selection | Device identity, disconnect, busy and unsupported states. Keep rotary displays outside the output list. |
| Inference | Pi CPU path, possible Q6A acceleration after firmware review | Discover capability and report unavailability consistently. No inference provider is required for the native shell. |

After source identification, run the existing contracts against a fake backend and then each real backend. Compare error semantics and observable events separately from latency, throughput and acceleration. Record missing coverage in IVX-PLT v0.1. Do not introduce a parallel HAL.

## Perotheia/Theia

**ADAPT — IVX-PLT.** The inspected [Theia revision](https://github.com/perotheia/theia/tree/60e029ec796c860c53fffa669fd1106943b3a189) uses an actor runtime, a process supervisor, generated descriptions and service clusters. The Pi manifest contains no named Theia or Mender package. Treat this as a separate integration experiment after the native platform boots.

| Concern | Evidence | Proposed proof before integration |
| --- | --- | --- |
| Toolchain | [Bazel configuration](https://github.com/perotheia/theia/blob/60e029ec796c860c53fffa669fd1106943b3a189/.bazelrc) selects a Pi Bookworm sysroot. [Packaging](https://github.com/perotheia/theia/blob/60e029ec796c860c53fffa669fd1106943b3a189/packaging/theia/BUILD.bazel) separates framework, runtime, services and tools. Vimba uses RPM, glibc 2.43 and libstdc++ 15.3.0. | Pin generators and submodules. Compare a Bazel build against the AGL SDK with packaging compatible upstream artifacts through Yocto. Inspect ELF interpreter, needed libraries, symbols, service accounts and paths. Keep generators, GUI and tests off target unless needed. |
| Transport | [HeartbeatPublisher](https://github.com/perotheia/theia/blob/60e029ec796c860c53fffa669fd1106943b3a189/platform/runtime/include/HeartbeatPublisher.hh) opens AF_TIPC sockets. The image lists neither a TIPC module nor an entry in modules.builtin. Theia's [Pi kernel notes](https://github.com/perotheia/theia/blob/60e029ec796c860c53fffa669fd1106943b3a189/tools/rpi4_tipc_kernel.sh) describe a different kernel. | Check the exact kernel configuration and local AF_TIPC socket creation on both boards. If missing, evaluate a BSP configuration fragment and rerun the heartbeat test. Do not install a Debian kernel into AGL. |
| Supervision | The image ships systemd units for the compositor, launcher and applaunchd. [Theia supervisor](https://github.com/perotheia/theia/tree/60e029ec796c860c53fffa669fd1106943b3a189/platform/supervisor) manages its children. | Let systemd start the supervisor in a test deployment. Assign one disposable worker exclusively to Theia. Force a worker crash and planned stop. Verify one restart owner, stale grant cleanup and uninterrupted native controls. |
| Services | [Theia services](https://github.com/perotheia/theia/tree/60e029ec796c860c53fffa669fd1106943b3a189/services) include com, per, sm, log, phm, ucm and vucm. | Start with supervisor and heartbeat evidence. Inventory service IDs, permissions and failure behavior before binding a typed read-only capability. Keep AGL device services and KUKSA independent. |
| Updates | [Runtime update module](https://github.com/perotheia/theia/blob/60e029ec796c860c53fffa669fd1106943b3a189/platform/runtime/ota/README.md) and [SWP module](https://github.com/perotheia/theia/blob/60e029ec796c860c53fffa669fd1106943b3a189/platform/runtime/ota/modules/theia-swp) describe release directories, a current symlink, migration and health checks with Mender. | Verify payload trust and dependency metadata, writable persistent storage, file ownership, quiescence and recovery against SW §3.1/T6. Prove compatible data after power cuts in activation and migration. A symlink rollback alone cannot undo irreversible data changes. |

Theia remains the designated application package coordinator. A transport module, package manager or BSP update agent must not independently activate the same payload. Keep base OS recovery a separate decision. Formal AUTOSAR conformance and AGL recovery remain unverified.

## Review gates for licensing and deployment

The [package ledger](evidence/pi4-packages.csv) records upstream declarations. Use these for triage. The IVX repository license does not determine third-party redistribution rights. Record the selected files, linkage, applicable terms, notices and corresponding source obligations before distribution. No clearance is claimed.

| Owner | Gate before selection or distribution |
| --- | --- |
| IVX-HMI | Qt modules have different license expressions. Review [Qt licensing guidance](https://www.qt.io/development/open-source-lgpl-obligations), exact Qt 6.12 modules, plugins and extracted UI assets. The two AGL Quick Controls packages declare MPL-2.0. Keep Neptune assessment with the HMI workstream. |
| IVX-SW and IVX-AUD | Radio service and app declare Apache-2.0 AND GPL-2.0-or-later. rtl-sdr declares GPL-2.0-or-later. Inspect actual linkage and source obligations. Review multimedia plugins and codecs individually, including Bluetooth codecs. Confirm map and tile terms separately from MapLibre software. |
| IVX-PLT | Pi firmware has LicenseRef entries and a synaptics-killswitch acceptance flag in the build. Inspect applicable firmware files. Radxa [DSP packages](https://github.com/radxa/meta-radxa-dragon/blob/bf84c2cc62a814eda9f03c1c2ccceb7c81fab127/recipes-bsp/hexagon-dsp-binaries/hexagon-dsp-binaries_20260622.bb) label Q6A ADSP and CDSP dspso-qcom. Check device, download and redistribution conditions for each blob, including graphics and Wi-Fi. Review [Theia](https://github.com/perotheia/theia/blob/60e029ec796c860c53fffa669fd1106943b3a189/LICENSE) and its dependencies separately. |
| IVX-PLT and IVX-VEH | The CI image enables debug access and includes demo certificates, tokens and a CAN provider. Isolate it. Before connected testing remove permissive login features, provision distinct credentials, limit service access and verify policy with denied operations. See [Yocto image hardening](https://docs.yoctoproject.org/6.0/security-manual/securing-images.html). |
| IVX-CON | Keep receiver access, approval, viewport and redistribution evidence separate for CarPlay and Android Auto. AGL package metadata establishes none of them. |

## Proposed repositories after review

These are candidate paths only. Keep upstream checkouts and revision pins in an integration manifest owned by ivx. Record the upstream image, layer order, features, source revisions, artifact hashes and license results per target. Start with minimum differences from the reference.

```text
meta-ivx/
  conf/layer.conf                          layer identity and dependencies
  conf/distro/include/ivx.inc              shared product policy if needed
  recipes-core/images/ivx-ivi.bb           proposed common cockpit image
  recipes-core/packagegroups/              shared package sets
  recipes-graphics/ivx-hmi/                package the HMI team's artifact
  recipes-core/ivx-session/                reviewed session and service policy
  recipes-platform/                        later HAL and Theia integration
  lib/oeqa/runtime/cases/                  common smoke and contract tests

meta-ivx-bsp/
  conf/layer.conf                          BSP integration dependencies
  conf/machine/include/                    board overrides only where necessary
  recipes-kernel/linux/                    scoped configuration fragments
  recipes-graphics/                        connector and touch configuration
  recipes-bsp/                             approved firmware and boot integration
  wic/                                     only if upstream layouts are insufficient
  lib/oeqa/runtime/cases/                  board-specific checks
```

Prefer existing machine definitions and reviewed overrides. Keep vendor kernels, firmware blobs and upstream layers outside both repositories. Use a distinct build directory per target. Compare generated package sets against the unmodified reference before replacing any service. Record exceptions and the exact IVX-HMI startup contract in IVX-PLT v0.1 after review.
