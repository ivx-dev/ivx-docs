# IVX-PRJ — Smartphone Projection

[IVX-PRJ-001 v0.1](IVX_Smartphone_Projection_v0.1.md) is the specification for M5 (26 December 2026).

It covers Android Auto as a projection subsystem beside the shell: an engine (OpenAutoCore, GPL-3.0) and a bridge in
their own processes, a manager and a view under Apache-2.0, video and sound off the control plane, projection as one
activity of L8, the audio service's roles and capture grant, and the security boundary of the engine. CarPlay is a later
backend of the same manager.

The real phone waits on the owner's decision D1: every open receiver carries another company's head-unit key (§0).

Implementation ownership belongs to `ivx-projection` (proposed). See also [Connectivity](../IVX-CON/),
[Audio](../IVX-AUD/), [Experience](../IVX-EXP/) and [Security](../IVX-SEC/).
