#!/bin/bash
# addding.sh in.mp4 out.mp4 t
ms=$(python3 -c "print(int(float('$3')*1000))")
ffmpeg -y -loglevel error -i "$1" -i /home/claude/voice/ding.wav -filter_complex "[1:a]adelay=${ms}|${ms},volume=0.55[d];[0:a][d]amix=inputs=2:duration=first:normalize=0[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -movflags +faststart "$2"
