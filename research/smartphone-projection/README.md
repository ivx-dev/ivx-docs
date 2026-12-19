# Smartphone projection receiver investigation

[Research](../README.md) · [Software Stack §6](../../design/IVX-SW/IVX_Software_Stack_v0.3.md#6-phone-and-projection) · [HMI §10](../../design/IVX-HMI/IVX_HMI_Architecture_v0.2.md#10-projection-audio-and-independent-resources) · [Audio §12](../../design/IVX-AUD/IVX_Audio_Architecture_v0.1.md#12-routing-telephony-and-projection)

CarPlay and Android Auto are independently required. A shared presentation prototype can exercise the shell while receiver access is pending. Keep the two [T4 acceptance records](../../validation/) separate.

| Evidence required | Apple CarPlay | Android Auto |
|---|---|---|
| Authorized receiver implementation, licensing and certification path | Open | Open |
| Receiver version, supported phones and operating systems | Unverified | Unverified |
| Wired USB and subsequent wireless assessment | Planned | Planned |
| Permitted embedded or full-screen viewport and native return | Unverified | Unverified |
| Input, stream roles, capture and call handoff | Untested | Untested |

## Receiver review sequence

1. Obtain the permitted receiver integration path, distribution restrictions and applicable approval evidence. Keep restricted SDKs, keys and agreements in authorized storage.
2. Verify a wired session, permitted viewport, aspect, insets, orientation and touch mapping on the actual console. If embedded mode is unavailable, test approved full-screen operation and native return.
3. Exercise only supported inputs. Verify one owner per gesture. Check separate audio roles or document combined-stream limitations and the single attenuation owner.
4. Trigger an incoming call during assistant capture, then disconnect USB mid-call. Correlate any surviving hands-free route and prevent a second answer or silent microphone reopening.
5. Record the supported wireless configuration separately, including network coexistence, recovery and resource use. A wired result establishes only the tested transport.

Use HMI-T13–T14 and AUD-T16–T19, AUD-T28 and AUD-T30 to review the resulting traces. User-visible availability, receiver approval and validation status are distinct findings.
