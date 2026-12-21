#!/bin/sh
# kullanım: run.sh <video-klasörü>  (klasörde vid.py ve ses.mp3 olmalı)
set -e
cd "$1"; E=/home/claude/work/v4/engine
export PYTHONPATH=$E
[ -e kitT ] || ln -s $E/kitT kitT
ffmpeg -v error -y -i ses.mp3 -ac 1 -ar 8000 -f f32le - | python3 -c "
import numpy as np,sys
x=np.frombuffer(sys.stdin.buffer.read(),np.float32);n=len(x)//80
np.save('env.npy',np.sqrt((x[:n*80].reshape(n,80)**2).mean(1)))"
python3 $E/core_timing.py
python3 $E/core_sfx.py
