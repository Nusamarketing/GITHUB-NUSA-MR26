#!/bin/bash
# muzik ditekan automatik bila ada suara; dua laluan loudnorm ke -14 LUFS
set -e; T=${T:-37}; OUT=${OUT:-../out.mp4}
M="[0:a]highpass=f=80,loudnorm=I=-15:TP=-2:LRA=7,aresample=48000,pan=stereo|c0=c0|c1=c0,apad,asplit[v][k];[1:a]volume=.62[m];[m][k]sidechaincompress=threshold=.03:ratio=5:attack=15:release=260[d];[2:a]volume=.6[s];[v][d][s]amix=3:normalize=0,atrim=0:$T"
ffmpeg -v error -y -i ${VO:-../src/b.mp3} -i music.wav -i sfx.wav -filter_complex "$M" -ar 48000 mix.wav
J=$(ffmpeg -nostdin -hide_banner -i mix.wav -af loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$J" | grep "\"$1\"" | cut -d'"' -f4; }
ffmpeg -v error -y -framerate 30 -i ${O:-fr}/%05d.jpg -i mix.wav -af "loudnorm=I=-14:TP=-1.5:LRA=9:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset),aresample=48000" -vf "scale=in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset medium -crf 18 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 192k -t $T -movflags +faststart "$OUT"
