#!/usr/bin/env bash
# MOFU Objection #4 — "MR-26 ni mahal ke? Jom kira!"
# Flow: Hook -> Jom kira (RM4.87 sehari, VO) -> Kalau dibiarkan (komplikasi) -> Cegah vs rawat (VO)
#       -> Testimoni -> Apa kata Dr Wawi + Fiza -> Tawaran Pakej 4+2 (VO) -> Outro
#
# Usage: SRC=/path/to/footage OUTRO=/path/to/outro.mp4 ./build.sh [out.mp4]
#   SRC must hold: fiza6.mp4 ad18.mp4 anita-ugc.mp4 rashimah-ugc.mp4 wawi2.mp4
#                  vo-kira.mp3 vo-cegah.mp3 vo-tawaran.mp3 (ElevenLabs, voice "Aisyah", eleven_v4)
#   Dr Wawi: wawi2.mp4 153.42-172.55 (bioaktif bantu rintangan insulin) + 176.10-188.98 (antioksida, radang)
#   (Drive: FIZA 6, MR_M_A1_S1_FRM_NNF_PA_AUT_FT_13C, anita ugc, rashimah ugc, "2 (1).mp4" Dr Wawi)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
: "${SRC:?set SRC to the footage folder}"; : "${OUTRO:?set OUTRO to the outro mp4}"
OUT="${1:-$HERE/mr26-mofu-objection-4.mp4}"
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
clip 01-hook      fiza6.mp4          92.10  96.95  360/0.12  hook:0.15:end
gfx  02-kira      gfx-kira.mp4       vo-kira.mp3     0.00 18.68 19.3
clip 03-ad18      ad18.mp4           49.30  57.90  440       logo:0:end  tag-ad18:0.2:end
gfx  04-cegah     gfx-cegah.mp4      vo-cegah.mp3    0.00  9.56 10.1
clip 05-anita     anita-ugc.mp4      47.40  58.15  420       logo:0:end  tag-anita:0.2:4
clip 06-rashimah  rashimah-ugc.mp4  112.34 118.62  480       logo:0:end  tag-rashimah:0.2:4
clip 07-wawi      wawi2.mp4         153.42 172.55  250       logo:0:end  tag-wawi:0.2:4  mek1:5.2:end  mek2:12.5:end
clip 07b-wawi     wawi2.mp4         176.10 188.98  250       logo:0:end  mek3:8.2:end  mek4:11.0:end
clip 08-fiza      fiza6.mp4         126.00 133.50  360       logo:0:end  tag-fiza:0.2:4
gfx  09-tawaran   gfx-tawaran.mp4    vo-tawaran.mp3  0.00  8.20 8.8

ffmpeg -v error -y -i "$OUTRO" -vf "scale=1080:1080,setsar=1,fps=30" -af "aresample=48000" "${VENC[@]}" "${AENC[@]}" "$B/10-outro.mp4"
echo "  10-outro"

ls "$B"/[01][0-9]*.mp4 | sed "s/.*/file '&'/" > "$B/list.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$B/list.txt" -c copy -movflags +faststart "$OUT"
echo "wrote $OUT ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")s)"
