# IVX — System Concept & Reference Architecture

IVX-SYS-001 · Version 0.6 \| 19 December 2026 \| Concept baseline for review

![Approved cockpit concept render](../../assets/ivx-cockpit-concept-v0.6.png)

Figure 1. Approved cockpit concept render; not a manufacturing drawing.

## Product definition

IVX combines a conventional automotive infotainment platform with Nina, our persistent, agentic personal assistant powered by Metis. It is an independent Linux-based product, not Android Automotive OS. AGL Unified Code Base (UCB) is the upstream distribution; IVX is the downstream integration and product experience.

This master document establishes the agreed concept and scope. Detailed device, software and subsystem specifications remain separate living documents. The initial prototype prioritizes a complete usable experience over additional sensors or custom infrastructure.

## 01 / Experience and scope

The main console combines native applications on the left with Nina on the right. Two adjacent rotary displays provide predictable tactile access to comfort and audio functions. The central seven-microphone array supports conversational interaction. Touch, rotary and voice invoke shared service interfaces; essential native controls remain usable when Nina is unavailable.

| Capability | Initial scope |
|---|---|
| Native infotainment | Navigation, media, FM radio, phone, contacts, settings, notifications and comfort interaction. |
| Nina / Metis | Persistent context, conversation, agentic tasks and contextual presentation; local/cloud split to be designed. |
| Phone integration | Bluetooth hands-free calling and media; Phone projection is not mandatory. Android Auto is planned as an IVX feature plugin around a receiver runtime available without a licence fee; CarPlay is not planned for now. |
| Displays | Main console; optional auxiliary displays; supplementary remote virtual navigation output. |
| Vehicle integration | An existing FlexRay gateway is assumed to feed KUKSA/VSS; its host interface and KUKSA provider are not yet identified. Live vehicle access is read-only. Label simulations separately. |
| Deferred | Cabin camera and external surround-camera belt; future visualization and perception integrations. |

### System boundary

IVX operates in a soft real-time domain. The primary instrument cluster, mandatory telltales and safety-critical display composition remain on independent real-time hardware. IVX may supply optional navigation content through a remote virtual surface; the receiving cluster controls placement and removal and must remain operational if IVX fails or updates. Hard real-time control and ADAS perception/control are excluded. This is a project safety boundary, not a claim of universal regulatory requirements.

### Scope discipline

Cameras are not required for initial acceptance. Preserve extension interfaces without selecting camera hardware, perception algorithms or a surround-view pipeline now. Future cabin sensing requires privacy, consent and retention policies; exterior camera integration requires separate safety assessment.

## 02 / Device baseline

| Component | Selected baseline |
|---|---|
| Main display | Waveshare 7.9-inch capacitive IPS, 1280 × 400 landscape (native panel mode 400 × 1280, rotated by the compositor); USB touch; HDMI versus DSI unresolved. |
| Rotary controls | 2 × Elecrow CrowPanel ESP32, 1.28-inch circular displays; stable left and right identities with [contextual bindings](../../design/IVX-HMI/). The pictured functions are illustrative. |
| Microphones | Sipeed 6+1 USB array; one central and six peripheral apertures. |
| Primary compute | Radxa Dragon Q6A, Qualcomm QCS6490; prototype 8 GB configuration. |
| Second target | Raspberry Pi 4; common application interfaces, target-specific BSP. |
| Radio | RTL-SDR USB receiver; FM first, RDS/stereo and DAB+ subject to validation. |
| Vehicle connection | Existing FlexRay gateway mapped to KUKSA/VSS. |
| Supporting hardware | Protected power supply, cooling, antenna, audio output, cables, enclosure and acoustic gaskets. |

### Mechanical concept

Two connected blocks: upper wide touchscreen and lower control/electronics enclosure. No additional climate touchscreen or integrated hazard switch. Existing vehicle hazard controls remain independent. Actual enclosure dimensions, acoustic port geometry, thermal design and power protection require bench validation.

### Procurement baseline

Previous device specification records €380.37 ordered subtotal and €427.06–442.06 estimated core hardware total, excluding supporting parts, shipping and taxes. These historical figures are not newly verified and exclude the second development target. See IVX Device Design v0.3 for supplier links and detailed BOM.

## 03 / Complete logical software stack

| Layer | Responsibilities and technology |
|---|---|
| L9 Applications | Navigation, Media, Radio, Phone, Nina, Climate, Vehicle, Settings, CarPlay, Android Auto |
| L8 Experience | Activity, attention, interaction policy, contextual presentation and native/projection switching |
| L7 HMI | Qt Quick/QML, templates that take Neptune 3 UI as a design reference (its sources are GPL-3.0 or commercial), AGL layout/compositor, input routing, local and remote surfaces |
| L6 Intelligence | Nina runtime, Metis, personal context, memory, agentic tasks, FSTTM |
| L5 Infotainment | Audio focus, media, radio, navigation, telephony, contacts, messaging, notifications, voice, projection service |
| L4 Connectivity | BlueZ, HFP, A2DP, AVRCP, PBAP, MAP, Wi-Fi, USB, Ethernet, CarPlay and Android Auto receivers |
| L3 Vehicle abstraction | KUKSA Databroker, VSS, Vehicle API and capability gateway. Existing FlexRay gateway feeds the KUKSA provider/mapper; VSS is the canonical vehicle signal model. |
| L2 Perotheia/Theia | AUTOSAR-inspired execution, communication, state, diagnostics, persistency, logging, health and package OTA. Use existing interfaces and Artheia models. |
| L1 Upstream platform | AGL UCB, Yocto/OpenEmbedded, Linux, systemd, Wayland, PipeWire, WirePlumber, security, networking |
| L0 HAL / BSP | Existing hardware abstraction, Qualcomm and Raspberry Pi backends, graphics, audio, inference and peripherals |

Logical responsibility layers, not a strict dependency chain. AGL spans multiple layers. Security, diagnostics, lifecycle and policy are cross-cutting. Independent real-time vehicle systems are outside this stack.

## 04 / Platform reuse and deployment

### Upstream and downstream

Start with an executable AGL UCB reference image, inventory actual services, and retain upstream components wherever practical. Maintain product-specific Yocto recipes in a proposed meta-ivx layer and isolate target-specific BSP configuration. Replacements must preserve stable service contracts. Raspberry Pi 4 provides an upstream-supported development path while Q6A integration proceeds independently.

### HMI and display infrastructure

Reuse AGL compositor, application and layout infrastructure; add only IVX-specific layout and experience policy. Evaluate AGL Unified HMI and remote rendering for optional navigation surfaces. Rotary displays use a peripheral service, not native Wayland outputs. Logical display roles avoid hard-coded connector names.

Use Neptune 3 UI as a code and design reference. Extract or adapt reusable QML controls, cards, application templates and theme patterns where licenses permit. Do not build a general-purpose template engine or import a competing application manager unnecessarily. Audit dependencies and Qt version compatibility before extraction. Qt Automotive and Surrounding Reality are references for future functionality; evaluate Qt Interface Framework against the existing HAL. Commercial or GPL-only modules require explicit licensing review.

### Execution and OTA

Perotheia/Theia provides our Adaptive AUTOSAR-style middleware and package-based OTA. A/B root filesystem switching is not the selected architecture. Yocto produces initial images and packages; Perotheia manages deployed package evolution. Validate signing, dependencies, interruption recovery, rollback, migration and controlled restart. Define lifecycle ownership between systemd, AGL and Theia to avoid competing supervisors. Formal AUTOSAR conformance is not established.

### Portability

Retain the existing hardware abstraction rather than introducing a competing HAL. Applications consume capabilities, not board-specific APIs. Graphics, inference, audio and peripherals are implemented by target backends; CPU or remote inference may be used where accelerators are unavailable.

## 05 / Service integration

### Phone and smartphone projection

Bluetooth HFP supports hands-free answer, reject, hang-up and call audio; A2DP provides media streaming; AVRCP provides control and metadata; PBAP provides contacts/call history; MAP provides messages where supported. Pairing, permissions and reconnection belong to the connectivity service.

CarPlay and Android Auto project supported phone applications into the IVX UI. Neither is a mandatory product requirement (owner decision, 22 December 2026): Android Auto is planned as an IVX feature plugin, and CarPlay is not planned for now because it needs Apple's MFi programme and an authentication chip. A proposed common Projection Service manages receiver sessions, video, audio, input, microphone routing and connection lifecycle. Prefer wired-first implementation, then wireless. Embedded projection beside Nina is preferred where permitted; full-screen projection and return to native UI are fallback modes. Receiver access, licensing, certification and viewport compatibility remain gates. AAOS is an architectural reference, not a projection protocol.

### Audio focus and conversation

Use AAOS-inspired AUDIOFOCUS_GAIN, AUDIOFOCUS_GAIN_TRANSIENT, AUDIOFOCUS_GAIN_TRANSIENT_MAY_DUCK, AUDIOFOCUS_LOSS, AUDIOFOCUS_LOSS_TRANSIENT and AUDIOFOCUS_LOSS_TRANSIENT_CAN_DUCK. A proposed focus service arbitrates media, radio, navigation, calls, Nina and phone assistants through PipeWire. Conversational floor (FSTTM) is separate from audio focus. Follow [Audio](../../design/IVX-AUD/) and [Security §6](../../design/IVX-SEC/) for both assistants, call isolation and fresh activation. Validate Sipeed channel exposure, beamforming, localization, echo cancellation and barge-in.

### Vehicle and intelligence integration

IVX and Nina remain independent of the vehicle platform. Required KUKSA/VSS represents vehicle state; typed capabilities request operations. The existing FlexRay gateway acquires signals and the KUKSA provider/mapper filters and maps them to VSS. Future vehicle platforms replace the provider, not the IVX-facing contract. Static deployment parameters are boot inputs; mutable configuration uses typed Perotheia PER with its etcd backend, not direct application access. Live telemetry remains in KUKSA. Durable and volatile configuration must be distinguished. Nina and native HMI consume the same authorized service APIs; no arbitrary bus writes or direct safety control. Start with simulation/read-only data. Deterministic service policy governs authorization, driver distraction and presentation; Nina may request actions, not bypass policy. Privacy, security, offline behaviour and failure isolation require detailed design.

## 06 / Delivery plan and decision gates

| Work package | Acceptance direction |
|---|---|
| Platform bring-up | Boot selected AGL reference on Pi 4; Q6A BSP in parallel; validate display, touch, audio and connectivity. |
| Native HMI and services | Approved asymmetric console, reusable QML components, rotary controls, FM and basic navigation. |
| Phone and projection | Pair/reconnect, answer calls, two-way audio, media restoration; validate both projection receivers. |
| Own technology | Integrate Nina/Metis, Perotheia and package OTA; conventional services survive assistant failure. |
| Vehicle and display | Read-only/simulated VSS first; optional remote navigation cannot impair independent cluster. |
| Future extensions | Auxiliary displays as available; cabin and external cameras deferred. |

### Subsystem authority

[Device Design](../../design/IVX-DEV/) owns physical integration. [Software Stack v0.4](../../design/IVX-SW/) consolidates software responsibilities. The [document index](../../README.md#document-baseline) identifies current subsystem contracts and their qualification status.

### Open gates

Select AGL release and actual package inventory; verify Q6A BSP, Qt/Neptune licensing, receiver access, HAL interfaces, OTA recovery, acoustic performance, navigation provider, remote transport and vehicle permissions. No new source-level audit or hardware validation has been performed. This concept is not a production or safety certification.

### Reference projects

- [AGL](https://www.automotivelinux.org/software/unified-code-base/)
- [Neptune](https://github.com/qtproject/qt-apps-neptune3-ui)
- [Qt Automotive](https://www.qt.io/development/qt-in-automotive)
- [Qt Surrounding Reality](https://www.qt.io/qt-surrounding-reality-hmi-template)
- [Nina](https://github.com/nina-ai-dev/nina-live)
- [Metis](https://github.com/metis-lang-dev)
- [Perotheia](https://github.com/perotheia)
