# Radxa Dragon Q6A

State of 2 January 2027. The next board. Tier V4. **Nothing has run on it: the board is ordered and not here.**
The gates: [M4, M5 and M6](../gates-M4-M6.md).

| | State | Source |
|---|---|---|
| Kernel | 6.18.37, built, with TIPC and the drivers of the dials and of LTE sticks | reported, 2 January |
| Card image | a bare one built, without the cockpit; never started | reported, 2 January; 19 minutes on the build server |
| The cockpit's packages for it | not built | – |
| The board's record in the layer | still says `blocked` ([`targets/q6a.json`](https://github.com/ivx-dev/meta-ivx-bsp/blob/main/targets/q6a.json)): one collection for the chip under AGL, firmware and its redistribution, kernel, graphics and audio | public |
| PLT-T01 to T03, SW T1, VAL-IT26 | NOT_RUN | – |
| Temperature, load, start time, graphics, sound, Wi-Fi, Bluetooth | not measured | – |

A build is evidence of tier V0. It says nothing about whether the board starts.

## What it may be used for

The owner's own board only, until the licences are settled: the chip maker's firmware and signal processor files, the Wi-Fi and Bluetooth chip's firmware, and
the board's BIOS. Until then no image with these files is given to anybody else or published.

## Open before the first start

- The screen's 400 by 1280 mode over HDMI is not proven with this graphics driver.
- Power: a 12 V USB-C supply of 50 W is in the [parts list](https://github.com/ivx-dev/ivx-hardware) for the board, the screen and the dials, about 44 W at most. Not measured. The 15 W battery module in the same list is too weak for that.
