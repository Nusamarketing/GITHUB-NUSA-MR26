#!/usr/bin/env python3
"""Mekanisme #1: build the two Metabolic Reset videos (9:16, 1080x1920) from specs.js.

Usage: python3 build.py SRC [--vids 1,2] [--outro OUTRO.mp4] [--build DIR] [--no-render]
  SRC holds the footage and audio named in specs.py (fiza6.mp4, wawi1-3.mp4, wawifaq.mp4, w1.mp4, w10.mp4, kh-full.mp4,
  kh-body.mp4, razin-iv.mp4, anita-ugc.mp4, azrin.mp4, azrin-iv.mp4, rashimah-iv.mp4, rashimah-ugc.mp4, intan-iv.mp4,
  kz-iv.mp4), the voiceovers vo-mek-problem.mp3, vo-mek-solution.mp3 and vo-cta.mp3 (ElevenLabs "Syalala", eleven_v4), music-epic.mp3
  (Epic Inspiration, AShamaluevMusic) and music-dark.mp3 (The Long Dark, Scott Buckley, CC-BY).
Steps: specs.py (hook lengths from the voiceovers) -> render.js (slides + overlays) -> one mp4 per segment -> concat ->
music (The Long Dark under "dark" segments, Epic Inspiration under "epic", 1.5 s crossfade at each turn; level by segment:
silent cards near speech level, low under voiceover, lower under footage) -> loudness -14 LUFS -> outro.
"""
import argparse, glob, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('--vids'); ap.add_argument('--outro'); ap.add_argument('--build', default=os.path.join(HERE, 'build'))
ap.add_argument('--no-render', action='store_true'); ap.add_argument('--crf', default='24')
A = ap.parse_args()
SRC, ROOT = os.path.abspath(A.src), os.path.abspath(A.build)
G = os.path.join(ROOT, 'gfx')
SIL_DB, VO_DB, CLIP_DB = -3, -19, -27     # music under silent cards / under voiceover / under footage
EPIC_AT, DARK_GAIN_DB, XF, RAMP = 60, 6, 1.5, 0.35
VENC = ['-c:v', 'libx264', '-preset', 'medium', '-crf', A.crf, '-pix_fmt', 'yuv420p', '-r', '30']
AENC = ['-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2']
AF = 'loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000'


def sh(cmd):
    subprocess.run(cmd, check=True)


def vlen(f):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))


sh([sys.executable, os.path.join(HERE, 'specs.py'), SRC])
src = open(os.path.join(HERE, 'specs.js')).read()
SPECS = json.loads(src[src.index('{'):src.rindex('}') + 1])
vids = A.vids.split(',') if A.vids else list(SPECS)
if not A.no_render:
    sh(['node', os.path.join(HERE, 'render.js'), G, '--vids', ','.join(vids)])


def clip(out, v, i, s):
    dur = round(s['b'] - s['a'], 3)
    pre = f"trim=start={s['skip']},setpts=PTS-STARTPTS,tpad=start_duration={s['skip']}:start_mode=clone," if s['skip'] else ''
    ins, fc, last = [], [f'[0:v]{pre}scale=1080:1920,setsar=1,fps=30[v0]'], 'v0'
    for j, o in enumerate(s['ov']):
        st, en = o['s'], (o['e'] if o['e'] is not None else dur)
        fin = '' if st == 0 else f'fade=t=in:st={st}:d=0.25:alpha=1,'
        ins += ['-loop', '1', '-t', str(dur), '-i', os.path.join(G, f'v{v}-s{i}-o{j}.png')]
        k = j + 1
        fc.append(f'[{k}:v]format=rgba,{fin}fade=t=out:st={max(0, en - 0.25):.3f}:d=0.25:alpha=1[o{k}]')
        fc.append(f'[{last}][o{k}]overlay=0:0:shortest=1[v{k}]'); last = f'v{k}'
    fc.append(f'[0:a]{AF},afade=t=in:d=0.03,afade=t=out:st={dur - 0.04:.3f}:d=0.04[a]')
    sh(['ffmpeg', '-v', 'error', '-y', '-ss', str(s['a']), '-t', str(dur), '-i', os.path.join(SRC, s['src'])] + ins +
       ['-filter_complex', ';'.join(fc), '-map', f'[{last}]', '-map', '[a]'] + VENC + AENC + [out])


def gfx(out, v, i, s):
    total, vo = s['dur'], s.get('vo') or ('vo-cta.mp3' if s['t'] == 'cta' else None)
    if vo:
        ain, af = ['-i', os.path.join(SRC, vo)], f'[1:a]{AF},afade=t=in:d=0.03,apad=whole_dur={total}[a]'
    else:
        ain, af = ['-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo'], f'[1:a]atrim=0:{total}[a]'
    sh(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(G, f'v{v}-s{i}.mp4')] + ain +
       ['-filter_complex', f'[0:v]setsar=1,fps=30,tpad=stop_mode=clone:stop_duration=2[v];{af}', '-map', '[v]', '-map', '[a]',
        '-t', str(total)] + VENC + AENC + [out])


def level(s):
    if s['t'] == 'clip': return CLIP_DB
    if s.get('vo') or s['t'] == 'cta': return VO_DB
    return SIL_DB


def envelope(segs):   # [(start, end, gain)] -> ffmpeg volume expression, ramps of RAMP s (down before speech, up after it)
    pts = [(0.0, segs[0][2])]
    for (a0, z0, l0), (a1, z1, l1) in zip(segs, segs[1:]):
        if l1 == l0: continue
        r0, r1 = (z0 - RAMP, z0) if l1 < l0 else (z0, z0 + RAMP)
        pts += [(r0, l0), (r1, l1)]
    pts.append((segs[-1][1], segs[-1][2]))
    expr = f'{pts[-1][1]:.4f}'
    for (ta, la), (tb, lb) in reversed(list(zip(pts, pts[1:]))):
        piece = f'{la:.4f}' if la == lb or tb <= ta else f'({la:.4f}+({lb - la:.4f})*(t-{ta:.3f})/{tb - ta:.3f})'
        expr = f'if(lt(t,{tb:.3f}),{piece},{expr})'
    return expr


outro = os.path.join(ROOT, 'outro.mp4')
if A.outro and not os.path.exists(outro):
    sh(['ffmpeg', '-v', 'error', '-y', '-i', A.outro, '-vf', 'scale=1080:1080,setsar=1,split=3[m][t][u];[t]crop=1080:4:0:0,scale=1080:420[top];'
        '[u]crop=1080:4:0:1076,scale=1080:420[bot];[top][m][bot]vstack=3,fps=30', '-af', 'aresample=48000'] + VENC + AENC + [outro])

for v in vids:
    V = SPECS[v]
    B = os.path.join(ROOT, f'v{v}'); os.makedirs(B, exist_ok=True)
    for f in glob.glob(os.path.join(B, 'seg-*.mp4')): os.remove(f)
    out = os.path.join(HERE, f"mr26-mekanisme-01-{V['slug']}-9x16.mp4")
    print(f'video {v} ({V["slug"]})', flush=True)
    files, segs, t = [], [], 0.0
    for i, s in enumerate(V['seg']):
        f = os.path.join(B, f'seg-{i:02d}.mp4')
        (clip if s['t'] == 'clip' else gfx)(f, v, i, s)
        d = vlen(f); files.append(f)
        segs.append((t, t + d, 10 ** (level(s) / 20), s['mood'])); t += d
    body = t
    with open(os.path.join(B, 'list-body.txt'), 'w') as fh:
        fh.writelines(f"file '{f}'\n" for f in files)
    sh(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(B, 'list-body.txt'), '-c', 'copy', os.path.join(B, 'body.mp4')])
    # mood runs -> one music part each, overlapping XF s at each turn
    runs = []
    for a, z, _, m in segs:
        if runs and runs[-1][2] == m: runs[-1][1] = z
        else: runs.append([a, z, m])
    expr = envelope([(a, z, g) for a, z, g, _ in segs])
    ins, parts = ['-i', os.path.join(B, 'body.mp4')], []
    for k, (a, z, m) in enumerate(runs):   # input k+1 = this run's track; overlap XF s with the neighbouring runs
        st = max(0.0, a - XF / 2) if k else 0.0
        en = min(body, z + XF / 2) if k < len(runs) - 1 else body
        ln = round(en - st, 3)
        fi, fo = (XF if k else 1.0), (XF if k < len(runs) - 1 else 2.0)
        off, gain = (EPIC_AT + st, 0) if m == 'epic' else (st, DARK_GAIN_DB)
        ms = int(round(st * 1000))
        ins += ['-stream_loop', '-1', '-i', os.path.join(SRC, f'music-{m}.mp3')]
        parts.append(f'[{k + 1}:a]aresample=48000,atrim=start={off:.3f}:duration={ln},asetpts=PTS-STARTPTS,volume={gain}dB,afade=t=in:d={fi},'
                     f'afade=t=out:st={max(0, ln - fo):.3f}:d={fo},adelay={ms}|{ms},apad,atrim=0:{body:.3f}[m{k}]')
    mix = ''.join(f'[m{k}]' for k in range(len(runs)))
    fc = ';'.join(parts) + f";{mix}amix=inputs={len(runs)}:duration=first:normalize=0,volume='{expr}':eval=frame[m];" \
         f'[0:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]'
    bm = os.path.join(B, 'body-music.mp4')
    sh(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-c:v', 'copy'] + AENC + [bm])
    print('  music', ', '.join(f'{m} {a:.1f}-{z:.1f}s' for a, z, m in runs), flush=True)
    if A.outro:
        with open(os.path.join(B, 'list.txt'), 'w') as fh:
            fh.write(f"file '{bm}'\nfile '{outro}'\n")
        sh(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(B, 'list.txt'), '-c', 'copy', '-movflags', '+faststart', out])
    else:
        sh(['ffmpeg', '-v', 'error', '-y', '-i', bm, '-c', 'copy', '-movflags', '+faststart', out])
    print(f'wrote {os.path.basename(out)} ({vlen(out):.2f}s)', flush=True)
