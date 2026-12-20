# a2pico-doom-bench

How fast can an [A2Pico2 Lite W](https://github.com/oliverschmidt/a2pico) card (an Apple II card with a
Raspberry Pi Pico 2 W on it) run Doom, if one of its two cores is kept free to serve the Apple II's bus?

**35.5 frames a second.** This is a benchmark, not a playable game: nothing is shown on the Apple II.

It is a patch for Graham Sanderson's [rp2040-doom](https://github.com/kilograham/rp2040-doom) that runs
everything on core 0, with no display and no sound output, plays the DEMO1 recording as a timed demo, and
reports over USB serial.

## Result

5 December 2026, A2Pico2 Lite W in slot 5 of a 1979 Apple II+, 200 MHz (the a2pico library's clock), DEMO1
from the Doom shareware data that comes with rp2040-doom. One run;
[the full log](logs/bench-200000-20261205-1451.log):

| | |
|---|---|
| Frames | 5,029 in 141.5 s: 35.5 a second |
| Frame time | 28.1 ms on average, 52.8 ms at worst |
| Frames slower than 20 a second | 9 |
| Sound | mixed on the same core (27.7% of its time), no gaps |

Not measured: getting the pictures to the Apple II. That would be the limit. The data port in
[a2picoMb-dataport](https://github.com/arguingbananas/a2picoMb-dataport) copies about 12 full hi-res
screens a second. The 270 MHz build (rp2040-doom's own clock, at a raised core voltage) compiles but has
never been run on the card.

## Build and run

You need Linux, the [Pico SDK](https://github.com/raspberrypi/pico-sdk) 2.2.0 with its submodules, CMake,
git, the Arm GNU toolchain (`arm-none-eabi-gcc` with newlib), and Python 3 with pyserial for the log.

    export PICO_SDK_PATH=~/pico-sdk
    ./build.sh                        # about a minute; downloads the sources into work/
    # copy doom_tiny_a2bench_200000.uf2 onto the card's USB drive (hold BOOTSEL while connecting it), then:
    python3 scripts/capture.py /dev/ttyACM0 bench.log

It replaces the card's firmware, so keep a copy of the one you use. **Mind the power:** the card's USB
connects the computer's 5 V to the Apple II's. Don't leave it connected while the Apple II is off, or use a
USB power-blocking adapter (data only) in the cable.

## Files

| | |
|---|---|
| `patches/rp2040-doom-a2bench.patch` | The whole change to rp2040-doom, for commit `29a453c9` |
| `build.sh` | Fetches the exact sources, applies the patch, builds |
| `boards/a2pico2_doom.h` | Board file: a Pico 2 W plus the pins rp2040-doom expects |
| `scripts/capture.py` | Logs the card's serial output until the result |
| `scripts/apply_a2bench_*.py` | How the patch was first made. The patch has later fixes; use the patch |
| `scripts/wadsize.py` | Lists what takes up the space in a WAD file |

## Status

Finished, and kept as a record: no further work is planned.

## License

GNU General Public License, version 2 or (at your option) any later version: see [LICENSE](LICENSE).
The patch changes rp2040-doom, which is based on [Chocolate Doom](https://www.chocolate-doom.org/) and the
Doom source released by id Software, all under that license; the lines it shows from `src/pd_render.cpp` and
`src/pico/piconet.c` are BSD-3-Clause, copyright Graham Sanderson.

No game data and no built firmware is included, because a built image contains Doom's shareware levels,
which have their own license. `build.sh` takes them from the rp2040-doom repository.

Not affiliated with or endorsed by id Software, Apple Inc., Raspberry Pi Ltd, or the authors of rp2040-doom
or the A2Pico. DOOM is a trademark of id Software LLC; other names belong to their owners.
