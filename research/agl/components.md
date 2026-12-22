# Component and API decisions

[Overview](README.md) · [Pi 4 package ledger](evidence/pi4-packages.csv) · [Evidence and method](evidence/README.md)

These are proposals for the Vimba 22.0.1 **Qt Pi 4** snapshot. A package version establishes presence in the release manifest. A unit, launch alias or socket establishes configuration. Runtime readiness still requires a board. Short versions below omit recipe commit suffixes recorded in the ledger.

- **REUSE** keeps an upstream component behind its existing interface.
- **ADAPT** keeps it with configuration, policy or an adapter.
- **REPLACE** substitutes a specific demo responsibility, retaining a baseline for comparison.
- **DEVELOP** identifies an IVX-specific gap. It authorizes no implementation.
- **UNRESOLVED** requires evidence before selecting a provider. This includes transitive packages with no separate IVX role below.

## Platform and cockpit boundary

| Component and owner | Proposal | Interface, evidence and acceptance question |
| --- | --- | --- |
| Pi kernel 6.18.33-v8, U-Boot, firmware · PLT | ADAPT | Keep Pi BSP ownership upstream. Check KMS, HID, USB audio, TIPC and boot settings per [board](boards.md). |
| Dragon Q6A BSP · PLT | UNRESOLVED | A Wrynose machine exists outside the AGL manifest. Require an AGL dependency and boot report. |
| systemd 259.5, udev, D-Bus 1.16.2 · PLT | REUSE | Use units, device events and system bus. Record the responsible supervisor and restart policy for every process. |
| polkit 127, SELinux, image access policy · PLT | ADAPT | Verify effective policy and denied operations. Replace demo credentials before any connected use. Check enforcement at runtime. |
| RPM 4.20.1 and DNF 4.24.0 · PLT | REUSE | Query the reference package set. Keep deployed application updates under the separate Theia contract. |
| Wayland 1.24.0, libweston 15, libinput 1.30.2 · HMI | REUSE | Validate seat, touch delivery and Wayland surface lifecycle. |
| Mesa 26.0.5, libdrm 2.4.131 · PLT | ADAPT | Confirm EGL/GBM rendering and KMS per target. Record GPU versus software rendering. |
| agl-compositor 0.0.24, agl-shell-grpc-server, weston-ini-conf-no-activate · HMI | ADAPT | Keep composition. Validate actual shell protocol version, permissions, activation, geometry, landscape output and touch. |
| applaunchd 2.0 and agl-app@.service · PLT | ADAPT | Keep launch requests separate from restart ownership. Verify app registration, list, start, exit and cleanup after crash. |
| homescreen, launcher and agl-shell-activator · HMI | REPLACE | Replace the demo shell role with the approved cockpit. Resolve launcher dependencies first. Keep activation tooling for comparison where useful. |
| qtbase, qtdeclarative, qtwayland 6.12.0 · HMI | REUSE | Verify a Qt Quick client under the existing compositor using the matching SDK and Wayland plugin. |
| qtgrpc, qtmultimedia, qtwebengine, qtinterfaceframework · HMI | ABSENT from the image | The package list has qtbase, qtdeclarative, qtwayland, qtsvg, qtshadertools, qtlocation, qtpositioning, qtserialport and qt5compat only. Nina's `panel.v1` client needs qtgrpc, and the content WebView needs a web engine: both have to be added by an IVX layer, with their licences settled ([Qt assessment](../qt-automotive/)). |
| qtquickcontrols2-agl, qtquickcontrols2-agl-style · HMI | UNRESOLVED | Reference components only. IVX-HMI assesses style, module compatibility and rights. |
| libqtappfw 2.0.1 · SW | ADAPT | Assess wrappers individually. Link success does not prove a working backend. See the disabled call path below. |
| gRPC 1.80.0 and protobuf interfaces · SW | REUSE | Use the matching upstream protocol definitions for client probes. Version and authorize any later adapter separately. |
| Existing HAL · PLT | UNRESOLVED | Obtain source and contract evidence before choosing a binding. Preserve existing abstractions. |
| Perotheia/Theia · PLT | ADAPT | Candidate supervisor for assigned processes and package lifecycle. Verify ABI, TIPC and recovery independently of the cockpit boot. |

## Services, applications and integration gaps

| Component and owner | Proposal | Interface, evidence and acceptance question |
| --- | --- | --- |
| PipeWire 1.6.8, WirePlumber 0.5.14, ALSA · AUD | ADAPT | Inspect the live system graph and device routes. The image masks wireplumber.service and links separate audio, Bluetooth, policy and video-capture instances to pipewire.service. |
| agl-service-audiomixer 2.0 · AUD | ADAPT | VSS volume and navigation gain handling are present. Verify route and gain changes with simulation. |
| IVX focus and mic arbitration · AUD | DEVELOP | Exercise capture preemption and explicit reactivation under SW §7. A mixer alone cannot satisfy that contract. |
| GStreamer 1.28.5, MPD 0.24.9, libmpdclient2 · SW | REUSE | Test playback, metadata, source state and PipeWire output. Check mpd.socket before diagnosing an inactive service. |
| agl-service-radio 2.0, rtl-sdr 2.0.2 · SW | ADAPT | Test FM tuning, helpers, stream status and physical reception. The existence of an RDS method provides no reception evidence. |
| ConnMan 2.0, wpa-supplicant 2.11 · CON | REUSE | Probe network discovery, state changes and reconnect over D-Bus and service events. |
| BlueZ 5.86, bluez5-obex, oFono 2.19, PipeWire Bluetooth plugins · CON | ADAPT | Inventory D-Bus objects and negotiated profiles on a bench phone. Check HFP and SCO duplex, A2DP sink, AVRCP metadata, PBAP grants and MAP availability independently. |
| Demo telephony and PBAP wrapper methods · CON | REPLACE | Disabled methods cannot implement calls or contact import. Evaluate service adapters after confirming working phone profiles. |
| gpsd 3.27.5, GeoClue 2.8.1 · SW | ADAPT | Test fix acquisition, loss and recovery via gpsd.socket and the location service. No dedicated GNSS hardware is assumed. |
| ondemandnavi, MapLibre Native Qt 4.0, Qt Location · SW | UNRESOLVED | Navigation demo and rendering libraries are present. Identify routing, tile rights, storage and offline behavior separately. |
| KUKSA Databroker 0.7.1, kuksa-client 0.6.0, vss-agl 6.0 · VEH | ADAPT | Use authorized, simulated reads. Check exact VSS paths, quality and stale data. Replace demo credentials for connected use. |
| kuksa-can-provider 0.4.4, agl-dbc, agl-vss-helper · VEH | REPLACE | Omit the demo provider in the vehicle profile. The existing gateway already populates KUKSA. |
| KUKSA observation boundary · VEH | ADAPT | Bind permitted observed values to typed ports, retain provenance and expire stale state. Upstream bus integration stays outside IVX. |
| [Nina world and domain ports](models/nina/README.md) · L6 | ADAPT | Reuse Nina’s port vocabulary, world and director. Scope the sensor binding and validate service feedback. These are external project dependencies, outside the image inventory. |
| agl-service-hvac 2.0 · VEH | ADAPT | Restrict the example to simulated data. The implementation sets VSS values. It cannot be treated as an inherently read-only client. |
| dashboard, hvac, mediaplayer, messaging, phone, radio, settings · HMI | REPLACE | Demo presentations provide smoke tests. Native UI decisions remain with IVX-HMI. Preserve useful service contracts independently. |
| camera-gstreamer and demo camera entry · PLT | REPLACE | Omit the demo entry and camera payload from the proposed cockpit selection. No replacement camera feature. |
| ESP32 rotary peripheral service · PLT | DEVELOP | Define identity, reconnect, event ordering and feedback with IVX-DEV after transport selection. No extra Wayland outputs. |
| CarPlay and Android Auto receivers · CON | UNRESOLVED | No matching receiver package names found. Verify access, terms, certification and permitted viewports for each. Both remain required product features outside first boot. |

## Source checks for integration

The [released layer revisions](https://download.automotivelinux.org/AGL/release/vimba/22.0.1/raspberrypi4/raspberrypi4_repo_default.xml) identify the recipes. Links below point at their source revisions. No endpoint was called on a running target.

- **Launch.** [AppLauncher](https://git.automotivelinux.org/src/applaunchd/tree/protos/applauncher.proto?id=c32fe42f40d0af8b31b6113a3140f52b83be7769) offers ListApplications, StartApplication and GetStatusEvents. Its [systemd manager](https://git.automotivelinux.org/src/applaunchd/tree/src/systemd_manager.c?id=c32fe42f40d0af8b31b6113a3140f52b83be7769) requests StartUnit. The image maps navigation to agl-app@navigation.service even though the package is ondemandnavi.
- **Layout.** The [agl_shell v11 XML](https://git.automotivelinux.org/src/agl-compositor/tree/protocol/agl-shell.xml?id=05cf370ac95d6f2fe62eb24d992e5b3f11c5b58e) adds set_app_split at v11. The [gRPC manager](https://git.automotivelinux.org/src/agl-compositor/tree/grpc-proxy/agl_shell.proto?id=05cf370ac95d6f2fe62eb24d992e5b3f11c5b58e) includes GetOutputs, ActivateApp, SetAppSplit and AppStatusState. Neither surface proves receiver permission for embedded projection.
- **Phone.** The [dialer](https://git.automotivelinux.org/apps/phone/tree/app/Dialer.qml?id=513de36724cfd7f56babc5ce47466f6e46737f4c) calls dial, answer and hangup. Their [Qt implementations](https://git.automotivelinux.org/src/libqtappfw/tree/telephony/telephony.cpp?id=352c84f60ff6e2a916443a7bb7c19dd704ffc727) and [PBAP import and search](https://git.automotivelinux.org/src/libqtappfw/tree/pbap/pbap.cpp?id=352c84f60ff6e2a916443a7bb7c19dd704ffc727) have disabled bodies under `#if 0`. This finding concerns the wrapper path. Test lower-level providers independently.
- **Radio.** The [Radio service](https://git.automotivelinux.org/apps/agl-service-radio/tree/protos/radio.proto?id=3720c2c4888b75ed7ca4c01bf6cf1903b551c4eb) exposes SetBand, SetFrequency, ScanStart and GetStatusEvents. Its [build](https://git.automotivelinux.org/apps/agl-service-radio/tree/src/meson.build?id=3720c2c4888b75ed7ca4c01bf6cf1903b551c4eb) references librtlsdr and libusb.
- **Signals.** The [mixer](https://git.automotivelinux.org/apps/agl-service-audiomixer/tree/src/AudiomixerService.cpp?id=b51d14b84894a1ff8faa10183bd67470aeb75e8e) references Vehicle.Cabin.Infotainment.Media.Volume. The [HVAC service](https://git.automotivelinux.org/apps/agl-service-hvac/tree/src/HvacService.cpp?id=20d83041ffcdafc325cb63e6de1ae5c42021cd0a) writes climate paths. [Navigation](https://git.automotivelinux.org/src/libqtappfw/tree/navigation/navigation.cpp?id=352c84f60ff6e2a916443a7bb7c19dd704ffc727) can set waypoint coordinates. Check the [VAL v1 client](https://git.automotivelinux.org/apps/agl-service-audiomixer/tree/src/KuksaClient.h?id=b51d14b84894a1ff8faa10183bd67470aeb75e8e) against the broker configuration and permissions before relying on subscriptions.
