"""Add the a2bench hooks to rp2040-doom. Usage: python3 -I apply_a2bench_hooks.py PATH/TO/rp2040-doom

Each edit must match exactly once; the script stops on the first that doesn't, and changes nothing
in that file. Running it twice is refused (the files are already patched).
"""
import pathlib
import sys

root = pathlib.Path(sys.argv[1])


def patch(rel, edits):
    p = root / rel
    s = p.read_text()
    if 'A2BENCH' in s and not rel.endswith('CMakeLists.txt'):
        sys.exit(f'{rel}: already patched')
    for old, new in edits:
        n = s.count(old)
        if n != 1:
            sys.exit(f'{rel}: expected 1 match, found {n}:\n{old}')
        s = s.replace(old, new)
    p.write_text(s)
    print(f'patched {rel} ({len(edits)} edits)')


patch('src/i_main.c', [
    ('#include "m_argv.h"\n',
     '#include "m_argv.h"\n#if A2BENCH\n#include "a2bench.h"\n#endif\n'),
    ('#if PICO_ON_DEVICE\n#if PICO_RP2350\n    uint clkdiv = 3;',
     '#if PICO_ON_DEVICE && A2BENCH\n    a2bench_setup_clock();\n#elif PICO_ON_DEVICE\n#if PICO_RP2350\n    uint clkdiv = 3;'),
    ('    stdio_init_all();\n#endif\n',
     '    stdio_init_all();\n#endif\n#if A2BENCH\n    a2bench_wait_for_usb();\n#endif\n'),
])

patch('src/doom/d_main.c', [
    ('\t    D_StartTitle ();                // start up intro loop\n',
     '#if A2BENCH\n\t    G_TimeDemo (DEH_String("demo1"));  // a2bench: time DEMO1 instead of the intro loop\n#else\n'
     '\t    D_StartTitle ();                // start up intro loop\n#endif\n'),
])

patch('src/doom/g_game.c', [
    ('        // Prevent recursive calls\n        timingdemo = false;\n',
     '#if A2BENCH\n        a2bench_finish(gametic, I_GetTime () - starttime);\n#endif\n'
     '        // Prevent recursive calls\n        timingdemo = false;\n'),
    ('boolean         timingdemo;',
     '#if A2BENCH\n#include "a2bench.h"\n#endif\nboolean         timingdemo;'),
])

patch('src/pd_render.cpp', [
    ('#if PICO_ON_DEVICE\n#define USE_CORE1_FOR_FLATS 1\n#endif\n#define USE_CORE1_FOR_REGULAR 1\n',
     '#ifndef A2BENCH\n#define A2BENCH 0\n#endif\n'
     '#if !A2BENCH // a2bench: core 0 draws everything\n'
     '#if PICO_ON_DEVICE\n#define USE_CORE1_FOR_FLATS 1\n#endif\n#define USE_CORE1_FOR_REGULAR 1\n#endif\n'),
    ('#include "v_video.h"\n#include "i_video.h"\n}\n',
     '#include "v_video.h"\n#include "i_video.h"\n#if A2BENCH\n#include "a2bench.h"\n#endif\n}\n'),
    ('        if (!(col & 63) && get_core_num()) {\n',
     '        if (!(col & 63) && (A2BENCH || get_core_num())) { // a2bench: core 0 mixes here too\n'),
    ('    sem_release(&core0_done);\n    sem_acquire_blocking(&core1_done);\n',
     '#if !A2BENCH // a2bench: core 1 isn\'t running\n    sem_release(&core0_done);\n    sem_acquire_blocking(&core1_done);\n#endif\n'),
    ('//    gpio_put(22, 1);\n    while (!sem_available(&display_frame_freed)) {\n',
     '//    gpio_put(22, 1);\n#if A2BENCH\n    I_UpdateSound();\n    a2bench_display_frame();  // stands in for core 1\'s display\n#endif\n'
     '    while (!sem_available(&display_frame_freed)) {\n'),
    ('    sem_release(&render_frame_ready);\n    DEBUG_PINS_CLR(start_end, 2);\n',
     '    sem_release(&render_frame_ready);\n    DEBUG_PINS_CLR(start_end, 2);\n#if A2BENCH\n    a2bench_frame_done();\n#endif\n'),
])

patch('src/pico/i_video.c', [
    ('    multicore_launch_core1(core1);\n    // wait for core1 launch as it may do malloc and we have no mutex around that\n    sem_acquire_blocking(&core1_launch);\n',
     '#if !A2BENCH // a2bench: core 1 stays free (on the card it serves the Apple II bus)\n'
     '    multicore_launch_core1(core1);\n    // wait for core1 launch as it may do malloc and we have no mutex around that\n    sem_acquire_blocking(&core1_launch);\n#endif\n'),
    ('#if PICO_RP2350\n#include "hardware/structs/accessctrl.h"\n#endif\nvoid I_InitGraphics(void)\n',
     '#if A2BENCH\n#include "a2bench.h"\n'
     '// a2bench: what core 1\'s display does at the start of each video frame, without showing anything:\n'
     '// take the finished frame and give the buffer back, and finish any screen melt at once.\n'
     'void a2bench_display_frame(void) {\n'
     '    if (sem_try_acquire(&render_frame_ready)) {\n'
     '        display_video_type = next_video_type;\n'
     '        display_frame_index = next_frame_index;\n'
     '        display_overlay_index = next_overlay_index;\n'
     '        sem_release(&display_frame_freed);\n'
     '    }\n'
     '    if (wipestate != WIPESTATE_NONE) wipe_min = 201;\n'
     '}\n#endif\n\n'
     '#if PICO_RP2350\n#include "hardware/structs/accessctrl.h"\n#endif\nvoid I_InitGraphics(void)\n'),
])

patch('src/pico/i_picosound.c', [
    ('#include "pico/audio_i2s.h"\n',
     '#include "pico/audio_i2s.h"\n#if A2BENCH\n#include "a2bench.h"\n'
     '// a2bench: no I2S (its pins are Apple II bus lines on the card); a2bench_sound_due() plays the buffers\n'
     'static audio_buffer_t *a2bench_take(audio_connection_t *c, bool block) { return get_free_audio_buffer(c->producer_pool, block); }\n'
     'static void a2bench_give(audio_connection_t *c, audio_buffer_t *b) { queue_full_audio_buffer(c->producer_pool, b); }\n'
     'static audio_connection_t a2bench_connection = { .producer_pool_take = a2bench_take, .producer_pool_give = a2bench_give };\n'
     '#endif\n'),
    ('    audio_buffer_t *buffer = take_audio_buffer(producer_pool, false);\n    if (buffer) {\n',
     '#if A2BENCH\n    a2bench_sound_due(producer_pool);\n    uint32_t a2bench_t0 = time_us_32();\n#endif\n'
     '    audio_buffer_t *buffer = take_audio_buffer(producer_pool, false);\n    if (buffer) {\n'),
    ('        give_audio_buffer(producer_pool, buffer);\n    }\n}\n',
     '        give_audio_buffer(producer_pool, buffer);\n#if A2BENCH\n        a2bench_sound_mixed(time_us_32() - a2bench_t0);\n#endif\n    }\n}\n'),
    ('    struct audio_i2s_config config = {\n',
     '#if A2BENCH\n    a2bench_connection.producer_pool = producer_pool;\n    producer_pool->connection = &a2bench_connection;\n#else\n'
     '    struct audio_i2s_config config = {\n'),
    ('    audio_i2s_set_enabled(true);\n',
     '    audio_i2s_set_enabled(true);\n#endif\n'),
])

patch('src/w_file_memory.c', [
    ('#define wad_map_base ((const uint8_t *)TINY_WAD_ADDR)\n',
     '#if A2BENCH\nextern const uint8_t a2bench_whx[];  // a2bench: the level data is embedded in the image\n#endif\n'
     '#define wad_map_base ((const uint8_t *)TINY_WAD_ADDR)\n'),
])
