# IVX-PRJ — Smartphone Projection

[IVX-PRJ-001 v0.1](IVX_Smartphone_Projection_v0.1.md) is the specification for M5 (26 December 2026).

It covers Android Auto as a projection subsystem beside the shell: an engine (OpenAutoCore, GPL-3.0) and a bridge in
their own processes, a manager and a view under Apache-2.0, video and sound off the control plane, projection as one
activity of L8, the audio service's roles and capture grant, and the security boundary of the engine. CarPlay is a later
backend of the same manager.

The owner decided D1 on 27 December 2026: a real phone in the laboratory only, his own (§9), because every open receiver carries another
company's head-unit key (§0). CarPlay is not in this release (2 January 2027).

It is built in [ivx-android-auto-plugin](https://github.com/ivx-dev/ivx-android-auto-plugin), a plugin of its own under GPL-3.0 (the document still says `ivx-projection`). What was shown:
[the evidence of M5](../../validation/gates-M4-M6.md#m5-g5-android-auto-and-packages). See also [Connectivity](../IVX-CON/),
[Audio](../IVX-AUD/), [Experience](../IVX-EXP/) and [Security](../IVX-SEC/).
