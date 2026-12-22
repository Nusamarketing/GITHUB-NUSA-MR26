#!/usr/bin/env bash
# MOFU Siri 2 #12 — Kompilasi pengguna, 5 video (9:16, 1080x1920)
# Flow (setiap video): Apa kata pengguna (kad teks) -> 3-4 klip testimoni -> komen pengguna sebenar
#   (WhatsApp / Shopee / TikTok / Facebook) -> Apa kata doktor -> Dr Wawi: bagaimana MR-26 membantu -> CTA (VO) -> Outro
#   1 Bacaan gula            Razin, Anita, Azrin                         Dr Wawi: 4 bahan, rintangan insulin, gula jadi tenaga
#   2 Darah tinggi & 3 ser.  Rashimah, Intan, Khairulzamani              Dr Wawi (FAQ): 4 bioaktif, metabolic reset, gula stabil
#   3 Lebih bertenaga        Anita, Noraini, Razin                       Dr Wawi: tanda metabolic reset, tenaga, segar, fokus
#   4 Tidur, tandas & kebas  Anita, Razin, Noraini                       Dr Wawi: vitamin C liposomal, antioksida, inflamasi
#   5 Ragu-ragu ke yakin     Khairulzamani, Razin, Azrin, Rashimah       Dr Wawi: gula masuk sel, "kunci" insulin, tenaga
#   Tiada klip testimoni atau tangkapan skrin yang diulang antara video.
# Music: "Epic Inspiration" under the users' results; video 5 opens on "The Long Dark" (Khairulzamani's worry about
#        diabetes in his family) and crossfades into Epic when the results start. Music is near speech level under the
#        silent cards and low under speech.
#
# Usage: SRC=/path/to/footage OUTRO=/path/to/outro.mp4 VID="1 2 3 4 5" ./build.sh   (without OUTRO a video ends on the CTA)
#   SRC must hold: razin-iv.mp4 anita-ugc.mp4 anita-iv.mp4 azrin.mp4 (Azrin UGC) azrin-iv.mp4 rashimah-iv.mp4 rashimah-ugc.mp4
#                  intan-iv.mp4 kz-iv.mp4 kz.mp4 (Khairulzamani UGC) noraini-ugc.mp4 noraini-iv.mp4 wawi2.mp4 wawi3.mp4 wawifaq.mp4
#                  vo-cta.mp3 (ElevenLabs "Syalala", eleven_v4)
#                  music-epic.mp3 (Epic Inspiration, AShamaluevMusic) music-dark.mp3 (The Long Dark, Scott Buckley, CC-BY)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
: "${SRC:?set SRC to the footage folder}"
ROOT="${BUILD:-$HERE/build}"; G="$ROOT/gfx"; mkdir -p "$G"
MUSIC_SIL_DB="${MUSIC_SIL_DB:--3}"      # music under the silent cards (hook, comments, bridge)
MUSIC_GFX_DB="${MUSIC_GFX_DB:--19}"     # music under the CTA voiceover
MUSIC_CLIP_DB="${MUSIC_CLIP_DB:--27}"   # music under the footage (speech carries its own sound)
EPIC_AT="${EPIC_AT:-60}"                # where in the Epic track the music starts (past its quiet intro)
DARK_GAIN_DB=6                          # The Long Dark is about 8 LU quieter than Epic

[ -n "${NO_RENDER:-}" ] || node "$HERE/render-graphics.js" "$G"

VENC=(-c:v libx264 -preset medium -crf "${VCRF:-23}" -pix_fmt yuv420p -r 30)
AENC=(-c:a aac -b:a 192k -ar 48000 -ac 2)
AF="loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000"

# clip NAME SRCFILE IN OUT[/SKIP] "overlay specs"  (spec = png:start:end, times relative to the clip;
#   a start of "=0" shows it from the first frame without a fade-in, an end of "end=" keeps it to the last frame
#   without a fade-out, "end" fades it out at the end of the clip)
#   SKIP = seconds of transition frames at the start, replaced by the first clean frame (audio kept)
clip() {
  local name=$1 src=$2 in=$3 out=${4%%/*} skip=0; [[ $4 == */* ]] && skip=${4##*/}; shift 4
  local dur; dur=$(python3 -c "print(round($out-$in,3))")
  local vpre=""; [ "$skip" != 0 ] && vpre="trim=start=${skip},setpts=PTS-STARTPTS,tpad=start_duration=${skip}:start_mode=clone,"
  local inputs=() fc="[0:v]${vpre}scale=1080:1920,setsar=1,fps=30[v0]" last="v0" i=1
  for spec in "$@"; do
    IFS=: read -r png st en <<<"$spec"
    local fout=1; [ "$en" = "end=" ] && fout=0; [[ $en == end* ]] && en=$dur
    local fin="fade=t=in:st=${st}:d=0.25:alpha=1,"; [[ $st == =* ]] && fin=""
    inputs+=(-loop 1 -t "$dur" -i "$G/ov-$png.png")
    fc+=";[$i:v]format=rgba,${fin}$( [ $fout = 1 ] && echo "fade=t=out:st=$(python3 -c "print(max(0,$en-0.25))"):d=0.25:alpha=1" || echo "null")[o$i]"
    fc+=";[$last][o$i]overlay=0:0:shortest=1[v$i]"; last="v$i"; i=$((i+1))
  done
  fc+=";[0:a]$AF,afade=t=in:d=0.03,afade=t=out:st=$(python3 -c "print($dur-0.04)"):d=0.04[a]"
  ffmpeg -v error -y -ss "$in" -t "$dur" -i "$SRC/$src" "${inputs[@]}" \
    -filter_complex "$fc" -map "[$last]" -map "[a]" "${VENC[@]}" "${AENC[@]}" "$B/$name.mp4"
  echo "  $name  ${dur}s"
}
# gfx NAME GFXMP4 VOICEOVER|- TOTAL : animated graphic (TOTAL s) over its voiceover ("-" = silent), padded with silence
gfx() {
  local name=$1 g=$2 src=$3 total=$4
  local ain=(-i "$SRC/$src") af="[1:a]$AF,afade=t=in:d=0.03,apad=whole_dur=${total}[a]"
  if [ "$src" = "-" ]; then ain=(-f lavfi -i anullsrc=r=48000:cl=stereo); af="[1:a]atrim=0:${total}[a]"; fi
  ffmpeg -v error -y -i "$G/$g" "${ain[@]}" \
    -filter_complex "[0:v]setsar=1,fps=30,tpad=stop_mode=clone:stop_duration=2[v];$af" \
    -map "[v]" -map "[a]" -t "$total" "${VENC[@]}" "${AENC[@]}" "$B/$name.mp4"
  echo "  $name  ${total}s"
}
vlen() { ffprobe -v error -show_entries format=duration -of csv=p=0 "$1"; }
tot() { python3 -c "print(round($(vlen "$SRC/$1")+0.5,2))"; }
KOMEN=13.5; HOOK=3.9; BRIDGE=2.3

segments() {
  case $1 in
  1)  # Bacaan gula
    gfx  01-hook    gfx-hook1.mp4  -  $HOOK
    clip 02-razin   razin-iv.mp4   259.20 272.00   tag-razin:0.15:end  st-razin:5.3:end  ch-razin-turun:9.9:end
    clip 03-anita   anita-ugc.mp4   47.44  58.10   tag-anita:0.15:end  ch-anita-10:1.4:7.0  st-anita:7.3:end
    clip 04-azrin   azrin.mp4       17.00  25.70   tag-azrin:0.2:end  st-azrin:2.2:end
    gfx  05-komen   gfx-komen1.mp4 -  $KOMEN
    gfx  06-bridge  gfx-bridge.mp4 -  $BRIDGE
    clip 07-wawi    wawi2.mp4        0.00  22.10   logo:=0:end  w1a:1.7:end  w1b:12.3:end  w1c:18.4:end
    gfx  08-cta     gfx-cta.mp4    vo-cta.mp3 "$(tot vo-cta.mp3)" ;;
  2)  # Darah tinggi & 3 serangkai
    gfx  01-hook    gfx-hook2.mp4  -  $HOOK
    clip 02-rashimah rashimah-iv.mp4 172.98 185.20/0.12   tag-rashimah:0.15:end  ch-rash-dt:2.3:end  ch-rash-gula:5.1:end
    clip 03-intan   intan-iv.mp4   141.44 148.94/0.10   tag-intan:0.15:end  pr-intan:3.3:end
    clip 04-kz      kz-iv.mp4      150.42 157.05   kz-dose:0.3:end
    gfx  05-komen   gfx-komen2.mp4 -  $KOMEN
    gfx  06-bridge  gfx-bridge.mp4 -  $BRIDGE
    clip 07-wawi    wawifaq.mp4     29.98  50.90/0.45   f1:1.4:14.0  f2:5.6:14.0  f3:14.2:end  f4:19.5:end
    gfx  08-cta     gfx-cta.mp4    vo-cta.mp3 "$(tot vo-cta.mp3)" ;;
  3)  # Lebih bertenaga
    gfx  01-hook    gfx-hook3.mp4  -  $HOOK
    clip 02-anita   anita-iv.mp4   167.50 178.16   tag-anita:0.15:end  sn-anita:4.0:end
    clip 03-noraini noraini-ugc.mp4 56.92  69.95   tag-noraini:0.15:end  ch-nor-mengah:9.4:end
    clip 04-razin   razin-iv.mp4   201.38 216.62   tag-razin:0.15:end  ch-razin-ringan:2.9:end  ch-razin-jarak:8.7:end
    gfx  05-komen   gfx-komen3.mp4 -  $KOMEN
    gfx  06-bridge  gfx-bridge.mp4 -  $BRIDGE
    clip 07-wawi    wawi3.mp4        5.34  34.60   logo:=0:end  t1:6.0:end  t2:12.7:end  t3:19.7:end  t4:25.4:end
    gfx  08-cta     gfx-cta.mp4    vo-cta.mp3 "$(tot vo-cta.mp3)" ;;
  4)  # Tidur, tandas malam & kebas
    gfx  01-hook    gfx-hook4.mp4  -  $HOOK
    clip 02-anita   anita-ugc.mp4   71.22  85.45   tag-anita:0.15:end  ch-anita-jaga:2.6:7.5  ch-anita-kebas:4.9:7.5  ch-anita-tidur:10.3:end  ch-anita-toilet:12.9:end
    clip 03-razin   razin-iv.mp4   277.68 296.30   tag-razin:0.15:end  ch-razin-kebas:1.8:end  ch-razin-malam:14.7:end
    clip 04-noraini noraini-iv.mp4 190.08 197.02   tag-noraini:0.15:end  ch-nor-kebas:0.6:end
    gfx  05-komen   gfx-komen4.mp4 -  $KOMEN
    gfx  06-bridge  gfx-bridge.mp4 -  $BRIDGE
    clip 07-wawi    wawi2.mp4      176.24 194.15   logo:=0:end  a1:1.5:end  a2:8.2:end  a3:11.0:end
    gfx  08-cta     gfx-cta.mp4    vo-cta.mp3 "$(tot vo-cta.mp3)" ;;
  5)  # Dari ragu-ragu ke yakin
    gfx  01-hook    gfx-hook5.mp4  -  $HOOK
    clip 02-kz      kz.mp4           9.30  24.70
    clip 03-razin   razin-iv.mp4   248.54 259.10   tag-razin:0.15:end  ch-razin-sijil:4.7:end
    clip 04-azrin   azrin-iv.mp4   131.40 138.02   tag-azrin:0.15:end  ch-azrin-botani:2.9:end
    clip 05-rashimah rashimah-ugc.mp4 104.06 118.65/0.12   tag-rashimah:0.15:end  ch-rash-border:5.3:end  ch-rash-doktor:11.4:end
    gfx  06-komen   gfx-komen5.mp4 -  $KOMEN
    gfx  07-bridge  gfx-bridge.mp4 -  $BRIDGE
    clip 08-wawi    wawi3.mp4      118.50 130.40   logo:=0:end  k1:0.3:end  k2:7.6:end  k3:9.2:end
    clip 09-wawi    wawi3.mp4      161.60 174.30   logo:=0:end  k4:4.0:end  k5:10.4:end
    gfx  10-cta     gfx-cta.mp4    vo-cta.mp3 "$(tot vo-cta.mp3)" ;;
  esac
}
NAMES=([1]=bacaan-gula [2]=darah-tinggi-3-serangkai [3]=lebih-bertenaga [4]=tidur-tandas-kebas [5]=ragu-ke-yakin)
DARK_UNTIL=([5]=03-)   # videos that open on The Long Dark, and the segment where Epic takes over

if [ -n "${OUTRO:-}" ]; then
  ffmpeg -v error -y -i "$OUTRO" -vf "scale=1080:1080,setsar=1,split=3[m][t][u];[t]crop=1080:4:0:0,scale=1080:420[top];[u]crop=1080:4:0:1076,scale=1080:420[bot];[top][m][bot]vstack=3,fps=30" \
    -af "aresample=48000" "${VENC[@]}" "${AENC[@]}" "$ROOT/outro.mp4"
fi

for v in ${VID:-1 2 3 4 5}; do
  B="$ROOT/v$v"; mkdir -p "$B"; rm -f "$B"/[01][0-9]-*.mp4
  OUT="$HERE/mr26-mofu-s2-12-kompilasi-pengguna-$v-${NAMES[$v]}-9x16.mp4"
  echo "video $v (${NAMES[$v]})"
  segments "$v"
  ls "$B"/[01][0-9]-*.mp4 | sed "s/.*/file '&'/" > "$B/list-body.txt"
  ffmpeg -v error -y -f concat -safe 0 -i "$B/list-body.txt" -c copy "$B/body.mp4"
  # music envelope: one level per segment, ramped over 0.35 s at each change (down before speech starts, up after it ends)
  TL=$(python3 - "$B" "$MUSIC_SIL_DB" "$MUSIC_GFX_DB" "$MUSIC_CLIP_DB" "${DARK_UNTIL[$v]:-}" <<'EOF'
import subprocess, sys, glob, os
b, sil, gfx, clip, dark = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
t, segs, mark = 0.0, [], 0.0
for f in sorted(glob.glob(os.path.join(b, '[01][0-9]-*.mp4'))):
    d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
    n = os.path.basename(f)[:-4]
    if dark and n.startswith(dark): mark = t
    kind = n.split('-', 1)[1]
    db = sil if kind in ('hook', 'komen', 'bridge') else gfx if kind == 'cta' else clip
    segs.append((t, t + d, 10 ** (db / 20))); t += d
R = .35
pts = [(0.0, segs[0][2])]
for (a0, z0, l0), (a1, z1, l1) in zip(segs, segs[1:]):
    if l1 == l0: continue
    r0, r1 = (z0 - R, z0) if l1 < l0 else (z0, z0 + R)
    pts += [(r0, l0), (r1, l1)]
pts.append((t, segs[-1][2]))
expr = f"{pts[-1][1]:.4f}"
for (ta, la), (tb, lb) in reversed(list(zip(pts, pts[1:]))):
    piece = f"{la:.4f}" if la == lb else f"({la:.4f}+({lb - la:.4f})*(t-{ta:.3f})/{tb - ta:.3f})"
    expr = f"if(lt(t,{tb:.3f}),{piece},{expr})"
print(f"{t:.3f}|{mark:.3f}|{expr}")
EOF
)
  IFS='|' read -r BODY T2 EXPR <<<"$TL"
  part() {  # part INLABEL OFFSET LEN START FADEIN FADEOUT GAIN_DB OUTLABEL
    local ms; ms=$(python3 -c "print(int(round($4*1000)))")
    echo "[$1]aresample=48000,atrim=start=$2:duration=$3,asetpts=PTS-STARTPTS,volume=${7}dB,afade=t=in:d=$5,afade=t=out:st=$(python3 -c "print(round($3-$6,3))"):d=$6,adelay=${ms}|${ms},apad,atrim=0:${BODY},volume='${EXPR}':eval=frame[$8]"
  }
  if [ -n "${DARK_UNTIL[$v]:-}" ]; then
    X=0.75   # half of the crossfade at the turn
    read -r D_LEN E_ST E_LEN < <(python3 -c "b,t2,x=$BODY,$T2,$X; print(round(t2+x,3), round(t2-x,3), round(b-t2+x+1,3))")
    FC="$(part 2:a 0 "$D_LEN" 0 1.0 1.5 $DARK_GAIN_DB dk);$(part 1:a "$EPIC_AT" "$E_LEN" "$E_ST" 1.5 2.0 0 eb);[dk][eb]amix=inputs=2:duration=first:normalize=0[m]"
    MSG="long dark 0-${D_LEN}s, epic ${E_ST}-${BODY}s"
  else
    FC="$(part 1:a "$EPIC_AT" "$(python3 -c "print($BODY+1)")" 0 1.0 2.0 0 m)"
    MSG="epic 0-${BODY}s"
  fi
  ffmpeg -v error -y -i "$B/body.mp4" -i "$SRC/music-epic.mp3" -i "$SRC/music-dark.mp3" -filter_complex \
    "${FC};[0:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]" \
    -map 0:v -map "[a]" -c:v copy "${AENC[@]}" "$B/body-music.mp4"
  echo "  music  $MSG"
  if [ -z "${OUTRO:-}" ]; then
    ffmpeg -v error -y -i "$B/body-music.mp4" -c copy -movflags +faststart "$OUT"
  else
    printf "file '%s'\nfile '%s'\n" "$B/body-music.mp4" "$ROOT/outro.mp4" > "$B/list.txt"
    ffmpeg -v error -y -f concat -safe 0 -i "$B/list.txt" -c copy -movflags +faststart "$OUT"
  fi
  echo "wrote $OUT ($(vlen "$OUT")s)"
done
