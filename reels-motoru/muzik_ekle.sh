#!/bin/sh
# Kullanım: muzik_ekle.sh video.mp4 cikti.mp4   (videoda ses varsa müzik altına karışır, yoksa tek başına eklenir)
V="$1"; O="$2"; B="$(dirname "$0")/alt_muzik_7sn.mp3"
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$V")
FO=$(python3 -c "print(max(0,$D-1.2))")
if ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$V" | grep -q .; then
  ffmpeg -v error -y -i "$V" -i "$B" -filter_complex "[1:a]atrim=0:$D,afade=t=out:st=$FO:d=1.2[m];[0:a][m]amix=inputs=2:duration=first:normalize=0[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest "$O"
else
  ffmpeg -v error -y -i "$V" -i "$B" -filter_complex "[1:a]atrim=0:$D,afade=t=out:st=$FO:d=1.2[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest "$O"
fi
