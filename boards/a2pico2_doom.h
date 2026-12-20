// Pico 2 W (A2Pico2 Lite W card) for the rp2040-doom benchmark builds.
// The standard pico2_w board plus the pins rp2040-doom expects from its VGA demo board.
// Audio and VGA output are stubbed out in the benchmark, so these pins are never driven there.
#ifndef _BOARDS_A2PICO2_DOOM_H
#define _BOARDS_A2PICO2_DOOM_H
#include "boards/pico2_w.h"
#ifndef PICO_AUDIO_I2S_DATA_PIN
#define PICO_AUDIO_I2S_DATA_PIN 26
#endif
#ifndef PICO_AUDIO_I2S_CLOCK_PIN_BASE
#define PICO_AUDIO_I2S_CLOCK_PIN_BASE 27
#endif
#endif
