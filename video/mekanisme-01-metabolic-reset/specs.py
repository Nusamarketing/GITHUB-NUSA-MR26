#!/usr/bin/env python3
"""Mekanisme #1: "Bagaimana MR-26 membantu" (Metabolic Reset), 9:16, two versions:
  1 = dengan klip Dr Wawi (insulin = kunci pintu sel) sebelum CTA, 2 = tanpa klip Dr Wawi.

Writes specs.js (read by graphics.html, mech.js, render.js and build.py).
Usage: python3 specs.py [SRC]   SRC = footage folder (vo-mek-problem.mp3, vo-mek-solution.mp3, vo-cta.mp3 set the lengths).

The voiceover reads the client's script word for word (ElevenLabs "Syalala", eleven_v4), in two parts:
PROBLEM (apa berlaku dalam badan) under The Long Dark, SOLUTION (konsep Metabolic Reset) under Epic Inspiration.
The animation (mech.js) is keyed to word times from ElevenLabs (words/*.txt: word start end): each cue below names the word
that starts a beat, with its occurrence number when the word repeats.
"""
import json, os, subprocess, sys

SRC = sys.argv[1] if len(sys.argv) > 1 else None
HERE = os.path.dirname(os.path.abspath(__file__))


def words(name):
    out = []
    for line in open(os.path.join(HERE, 'words', name + '.txt'), encoding='utf-8'):
        w, a, b = line.split()
        out.append([w, float(a), float(b)])
    return out


def cues(ws, spec):   # spec: name -> word or (word, n): the start of the n-th word whose letters match
    norm = lambda s: ''.join(c for c in s.lower() if c.isalnum())
    out = {}
    for name, w in spec.items():
        w, n = (w, 1) if isinstance(w, str) else w
        hits = [x[1] for x in ws if norm(x[0]) == norm(w)]
        if len(hits) < n:
            sys.exit(f'cue {name}: "{w}" #{n} not in the voiceover')
        out[name] = hits[n - 1]
    return out


def vlen(f):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))


PW, SW = words('problem'), words('solution')
PROBLEM = dict(t='anim', part='problem', vo='vo-mek-problem.mp3', mood='dark', words=PW, cues=cues(PW, dict(
    food='Setiap', karbo='karbohidrat', gluc='glukosa', blood='saluran', panc='pankreas', ins='insulin', cell='sel',
    energy='tenaga', namun='Namun', resist='rintangan', sens='sensitif', isyarat='isyarat', bayang='Bayangkan',
    ketuk='mengetuk', sukar='sukar', akibat='Akibatnya', tinggal='tertinggal', panc2=('pankreas', 2), keras='keras',
    inilah='Inilah', kekal='kekal', manis='manis')))
SOLUTION = dict(t='anim', part='solution', vo='vo-mek-solution.mp3', mood='epic', words=SW, cues=cues(SW, dict(
    mr='MR-26', fungsi='sokongan', bahan='Antara', kur=('kurkumin', 2), radang='keradangan', isyarat='isyarat',
    peria='Manakala', sens='sensitiviti', ambil='pengambilan', apabila='Apabila', pintu='pintu', respons='respons',
    bolehkan='membolehkan', tenaga='tenaga', sama='Pada', panc='pankreas', inilah='Inilah', stabil='stabil',
    makan='pemakanan', gaya='gaya', rawat='rawatan')))
BRIDGE = dict(t='bridge', kick='APA KATA DOKTOR?', h='Insulin ialah <b>kunci</b> pintu sel', hs=88, mood='epic', dur=2.6)
WAWI = dict(t='clip', src='wawi3.mp4', a=161.60, b=174.30, skip=0, mood='epic', ov=[   # "...jumpa balik kunci dia, boleh buka pintu ni"
    dict(k='logo', s=0, e=None), dict(k='pill', txt='Insulin = <span>kunci</span> pintu sel', top=240, s=4.0, e=None),
    dict(k='pill', txt='Gula masuk → <span>tenaga</span>', top=322, s=7.4, e=None), dict(k='pill', txt='Badan <span>lebih aktif</span>', top=404, s=10.4, e=None)])
CTA = dict(t='cta', mood='epic')

V = {1: dict(slug='metabolic-reset-dengan-dr-wawi', seg=[PROBLEM, SOLUTION, BRIDGE, WAWI, CTA]),
     2: dict(slug='metabolic-reset-tanpa-dr-wawi', seg=[PROBLEM, SOLUTION, CTA])}

for v in V.values():
    for s in v['seg']:
        if s['t'] == 'anim':
            f = os.path.join(SRC, s['vo']) if SRC else None
            last = s['words'][-1][2]
            s['dur'] = round((vlen(f) if f and os.path.exists(f) else last) + (0.8 if s['part'] == 'problem' else 1.6), 2)
        if s['t'] == 'cta':
            f = os.path.join(SRC, 'vo-cta.mp3') if SRC else None
            s['dur'] = round(vlen(f) + 0.5, 2) if f and os.path.exists(f) else 7.35
with open(os.path.join(HERE, 'specs.js'), 'w') as f:
    f.write('window.SPECS = ' + json.dumps({str(k): v for k, v in V.items()}, ensure_ascii=False) + ';\n')
print('wrote specs.js:', len(V), 'versions')
