# Raspberry Pi 4

State of 2 January 2027. The laboratory's board, and the board of M6 by the owner's decision of 25 December 2026. Tier V3.
This page says what runs and what was measured. **It is no acceptance report:** no test of [IVX-VAL](../../design/IVX-VAL/) has a filed run on this board.
The gates: [M4, M5 and M6](../gates-M4-M6.md).

All that is "reported" here comes from the people who keep the image; the raw records are not public and this page's author did not see the board.

## What runs (reported)

| | |
|---|---|
| Image | `pi4-20270101165403`, confirmed by the updater; no service failed |
| Runs | the System UI, Nina, the plugins, the services of the phone and of Android Auto |
| Connected | a screen on HDMI, a microphone array on USB |
| Vehicle | none. Nina reads the simulated car ([meta-ivx-emu `fb078f3`](https://github.com/ivx-dev/meta-ivx-emu/commit/fb078f3)) |
| Access | no account has a password; keys only |

## Measured (reported, 2 January 2027)

| | Load, share of all four cores | Temperature |
|---|---|---|
| At rest | 14 % | 64 °C |
| Talking with Nina | 33 % | 74 to 78 °C |
| Full map, driving | 44 % | 78 to 82 °C |

- On the full map one thread, which draws it, takes about 90 % of one core. The cause was being looked for when this was written.
- At rest Nina's core woke about 3,300 times a second, 2,853 of 3,348 from one blocking read of the microphone. That is mended on main
  ([fsttm-live `028602d`](https://github.com/nina-ai-dev/fsttm-live/commit/028602d), [nina-car `235279f`](https://github.com/ivx-dev/nina-car/commit/235279f)).
  **The mend has not been on the Pi yet.** On a desktop PC, microphone off, it went from 2,912 to 551 a second. The figures above are from before it.
- Cooling, room temperature and the length of each measurement are not recorded with these figures. No limit is approved that they could pass or fail.

## Tried once (reported, 27 December 2026)

Android Auto with a real phone by cable: maps on the screen, videos. Not run as a test case; see [the ledger](../gates-M4-M6.md#m5-g5-android-auto-and-packages).

## Built for this board, not tried on it

| What | Shown so far |
|---|---|
| The two dials on USB ([meta-ivx-bsp `6137c7c`](https://github.com/ivx-dev/meta-ivx-bsp/commit/6137c7c)) | host tests against a pseudo-terminal; the firmware was not compiled for the board yet |
| The cabin's radar sensor ([ivx-hmi `5c7a281`](https://github.com/ivx-dev/ivx-hmi/commit/5c7a281)), a prototype | host tests on made-up frames; it tells the vehicle's signals nothing yet |
| A telephone call through the car | stand-ins on a host; no Bluetooth card was used |
| Routines, one gate for warnings, faults of the car | her rules' scenes and host tests; newer than the image above |

## Not measured

- Time from power to the first picture and to the first word; restart; suspend and resume.
- PLT-T01 to T03 and PLT-T05, SW T1, the touch screen's mapping, the memory in use, a long run.
- The direction of a voice with the array; echo and noise; the sound of a call.
- The network cut, a power cut during an update, an artifact with a wrong signature.
- The inventory that [IVX-VAL §6.3](../../design/IVX-VAL/IVX_Integration_and_Validation_Strategy_v0.2.md#63-board-evidence-bundle) asks for.

## Known limits

- The base (kernel, supervisor, the updater's own client) changes only with a new card. The updater lays packages and can go back to the former set; there is no second system partition.
- No FM receiver is decided for this board.
