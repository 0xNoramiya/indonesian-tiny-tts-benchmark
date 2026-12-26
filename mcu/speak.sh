#!/bin/bash
# ArboTTS MCU: phoneme ids from ArboTTS, speech from the sanoTTS C code that its weights were made for.
#   mcu/speak.sh          writes audio/arbotts-mcu/*.wav
#   mcu/speak.sh speed    times every fourth sentence on one core
set -euo pipefail
cd "$(dirname "$0")/.."; S=engines/sanotts/code/mcu; mkdir -p audio/mcu
cc -O3 -march=native -ffast-math -std=c99 -DFSD_FAST_MATH -I$S/include -I$S/src $S/src/snt_{front_q8,front_f32,piperlite,piperlite_q8}.c mcu/main.c -lm -o audio/mcu/fast
cc -O2 -std=c99 -DFSD_FAST_MATH -I$S/include -I$S/src $S/src/snt_{front_q8,front_f32,piperlite,piperlite_q8}.c mcu/main.c -lm -o audio/mcu/plain
./sandbox.sh env/arbotts/bin/python mcu/ids.py
if [ "${1:-}" = speed ]; then
  ./sandbox.sh taskset -c 2 audio/mcu/fast audio/mcu/bundle time $(ls audio/mcu/ids/*.bin | awk 'NR % 4 == 1')
else
  ls audio/mcu/ids/*.bin | xargs -P "$(( $(nproc) / 2 ))" -n 8 ./sandbox.sh audio/mcu/plain audio/mcu/bundle write
  ./sandbox.sh env/arbotts/bin/python mcu/wav.py
fi
