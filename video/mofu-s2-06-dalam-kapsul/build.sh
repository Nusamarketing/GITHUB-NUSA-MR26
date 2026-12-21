#!/usr/bin/env bash
# MOFU Siri 2 #6 — "Apa yang ada dalam kapsul MR-26?"
# Flow: Hook (VO) -> Fiza (4 bahan satu persatu: Maxicuma, Gingeren, Bitter Melon, Liposomal Vitamin C)
#       -> Dr Wawi (4 bioaktif bantu rintangan insulin, gula masuk sel jadi tenaga) -> "Apa pengguna rasa?" (VO)
#       -> Razin (bacaan menurun) -> Mas Anita (kebas, terjaga malam) -> Rashimah (tenaga, sakit badan berkurang)
#       -> Penutup: 4 bahan utama, Metabolic Reset, ujian SGS, 4 kapsul sehari (VO) -> Outro
#
# Usage: SRC=/path/to/footage OUTRO=/path/to/outro.mp4 ./build.sh [out.mp4]
#   SRC must hold: fiza6.mp4 wawi2.mp4 razin-ugc.mp4 anita-ugc.mp4 rashimah-iv.mp4
#                  vo-hook.mp3 vo-pengguna.mp3 vo-penutup.mp3 (ElevenLabs, voice "Aisyah", eleven_v4)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
: "${SRC:?set SRC to the footage folder}"; : "${OUTRO:?set OUTRO to the outro mp4}"
FORMAT="${FORMAT:-1x1}"; export FORMAT   # 1x1 = 1080x1080, 9x16 = 1080x1920 (full vertical source frame)
SFX=""; [ "$FORMAT" = 9x16 ] && SFX="-9x16"
OUT="${1:-$HERE/mr26-mofu-s2-06-dalam-kapsul$SFX.mp4}"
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
H=$(vlen vo-hook.mp3); U=$(vlen vo-pengguna.mp3); P=$(vlen vo-penutup.mp3)

echo "cutting segments"
gfx  01-hook       gfx-hook.mp4       vo-hook.mp3       0.00 "$H"  "$(tot "$H")"
clip 02-fiza       fiza6.mp4          48.94  91.76  360   tag-i1:0.2:11.1  tag-i2:11.3:21.8  tag-i3:21.95:29.4  tag-i4:29.55:end
clip 03-wawi       wawi2.mp4           0.00  22.18  250   logo:0:end  v:logo:0:end  1:tag-wawi:0.2:4.4  1:p-bio:0.6:end  1:p-insulin:11.1:end  1:p-tenaga:19.5:end  v:pu-bio:0.6:end  v:pu-insulin:11.1:end  v:pu-tenaga:19.5:end
gfx  04-pengguna   gfx-pengguna.mp4   vo-pengguna.mp3   0.00 "$U"  "$(tot "$U")"
clip 05-razin      razin-ugc.mp4       0.00   7.64  522/0.33  logo:0:end  1:tag-razin:0:end  1:p-turun:5.9:end  v:cov-razin:0:end
clip 06-anita      anita-ugc.mp4      71.22  81.50  360   logo:0:end  tag-anita:0.2:4  p-kebas:7.56:end
clip 07-rashimah   rashimah-iv.mp4   106.66 124.00  380   logo:0:end  tag-rashimah:0.2:4  p-letih:7.2:end  p-sakit:15.64:end
gfx  08-penutup    gfx-penutup.mp4    vo-penutup.mp3    0.00 "$P"  "$(tot "$P")"

OVF="scale=1080:1080,setsar=1,fps=30"
# 9x16: the square outro sits in the middle; its own top and bottom edge rows are stretched to fill above and below
[ "$FORMAT" = 9x16 ] && OVF="scale=1080:1080,setsar=1,split=3[m][t][u];[t]crop=1080:4:0:0,scale=1080:420[top];[u]crop=1080:4:0:1076,scale=1080:420[bot];[top][m][bot]vstack=3,fps=30"
ffmpeg -v error -y -i "$OUTRO" -vf "$OVF" -af "aresample=48000" "${VENC[@]}" "${AENC[@]}" "$B/09-outro.mp4"
echo "  09-outro"

ls "$B"/[01][0-9]*.mp4 | sed "s/.*/file '&'/" > "$B/list.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$B/list.txt" -c copy -movflags +faststart "$OUT"
echo "wrote $OUT ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")s)"
