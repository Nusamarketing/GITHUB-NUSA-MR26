#!/bin/bash
# Potong klip pengguna daripada video/mofu-s2-12-kompilasi-pengguna (branch claude/adoring-euler-ub1414), disimpan sebagai tv/k1..k4.mp4
mkdir -p cl
cut(){ ffmpeg -v error -y -ss $2 -i tv/$1.mp4 -t $(python3 -c "print($3-$2)") -vf fps=30,setsar=1 -c:v libx264 -crf 14 -preset veryfast -c:a pcm_s16le -ar 48000 -ac 2 cl/$4.mov; }
cut k1 33.68 36.1 azrin; cut k1 6.62 10.72 razin; cut k2 19.5 23.7 intan; cut k3 22.98 25.5 noraini; cut k4 14.32 17.78 anita
