# FM operation model

[IVX-INF v0.1 §4.2](../../design/IVX-INF/IVX_Native_Infotainment_Architecture_v0.1.md#42-fm-radio) · [Godwit G3](../godwit/#source-and-destination) · [AGL Radio](../agl/components.md)

The peer implementation can emit a tune notification before the retune is verified. [This finite model](check_radio.py) exercises the proposed IVX response to that gap. It reads the two JSON examples in IVX-INF §5. Run from the documentation repository root with Python 3.10 or later.

```sh
python3 research/infotainment/check_radio.py -v
```

| Input | Expected behavior |
|---|---|
| Reorder rendered presets and select by option ID | Preserve the selected frequency. Reject unknown IDs, a repeated selection or changes to profile, activity, presentation, session or list revision. |
| Busy, stale or denied card submission | Keep an eligible busy choice available for explicit retry. Dismiss an invalid or unauthorized card without consuming it as a successful selection. |
| Acknowledgement at revision 29 | Retain 100.9 MHz and show 101.1 MHz as pending. |
| Checked applied frequency with fresh post-retune samples | Confirm once and advance to revision 30 if the matching operation is still pending. |
| Deadline or session loss before proof | Finish unconfirmed. Clear the current value on uncertainty or loss. Only an independently verified fresh snapshot can restore it. The terminal outcome stays fixed. |
| Duplicate, conflicting request, wrong provider, off-grid frequency or denied caller | No second dispatch and no revision change from rejected input. |

[PR automation](../../.github/workflows/infotainment-contract.yml) runs the command above on changes to this fixture, IVX-INF or the workflow. Check the GitHub run for the specific commit independently of these host results. The upstream Godwit runs are separate evidence.

**Host result, 20 December 2026.** Eight test methods passed. The ordering test enumerates all 24 permutations of acknowledgement, matching evidence, deadline and session loss. The first terminal event fixes the outcome. Regression cases fence provider loss independently of requests, check timer generation before advancing the clock, separate admission from selection and refresh state after uncertainty. A fixed seed shuffles stale events 50 times in each of three epoch, provider and profile combinations.

The model assumes one authenticated principal, one active profile, an applied card, one fixed tuner and a synthetic regional plan. It represents admission and dispatch as one transition. The adapter supplies the distinction between acknowledgement and verified evidence. The test cannot establish that a real adapter provides that evidence. It does not exercise QML, physical inputs, security enforcement, audio, reconnection or timing on a target. INF-T01–15 remain planned.
