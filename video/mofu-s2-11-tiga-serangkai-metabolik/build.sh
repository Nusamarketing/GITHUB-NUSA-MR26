#!/usr/bin/env bash
# MOFU Siri 2 #11 — Kenapa MR-26 memberi fokus kepada kesihatan metabolik dalam konteks 3 serangkai?  (9:16, 1080x1920)
# Flow (flow asal): Hook (VO: kencing manis, darah tinggi, kolesterol — kenapa datang bersama?) -> Testimoni: masalah
#   (Khairulzamani: keluarga kencing manis sampai insulin; stress -> darah tinggi) -> hasil (Intan: darah tinggi,
#   kolesterol, gula semua stabil; 160 -> 120; Azrin 7.8 -> 5.5; Anita 10-11 -> 6; Khairulzamani 2 pagi + 2 malam)
#   -> Apa kata mereka: Dr Wawi (metabolisme terganggu / insulin resistance), Fiza (Metabolic Reset, 4 bahan serentak),
#   Dr Wawi whiteboard -> CTA (VO) -> Outro
# Music: "The Long Dark" under the hook and the problem testimonials, "Epic Inspiration" from the results onwards.
#
# Usage: SRC=/path/to/footage OUTRO=/path/to/outro.mp4 ./build.sh [out.mp4]   (without OUTRO the video ends on the CTA)
#   SRC must hold: kz.mp4 (Khairulzamani UGC) kz-iv.mp4 intan-iv.mp4 intan.mp4 (Intan UGC) azrin.mp4 (Azrin UGC)
#                  anita-iv.mp4 w11.mp4 fiza6.mp4 wawi2.mp4  vo-hook.mp3 vo-cta.mp3 (ElevenLabs "Syalala", eleven_v4)
#                  music-epic.mp3 (Epic Inspiration, AShamaluevMusic) music-dark.mp3 (The Long Dark, Scott Buckley, CC-BY)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
: "${SRC:?set SRC to the footage folder}"
OUT="${1:-$HERE/mr26-mofu-s2-11-tiga-serangkai-metabolik-9x16.mp4}"
B="${BUILD:-$HERE/build}"; mkdir -p "$B"
MUSIC_GFX_DB="${MUSIC_GFX_DB:--19}"     # music level under the voiceover graphics
MUSIC_CLIP_DB="${MUSIC_CLIP_DB:--27}"   # music level under the footage (speech carries its own sound)
# VCRF: x264 quality for the cut segments (23 keeps the file small;)

[ -n "${NO_RENDER:-}" ] || node "$HERE/render-graphics.js" "$B"

VENC=(-c:v libx264 -preset medium -crf "${VCRF:-23}" -pix_fmt yuv420p -r 30)
AENC=(-c:a aac -b:a 192k -ar 48000 -ac 2)
AF="loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000"

# clip NAME SRCFILE IN OUT[/SKIP] "overlay specs"  (spec = png:start:end, times relative to the clip;
#   for overlays carried across a cut: a start of "=0" shows it from the first frame without a fade-in,
#   an end of "end=" keeps it to the last frame without a fade-out)
#   SKIP = seconds of frames from another camera angle at the start, replaced by the first clean frame (audio kept)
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
# gfx NAME GFXMP4 VOICEOVER|- TOTAL : animated graphic (TOTAL s) over its voiceover, padded with silence ("-" = no voiceover)
gfx() {
  local name=$1 g=$2 src=$3 total=$4
  local ain=(-i "$SRC/$src") af="[1:a]$AF,afade=t=in:d=0.03,apad=whole_dur=${total}[a]"
  if [ "$src" = "-" ]; then ain=(-f lavfi -i anullsrc=r=48000:cl=stereo); af="[1:a]atrim=0:${total}[a]"; fi
  ffmpeg -v error -y -i "$B/$g" "${ain[@]}" \
    -filter_complex "[0:v]setsar=1,fps=30,tpad=stop_mode=clone:stop_duration=2[v];$af" \
    -map "[v]" -map "[a]" -t "$total" "${VENC[@]}" "${AENC[@]}" "$B/$name.mp4"
  echo "  $name  ${total}s"
}
vlen() { ffprobe -v error -show_entries format=duration -of csv=p=0 "$1"; }
tot() { python3 -c "print(round($(vlen "$SRC/$1")+0.5,2))"; }

echo "cutting segments"
rm -f "$B"/[01][0-9]-*.mp4
# Hook (VO): kenapa 3 serangkai datang bersama?
gfx  01-hook      gfx-hook.mp4      vo-hook.mp3      "$(tot vo-hook.mp3)"
# Testimoni: masalah
clip 02-kz       kz.mp4           9.30  24.70
clip 03-kz       kz-iv.mp4       38.68  49.54     tag-kz:0.15:end  pb-kz1:2.2:end  pb-kz2:4.9:end
# Testimoni: hasil
clip 04-intan    intan-iv.mp4   184.95 189.82     tag-intan:0.1:end  i3-1:0.75:end  i3-2:1.9:end  i3-3:3.1:end
clip 05-intan    intan.mp4        0.00   3.20     hk-in:=0:end
clip 06-azrin    azrin.mp4       17.00  25.70     tag-azrin:0.2:end=  st-azrin:2.2:end
clip 07-anita    anita-iv.mp4   129.30 133.20     tag-anita:0.15:end  st-anita:0.2:end
clip 08-kz       kz-iv.mp4      150.42 157.05     kz-dose:0.2:end
# Apa kata mereka
gfx  09-bridge    gfx-bridge.mp4    -                2.2
clip 10-wawi     w11.mp4         40.35  52.46     cov-w11:0:end  t11a:0.2:7.4  t11b:7.4:end
clip 11-fiza     fiza6.mp4       35.45  48.70     tag-fiza:0.2:end  tag-fiza-n:5.9:end
clip 12-wawi     wawi2.mp4       11.00  22.18     logo:0:end  pu-bio:0.15:end  pu-insulin:1.6:end  pu-tenaga:8.4:end
# CTA
gfx  13-cta       gfx-cta.mp4       vo-cta.mp3       "$(tot vo-cta.mp3)"

# body + background music
ls "$B"/[01][0-9]-*.mp4 | sed "s/.*/file '&'/" > "$B/list-body.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$B/list-body.txt" -c copy "$B/body.mp4"
# segment timeline -> per-segment music level, and the two turning points (end of the hook, start of the solution)
TL=$(python3 - "$B" "$MUSIC_GFX_DB" "$MUSIC_CLIP_DB" <<'EOF'
import subprocess, sys, glob, os
b, g, c = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
t, parts, marks = 0.0, [], {}
for f in sorted(glob.glob(os.path.join(b, '[01][0-9]-*.mp4'))):
    d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
    n = os.path.basename(f)[:-4]
    if n.startswith('04-'): marks['epic'] = t
    kind = n.split('-', 1)[1]
    db = g if kind in ('hook', 'bridge', 'cta') else c
    parts.append((t, t + d, db)); t += d
expr = '0'
for a, z, db in reversed(parts):
    expr = f"if(between(t,{a:.3f},{z:.3f}),{10 ** (db / 20):.4f},{expr})"
print(f"{t:.3f}|{marks['epic']:.3f}|{expr}")
EOF
)
IFS='|' read -r BODY T2 EXPR <<<"$TL"
X=0.75   # half of the crossfade at each turn
read -r D_LEN E_ST E_LEN < <(python3 -c "b,t2,x=$BODY,$T2,$X; print(round(t2+x,3), round(t2-x,3), round(b-t2+x,3))")
part() {  # part INLABEL OFFSET LEN START FADEIN FADEOUT OUTLABEL
  local ms; ms=$(python3 -c "print(int(round($4*1000)))")
  echo "[$1]aresample=48000,atrim=start=$2:duration=$3,asetpts=PTS-STARTPTS,afade=t=in:d=$5,afade=t=out:st=$(python3 -c "print(round($3-$6,3))"):d=$6,adelay=${ms}|${ms},apad,atrim=0:${BODY},volume='${EXPR}':eval=frame[$7]"
}
FC="$(part 2:a 0 "$D_LEN" 0 1.0 1.5 dk);$(part 1:a 0 "$E_LEN" "$E_ST" 1.5 2.0 eb)"
ffmpeg -v error -y -i "$B/body.mp4" -i "$SRC/music-epic.mp3" -i "$SRC/music-dark.mp3" -filter_complex \
  "${FC};[dk][eb]amix=inputs=2:duration=first:normalize=0[m];[0:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]" \
  -map 0:v -map "[a]" -c:v copy "${AENC[@]}" "$B/body-music.mp4"
echo "  music  long dark 0-${D_LEN}s, epic ${E_ST}-${BODY}s"

if [ -z "${OUTRO:-}" ]; then
  ffmpeg -v error -y -i "$B/body-music.mp4" -c copy -movflags +faststart "$OUT"
else
  ffmpeg -v error -y -i "$OUTRO" -vf "scale=1080:1080,setsar=1,split=3[m][t][u];[t]crop=1080:4:0:0,scale=1080:420[top];[u]crop=1080:4:0:1076,scale=1080:420[bot];[top][m][bot]vstack=3,fps=30" \
    -af "aresample=48000" "${VENC[@]}" "${AENC[@]}" "$B/outro.mp4"
  printf "file '%s'\nfile '%s'\n" "$B/body-music.mp4" "$B/outro.mp4" > "$B/list.txt"
  ffmpeg -v error -y -f concat -safe 0 -i "$B/list.txt" -c copy -movflags +faststart "$OUT"
fi
echo "wrote $OUT ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")s)"
