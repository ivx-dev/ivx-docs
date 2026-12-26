# IVX-SEC — Security & Privacy Architecture

**Current design:** [IVX-SEC-001 v0.2 — Security & Privacy Architecture](IVX_Security_and_Privacy_Architecture_v0.2.md) (the former [v0.1](IVX_Security_and_Privacy_Architecture_v0.1.md) is kept for the links that point into it)

**Beside it:** [IVX-SEC-002 v0.2 — Device, Fleet and Owner Identity](IVX_Device_Fleet_and_Owner_Identity_v0.2.md): fleets and the security vault, the security zone and its engine, how a unit gets its identity, network zones, the plugins' vehicle rights, the vehicle's own Google account, the provisioning cases and the work packages SEC-WP10 to 14. It stands on the [Perotheia security model](https://github.com/perotheia/theia/wiki/Security-Model) and carries the product owner's decisions of 26 December 2026; its section 10 lists what changed in 001 with it.

**Status** · Reviewed v0.1 requirements, revised in v0.2 by the product owner's decisions of 24 to 26 December 2026. Hardware and runtime qualification remain open.

**Priority:** High.

**Ownership:** Cross-repository security coordination; domain owners enforce their own services.

This specification grounds security in the existing [AI](../IVX-AI/IVX_Intelligence_Architecture_v0.1.md), [HMI](../IVX-HMI/IVX_HMI_Architecture_v0.2.md), [Experience](../IVX-EXP/IVX_Experience_Orchestration_v0.2.md), [Audio](../IVX-AUD/IVX_Audio_Architecture_v0.1.md), [Vehicle](../IVX-VEH/IVX_Vehicle_Integration_v0.1.md), [Connectivity](../IVX-CON/IVX_Connectivity_v0.1.md), [Platform](../IVX-PLT/IVX_Platform_and_Deployment_v0.1.md) and [Implementation Roadmap](../IVX-IMP/IVX_Implementation_Roadmap_v0.2.md) designs.

## What to implement

- Authenticated IPC caller identity, object/purpose/profile-scoped authorization and stale-session fencing at authoritative domain services.
- Separate and enforceable Nina, HMI, WebView, mic/audio, KUKSA, phone and projection boundaries.
- Personal data inventory, per-purpose permissions, revocation, redaction and proposed privacy retention decisions.
- Signed release, key/trust-anchor policy and Theia package/migration recovery qualification.
- Fourteen work packages (SEC-WP10 to 14 in IVX-SEC-002), 35 proposed tests (SEC-T01–35) and 16 ADRs.

## Design review gates

1. Approve an identity and permission matrix with IVX-API; inventory actual IPC and OS controls.
2. Agree privacy defaults and inspect Nina memory/cloud/data flows before asserting retention or deletion.
3. Prove capture bypass denial, the gateway's refusal of a write it does not allow and WebView isolation on the actual targets.
4. Run the first provisioning scenario of IVX-SEC-002 (case 0) on the emulated security engine; the production hardware brings its own zone.

**Evidence note:** All SEC acceptance scenarios are proposed and NOT RUN. See [IVX-VAL](../IVX-VAL/) and the [run record](../../validation/run-record.md).
