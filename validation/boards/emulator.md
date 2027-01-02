# The emulator

State of 2 January 2027. A guest in QEMU (x86-64) that runs the car's software as packages of the same bundle form as a board gets, for its own processor. Tier V2i. It is no board,
and what passes here is never read as a pass on one. The gates: [M4, M5 and M6](../gates-M4-M6.md).

## What was run in it

| Run | Result | Source |
|---|---|---|
| M1 and M2: HMI-T02, HMI-T04, HMI-T12, EXP-T01, AUD-T24, AUD-T25 | PASS, with the image named in each row | ivx [`g1.md`](https://github.com/ivx-dev/ivx/blob/main/integration/g1.md), [`g2.md`](https://github.com/ivx-dev/ivx/blob/main/integration/g2.md); images of 24 and 25 December |
| The update that a person starts, from the card to the restarted system and back | passed on 27 December after four mends | reported |
| Going back to the former bundle | seen on 27 December by itself and on 2 January on request | reported |
| A forbidden page in a web card, SEC-T09a | passed in nine checks, two more by a press | reported, 27 December |
| Level 2, typed missions with the local model | 50 green, 10 unsteady, 8 red of 68 | reported, 31 December |
| Level 3, every page by script | 30 of 30 with the network, 32 of 32 without | reported, 1 to 2 January |
| Level 4, a second model as the tester | 12 of 13, the red one three of three afterwards | reported, 1 to 2 January |

"Reported" means that no record is public. The missions and scripts are in [ivx-testing](https://github.com/ivx-dev/ivx-testing/tree/main/sitl).

The M1 and M2 rows were run on images that are older than today's software. By IVX-VAL §8.1 a new image starts at NOT_RUN.

## What stands in for what

| In the car | In the emulator |
|---|---|
| the vehicle and its gateway | a simulated car behind the real KUKSA Databroker |
| the two dials | a stand-in on the screen; the USB reader is not used |
| a telephone | stand-ins of BlueZ, oFono and obexd |
| Android Auto | a stand-in engine; its run in the guest is still owed |
| her cloud models (levels 2 to 4) | one local model on a graphics card |
| a voice | typed words; recorded sound where a test needs it |

## What it cannot show

The load and heat of a board, its graphics driver, its start time, real sound and echo, USB, Bluetooth, touch, a real phone, a real vehicle, and what a disk loses when the power
goes. Nor does a level 2 to 4 result say how her cloud models behave.
