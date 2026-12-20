"""Add the a2bench build targets to rp2040-doom's src/CMakeLists.txt.
Usage: python3 -I apply_a2bench_cmake.py PATH/TO/rp2040-doom
"""
import pathlib
import sys

p = pathlib.Path(sys.argv[1]) / 'src' / 'CMakeLists.txt'
s = p.read_text()
if 'a2bench' in s:
    sys.exit('src/CMakeLists.txt: already patched')

edits = [
    ('        PICO_DISABLE_SHARED_IRQ_HANDLERS=1\n',
     '        $<$<STREQUAL:${PICO_PLATFORM},rp2040>:PICO_DISABLE_SHARED_IRQ_HANDLERS=1> # SDK 2.2.0 fails to link this on rp2350 with a RAM vector table\n'),
    ('        PICO_TIME_DEFAULT_ALARM_POOL_DISABLED=1\n',
     '        PICO_TIME_DEFAULT_ALARM_POOL_DISABLED=$<IF:$<BOOL:$<TARGET_PROPERTY:A2BENCH>>,0,1> # a2bench: USB serial needs it\n'),
]
for old, new in edits:
    n = s.count(old)
    if n != 1:
        sys.exit(f'expected 1 match, found {n}:\n{old}')
    s = s.replace(old, new)

s += '''
# a2bench: core-0-only timed-demo builds for the A2Pico2 Lite W card (see pico/a2bench.h).
# One per clock: 200 MHz is the A2Pico library's setting, 270 MHz is rp2040-doom's own.
if (PICO_SDK AND PICO_ON_DEVICE)
    set(A2BENCH_WHX "${CMAKE_CURRENT_SOURCE_DIR}/../doom1.whx" CACHE FILEPATH "WHX level data embedded in the a2bench builds")
    set_source_files_properties(pico/a2bench_whx.S PROPERTIES OBJECT_DEPENDS "${A2BENCH_WHX}")
    foreach(KHZ 200000 270000)
        set(T doom_tiny_a2bench_${KHZ})
        add_doom_tiny(_a2bench_${KHZ} render_newhope)
        set_target_properties(${T} PROPERTIES A2BENCH 1)
        target_link_libraries(${T} PRIVATE tiny_settings)
        target_sources(${T} PRIVATE pico/a2bench.c pico/a2bench_whx.S)
        target_compile_definitions(${T} PRIVATE
                A2BENCH=1
                A2BENCH_KHZ=${KHZ}
                TINY_WAD_ADDR=a2bench_whx
                A2BENCH_WHX_PATH="${A2BENCH_WHX}"
                PICO_SDK_STDIO_USB_TUSB_CONFIG="${PICO_SDK_PATH}/src/rp2_common/pico_stdio_usb/include/tusb_config.h"
        )
        pico_enable_stdio_usb(${T} 1)
        # src/pico/tusb_config.h is for doom's USB keyboard (host); USB serial needs the SDK's device config
        target_include_directories(${T} BEFORE PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/pico/a2bench_usb)
        pico_enable_stdio_uart(${T} 0) # GPIO 0/1 are Apple II bus lines on the card
    endforeach()
endif()
'''
p.write_text(s)
print('patched src/CMakeLists.txt')
