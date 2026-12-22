#!/usr/bin/env bash
# MOFU Siri 2 #10 — Kesihatan metabolik secara menyeluruh  (9:16, 1080x1920)
# Flow (skrip): 1 Hook hasil: Intan 160 -> 120 -> 2 Problem aware (VO) -> 3 Mekanisme: insulin, rintangan insulin,
#   gangguan metabolik (VO) -> 4 Testimoni masalah: Khairulzamani, Anita -> 5 Solusi: Metabolic Reset (VO) + Fiza +
#   Dr Wawi -> 6 Nilai: kandungan, kilang bersijil, SGS, jarak ubat (VO) + Intan (kesan sampingan, jawapan sendiri)
#   -> 8 Testimoni hasil: Intan, Azrin, Anita -> 9 CTA (VO) -> Outro
# Music: "Epic Inspiration" under the results (hook, then from the solution onwards),
#        "The Long Dark" under the problem part (problem, mechanism, problem testimonials), crossfaded at each turn.
#
# Usage: SRC=/path/to/footage OUTRO=/path/to/outro.mp4 ./build.sh [out.mp4]   (without OUTRO the video ends on the CTA)
#   SRC must hold: intan.mp4 (Intan UGC) intan-iv.mp4 kz-iv.mp4 anita-iv.mp4 azrin.mp4 (Azrin UGC) fiza6.mp4 wawi2.mp4
#                  vo-problem.mp3 vo-mekanisme.mp3 vo-solusi.mp3 vo-nilai.mp3 vo-cta.mp3 (ElevenLabs "Syalala", eleven_v4)
#                  music-epic.mp3 (Epic Inspiration, AShamaluevMusic) music-dark.mp3 (The Long Dark, Scott Buckley, CC-BY)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
: "${SRC:?set SRC to the footage folder}"
OUT="${1:-$HERE/mr26-mofu-s2-10-metabolik-menyeluruh-9x16.mp4}"
B="${BUILD:-$HERE/build}"; mkdir -p "$B"
MUSIC_GFX_DB="${MUSIC_GFX_DB:--19}"     # music level under the voiceover graphics
MUSIC_CLIP_DB="${MUSIC_CLIP_DB:--27}"   # music level under the footage (speech carries its own sound)
EPIC_HOOK_AT="${EPIC_HOOK_AT:-100}"     # where in the Epic track the hook's music starts (its full-energy part)
# VCRF: x264 quality for the cut segments (23 keeps this 4-minute video under GitHub's 100 MB file limit)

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
rm -f "$B"/[01][0-9]-*.mp4
# 1 Hook: hasil
clip 01-intan    intan.mp4        0.00   3.20     hk-in:0.15:end=
clip 02-intan    intan.mp4        9.20  13.72     hk-in:=0:end  hk-in2:0.3:end
# 2 Problem aware, 3 Mekanisme
gfx  03-problem   gfx-problem.mp4   vo-problem.mp3   "$(tot vo-problem.mp3)"
gfx  04-mekanisme gfx-mekanisme.mp4 vo-mekanisme.mp3 "$(tot vo-mekanisme.mp3)"
# 4 Testimoni: bagaimana masalah mengganggu hidup
clip 05-kz       kz-iv.mp4       38.68  49.54     tag-kz:0.15:end=  pb-kz1:2.2:end  pb-kz2:4.9:end
clip 06-kz       kz-iv.mp4       52.62  61.66/0.12    tag-kz:=0:end  pb-kz3:3.2:end
clip 07-anita    anita-iv.mp4    12.72  21.20     tag-anita:0.15:end  pb-an1:1.8:end  pb-an2:5.0:end
# 5 Solusi
gfx  08-solusi    gfx-solusi.mp4    vo-solusi.mp3    "$(tot vo-solusi.mp3)"
clip 09-fiza     fiza6.mp4       35.45  48.70     tag-fiza:0.2:end  tag-fiza-n:5.9:end
clip 10-wawi     wawi2.mp4       11.00  22.18     logo:0:end  pu-bio:0.15:end  pu-insulin:1.6:end  pu-tenaga:8.4:end
# 6 Nilai
gfx  11-nilai     gfx-nilai.mp4     vo-nilai.mp3     "$(tot vo-nilai.mp3)"
clip 12-intan    intan.mp4       14.45  23.00     ks-in1:=0:end  ks-in2:7.1:end
# 8 Testimoni: hasil
clip 13-intan    intan-iv.mp4   141.44 148.94/0.10    tag-intan:0.15:end  pr-intan:3.3:end
clip 14-azrin    azrin.mp4       17.00  25.70     tag-azrin:0.2:end=  st-azrin:2.2:end=
clip 15-azrin    azrin.mp4       60.45  74.16     tag-azrin:=0:end  st-azrin:=0:end  gy-azrin:0.3:end
clip 16-anita    anita-iv.mp4   129.30 133.20     tag-anita:0.15:end=  st-anita:0.2:end
clip 17-anita    anita-iv.mp4   167.50 178.16     tag-anita:=0:end  sn-anita:4.0:end
# 9 CTA
gfx  18-cta       gfx-cta.mp4       vo-cta.mp3       "$(tot vo-cta.mp3)"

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
    if n.startswith('03-'): marks['dark'] = t
    if n.startswith('08-'): marks['epic'] = t
    kind = n.split('-', 1)[1]
    db = g if kind in ('problem', 'mekanisme', 'solusi', 'nilai', 'cta') else c
    parts.append((t, t + d, db)); t += d
expr = '0'
for a, z, db in reversed(parts):
    expr = f"if(between(t,{a:.3f},{z:.3f}),{10 ** (db / 20):.4f},{expr})"
print(f"{t:.3f}|{marks['dark']:.3f}|{marks['epic']:.3f}|{expr}")
EOF
)
IFS='|' read -r BODY T1 T2 EXPR <<<"$TL"
X=0.75   # half of the crossfade at each turn
read -r A_LEN D_ST D_LEN E_ST E_LEN < <(python3 -c "b,t1,t2,x=$BODY,$T1,$T2,$X; print(round(t1+x,3), round(t1-x,3), round(t2-t1+2*x,3), round(t2-x,3), round(b-t2+x,3))")
part() {  # part INLABEL OFFSET LEN START FADEIN FADEOUT OUTLABEL
  local ms; ms=$(python3 -c "print(int(round($4*1000)))")
  echo "[$1]aresample=48000,atrim=start=$2:duration=$3,asetpts=PTS-STARTPTS,afade=t=in:d=$5,afade=t=out:st=$(python3 -c "print(round($3-$6,3))"):d=$6,adelay=${ms}|${ms},apad,atrim=0:${BODY},volume='${EXPR}':eval=frame[$7]"
}
FC="$(part e1 "$EPIC_HOOK_AT" "$A_LEN" 0 1.0 1.5 ea);$(part 2:a 0 "$D_LEN" "$D_ST" 1.5 1.5 dk);$(part e2 0 "$E_LEN" "$E_ST" 1.5 2.0 eb)"
ffmpeg -v error -y -i "$B/body.mp4" -i "$SRC/music-epic.mp3" -i "$SRC/music-dark.mp3" -filter_complex \
  "[1:a]asplit=2[e1][e2];${FC};[ea][dk][eb]amix=inputs=3:duration=first:normalize=0[m];[0:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]" \
  -map 0:v -map "[a]" -c:v copy "${AENC[@]}" "$B/body-music.mp4"
echo "  music  epic 0-${A_LEN}s, long dark ${D_ST}-$(python3 -c "print(round($D_ST+$D_LEN,2))")s, epic ${E_ST}-${BODY}s"

if [ -z "${OUTRO:-}" ]; then
  ffmpeg -v error -y -i "$B/body-music.mp4" -c copy -movflags +faststart "$OUT"
else
  ffmpeg -v error -y -i "$OUTRO" -vf "scale=1080:1080,setsar=1,split=3[m][t][u];[t]crop=1080:4:0:0,scale=1080:420[top];[u]crop=1080:4:0:1076,scale=1080:420[bot];[top][m][bot]vstack=3,fps=30" \
    -af "aresample=48000" "${VENC[@]}" "${AENC[@]}" "$B/outro.mp4"
  printf "file '%s'\nfile '%s'\n" "$B/body-music.mp4" "$B/outro.mp4" > "$B/list.txt"
  ffmpeg -v error -y -f concat -safe 0 -i "$B/list.txt" -c copy -movflags +faststart "$OUT"
fi
echo "wrote $OUT ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")s)"
