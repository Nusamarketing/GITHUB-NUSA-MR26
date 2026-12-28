#!/usr/bin/env python3
"""TOFU #1: "Bahaya diabetes" (9:16). Writes specs.js (read by graphics.html, render.js and build.py).
Usage: python3 specs.py [SRC]   SRC = footage folder; vo-tofu01.mp3 there sets the hook length.

Flow (brief): hook (VO Syalala over newspaper clippings) -> what the papers report -> perkenalkan MR-26 ->
bagaimana MR-26 membantu (Dr Wawi) -> testimoni -> CTA -> outro.
Each clipping slide states only what that article reports, with the paper's name. MR-26 is never said to prevent
or treat the complications in the clippings: its part speaks of insulin resistance and sugar use only.
Music: The Long Dark under the hook, the clippings and the "punca" card; Epic Inspiration from "Kenali MR-26" on.
"""
import json, os, subprocess, sys

SRC = sys.argv[1] if len(sys.argv) > 1 else None
HERE = os.path.dirname(os.path.abspath(__file__))


def words(html):
    import re
    return len(re.sub(r'<[^>]+>', ' ', html).split())


def news(img, fact, frm, kick=None, rot=-1.5, hmax=760):
    return dict(t='news', img=img, fact=fact, from_=frm, kick=kick, rot=rot, hmax=hmax, mood='dark',
                dur=round(2.4 + words(fact) / 3.0, 2))


def clip(src, a, b, *ov, skip=0, mood='epic'):
    return dict(t='clip', src=src, a=a, b=b, skip=skip, ov=list(ov), mood=mood)


def logo():
    return dict(k='logo', s=0, e=None)


def tag(a, n=None, r=None, s=0.15, e=None, top=240):
    return dict(k='tag', a=a, n=n, r=r, s=s, e=e, top=top)


def pill(txt, top, s, e=None):
    return dict(k='pill', txt=txt, top=top, s=s, e=e)


def chip(txt, top, s, e=None, info=False, i=None):
    return dict(k='chip', txt=txt, top=top, s=s, e=e, info=info, i=i)


u = lambda n, r=None: tag('PENGALAMAN PENGGUNA', n, r)
V = {1: dict(slug='bahaya-diabetes', seg=[
    dict(t='hook', kick='BAHAYA DIABETES', h='Kencing manis bukan sekadar <b>gula tinggi</b>', hs=96, vo='vo-tofu01.mp3', mood='dark',
         news=[['metro-ginjal.jpg', -150, 700, -5, 620], ['utusan-haji.jpg', 140, 820, 4, 620], ['utusan-3-6-juta.jpg', -20, 1000, -1.5, 540]]),
    news('utusan-3-6-juta.jpg', '<b>3.6 juta</b> rakyat Malaysia hidap diabetes. <b>Separuh</b> belum tahu.', 'UTUSAN MALAYSIA'),
    news('metro-ginjal.jpg', '<b>52%</b> pesakit dialisis buah pinggang menghidap <b>kencing manis</b>', 'HARIAN METRO · DATA 2022', rot=1.5),
    news('bh-potong-anggota.jpg', '<b>1 daripada 5</b> orang dewasa di Malaysia sakit kencing manis', 'BERITA HARIAN', hmax=720),
    news('metro-mati-pucuk.jpg', 'Diabetes juga menjejaskan <b>kesihatan seksual</b> lelaki', 'HARIAN METRO', rot=1.5, hmax=720),
    news('utusan-haji.jpg', 'Kencing manis tak terkawal: antara sebab bakal jemaah <b>gagal saringan haji</b>', 'UTUSAN MALAYSIA · 12 MEI 2022'),
    dict(t='say', kick='PUNCANYA', h='Gula darah yang <b>tak terkawal</b> bertahun-tahun', sub='Jaga gula lebih awal, sebelum komplikasi', mood='dark', dur=4.6),
    dict(t='ing4', kick='KENALI MR-26', h='4 bahan botani, <b>satu formulasi</b>',
         items=[['maxicuma', 'Sensitiviti insulin'], ['bittermelon', 'Penggunaan gula oleh sel'], ['gingeren', 'Radang kronik'], ['vitc', 'Antioksidan & salur darah']],
         step=1.5, mood='epic', dur=10.5),
    dict(t='bridge', h='Bagaimana MR-26 <b>membantu?</b>', kick=None, mood='epic', dur=2.4),
    clip('wawi2.mp4', 0.00, 22.10, logo(), pill('4 bioaktif dalam <span>MR-26</span>', 240, 1.7),
         pill('Bantu <span>rintangan insulin</span>', 322, 12.3), pill('Gula masuk sel → <span>tenaga</span>', 404, 18.4)),
    clip('azrin.mp4', 17.00, 25.70, u('Azrin, <span>51 tahun</span>', 'Kencing manis'), chip('Bacaan gula 7.8 → 5.5', 1120, 2.2)),
    clip('anita-ugc.mp4', 47.44, 58.10, u('Anita, <span>Kajang</span>', 'Kencing manis'), chip('10 botol · bacaan gula 6', 1050, 7.3)),
    clip('razin-iv.mp4', 259.20, 272.00, u('Razin', 'Kencing manis'), chip('Bacaan gula terus menurun', 1070, 9.9)),
    dict(t='cta', mood='epic'),
])}


def vlen(f):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))


for v in V.values():
    for s in v['seg']:
        if 'from_' in s: s['from'] = s.pop('from_')
        if s['t'] == 'news':   # display size: fit 940 x hmax (clippings are small scans, so they are scaled up)
            w, h = map(int, subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height', '-of', 'csv=p=0',
                                                      os.path.join(HERE, 'assets', 'news', s['img'])], text=True).split(','))
            k = min(940 / w, s['hmax'] / h); s['iw'], s['ih'] = round(w * k), round(h * k)
        if s['t'] == 'hook':
            vo = os.path.join(SRC, s['vo']) if SRC else None
            s['dur'] = round(max(4.2, vlen(vo) + 0.9) if vo and os.path.exists(vo) else 6.9, 2)
        if s['t'] == 'cta':
            vo = os.path.join(SRC, 'vo-cta.mp3') if SRC else None
            s['dur'] = round(vlen(vo) + 0.5, 2) if vo and os.path.exists(vo) else 7.35
with open(os.path.join(HERE, 'specs.js'), 'w') as f:
    f.write('window.SPECS = ' + json.dumps({str(k): v for k, v in V.items()}, ensure_ascii=False, indent=1) + ';\n')
print('wrote specs.js:', len(V), 'video')
