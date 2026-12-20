"""Log the card's USB serial output with timestamps until a pattern appears or time runs out.

Usage: capture.py PORT LOGFILE [--until TEXT] [--seconds N]
Waits for PORT to appear (the card reboots after flashing), then copies lines to the screen and LOGFILE.
Exit status: 0 if TEXT was seen, 1 on timeout, 2 if the port never appeared.
"""
import argparse
import os
import sys
import time

import serial  # pyserial, from a2kit's .venv

ap = argparse.ArgumentParser()
ap.add_argument('port')
ap.add_argument('log')
ap.add_argument('--until', default='A2BENCH END')
ap.add_argument('--seconds', type=float, default=300)
a = ap.parse_args()

deadline = time.time() + a.seconds
while not os.path.exists(a.port):
    if time.time() > deadline:
        print(f'{a.port} never appeared', file=sys.stderr)
        sys.exit(2)
    time.sleep(0.2)
time.sleep(0.5)

with open(a.log, 'a') as log:
    log.write(f'--- {time.strftime("%F %T")} capture {a.port}\n')
    buf = b''
    port = None
    while time.time() < deadline:
        try:
            if port is None:
                port = serial.Serial(a.port, 115200, timeout=0.5)
            chunk = port.read(4096)
        except (serial.SerialException, OSError):
            # the port goes away and comes back when the card reboots (e.g. a watchdog reset)
            port = None
            time.sleep(0.5)
            continue
        buf += chunk
        while b'\n' in buf:
            line, buf = buf.split(b'\n', 1)
            text = line.decode('utf-8', 'replace').rstrip('\r')
            stamped = f'{time.strftime("%T")} {text}'
            print(stamped, flush=True)
            log.write(stamped + '\n')
            log.flush()
            if a.until and a.until in text:
                sys.exit(0)
    sys.exit(1)
