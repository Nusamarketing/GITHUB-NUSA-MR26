#!/usr/bin/env bash
# MOFU Objection #3 — "Selamat ke? Ada steroid atau kesan sampingan?"
# Flow: Hook -> Jawapan (selamat bersama ubat doktor) -> Testimoni -> Apa kata Dr Wawi + Fiza -> Bukti ringkas (SGS) -> Outro
#
# Usage: SRC=/path/to/footage OUTRO=/path/to/outro.mp4 ./build.sh [out.mp4]
#   SRC must hold: razin-ugc.mp4 noraini-iv.mp4 wawi2.mp4 ad16.mp4 ad18.mp4 fiza-aut4.mp4
#   (Drive: razin deman ugc, noraini iv, "2 (1).mp4" Dr Wawi, MR_CP_A6_S3_TRUST_FRM_PRA_FAQIH_FIZATIJANI_01,
#    MR_M_A1_S1_FRM_NNF_PA_AUT_FT_13C, A2_S3_TO_M_MR_FT_AUT_4_I3)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
: "${SRC:?set SRC to the footage folder}"; : "${OUTRO:?set OUTRO to the outro mp4}"
OUT="${1:-$HERE/mr26-mofu-objection-3.mp4}"
B="${BUILD:-$HERE/build}"; mkdir -p "$B"

node "$HERE/render-graphics.js" "$B"

VENC=(-c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -r 30)
AENC=(-c:a aac -b:a 192k -ar 48000 -ac 2)
AF="loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000"

# clip NAME SRCFILE IN OUT CROP_Y[/SKIP] "overlay specs"  (spec = png:start:end, times relative to clip)
#   SKIP = seconds of bad source frames (flash/fade) at the start to replace with the first clean frame;
#   the audio is kept untouched.
clip() {
  local name=$1 src=$2 in=$3 out=$4 cy=${5%%/*} skip=0; [[ $5 == */* ]] && skip=${5##*/}; shift 5
  local dur; dur=$(python3 -c "print(round($out-$in,3))")
  local vpre=""; [ "$skip" != 0 ] && vpre="trim=start=${skip},setpts=PTS-STARTPTS,tpad=start_duration=${skip}:start_mode=clone,"
  local inputs=() fc="[0:v]${vpre}crop=1080:1080:0:${cy},setsar=1,fps=30[v0]" last="v0" i=1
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
# gfx NAME GFXMP4 AUDIOSRC IN OUT TOTAL : animated graphic (TOTAL s) with a slice of audio underneath,
#   padded with silence when the graphic runs longer than the audio
gfx() {
  local name=$1 g=$2 src=$3 in=$4 out=$5 total=$6
  local dur; dur=$(python3 -c "print(round($out-$in,3))")
  ffmpeg -v error -y -i "$B/$g" -ss "$in" -t "$dur" -i "$SRC/$src" \
    -filter_complex "[0:v]setsar=1,fps=30,tpad=stop_mode=clone:stop_duration=2[v];[1:a]$AF,afade=t=in:d=0.03,afade=t=out:st=$(python3 -c "print($dur-0.04)"):d=0.04,apad=whole_dur=${total}[a]" \
    -map "[v]" -map "[a]" -t "$total" "${VENC[@]}" "${AENC[@]}" "$B/$name.mp4"
  echo "  $name  ${total}s"
}

echo "cutting segments"
clip 01-hook      razin-ugc.mp4     44.62  47.80  310       hook:0.1:end
gfx  02-jawapan   gfx-jawapan.mp4   ad18.mp4   105.12 107.40 3.2
clip 03-noraini   noraini-iv.mp4   160.62 175.90  400       logo:0:end  tag-noraini:0.2:4
clip 04-noraini2  noraini-iv.mp4   219.02 224.30  400       logo:0:end
clip 05-wawi      wawi2.mp4          3.00  11.20  250       logo:0:end  tag-wawi:0.2:4  bahan:3.3:end
clip 06-fiza      ad16.mp4          26.40  35.30  380       logo:0:end  tag-fiza:0.2:5
gfx  07-bukti     gfx-bukti.mp4     fiza-aut4.mp4  0.00  5.05 5.2

ffmpeg -v error -y -i "$OUTRO" -vf "scale=1080:1080,setsar=1,fps=30" -af "aresample=48000" "${VENC[@]}" "${AENC[@]}" "$B/08-outro.mp4"
echo "  08-outro"

ls "$B"/0*.mp4 | sed "s/.*/file '&'/" > "$B/list.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$B/list.txt" -c copy -movflags +faststart "$OUT"
echo "wrote $OUT ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")s)"
