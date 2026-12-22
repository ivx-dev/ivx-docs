# IVX cockpit device

IVX-DEV · Version 0.3 · December 2026 · Prototype baseline

Industrial design & prototype hardware specification

![Approved cockpit concept render](../../assets/ivx-cockpit-concept-v0.6.png)

Figure 1. Approved visual design reference. Concept render, not a dimensioned manufacturing drawing.

## 01 / Product concept

A compact automotive head unit combining conventional infotainment, Nina’s visual presence, tactile rotary controls and spatial voice acquisition. The device consists of two mechanically connected modules: a wide touchscreen mounted above a control and electronics enclosure.

Scope: physical device, local interface layout, component selection and integration requirements. Overall system architecture and assistant behaviour are outside this document.

## 02 / Industrial design and interaction

The upper module contains the single 7.9-inch touchscreen. The lower module houses two adjacent rotary displays, a concealed microphone array between them, the main computing board and supporting electronics. Retain the approved silver-toned enclosure, dark display surfaces and orange interface accents.

No additional climate touchscreen, emergency panel or integrated hazard switch is included. Existing vehicle hazard controls must remain accessible and independent.

| Interface | Design intent |
|---|---|
| Main display — left | Conventional infotainment: navigation, media, radio, phone and vehicle information. |
| Main display — right | Nina portrait, conversation and contextual information. |
| Left rotary | Stable left identity. Normally volume under the [HMI §6 proposal](../IVX-HMI/). Dual-zone climate may display the driver zone. |
| Right rotary | Stable right identity. Show the current eligible target, such as FM tuning, map zoom or passenger zone. |
| Central apertures | Seven microphone holes: one central, six arranged in a hexagon. No exposed microphone PCB. |

### Display geometry

| Parameter | Specification |
|---|---|
| Main display | 7.9 in; 1280 × 400 px landscape; 3.2:1 |
| Active area (calculated) | 191.5 × 59.9 mm; approximately 170 PPI |
| Rotary displays | 2 × 1.28 in; 240 × 240 px; active diameter ~32.5 mm each |
| Enclosure dimensions | Pending measurement of actual components and connectors |

The display layout is asymmetric; exact allocation of pixels between infotainment and Nina remains a UI design decision. The render illustrates one context. Firmware reports physical input independently of domain policy. Verify that the displayed mode and ordered input boundary agree after remapping and reconnect. If that boundary cannot be demonstrated, leave the affected dial disabled and retain native touch. See [PLT §4.1](../IVX-PLT/) and [API §7](../IVX-API/). Live climate is read-only.

## 03 / Core bill of materials

| ID / component | Qty | Status | Cost (€) |
|---|---|---|---|
| 001 Waveshare 7.9″ HDMI capacitive LCD | 1 | Ordered | 112.36 |
| 002 Elecrow CrowPanel 1.28″ ESP32 rotary HMI | 2 | Ordered | 89.74 |
| 003 Radxa Dragon Q6A, QCS6490, 8 GB | 1 | Ordered | 178.27 |
| 004 Sipeed 6+1 USB microphone array | 1 | Selected | 16.69\* |
| 005 RTL-SDR USB receiver | 1 | Proposed | 30–45\* |
| 006 FlexRay gateway | 1 | Existing | Excluded |
| 007 12 V UPS (carries the device through short supply interruptions) | 1 | Planned; part not selected | Not estimated |

Prices are historical line totals, including both rotaries in row 002. Ordered subtotal: €380.37. Estimated core hardware total: €427.06–442.06. \*Microphone price is indicative from the supplied listing URL; SDR price is an unverified planning estimate. Supporting parts, additional shipping and taxes are excluded.

### Procurement references

[001 — Waveshare display](https://www.aliexpress.com/item/1005009748322039.html)

[002 — Elecrow rotary displays](https://www.aliexpress.com/item/1005012983627676.html)

[003 — Radxa Dragon Q6A](https://www.aliexpress.com/item/1005010643597937.html)

[004 — Sipeed microphone array](https://www.aliexpress.com/item/1005010179788985.html)

[005 — RTL-SDR Blog (V4 candidate)](https://www.rtl-sdr.com/)

### Supporting materials

FM/DAB antenna; protected DC/DC supply; USB hub if required; audio DAC/amplifier; cooling assembly; HDMI and USB cables; internal harnesses; upper and lower enclosures; microphone acoustic gaskets; mounting hardware. Quantities and part numbers remain subject to mechanical and electrical design.

## 04 / Device integration

| Component | Host connection / requirement |
|---|---|
| Waveshare LCD | HDMI video and USB touch; verify native landscape mode. |
| Two ESP32 rotary modules | Qualify power, transport and firmware. USB is a candidate in the input traces. Confirm physical identity, ordered input, face application and reconnect on both boards. |
| Sipeed 6+1 array | USB audio; validate available channels and firmware processing. |
| RTL-SDR | USB IQ sample acquisition; external antenna connection. |
| FlexRay gateway | Existing gateway; host transport and packaging to be confirmed. |
| Audio output | DAC/amplifier or existing vehicle audio interface. |
| Power | Protected vehicle DC supply; verify peak loads and thermal limits. |

### Microphone integration

Mount the array behind seven apertures aligned to the actual PCB microphone locations. Preserve the array geometry and isolate acoustic paths from enclosure reflections, rotary noise and cooling vibration. Beamforming, sound source localization, echo cancellation and full-duplex speech are intended capabilities; verify firmware support, channel exposure and in-cabin performance before committing to them.

### Radio integration

Use RTL-SDR as the prototype terrestrial radio receiver. FM is the initial target; stereo, RDS and DAB+ depend on software decoding and reception quality. Select the receiver and antenna after checking frequency coverage, USB bandwidth, RF interference and enclosure placement.

### Engineering release gates

Measure all components; confirm mechanical fit, connector clearances, heat dissipation, power protection, acoustic performance and radio reception. Validate display readability, touch and rotary operation on the bench before controlled vehicle integration. The approved visual design is fixed; this specification is not a production-ready or safety-certified device design.
