#!/usr/bin/env bash
# MOFU Objection #2 — "Dah cuba macam-macam supplement, apa beza MR-26?"
# Flow: Hook -> MR-26 lebih selamat & berkesan -> Testimoni -> Apa kata Dr Wawi + Fiza -> Bukti ringkas -> Outro
#
# Usage: SRC=/path/to/footage OUTRO=/path/to/outro.mp4 ./build.sh [out.mp4]
#   SRC must hold: fiza6.mp4 wawifaq.mp4 anita-ugc.mp4 rashimah-ugc.mp4 razin-ugc.mp4
#   (Drive: A2_S3_TO_M_MR_FT_AUT_6, FAQ MIX & MATCH 1, mas anita ugc, rashimah bee ugc, razin deman ugc)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
: "${SRC:?set SRC to the footage folder}"; : "${OUTRO:?set OUTRO to the outro mp4}"
OUT="${1:-$HERE/mr26-mofu-objection-2.mp4}"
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
# gfx NAME GFXMP4 AUDIOSRC IN OUT : animated graphic with a slice of audio underneath
gfx() {
  local name=$1 g=$2 src=$3 in=$4 out=$5
  local dur; dur=$(python3 -c "print(round($out-$in,3))")
  ffmpeg -v error -y -i "$B/$g" -ss "$in" -t "$dur" -i "$SRC/$src" \
    -filter_complex "[0:v]setsar=1,fps=30[v];[1:a]$AF,afade=t=in:d=0.03,afade=t=out:st=$(python3 -c "print($dur-0.04)"):d=0.04[a]" \
    -map "[v]" -map "[a]" -t "$dur" "${VENC[@]}" "${AENC[@]}" "$B/$name.mp4"
  echo "  $name  ${dur}s"
}

echo "cutting segments"
clip 01-hook      fiza6.mp4         92.10  96.95  360/0.12  hook:0.15:end
gfx  02-selamat   gfx-sec2.mp4      fiza6.mp4  32.05  41.10
clip 03-anita     anita-ugc.mp4     26.55  43.50  420  logo:0:end  tag-anita:0.2:4  disc:0:end
clip 04-rashimah  rashimah-ugc.mp4 103.95 112.50  480/0.25  logo:0:end  tag-rashimah:0.2:4  disc:0:end
clip 05-razin     razin-ugc.mp4      0.00   7.75  540/0.35  logo:0:end  tag-razin:0.2:4  disc:0:end
clip 06-wawi      wawifaq.mp4       33.40  51.00  540  logo:0:end  tag-wawi:0.2:5
clip 07-fiza      fiza6.mp4         97.10 107.00  360  logo:0:end  tag-fiza:0.2:4
gfx  08-bukti     gfx-bukti.mp4     fiza6.mp4 107.00 112.95

ffmpeg -v error -y -i "$OUTRO" -vf "scale=1080:1080,setsar=1,fps=30" -af "aresample=48000" "${VENC[@]}" "${AENC[@]}" "$B/09-outro.mp4"
echo "  09-outro"

ls "$B"/0*.mp4 | sed "s/.*/file '&'/" > "$B/list.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$B/list.txt" -c copy -movflags +faststart "$OUT"
echo "wrote $OUT ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")s)"
