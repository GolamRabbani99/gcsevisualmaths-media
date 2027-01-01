#!/bin/bash
s=$1; R=/home/claude/gcsevisualmaths-media/tts_out; T=/home/claude/trap
[ -f /home/claude/out/gcsevisualmaths-$s.mp4 ] && exit 0
python3 $T/j/tighten.py $R/$s.wav $R/$s.json /home/claude/voice/j/$s.wav /home/claude/voice/j/$s.json >/dev/null
rv=$(python3 $T/j/make.py $s /home/claude/voice/j/$s.json /home/claude/voice/j/$s.wav $T/j/cfg/$s.py | cut -d' ' -f1)
cd $T && python3 trap.py j/cfg/$s.py /tmp/$s-raw.mp4 >/dev/null && ./addding.sh /tmp/$s-raw.mp4 /home/claude/out/gcsevisualmaths-$s.mp4 $rv && python3 trap.py j/cfg/$s.py /home/claude/out/gcsevisualmaths-$s-thumbnail.png thumb && rm /tmp/$s-raw.mp4 && echo OK $s
