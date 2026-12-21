#!/bin/sh
# kullanım: render.sh <klasör> <çıktı-adı>
cd "$1"; export PYTHONPATH=/home/claude/work/v4/engine; rm -rf fr; mkdir -p fr
N=$(python3 -c "import json;print(int(json.load(open('timing.json'))['dur']*30)+1)")
M=$((N/2))
python3 /home/claude/work/v4/engine/core_build.py 0 $M &
python3 /home/claude/work/v4/engine/core_build.py $M $N &
wait
D=$(python3 -c "import json;print(json.load(open('timing.json'))['dur']+0.4)")
FO=$(python3 -c "print(max(0,$D-1.4))")
ffmpeg -v error -y -framerate 30 -i fr/%05d.jpg -c:v libx264 -crf 20 -preset veryfast -pix_fmt yuv420p v.mp4
ffmpeg -v error -y -i v.mp4 -i ses.mp3 -i sfx.wav -i /home/claude/work/muzik/alt_muzik_7sn.mp3 -filter_complex "[1:a]volume=0.8,apad[v];[2:a]volume=0.7[s];[3:a]atrim=0:$D,volume=0.45,afade=t=out:st=$FO:d=1.2[m];[v][s][m]amix=inputs=3:duration=longest:normalize=0,atrim=0:$D,alimiter=limit=0.95[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest "$2.mp4"
echo FINISHED $2
