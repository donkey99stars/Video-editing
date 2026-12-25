#!/bin/bash
# usage: render_all.sh workdir audio.wav total_seconds out.mp4   (1080p, 25 fps, 4 parallel workers)
set -e; HERE=$(cd "$(dirname "$0")" && pwd); W=$1; mkdir -p "$W"; T=$3; STEP=${STEP:-42}; export PAGE=final SCALE=1.5 HERE W
one(){ set -e; i=$1; a=$2; b=$3; d="$W/c$i"; rm -rf "$d"; node "$HERE/render.js" "$d" 25 $a $b 1; ffmpeg -v error -y -framerate 25 -start_number $((a*25)) -i "$d/%05d.jpg" -c:v libx264 -crf 18 -preset fast -threads 1 -pix_fmt yuv420p -r 25 "$W/$(printf %02d $i).mp4"; rm -rf "$d"; echo "chunk $i done"; }
export -f one; i=0; a=0; : > "$W/jobs"; while awk "BEGIN{exit !($a<$T)}"; do b=$(awk "BEGIN{x=$a+$STEP; print (x<$T)?x:$T}"); echo "$i $a $b" >> "$W/jobs"; i=$((i+1)); a=$((a+STEP)); done
xargs -P 4 -L 1 bash -c 'one $0 $1 $2' < "$W/jobs"
ls "$W"/[0-9][0-9].mp4 | sed "s/.*/file '&'/" > "$W/list"
ffmpeg -v error -y -f concat -safe 0 -i "$W/list" -i "$2" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart -shortest "$4"; echo ALLDONE
