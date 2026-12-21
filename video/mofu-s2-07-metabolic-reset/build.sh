#!/usr/bin/env bash
# MOFU Siri 2 #7 — "Apa sebenarnya Teknologi Metabolic Reset™ MR-26?"  (9:16, 1080x1920)
# Flow: Hook (VO) -> Dr Wawi: apa itu metabolisme -> Dr Wawi: bila metabolisme terganggu (insulin resistance,
#       "kunci" sel tak terbuka) -> Konsep Metabolic Reset: 4 aspek + 4 bahan (VO) -> Fiza: 4 bahan bekerja serentak
#       -> Dr Wawi: 4 bioaktif, rintangan insulin, gula jadi tenaga -> Dr. Khairul (PhD): reset bukan butang, pemulihan
#       ambil masa -> Dr Wawi: senaman, suplemen tepat, tidur, stres -> Penutup (VO) -> Outro
#
# Usage: SRC=/path/to/footage OUTRO=/path/to/outro.mp4 ./build.sh [out.mp4]
#   SRC must hold: w1.mp4 w11.mp4 w10.mp4 (Dr Wawi FAQ) fiza6.mp4 wawi2.mp4 khairul.mp4 (Dr Khairul "final body")
#                  vo-hook.mp3 vo-konsep.mp3 vo-penutup.mp3 (ElevenLabs, voice "Syalala", eleven_v4)
#                  music.mp3 (background music; credit the artist as its licence requires)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
: "${SRC:?set SRC to the footage folder}"; : "${OUTRO:?set OUTRO to the outro mp4}"
OUT="${1:-$HERE/mr26-mofu-s2-07-metabolic-reset-9x16.mp4}"
B="${BUILD:-$HERE/build}"; mkdir -p "$B"
MUSIC_GFX_DB="${MUSIC_GFX_DB:--19}"     # music level under the voiceover graphics
MUSIC_CLIP_DB="${MUSIC_CLIP_DB:--27}"   # music level under the footage (speech already carries its own sound)

node "$HERE/render-graphics.js" "$B"

VENC=(-c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -r 30)
AENC=(-c:a aac -b:a 192k -ar 48000 -ac 2)
AF="loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000"

# clip NAME SRCFILE IN OUT[/SKIP] "overlay specs"  (spec = png:start:end, times relative to the clip)
#   the full vertical source frame is used; SKIP = seconds of bad frames at the start replaced by the first clean frame
clip() {
  local name=$1 src=$2 in=$3 out=${4%%/*} skip=0; [[ $4 == */* ]] && skip=${4##*/}; shift 4
  local dur; dur=$(python3 -c "print(round($out-$in,3))")
  local vpre=""; [ "$skip" != 0 ] && vpre="trim=start=${skip},setpts=PTS-STARTPTS,tpad=start_duration=${skip}:start_mode=clone,"
  local inputs=() fc="[0:v]${vpre}scale=1080:1920,setsar=1,fps=30[v0]" last="v0" i=1
  for spec in "$@"; do
    IFS=: read -r png st en <<<"$spec"; [ "$en" = "end" ] && en=$dur
    inputs+=(-loop 1 -t "$dur" -i "$B/ov-$png.png")
    fc+=";[$i:v]format=rgba,fade=t=in:st=${st}:d=0.25:alpha=1,fade=t=out:st=$(python3 -c "print(max(0,$en-0.25))"):d=0.25:alpha=1[o$i]"
    fc+=";[$last][o$i]overlay=0:0:shortest=1[v$i]"; last="v$i"; i=$((i+1))
  done
  fc+=";[0:a]$AF,afade=t=in:d=0.03,afade=t=out:st=$(python3 -c "print($dur-0.04)"):d=0.04[a]"
  ffmpeg -v error -y -ss "$in" -t "$dur" -i "$SRC/$src" "${inputs[@]}" \
    -filter_complex "$fc" -map "[$last]" -map "[a]" "${VENC[@]}" "${AENC[@]}" "$B/$name.mp4"
  echo "  $name  ${dur}s"
}
# gfx NAME GFXMP4 VOICEOVER TOTAL : animated graphic (TOTAL s) over its voiceover, padded with silence
gfx() {
  local name=$1 g=$2 src=$3 total=$4
  ffmpeg -v error -y -i "$B/$g" -i "$SRC/$src" \
    -filter_complex "[0:v]setsar=1,fps=30,tpad=stop_mode=clone:stop_duration=2[v];[1:a]$AF,afade=t=in:d=0.03,apad=whole_dur=${total}[a]" \
    -map "[v]" -map "[a]" -t "$total" "${VENC[@]}" "${AENC[@]}" "$B/$name.mp4"
  echo "  $name  ${total}s"
}
vlen() { ffprobe -v error -show_entries format=duration -of csv=p=0 "$1"; }
tot() { python3 -c "print(round($(vlen "$SRC/$1")+0.5,2))"; }

echo "cutting segments"
gfx  01-hook     gfx-hook.mp4     vo-hook.mp3     "$(tot vo-hook.mp3)"
clip 02-wawi     w1.mp4           0.00  12.30
clip 03-wawi     w11.mp4         40.30  61.56     cov-w11:0:end  t11a:0.2:7.45  t11b:7.45:16.45  t11c:16.45:end
gfx  04-konsep   gfx-konsep.mp4   vo-konsep.mp3   "$(tot vo-konsep.mp3)"
clip 05-fiza     fiza6.mp4       31.95  48.70/0.14   tag-fiza:0.2:end  tag-fiza-n:9.4:end
clip 06-wawi     wawi2.mp4        0.00  22.18     logo:0:end  pu-bio:0.6:end  pu-insulin:11.1:end  pu-tenaga:19.5:end
clip 07-khairul  khairul.mp4    193.02 207.95     logo:0:end  tag-khairul:0.2:end
clip 08-wawi     w10.mp4         40.15  51.30     cov-w10:0:end  c10a:0.6:end  c10b:3.5:end  c10c:7.37:end  c10d:8.71:end
gfx  09-penutup  gfx-penutup.mp4  vo-penutup.mp3  "$(tot vo-penutup.mp3)"

# body + background music: louder under the voiceover graphics, low under the footage, faded out before the outro
ls "$B"/0[0-9]-*.mp4 | sed "s/.*/file '&'/" > "$B/list-body.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$B/list-body.txt" -c copy "$B/body.mp4"
VOL=$(python3 - "$B" "$MUSIC_GFX_DB" "$MUSIC_CLIP_DB" <<'EOF'
import subprocess, sys, glob, os
b, g, c = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
t, parts = 0.0, []
for f in sorted(glob.glob(os.path.join(b, '0[0-9]-*.mp4'))):
    d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
    db = g if os.path.basename(f).split('-')[1].split('.')[0] in ('hook', 'konsep', 'penutup') else c
    parts.append((t, t + d, db)); t += d
expr = '0'
for a, z, db in reversed(parts):
    expr = f"if(between(t,{a:.3f},{z:.3f}),{10 ** (db / 20):.4f},{expr})"
print(f"{t:.3f}|{expr}")
EOF
)
BODY=${VOL%%|*}; EXPR=${VOL#*|}
ffmpeg -v error -y -i "$B/body.mp4" -i "$SRC/music.mp3" -filter_complex \
  "[1:a]aresample=48000,atrim=0:${BODY},asetpts=PTS-STARTPTS,volume='${EXPR}':eval=frame,afade=t=in:d=1.5,afade=t=out:st=$(python3 -c "print($BODY-2.5)"):d=2.5[m];[0:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]" \
  -map 0:v -map "[a]" -c:v copy "${AENC[@]}" "$B/body-music.mp4"
echo "  music bed  ${BODY}s"

ffmpeg -v error -y -i "$OUTRO" -vf "scale=1080:1080,setsar=1,split=3[m][t][u];[t]crop=1080:4:0:0,scale=1080:420[top];[u]crop=1080:4:0:1076,scale=1080:420[bot];[top][m][bot]vstack=3,fps=30" \
  -af "aresample=48000" "${VENC[@]}" "${AENC[@]}" "$B/outro.mp4"
echo "  outro"

printf "file '%s'\nfile '%s'\n" "$B/body-music.mp4" "$B/outro.mp4" > "$B/list.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$B/list.txt" -c copy -movflags +faststart "$OUT"
echo "wrote $OUT ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")s)"
