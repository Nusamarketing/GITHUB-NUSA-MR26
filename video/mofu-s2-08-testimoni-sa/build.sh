#!/usr/bin/env bash
# MOFU Siri 2 #8 — Kompilasi testimoni (Solution Aware): "Dah cuba macam-macam. Kenapa mereka pilih MR-26?"  (9:16)
# Flow: Hook: Anita "dah cuba tapi tetap tak berkesan" + Intan "cuba beli, tapi bazir saja"  ->  Body 1, mekanisme:
#       Dr Wawi whiteboard  ->  Body 2, sebab pilih MR-26: Azrin (bahan botani, semula jadi), Khairulzamani (disyorkan
#       kawan, 2 pagi + 2 malam)  ->  Body 3, pengalaman: Azrin gula 7.8 -> 5.5 + masih jaga makan; Intan tekanan darah
#       160 -> 120 bersama ubat doktor  ->  CTA (VO)  ->  Outro
#
# Usage: SRC=/path/to/footage OUTRO=/path/to/outro.mp4 ./build.sh [out.mp4]   (without OUTRO the video ends on the CTA)
#   SRC must hold: anita-iv.mp4 intan-iv.mp4 intan.mp4 (Intan UGC) azrin-iv.mp4 azrin.mp4 (Azrin UGC) kz-iv.mp4
#                  (Khairulzamani IV) wawi2.mp4 (Dr Wawi whiteboard) vo-cta.mp3 (ElevenLabs "Syalala") music.mp3
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
: "${SRC:?set SRC to the footage folder}"
OUT="${1:-$HERE/mr26-mofu-s2-08-testimoni-sa-9x16.mp4}"
B="${BUILD:-$HERE/build}"; mkdir -p "$B"
MUSIC_GFX_DB="${MUSIC_GFX_DB:--19}"     # music level under the voiceover graphics
MUSIC_CLIP_DB="${MUSIC_CLIP_DB:--27}"   # music level under the footage (speech already carries its own sound)

node "$HERE/render-graphics.js" "$B"

VENC=(-c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -r 30)
AENC=(-c:a aac -b:a 192k -ar 48000 -ac 2)
AF="loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000"

# clip NAME SRCFILE IN OUT[/SKIP] "overlay specs"  (spec = png:start:end, times relative to the clip;
#   for overlays carried across a cut: a start of "=0" shows it from the first frame without a fade-in,
#   an end of "end=" keeps it to the last frame without a fade-out)
#   the full vertical source frame is used; SKIP = seconds of bad frames at the start replaced by the first clean frame
clip() {
  local name=$1 src=$2 in=$3 out=${4%%/*} skip=0; [[ $4 == */* ]] && skip=${4##*/}; shift 4
  local dur; dur=$(python3 -c "print(round($out-$in,3))")
  local vpre=""; [ "$skip" != 0 ] && vpre="trim=start=${skip},setpts=PTS-STARTPTS,tpad=start_duration=${skip}:start_mode=clone,"
  local inputs=() fc="[0:v]${vpre}scale=1080:1920,setsar=1,fps=30[v0]" last="v0" i=1
  for spec in "$@"; do
    IFS=: read -r png st en <<<"$spec"
    local fout=1; [ "$en" = "end=" ] && fout=0; [[ $en == end* ]] && en=$dur
    local fin="fade=t=in:st=${st}:d=0.25:alpha=1,"; [[ $st == =* ]] && fin=""
    inputs+=(-loop 1 -t "$dur" -i "$B/ov-$png.png")
    fc+=";[$i:v]format=rgba,${fin}$( [ $fout = 1 ] && echo "fade=t=out:st=$(python3 -c "print(max(0,$en-0.25))"):d=0.25:alpha=1" || echo "null")[o$i]"
    fc+=";[$last][o$i]overlay=0:0:shortest=1[v$i]"; last="v$i"; i=$((i+1))
  done
  fc+=";[0:a]$AF,afade=t=in:d=0.03,afade=t=out:st=$(python3 -c "print($dur-0.04)"):d=0.04[a]"
  ffmpeg -v error -y -ss "$in" -t "$dur" -i "$SRC/$src" "${inputs[@]}" \
    -filter_complex "$fc" -map "[$last]" -map "[a]" "${VENC[@]}" "${AENC[@]}" "$B/$name.mp4"
  echo "  $name  ${dur}s"
}
# gfx NAME GFXMP4 VOICEOVER TOTAL [KEEP] : animated graphic (TOTAL s) over its voiceover (first KEEP s), padded with silence
gfx() {
  local name=$1 g=$2 src=$3 total=$4 keep=${5:-}
  local cut=""; [ -n "$keep" ] && cut="atrim=0:${keep},afade=t=out:st=$(python3 -c "print($keep-0.08)"):d=0.08,"
  ffmpeg -v error -y -i "$B/$g" -i "$SRC/$src" \
    -filter_complex "[0:v]setsar=1,fps=30,tpad=stop_mode=clone:stop_duration=2[v];[1:a]${cut}$AF,afade=t=in:d=0.03,apad=whole_dur=${total}[a]" \
    -map "[v]" -map "[a]" -t "$total" "${VENC[@]}" "${AENC[@]}" "$B/$name.mp4"
  echo "  $name  ${total}s"
}
vlen() { ffprobe -v error -show_entries format=duration -of csv=p=0 "$1"; }
tot() { python3 -c "print(round($(vlen "$SRC/$1")+0.5,2))"; }

echo "cutting segments"
clip 01-anita    anita-iv.mp4    93.55  95.66     hk-a:0.05:end=
clip 02-intan    intan-iv.mp4    86.62  88.56     hk-a:=0:end  hk-b:0.15:end
clip 03-wawi     wawi2.mp4       11.00  22.18     logo:0:end  pu-bio:0.15:end  pu-insulin:1.6:end  pu-tenaga:8.4:end
clip 04-azrin    azrin-iv.mp4   131.40 138.02     why-azrin:0.3:end
clip 05-kz       kz-iv.mp4      133.27 135.76     why-kz:0.2:end=
clip 06-kz       kz-iv.mp4      150.42 153.56     why-kz2:=0:end
clip 07-azrin    azrin.mp4       17.00  25.70     tag-azrin:0.2:end=  st-azrin:2.2:end=
clip 08-azrin    azrin.mp4       60.45  64.80     tag-azrin:=0:end  st-azrin:=0:end  gy-azrin:0.2:end
clip 09-intan    intan.mp4        0.00   3.20     in-a:=0:end=
clip 10-intan    intan.mp4       14.45  21.64     in-b:=0:end
gfx  11-cta      gfx-cta.mp4      vo-cta.mp3      "$(tot vo-cta.mp3)"

# body + background music: louder under the voiceover graphics, low under the footage, faded out at the end
ls "$B"/[01][0-9]-*.mp4 | sed "s/.*/file '&'/" > "$B/list-body.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$B/list-body.txt" -c copy "$B/body.mp4"
VOL=$(python3 - "$B" "$MUSIC_GFX_DB" "$MUSIC_CLIP_DB" <<'EOF'
import subprocess, sys, glob, os
b, g, c = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
t, parts = 0.0, []
for f in sorted(glob.glob(os.path.join(b, '[01][0-9]-*.mp4'))):
    d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
    db = g if os.path.basename(f).split('-')[1].split('.')[0] in ('cta',) else c
    parts.append((t, t + d, db)); t += d
expr = '0'
for a, z, db in reversed(parts):
    expr = f"if(between(t,{a:.3f},{z:.3f}),{10 ** (db / 20):.4f},{expr})"
print(f"{t:.3f}|{expr}")
EOF
)
BODY=${VOL%%|*}; EXPR=${VOL#*|}
ffmpeg -v error -y -i "$B/body.mp4" -i "$SRC/music.mp3" -filter_complex \
  "[1:a]aresample=48000,atrim=0:${BODY},asetpts=PTS-STARTPTS,volume='${EXPR}':eval=frame,afade=t=in:d=1.5,afade=t=out:st=$(python3 -c "print($BODY-2.0)"):d=2.0[m];[0:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]" \
  -map 0:v -map "[a]" -c:v copy "${AENC[@]}" "$B/body-music.mp4"
echo "  music bed  ${BODY}s"

if [ -z "${OUTRO:-}" ]; then
  ffmpeg -v error -y -i "$B/body-music.mp4" -c copy -movflags +faststart "$OUT"
else
  ffmpeg -v error -y -i "$OUTRO" -vf "scale=1080:1080,setsar=1,split=3[m][t][u];[t]crop=1080:4:0:0,scale=1080:420[top];[u]crop=1080:4:0:1076,scale=1080:420[bot];[top][m][bot]vstack=3,fps=30" \
    -af "aresample=48000" "${VENC[@]}" "${AENC[@]}" "$B/outro.mp4"
  printf "file '%s'\nfile '%s'\n" "$B/body-music.mp4" "$B/outro.mp4" > "$B/list.txt"
  ffmpeg -v error -y -f concat -safe 0 -i "$B/list.txt" -c copy -movflags +faststart "$OUT"
fi
echo "wrote $OUT ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")s)"
