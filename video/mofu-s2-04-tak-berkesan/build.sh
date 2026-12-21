#!/usr/bin/env bash
# MOFU Siri 2 #4 — "Kalau tak berkesan macam mana?"
# Flow: Hook (VO) -> Razin (dulu ragu-ragu -> periksa sijil -> bacaan turun) -> Mas Anita (cuba-cuba, ikhtiar)
#       -> Noraini (bukan magic, tapi ada kesan) -> Komen pengguna yang mula-mula skeptikal (VO)
#       -> Dr Wawi (4 bioaktif reset metabolisme) -> Jaminan wang dikembalikan 60 hari, Pakej 4 Percuma 2 (VO) -> Outro
#
# Usage: SRC=/path/to/footage OUTRO=/path/to/outro.mp4 ./build.sh [out.mp4]
#   SRC must hold: razin-iv.mp4 anita-iv.mp4 noraini-ugc.mp4 wawifaq.mp4
#                  vo-hook.mp3 vo-skeptikal.mp3 vo-jaminan.mp3 (ElevenLabs, voice "Aisyah", eleven_v4)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
: "${SRC:?set SRC to the footage folder}"; : "${OUTRO:?set OUTRO to the outro mp4}"
FORMAT="${FORMAT:-1x1}"; export FORMAT   # 1x1 = 1080x1080, 9x16 = 1080x1920 (full vertical source frame)
SFX=""; [ "$FORMAT" = 9x16 ] && SFX="-9x16"
OUT="${1:-$HERE/mr26-mofu-s2-04-tak-berkesan$SFX.mp4}"
B="${BUILD:-$HERE/build$SFX}"; mkdir -p "$B"

node "$HERE/render-graphics.js" "$B"

VENC=(-c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -r 30)
AENC=(-c:a aac -b:a 192k -ar 48000 -ac 2)
AF="loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000"

# clip NAME SRCFILE IN OUT CROP_Y[/SKIP] "overlay specs"  (spec = png:start:end, times relative to clip)
#   9x16: the full source frame is used (CROP_Y ignored), "logo" is dropped (the footage carries its own MR-26 logo);
#   a spec prefixed "1:" is used only in 1x1, one prefixed "v:" only in 9x16.
#   SKIP = seconds of bad source frames (flash/fade) at the start to replace with the first clean frame;
#   the audio is kept untouched.
clip() {
  local name=$1 src=$2 in=$3 out=$4 cy=${5%%/*} skip=0; [[ $5 == */* ]] && skip=${5##*/}; shift 5
  local dur; dur=$(python3 -c "print(round($out-$in,3))")
  local vpre=""; [ "$skip" != 0 ] && vpre="trim=start=${skip},setpts=PTS-STARTPTS,tpad=start_duration=${skip}:start_mode=clone,"
  local frame="crop=1080:1080:0:${cy}"; [ "$FORMAT" = 9x16 ] && frame="scale=1080:1920"
  local inputs=() fc="[0:v]${vpre}${frame},setsar=1,fps=30[v0]" last="v0" i=1
  for spec in "$@"; do
    case "$spec" in
      1:*) [ "$FORMAT" = 9x16 ] && continue; spec=${spec#1:} ;;
      v:*) [ "$FORMAT" = 9x16 ] || continue; spec=${spec#v:} ;;
      logo:*) [ "$FORMAT" = 9x16 ] && continue ;;
    esac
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

# graphic lengths follow the voiceover lengths (+ ~0.5 s tail)
vlen() { ffprobe -v error -show_entries format=duration -of csv=p=0 "$SRC/$1"; }
tot() { python3 -c "print(round($1+0.5,2))"; }
H=$(vlen vo-hook.mp3); SK=$(vlen vo-skeptikal.mp3); J=$(vlen vo-jaminan.mp3)

echo "cutting segments"
gfx  01-hook       gfx-hook.mp4       vo-hook.mp3       0.00 "$H"  "$(tot "$H")"
clip 02-razin      razin-iv.mp4      248.50 270.04  360   logo:0:end  tag-razin:0.2:4.4  p-sijil:4.7:end  p-turun:13.4:end
clip 03-anita      anita-iv.mp4       43.00  54.90  380   logo:0:end  tag-anita:0.2:4  p-cuba:7.3:end  p-letih:9.6:end
clip 04-noraini    noraini-ugc.mp4    56.88  69.95  330   logo:0:end  tag-noraini:0.2:4  p-magic:3.1:end
gfx  05-skeptikal  gfx-skeptikal.mp4  vo-skeptikal.mp3  0.00 "$SK" "$(tot "$SK")"
clip 06-wawi       wawifaq.mp4        33.40  50.95  510   logo:0:end  1:tag-wawi:0.2:4.4  v:cov-wawi:0:7.0  p-insulin:11.1:end  p-stabil:16.0:end
gfx  07-jaminan    gfx-jaminan.mp4    vo-jaminan.mp3    0.00 "$J"  "$(tot "$J")"

OVF="scale=1080:1080,setsar=1,fps=30"
# 9x16: the square outro sits in the middle; its own top and bottom edge rows are stretched to fill above and below
[ "$FORMAT" = 9x16 ] && OVF="scale=1080:1080,setsar=1,split=3[m][t][u];[t]crop=1080:4:0:0,scale=1080:420[top];[u]crop=1080:4:0:1076,scale=1080:420[bot];[top][m][bot]vstack=3,fps=30"
ffmpeg -v error -y -i "$OUTRO" -vf "$OVF" -af "aresample=48000" "${VENC[@]}" "${AENC[@]}" "$B/08-outro.mp4"
echo "  08-outro"

ls "$B"/[01][0-9]*.mp4 | sed "s/.*/file '&'/" > "$B/list.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$B/list.txt" -c copy -movflags +faststart "$OUT"
echo "wrote $OUT ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")s)"
