#!/bin/bash
# Build the benchmark firmware: ./build.sh [WORKDIR]   (default: ./work)
# Needs PICO_SDK_PATH (Pico SDK 2.2.0 with its submodules), cmake, git and the Arm GNU toolchain.
# Downloads the exact rp2040-doom and pico-extras commits the patch was made for, applies it, and builds.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
: "${PICO_SDK_PATH:?set PICO_SDK_PATH to a Pico SDK 2.2.0 checkout}"
work=${1:-$here/work}; mkdir -p "$work"; work=$(cd "$work" && pwd)
fetch() {  # fetch NAME URL COMMIT
    [ -d "$work/$1" ] && return
    git init -q "$work/$1.part"
    git -C "$work/$1.part" fetch -q --depth 1 "$2" "$3"
    git -C "$work/$1.part" checkout -q FETCH_HEAD
    [ "$1" != rp2040-doom ] || git -C "$work/$1.part" apply "$here/patches/rp2040-doom-a2bench.patch"
    mv "$work/$1.part" "$work/$1"
}
fetch rp2040-doom https://github.com/kilograham/rp2040-doom.git 29a453c980918a03e40fc8b69b024e7a3bdb5dc2
fetch pico-extras https://github.com/raspberrypi/pico-extras.git 82409a94de00802105c84e5c06f333114bb8b316
cmake -S "$work/rp2040-doom" -B "$work/build" -DCMAKE_BUILD_TYPE=MinSizeRel \
    -DPICO_SDK_PATH="$PICO_SDK_PATH" -DPICO_PLATFORM=rp2350-arm-s \
    -DPICO_BOARD=a2pico2_doom -DPICO_BOARD_HEADER_DIRS="$here/boards" -DPICO_EXTRAS_PATH="$work/pico-extras"
cmake --build "$work/build" -j"$(nproc)" --target doom_tiny_a2bench_200000 doom_tiny_a2bench_270000
find "$work/build" -name 'doom_tiny_a2bench_*.uf2'
