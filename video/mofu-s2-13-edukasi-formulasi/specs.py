#!/usr/bin/env python3
"""MOFU Siri 2 #13: 26 video edukasi bahan & formulasi MR-26 (9:16).

Writes specs.js (read by graphics.html, render.js and build.py).
Usage: python3 specs.py [SRC]   SRC = footage folder; the hook voiceovers vo-hNN.mp3 there set the hook lengths.

Every video follows the Solution Aware flow of the brief: hook (soalan, VO Syalala) -> penerangan (kad teks / Fiza /
Dr Wawi) -> perbezaan formulasi -> bukti (kajian bahan yang boleh disemak atau pengalaman pengguna sebenar) -> CTA -> outro.
Study cards cite published research on the ingredient itself, never on the finished MR-26 product, and say so.
"""
import json, os, re, subprocess, sys

SRC = sys.argv[1] if len(sys.argv) > 1 else None
HERE = os.path.dirname(os.path.abspath(__file__))
NOTE = 'Kajian ke atas bahan ini, bukan ke atas produk siap MR-26'
PEMBEKAL_M = 'Sumber: Ennature Biopharma, pembekal Maxicuma®'
PEMBEKAL_G = 'Sumber: Ennature Biopharma, pembekal Gingeren™ (maklumat pembekal)'


def words(html):
    return len(re.sub(r'<[^>]+>', ' ', html).split())


# ---------- slides ----------
def hook(kick, h, vo, img=None, imgs=None, sub=None, hs=None, mood='epic'):
    return dict(t='hook', kick=kick, h=h, vo_text=vo, img=img, imgs=imgs, sub=sub, hs=hs, mood=mood)


def text(kick, h, pts, src=None, img=None, mark=None, hs=None, mood='epic', top=None):
    step = 1.0 + max(words(p) for p in pts) / 3.4
    return dict(t='text', kick=kick, h=h, pts=pts, src=src, img=img, mark=mark, hs=hs, mood=mood, top=top,
                step=round(step, 2), dur=round(1.2 + step * len(pts) + 1.3, 2))


def study(h, lab, d, r, src, note=NOTE, img=None, kick=None, hs=None, mood='epic'):
    dur = 2.0 + (words(d) + words(r) + words(src)) / 3.2 + 1.5
    return dict(t='study', kick=kick, h=h, lab=lab, d=d, r=r, src=src, note=note, img=img, hs=hs, mood=mood, dur=round(max(dur, 8), 2))


def vs(kick, h, lt, li, rt, ri, note=None, hs=None, mood='epic'):
    step = 1.0 + sum(words(x) for x in li) / 3.6
    dur = 1.0 + step + sum(words(x) for x in ri) / 3.6 + 2.0 + (words(note) / 3.5 if note else 0)
    return dict(t='vs', kick=kick, h=h, lt=lt, li=li, rt=rt, ri=ri, note=note, hs=hs, mood=mood, step=round(step, 2), dur=round(dur, 2))


ROLES = {'maxicuma': 'Sensitiviti insulin', 'bittermelon': 'Penggunaan gula oleh sel', 'gingeren': 'Radang kronik',
         'vitc': 'Antioksidan & salur darah'}


def ing4(kick, h, mood='epic'):
    items = [[k, ROLES[k]] for k in ('maxicuma', 'bittermelon', 'gingeren', 'vitc')]
    return dict(t='ing4', kick=kick, h=h, items=items, step=1.5, mood=mood, dur=10.5)


def bridge(h='Bagaimana MR-26 <b>membantu?</b>', kick=None):
    return dict(t='bridge', h=h, kick=kick, mood='epic', dur=2.4)


CTA = dict(t='cta', mood='epic')


def clip(src, a, b, *ov, skip=0, mood='epic'):
    return dict(t='clip', src=src, a=a, b=b, skip=skip, ov=list(ov), mood=mood)


# ---------- overlays on clips: (start, end) relative to the clip; end None = to the last frame ----------
def logo():
    return dict(k='logo', s=0, e=None, fin=False)


def tag(a, n=None, r=None, s=0.15, e=None, top=240):
    return dict(k='tag', a=a, n=n, r=r, s=s, e=e, top=top)


def pill(txt, top, s, e=None):
    return dict(k='pill', txt=txt, top=top, s=s, e=e)


def chip(txt, top, s, e=None, info=False, i=None):
    return dict(k='chip', txt=txt, top=top, s=s, e=e, info=info, i=i)


def cap(txt, s, e, top=1380):
    return dict(k='cap', txt=txt, s=s, e=e, top=top)


# Captions for Dr. Khairul's August interview (no burned captions in the source). Text checked against Whisper medium and
# corrected by hand; times are relative to the clip start.
KC = {
    51.74: [(0, 1.75, 'Kulit kaki mula gatal'), (1.78, 4.82, 'Ada luka, sembuh tapi lambat'), (4.86, 7.1, 'Jadi saya dah suspect, gula ni')],
    86.50: [(0, 2.45, 'Nampak? Blood pressure masa tu 154'), (2.5, 3.4, 'Dengan 100')],
    98.28: [(0, 1.62, 'Glukosa naik, dah 10'), (1.66, 3.1, 'Masa puasa'), (3.16, 4.04, 'Nampak dah tinggi')],
    841.08: [(0, 2.1, 'Bangun malam dua kali'), (2.14, 4.2, 'Pukul dua bangun, pergi tandas'), (4.24, 5.45, 'Pukul empat bangun lagi'),
             (5.48, 6.6, 'Sampai bangun pagi'), (6.7, 10.85, 'Masa tu paling kritikal, memang terganggu'), (10.9, 12.45, 'Lepas tu nak minum lagi'),
             (12.5, 13.6, 'Pergi tandas, nak minum lagi'), (13.64, 17.3, 'Sebab dehidrasi, rasa dahaga'), (17.32, 18.3, 'Bila gula ni tinggi'),
             (18.36, 19.7, 'Rasa dahaga, rasa nak makan')],
    680.68: [(0, 1.4, 'Saya sebagai pensyarah'), (1.44, 2.65, 'Kalau saya sakit'), (2.7, 3.85, 'Selalu MC'), (3.88, 5.05, 'I might lose my job'),
             (5.1, 7.1, 'Itu belum kesan kepada masyarakat lagi'), (7.16, 8.1, 'Kita nak mendidik'), (10.56, 12.65, 'Not only for yourself, your family'),
             (12.7, 14.85, 'Sakit, nak hantar anak pun tak boleh'), (14.92, 16.1, 'You lost income'), (16.16, 17.8, 'Impact pada keluarga? Banyak impact')],
    706.20: [(0, 2.15, 'Bila saya tengok produk, saya kaji'), (2.2, 3.5, 'Saya kaji, tengok'), (6.08, 7.75, 'Apa kita jumpa, kita kaji dulu'),
             (9.28, 11.45, "I'm very positive tengok produk ni"), (11.48, 13.34, 'Sebab I tengok dia punya improvement')],
    599.66: [(0, 2.9, 'Kawan-kawan ramai recommend macam-macam produk'), (2.96, 4.85, "Tapi it's very costly sebenarnya"),
             (6.54, 9.45, 'Kalau boleh nak cari solution yang betul-betul genuine'), (9.48, 12.1, 'Banyak produk ni bukan tak bagus'),
             (12.12, 13.74, 'Tapi dia go for single')],
    542.74: [(0, 1.1, 'Saya suka produk ni'), (1.12, 2.6, 'Sebab dia asas botanika')],
}


def kcaps(a):
    return [cap(t, s, e) for s, e, t in KC[a]]


# ---------- reusable footage (edges checked against word timings) ----------
def W_INS():   # Dr Wawi whiteboard: 4 bioaktif, recover insulin resistance, gula masuk sel jadi tenaga
    return clip('wawi2.mp4', 0.00, 22.10, logo(), pill('4 bioaktif dalam <span>MR-26</span>', 240, 1.7),
                pill('Bantu <span>rintangan insulin</span>', 322, 12.3), pill('Gula masuk sel → <span>tenaga</span>', 404, 18.4))


def W_FAQ():   # Dr Wawi FAQ: 4 bioaktif, metabolic reset, insulin, gula stabil (burned logo + captions at the bottom)
    return clip('wawifaq.mp4', 29.98, 50.90, pill('4 bioaktif dalam <span>MR-26</span>', 1420, 1.4, 14.0),
                pill('Bantu <span>metabolic reset</span>', 1500, 5.6, 14.0), pill('Kurangkan <span>rintangan insulin</span>', 1420, 14.2),
                pill('Gula lebih <span>stabil</span>', 1500, 19.5), skip=0.45)


def W_AOX():   # Dr Wawi: liposomal vitamin C & antioksida, kurang tekanan oksidatif & radang
    return clip('wawi2.mp4', 176.24, 194.15, logo(), pill('Liposomal <span>vitamin C</span>', 240, 1.5),
                pill('Kurangkan <span>tekanan oksidatif</span>', 322, 8.2), pill('Kurangkan <span>radang</span>', 404, 11.0))


def W_KUNCI():  # Dr Wawi: pintu sel, mitochondria, "kunci" insulin
    return [clip('wawi3.mp4', 118.50, 130.40, logo(), pill('Gula masuk <span>ke dalam sel</span>', 240, 0.3),
                 pill('Mitokondria → <span>tenaga</span>', 322, 7.6)),
            clip('wawi3.mp4', 161.60, 174.30, logo(), pill('Insulin = <span>kunci</span> pintu sel', 240, 4.0),
                 pill('Badan <span>lebih aktif</span>', 322, 10.4))]


def W_TANDA():  # Dr Wawi: tanda metabolic reset
    return clip('wawi3.mp4', 5.34, 34.60, logo(), pill('Tanda <span>metabolic reset</span>', 240, 6.0),
                pill('Lebih <span>bertenaga</span>', 322, 12.7), pill('Lebih <span>segar</span>', 404, 19.7), pill('Lebih <span>fokus</span>', 486, 25.4))


def W_MR():    # Dr Wawi: bioaktif MR-26 bantu rintangan insulin, gula masuk sel jadi tenaga
    return clip('wawi2.mp4', 153.48, 172.60, logo(), pill('Bioaktif <span>MR-26</span>', 240, 0.5),
                pill('Bantu <span>rintangan insulin</span>', 322, 7.5), pill('Gula → <span>tenaga</span>', 404, 15.0))


def W_OX(mood='dark'):  # Dr Wawi: tekanan oksidatif -> radang kronik
    return clip('wawi2.mp4', 98.50, 110.34, logo(), pill('Tekanan <span>oksidatif</span>', 240, 4.2), pill('Radang <span>kronik</span>', 322, 6.5), mood=mood)


def F(name):   # Fiza (MR-26), lab coat; burned logo top right, captions about y 1150-1350
    return {
        'max': clip('fiza6.mp4', 48.94, 55.28, tag('BAHAN #1', 'Maxicuma<span>®</span>'), pill('Sokong <span>sensitiviti insulin</span>', 420, 2.0)),
        'gin': clip('fiza6.mp4', 60.20, 70.44, tag('BAHAN #2', 'Gingeren<span>™</span>'), pill('Fokus <span>radang kronik</span>', 420, 2.5)),
        'bm': clip('fiza6.mp4', 70.86, 78.42, tag('BAHAN #3', 'Peria <span>Katak</span>'), pill('Bantu <span>penyerapan gula</span>', 420, 2.5)),
        'lipo1': clip('fiza6.mp4', 78.44, 82.30, skip=0.05),   # opens on Fiza's own infographic titled Liposomal Vitamin C: no tag
        'lipo2': clip('fiza6.mp4', 87.58, 91.76, tag('BAHAN #4', 'Liposomal <span>Vitamin C</span>', s=0), pill('Lindungi <span>salur darah</span>', 420, 0.6)),
        '4': clip('fiza6.mp4', 41.36, 48.54, tag('TEKNOLOGI METABOLIC RESET™', '4 bahan <span>bekerja serentak</span>')),
    }[name]


def T(name):   # user testimonials (burned captions about y 1260-1560)
    u = lambda n, r=None: tag('PENGALAMAN PENGGUNA', n, r)
    KH = tag('PENGALAMAN PENGGUNA', 'Dr. Khairul, <span>58</span>', 'PhD · Pensyarah · bukan doktor perubatan')
    return {
        'razin_turun': clip('razin-iv.mp4', 259.20, 272.00, u('Razin', 'Kencing manis'), chip('Bacaan gula terus menurun', 1070, 9.9)),
        'razin_jarak': clip('razin-iv.mp4', 201.38, 216.62, u('Razin', 'Kencing manis'), chip('Badan rasa ringan', 1050, 2.9), chip('Jarak 2 jam dari ubat doktor', 1140, 8.7, info=True)),
        'razin_sijil': clip('razin-iv.mp4', 248.54, 259.10, u('Razin', 'Kencing manis'), chip('Semak sijil & kandungan dulu', 1070, 4.7)),
        'anita_6': clip('anita-ugc.mp4', 47.44, 58.10, u('Anita, <span>Kajang</span>', 'Kencing manis'), chip('10 botol · bacaan gula 6', 1050, 7.3)),
        'azrin_55': clip('azrin.mp4', 17.00, 25.70, u('Azrin, <span>51 tahun</span>', 'Kencing manis'), chip('Bacaan gula 7.8 → 5.5', 1120, 2.2)),
        'azrin_botani': clip('azrin-iv.mp4', 131.40, 138.02, u('Azrin, <span>51 tahun</span>', 'Kencing manis'), chip('Pilih kerana bahan botani', 1070, 2.9)),
        'rash_2bln': clip('rashimah-iv.mp4', 172.98, 185.20, u('Rashimah, <span>57</span>', 'Darah tinggi & kencing manis'),
                          chip('2 bulan · darah tinggi makin normal', 1050, 2.3), chip('Gula borderline · terus jaga makan', 1140, 5.1), skip=0.12),
        'rash_doktor': clip('rashimah-ugc.mp4', 104.06, 118.65, u('Rashimah, <span>57</span>', 'Darah tinggi & kencing manis'),
                            chip('Doktor: “semua dah okey”', 1140, 11.4), skip=0.12),
        'intan_4bln': clip('intan-iv.mp4', 141.44, 148.94, u('Intan, <span>darah tinggi</span>'), chip('Bulan ke-4 · 160 → 130 → 120', 860, 3.3), skip=0.10),
        'kz_dos': clip('kz-iv.mp4', 150.42, 157.05, tag('PENGALAMAN PENGGUNA', 'Khairulzamani, <span>56</span>', 'Darah tinggi'),
                       chip('2 kapsul pagi + 2 malam', 1060, 0.3)),
        'kh_kaji': clip('kh-full.mp4', 706.20, 719.54, KH, chip('Kaji produk dulu sebelum guna', 1060, 1.5), *kcaps(706.20)),
        'kh_single': clip('kh-full.mp4', 599.66, 613.40, KH, chip('Banyak produk “go for single”', 1060, 9.5), *kcaps(599.66)),
        'kh_botani': clip('kh-full.mp4', 542.74, 545.34, KH, chip('Suka kerana asas botani', 1060, 0.8), *kcaps(542.74)),
        'kh_lean': clip('kh-body.mp4', 63.44, 70.75, KH),   # the source cuts to stock footage of another man at 71.0 s: stop before it
        'kh_reset': clip('kh-body.mp4', 193.00, 208.02, KH, chip('Pemulihan ambil masa', 1060, 9.0)),
    }[name]


V = {}

V[1] = dict(slug='kenapa-maxicuma', seg=[
    hook('BAHAN UTAMA MR-26', 'Kenapa MR-26 pilih <b>Maxicuma®</b>?', 'Kenapa MR dua puluh enam memilih Maxicuma sebagai salah satu bahan utamanya?', img='maxicuma', sub='Bahan #1 daripada 4'),
    text('APA ITU MAXICUMA®?', 'Kurkumin daripada <b>kunyit</b>',
         ['Bahan aktif utama kunyit ialah <b>kurkumin</b>', 'Kurkumin biasa <b>sukar larut</b> & sukar diserap badan',
          'Maxicuma® ialah kurkumin <b>berpaten</b> yang larut dalam air'], src=PEMBEKAL_M, img='maxicuma'),
    F('max'),
    text('KENAPA MAXICUMA®?', 'Direka supaya <b>lebih mudah diserap</b>',
         ['Teknologi mikroenkapsulasi <b>liposomal</b> (LIMAN™)', 'Diseragamkan kepada <b>40% kurkuminoid</b>',
          'Melindungi kurkumin daripada <b>rosak dalam usus</b>'], mark=['ok'] * 3, src=PEMBEKAL_M),
    T('anita_6'),
    bridge(), W_INS(), CTA])

V[2] = dict(slug='kenapa-peria-katak', seg=[
    hook('BAHAN UTAMA MR-26', 'Apa rasional <b>Peria Katak</b> dalam MR-26?', 'Kenapa peria katak dipilih dalam formulasi MR dua puluh enam?', img='bittermelon', sub='Bahan #3 daripada 4'),
    text('PERIA KATAK', 'Bahan tradisional yang <b>dikaji saintis</b>',
         ['Nama saintifik: <b>Momordica charantia</b>', 'Mengandungi sebatian seperti <b>charantin</b> & <b>polipeptida-p</b>',
          'Dikaji kerana kaitannya dengan <b>metabolisme glukosa</b>'], img='bittermelon'),
    F('bm'),
    text('PERANANNYA DALAM MR-26', 'Kenapa dalam <b>formulasi</b>?',
         ['Fokus pada cara sel <b>menggunakan gula</b>', 'Bekerja bersama 3 bahan lain, <b>bukan bersendirian</b>',
          'Dalam kapsul: <b>tak perlu minum jus pahit</b>'], mark=['ok'] * 3),
    T('azrin_55'),
    bridge(), W_FAQ(), CTA])

V[3] = dict(slug='kenapa-liposomal-vitamin-c', seg=[
    hook('BAHAN UTAMA MR-26', 'Kenapa MR-26 guna <b>Liposomal</b> Vitamin C?', 'Kenapa MR dua puluh enam menggunakan liposomal vitamin C, bukan vitamin C biasa?', img='vitc', sub='Bahan #4 daripada 4'),
    text('VITAMIN C', 'Antioksidan yang <b>penting</b>',
         ['Vitamin C ialah <b>antioksidan</b> penting badan', 'Bantu badan melawan <b>tekanan oksidatif</b>',
          'Tekanan oksidatif berkait dengan <b>masalah metabolik</b>'], img='vitc'),
    W_OX(mood='epic'),
    text('APA ITU LIPOSOMAL?', 'Vitamin C dalam <b>“gelembung” lemak</b>',
         ['Liposom: lapisan <b>fosfolipid</b>, macam dinding sel', 'Melindungi vitamin C semasa <b>melalui usus</b>',
          'Dikaji kerana <b>penyerapan yang lebih baik</b>'], mark=['ok'] * 3),
    F('lipo1'), F('lipo2'),
    T('razin_turun'),
    CTA])

V[4] = dict(slug='peranan-gingeren', seg=[
    hook('BAHAN UTAMA MR-26', 'Apa peranan <b>Gingeren™</b> dalam MR-26?', 'Apa sebenarnya peranan Gingeren dalam formulasi MR dua puluh enam?', img='gingeren', sub='Bahan #2 daripada 4'),
    text('APA ITU GINGEREN™?', 'Halia dalam bentuk <b>pelepasan perlahan</b>',
         ['Dibuat daripada <b>halia</b> (Zingiber officinale)', 'Bahan aktif: <b>gingerol</b> & <b>shogaol</b>',
          'Granul <b>pelepasan berterusan</b>, sehingga 10 jam'], src=PEMBEKAL_G, img='gingeren'),
    F('gin'),
    text('KENAPA PELEPASAN PERLAHAN?', 'Halia biasa <b>cepat diproses</b> badan',
         ['Halia biasa diproses badan dengan <b>cepat</b>', 'Gingeren™ lepaskan bahan aktif <b>sedikit demi sedikit</b>',
          'Kurang <b>pedas</b>, lebih selesa di perut'], mark=['ok'] * 3, src=PEMBEKAL_G),
    bridge(), clip('wawi3.mp4', 35.00, 61.36, logo(), pill('Antioksida dalam <span>MR-26</span>', 240, 0.9),
                   pill('Kurangkan <span>radang</span>', 322, 3.5), pill('Badan rasa <span>lebih sihat</span>', 404, 10.0)),
    CTA])

V[5] = dict(slug='empat-bahan-melengkapi', seg=[
    hook('FORMULASI MR-26', 'Bagaimana <b>4 bahan</b> MR-26 saling melengkapi?', 'Bagaimana empat bahan dalam MR dua puluh enam saling melengkapi antara satu sama lain?',
         imgs=['maxicuma', 'bittermelon', 'gingeren', 'vitc'], hs=92),
    ing4('4 BAHAN · 4 PERANAN', 'Setiap bahan, <b>sudut berbeza</b>'),
    F('4'),
    text('KENAPA GABUNGAN?', 'Masalah metabolik ada <b>banyak lapisan</b>',
         ['<b>Rintangan insulin</b>: gula sukar masuk sel', '<b>Radang kronik</b> & tekanan oksidatif',
          'Kesan pada <b>salur darah</b> & lemak darah']),
    bridge(), W_MR(), W_AOX(), CTA])

V[6] = dict(slug='sensitiviti-insulin', seg=[
    hook('KESIHATAN METABOLIK', 'Kenapa <b>sensitiviti insulin</b> penting?', 'Kenapa sensitiviti insulin sangat penting untuk kesihatan metabolik?', sub='Kunci kepada metabolisme gula', mood='dark'),
    clip('wawi1.mp4', 9.90, 32.85, logo(), pill('Sel ada <span>pintu</span>', 240, 2.5), pill('Gula masuk → <span>tenaga</span>', 322, 12.5), mood='dark'),
    clip('wawi1.mp4', 41.34, 56.88, logo(), pill('Rintangan insulin: <span>gula dihalang</span>', 404, 4.0), mood='dark'),
    text('SENSITIVITI INSULIN', 'Bila sel <b>peka</b> kepada insulin',
         ['Insulin ialah <b>kunci</b> yang buka pintu sel', 'Sel peka: gula <b>masuk & jadi tenaga</b>',
          'Sel kurang peka: gula <b>berlambak dalam darah</b>']),
    text('PENDEKATAN MR-26', 'Sokong sel yang <b>lebih peka</b>',
         ['<b>Maxicuma®</b> & <b>Peria Katak</b>: sokong penggunaan gula', '<b>Gingeren™</b> & <b>Vitamin C liposomal</b>: radang & oksidatif',
          'Bersama <b>makan seimbang, senaman & tidur</b>'], mark=['ok'] * 3),
    T('razin_turun'), CTA])

V[7] = dict(slug='tiga-serangkai-banyak-aspek', seg=[
    hook('3 SERANGKAI', 'Kenapa 3 serangkai perlu <b>lebih daripada satu</b> penjagaan?', 'Kenapa penjagaan tiga serangkai melibatkan lebih daripada satu aspek kesihatan?', hs=86, mood='dark',
         sub='Kencing manis · darah tinggi · kolesterol'),
    clip('wawi2.mp4', 120.90, 153.48, logo(), pill('Radang <span>salur darah</span>', 240, 2.0), pill('Kolesterol <span>mendap</span>', 322, 8.0),
         pill('Tekanan darah <span>naik</span>', 404, 12.5), mood='dark'),
    text('SATU PUNCA, BANYAK KESAN', '3 serangkai <b>saling berkait</b>',
         ['<b>Gula</b>: rintangan insulin', '<b>Lemak darah</b>: kolesterol & trigliserida', '<b>Tekanan darah</b>: radang & salur darah'], mood='dark'),
    text('PENJAGAAN MENYELURUH', 'Jaga <b>semua aspek</b>, bukan satu',
         ['Ikut <b>rawatan & nasihat doktor</b>', '<b>Makan, senaman, tidur</b> & kawal stres',
          'Sokongan formulasi yang fokus pada <b>metabolik</b>'], mark=['ok'] * 3),
    T('rash_2bln'), bridge(), W_FAQ(), CTA])

V[8] = dict(slug='ciri-memilih-supplement', seg=[
    hook('PANDUAN PEMBELI', 'Apa perlu dinilai bila <b>pilih supplement?</b>', 'Nak pilih supplement untuk kesihatan metabolik? Ini ciri yang perlu dinilai.', hs=92),
    text('SEMAK 5 PERKARA', 'Sebelum <b>beli</b>, semak:',
         ['<b>Bahan aktif</b> & sebab ia dipilih', '<b>Dos</b> setiap bahan pada label', '<b>Bentuk</b> bahan: ekstrak, berpaten, liposomal',
          '<b>Kajian</b> ke atas bahan tersebut', '<b>Kualiti</b>: kilang & ujian makmal']),
    T('kh_kaji'),
    text('MR-26 PADA SENARAI SEMAK', 'Bagaimana <b>MR-26</b> menjawabnya?',
         ['4 bahan: <b>Maxicuma®, Peria Katak, Gingeren™, Vitamin C liposomal</b>', 'Bahan <b>berjenama</b> dengan teknologi penyerapan',
          'Ujian makmal SGS: <b>9 steroid & 4 logam berat tidak dikesan</b>'], mark=['ok'] * 3),
    bridge('Apa kata <b>doktor?</b>', kick='SOKONGAN YANG TEPAT'),
    clip('w10.mp4', 35.56, 51.14, pill('Senaman', 240, 4.5), pill('Suplemen <span>yang tepat</span>', 322, 7.0), pill('Tidur & <span>kawal stres</span>', 404, 12.0)),
    CTA])

V[9] = dict(slug='metabolik-gula-lemak', seg=[
    hook('KESIHATAN METABOLIK', 'Apa kaitan metabolisme dengan <b>gula & lemak?</b>', 'Bagaimana kesihatan metabolik berkait dengan pengurusan gula dan lemak dalam badan?', hs=92),
    clip('w1.mp4', 0.00, 23.66, pill('Proses <span>gula</span>', 240, 5.2), pill('Proses <span>lemak</span>', 322, 12.4), pill('Simpanan <span>tenaga</span>', 404, 15.9)),
    clip('wawi2.mp4', 62.90, 82.82, logo(), pill('Gula tinggi → <span>kolesterol</span>', 240, 1.6), pill('Lemak <span>viseral</span>', 322, 9.2), mood='dark'),
    text('GULA & LEMAK', 'Bila gula <b>tak digunakan</b>',
         ['Gula berlebihan <b>disimpan sebagai lemak</b>', 'Boleh beri kesan pada <b>profil lipid</b>', 'Lemak boleh berkumpul di sekitar <b>organ</b>'], mood='dark'),
    text('PENDEKATAN MR-26', 'Sokong <b>metabolisme</b>, bukan satu bacaan',
         ['Sokong <b>penggunaan gula</b> oleh sel', 'Sokong <b>keseimbangan metabolik</b> & salur darah', 'Bersama <b>diet & aktiviti</b> harian'], mark=['ok'] * 3),
    T('kh_lean'), CTA])

V[10] = dict(slug='bukti-kajian-maxicuma', seg=[
    hook('BUKTI KAJIAN', 'Apa <b>bukti kajian</b> di sebalik Maxicuma®?', 'Apa bukti kajian yang menyokong pemilihan Maxicuma dalam MR dua puluh enam?', img='maxicuma'),
    text('MASALAH KURKUMIN BIASA', 'Kurkumin <b>sukar diserap</b>',
         ['Kurkumin biasa <b>tidak larut</b> dalam air', 'Banyak yang <b>dipecahkan</b> sebelum sampai ke darah', 'Sebab itu <b>bentuk formulasi</b> kurkumin penting'],
         src='Rujukan: Linus Pauling Institute, Oregon State University'),
    study('Maxicuma® <b>vs kurkumin biasa</b>', 'KAJIAN PENYERAPAN · MANUSIA · 2023',
          'Satu dos Maxicuma® berbanding kurkumin mikronis 95%, pada orang dewasa sihat',
          'Paras kurkumin bebas dalam darah <b>lebih tinggi</b>', 'Kajian bioavailabiliti Maxicuma®, 2023 · pembekal: Ennature Biopharma',
          note='Kajian penyerapan, bukan kajian rawatan', img='maxicuma'),
    study('Kurkumin & <b>rintangan insulin</b>', 'ULASAN META-ANALISIS · 2024',
          'Ulasan 12 meta-analisis kajian klinikal kurkumin yang mengukur HOMA-IR',
          '12 daripada 12 melaporkan <b>penurunan HOMA-IR</b>', 'HOMA-IR = penanda rintangan insulin · Nutrients 2024; 16(11):1728'),
    bridge(), *W_KUNCI(), CTA])

V[11] = dict(slug='bukti-kajian-peria-katak', seg=[
    hook('BUKTI KAJIAN', 'Apa kata <b>kajian</b> tentang Peria Katak?', 'Apa kata kajian saintifik tentang peria katak dan metabolisme glukosa?', img='bittermelon'),
    text('DIKAJI SECARA KLINIKAL', 'Peria katak dalam <b>ujian klinikal</b>',
         ['Dikaji dalam <b>ujian rawak terkawal</b> (RCT)', 'Diukur: <b>gula berpuasa</b>, gula selepas makan & HbA1c', 'Hasil digabungkan dalam <b>meta-analisis</b>']),
    study('Peria katak & <b>gula darah</b>', 'META-ANALISIS RCT · 2019',
          '10 ujian rawak terkawal, 1,045 pesakit diabetes jenis 2, berbanding plasebo',
          'Gula berpuasa, gula selepas makan & HbA1c <b>turun secara signifikan</b>',
          'Journal of Ethnopharmacology, 2019 · HbA1c turun purata 0.26% · kualiti kajian sederhana', img='bittermelon'),
    text('KENAPA TAK BERSENDIRIAN?', 'Bukti satu bahan <b>berbeza-beza</b>',
         ['Ada kajian tunjuk kesan, ada yang <b>tidak signifikan</b>', 'Sebab itu MR-26 <b>gabungkan</b> peria katak dengan 3 bahan lain',
          'Setiap bahan fokus pada <b>sudut berbeza</b>'], mark=['', 'ok', 'ok']),
    bridge(), W_INS(), CTA])

V[12] = dict(slug='liposomal-vs-vitamin-c-biasa', seg=[
    hook('PERBANDINGAN', '<b>Liposomal</b> vs Vitamin C biasa: apa beza?', 'Apa beza liposomal vitamin C dengan vitamin C biasa?', img='vitc', hs=92),
    vs('PERBANDINGAN', 'Apa yang <b>berbeza?</b>', 'Vitamin C biasa', ['Serbuk atau tablet biasa', 'Diserap melalui pengangkut di usus', 'Peratus penyerapan turun bila dos tinggi'],
       'Liposomal Vitamin C', ['Dibalut lapisan fosfolipid', 'Dilindungi semasa melalui usus', 'Dikaji untuk penyerapan lebih baik']),
    study('Liposomal vs <b>biasa</b>', 'UJIAN RAWAK TERKAWAL · 2024',
          '27 orang dewasa, satu dos 500 mg: vitamin C biasa, liposomal atau plasebo',
          'Liposomal: paras puncak dalam plasma <b>~27% lebih tinggi</b>', 'European Journal of Nutrition, 2024 · juga lebih tinggi dalam sel darah putih', img='vitc'),
    bridge('Kenapa antioksidan <b>penting?</b>'), W_AOX(), CTA])

V[13] = dict(slug='bukti-kajian-gingeren', seg=[
    hook('BUKTI KAJIAN', 'Apa <b>bukti kajian</b> tentang Gingeren™?', 'Apa bukti kajian yang ada mengenai bahan Gingeren?', img='gingeren'),
    text('DUA JENIS BUKTI', 'Apa yang <b>sudah dikaji?</b>',
         ['<b>Halia</b>: bahan asas Gingeren™, banyak dikaji secara klinikal', '<b>Teknologi Gingeren™</b>: pelepasan perlahan, data pembekal']),
    study('Halia & <b>diabetes jenis 2</b>', 'META-ANALISIS RCT · 2022',
          'Gabungan 10 ujian rawak terkawal pada pesakit diabetes jenis 2',
          'Gula berpuasa & HbA1c <b>turun secara signifikan</b>', 'Complementary Therapies in Medicine, 2022 · HbA1c turun purata 0.57%', img='gingeren'),
    text('KENAPA GINGEREN™?', 'Halia dalam bentuk yang <b>lebih stabil</b>',
         ['Bahan aktif dilepaskan <b>berperingkat</b> (sehingga 10 jam)', 'Kandungan <b>gingerol & shogaol</b>', 'Kurang pedas, <b>lebih selesa</b> di perut'],
         mark=['ok'] * 3, src=PEMBEKAL_G),
    F('gin'), CTA])

V[14] = dict(slug='formulasi-vs-bilangan-bahan', seg=[
    hook('FORMULASI', 'Lebih banyak bahan = <b>lebih bagus?</b>', 'Supplement yang ada banyak bahan, adakah semestinya lebih bagus?'),
    vs('BILANGAN VS FORMULASI', 'Yang penting: <b>formulasi</b>', 'Fokus bilangan', ['Puluhan bahan dalam satu kapsul', 'Dos setiap bahan jadi kecil', 'Sukar tahu peranan setiap bahan'],
       'Fokus formulasi', ['Bahan dipilih ikut peranan', 'Dos & bentuk bahan diberi perhatian', 'Bahan saling melengkapi']),
    ing4('FORMULASI MR-26', '<b>4 bahan</b>, setiap satu ada sebab'),
    text('BENTUK BAHAN', 'Bukan sekadar <b>nama bahan</b>',
         ['Maxicuma®: kurkumin <b>liposomal</b> yang larut air', 'Gingeren™: halia <b>pelepasan perlahan</b>', 'Vitamin C dalam bentuk <b>liposomal</b>'], mark=['ok'] * 3),
    F('4'), T('azrin_botani'), CTA])

V[15] = dict(slug='satu-bahan-vs-kombinasi', seg=[
    hook('PERBANDINGAN', 'Satu bahan vs <b>kombinasi</b>: apa bezanya?', 'Supplement satu bahan atau kombinasi beberapa bahan, apa sebenarnya perbezaannya?'),
    vs('PERBANDINGAN', 'Satu bahan vs <b>kombinasi</b>', 'Satu bahan', ['Fokus pada satu sasaran', 'Mudah dikaji secara khusus', 'Masalah metabolik ada banyak lapisan'],
       'Kombinasi bahan', ['Beberapa sasaran serentak', 'Bahan dipilih untuk saling melengkapi', 'Perlu formulasi yang dirancang']),
    T('kh_single'),
    ing4('KOMBINASI MR-26', '4 bahan, <b>4 sudut</b>'),
    bridge(), W_FAQ(), CTA])

V[16] = dict(slug='apa-itu-bioavailability', seg=[
    hook('ISTILAH PENTING', 'Apa itu <b>bioavailability?</b>', 'Apa yang dimaksudkan dengan bioavailability dalam supplement?'),
    text('BIOAVAILABILITY', 'Berapa banyak yang <b>betul-betul sampai</b>',
         ['Bahagian bahan aktif yang <b>sampai ke darah</b>', 'Selepas ditelan, <b>dicerna & diserap</b>', 'Bukan semua yang ditelan <b>dapat digunakan</b> badan']),
    text('APA YANG MEMPENGARUHINYA?', 'Kenapa ada bahan <b>sukar diserap</b>',
         ['<b>Tidak larut</b> dalam air (contoh: kurkumin)', '<b>Dipecahkan</b> dalam usus & hati', 'Cepat <b>dikeluarkan</b> daripada badan']),
    text('DALAM MR-26', 'Bentuk bahan <b>diberi perhatian</b>',
         ['Maxicuma®: kurkumin <b>liposomal</b> yang larut air', 'Vitamin C dalam bentuk <b>liposomal</b>', 'Gingeren™: halia <b>pelepasan perlahan</b>'], mark=['ok'] * 3),
    bridge('Bila bahan sampai ke sel, <b>apa berlaku?</b>', kick='APA KATA DOKTOR?'), W_INS(), CTA])

V[17] = dict(slug='bioavailability-dan-formulasi', seg=[
    hook('PANDUAN PEMBELI', 'Apa kaitan <b>bioavailability</b> dengan pilihan supplement?', 'Apa kaitan bioavailability dengan pemilihan formulasi supplement?', hs=86),
    text('BAHAN SAMA, BENTUK BERBEZA', 'Nama sama, <b>penyerapan berbeza</b>',
         ['Dua produk boleh guna bahan <b>yang sama</b>', 'Tapi bentuknya berbeza: <b>serbuk, ekstrak, liposomal</b>', 'Penyerapan ke dalam darah <b>boleh berbeza</b>']),
    study('Contoh: <b>vitamin C</b>', 'UJIAN RAWAK TERKAWAL · 2024',
          'Dos sama (500 mg): vitamin C biasa berbanding liposomal, 27 orang dewasa',
          'Liposomal: paras puncak dalam plasma <b>~27% lebih tinggi</b>', 'European Journal of Nutrition, 2024', img='vitc'),
    text('SEMAK SEBELUM BELI', 'Soalan untuk <b>ditanya</b>',
         ['Bahan dalam <b>bentuk apa?</b>', 'Ada <b>data penyerapan?</b>', 'Berapa <b>dos sehari?</b>']),
    F('lipo1'), F('lipo2'), CTA])

V[18] = dict(slug='dos-bahan-aktif', seg=[
    hook('PANDUAN PEMBELI', 'Kenapa <b>dos bahan aktif</b> perlu diberi perhatian?', 'Kenapa dos bahan aktif perlu diberi perhatian semasa memilih supplement?', hs=90),
    text('DOS PENTING', 'Bahan ada, tapi <b>cukupkah?</b>',
         ['Kajian menggunakan <b>dos tertentu</b>', 'Dos terlalu kecil: mungkin <b>tiada kesan bermakna</b>', 'Lebih banyak <b>tak semestinya</b> lebih baik']),
    text('CARA SEMAK', 'Baca <b>label</b> dengan teliti',
         ['Jumlah <b>mg setiap bahan</b>, bukan jumlah campuran', 'Dos <b>sehari</b>, bukan sekapsul', 'Bentuk bahan: <b>ekstrak diseragamkan</b>']),
    text('DOS MR-26', '<b>4 kapsul</b> sehari', ['<b>2 kapsul</b> selepas sarapan', '<b>2 kapsul</b> selepas makan malam', '1 botol = 30 kapsul, lebih kurang <b>seminggu</b>'],
         mark=['ok'] * 3, src='Ikut arahan pada label produk'),
    T('kz_dos'), CTA])

V[19] = dict(slug='ekstrak-vs-serbuk', seg=[
    hook('PERBANDINGAN', 'Ekstrak vs <b>serbuk tumbuhan</b>: apa bezanya?', 'Ekstrak bahan aktif dan serbuk tumbuhan biasa, apa perbezaannya?', hs=92),
    vs('PERBANDINGAN', 'Serbuk vs <b>ekstrak</b>', 'Serbuk tumbuhan', ['Tumbuhan dikeringkan & dikisar', 'Bahan aktif hanya sebahagian kecil', 'Kandungan berubah ikut tanaman'],
       'Ekstrak bahan aktif', ['Bahan aktif dipekatkan', 'Diseragamkan kepada % tertentu', 'Lebih konsisten setiap kelompok']),
    text('CONTOH: KUNYIT', 'Serbuk kunyit vs <b>ekstrak kurkumin</b>',
         ['Kurkumin hanya <b>sebahagian kecil</b> serbuk kunyit', 'Maxicuma®: diseragamkan kepada <b>40% kurkuminoid</b>', 'Ditambah teknologi untuk <b>penyerapan</b>'],
         mark=['', 'ok', 'ok'], src=PEMBEKAL_M, img='maxicuma'),
    T('azrin_botani'), T('kh_botani'), CTA])

V[20] = dict(slug='dr-wawi-rasional-formulasi', seg=[
    hook('APA KATA DOKTOR', 'Dr. Wawi terangkan <b>rasional formulasi</b> MR-26', 'Doktor Wawi terangkan rasional di sebalik formulasi MR dua puluh enam.', hs=90, mood='dark',
         sub='Dr. Wawi · Medical Doctor (MD)'),
    clip('wawi1.mp4', 41.34, 56.88, logo(), pill('Masalah: <span>rintangan insulin</span>', 240, 1.0), mood='dark'),
    W_OX(),
    ing4('JAWAPAN FORMULASI', '4 bahan untuk <b>4 sudut</b>'),
    W_MR(), W_AOX(), CTA])

V[21] = dict(slug='sebelum-mula-mr26', seg=[
    hook('SEBELUM MULA', 'Apa perlu tahu <b>sebelum mula</b> MR-26?', 'Ada beberapa perkara yang perlu diketahui sebelum mula mengambil MR dua puluh enam.'),
    text('5 PERKARA', 'Sebelum <b>mula</b>, tahu ini',
         ['MR-26 ialah <b>produk sokongan kesihatan</b>, bukan ubat', '<b>2 kapsul</b> selepas sarapan, <b>2 kapsul</b> selepas makan malam',
          'Ada ubat doktor? <b>Teruskan</b>, jarakkan <span style="white-space:nowrap">1–2 jam</span>', 'Amalkan secara <b>konsisten</b>, bersama gaya hidup sihat',
          'Ibu mengandung/menyusu & kanak-kanak: <b>tanya doktor dulu</b>']),
    T('razin_jarak'), T('kh_reset'),
    text('JANGKAAN YANG BETUL', 'Pemulihan <b>ambil masa</b>',
         ['Badan setiap orang <b>berbeza</b>', 'Jangan bandingkan dengan <b>orang lain</b>', 'Yang penting: <b>disiplin & konsisten</b>']),
    CTA])

V[22] = dict(slug='pengguna-3-bulan', seg=[
    hook('PERKEMBANGAN SEBENAR', 'Pengguna MR-26 <b>sekitar 3 bulan</b>', 'Apa perkembangan sebenar pengguna MR dua puluh enam dalam tempoh lebih kurang tiga bulan?',
         sub='2 bulan · 10 botol · bulan ke-4'),
    T('rash_2bln'), T('anita_6'), T('intan_4bln'),
    text('APA YANG MEREKA KONGSI', 'Perubahan yang <b>mereka rasa</b>',
         ['Bacaan gula & tekanan darah <b>lebih stabil</b>', 'Masih <b>jaga makan</b> & ikut nasihat doktor', 'Amalan <b>konsisten</b> setiap hari'], mark=['ok'] * 3),
    bridge('Apa tanda <b>metabolisme makin baik?</b>'), W_TANDA(), CTA])

V[24] = dict(slug='bersama-ubat-sedia-ada', seg=[
    hook('ADA UBAT DOKTOR?', 'Macam mana masukkan <b>MR-26</b> dalam rutin bersama ubat?', 'Masih ambil ubat doktor? Bagaimana MR dua puluh enam boleh dimasukkan dalam rutin harian?', hs=86),
    text('PANDUAN RUTIN', 'Bersama ubat <b>sedia ada</b>',
         ['<b>Teruskan</b> ubat doktor seperti biasa', 'Jarakkan MR-26 <b><span style="white-space:nowrap">1–2 jam</span></b> selepas ubat', 'Maklumkan kepada <b>doktor atau ahli farmasi</b>',
          '<b>Jangan hentikan</b> atau ubah ubat tanpa arahan doktor'], mark=['ok', 'ok', 'ok', 'no']),
    T('razin_jarak'),
    text('CONTOH RUTIN', 'Satu hari bersama <b>MR-26</b>',
         ['Ubat doktor: ikut <b>masa yang doktor tetapkan</b>', '<b>2 kapsul</b> selepas sarapan, <b>2 kapsul</b> selepas makan malam', 'Jarak <b><span style="white-space:nowrap">1–2 jam</span></b> antara ubat & MR-26']),
    T('rash_doktor'), CTA])

V[25] = dict(slug='bukti-saintifik-bahan', seg=[
    hook('BUKTI KAJIAN', 'Apa <b>bukti saintifik</b> di sebalik bahan MR-26?', 'Apakah bukti saintifik yang menyokong pemilihan bahan dalam MR dua puluh enam?', imgs=['maxicuma', 'bittermelon', 'gingeren', 'vitc'], hs=92),
    text('RINGKASAN KAJIAN BAHAN', 'Apa yang <b>telah dikaji</b>',
         ['<b>Kurkumin</b>: 12/12 meta-analisis, HOMA-IR turun (Nutrients 2024)', '<b>Peria katak</b>: 10 RCT, gula & HbA1c turun (J Ethnopharmacol 2019)',
          '<b>Halia</b>: 10 RCT, HbA1c turun (Complement Ther Med 2022)', '<b>Vitamin C liposomal</b>: penyerapan lebih tinggi (Eur J Nutr 2024)'],
         src=NOTE),
    text('BAHAN VS PRODUK', 'Kajian bahan ≠ <b>kajian produk</b>',
         ['Kajian bahan tunjuk <b>potensi</b> setiap bahan', 'MR-26 gabungkan bahan yang <b>telah dikaji</b>', 'Pengalaman pengguna: <b>sokongan tambahan</b>'], mark=['', 'ok', 'ok']),
    T('razin_sijil'), bridge(), *W_KUNCI(), CTA])

V[26] = dict(slug='standardisasi-ekstrak', seg=[
    hook('KUALITI BAHAN', 'Kenapa <b>standardisasi ekstrak</b> penting?', 'Kenapa standardisasi ekstrak bahan sangat penting dalam supplement?'),
    text('APA ITU STANDARDISASI?', 'Kandungan aktif <b>sama setiap kali</b>',
         ['Ekstrak diukur untuk <b>% bahan aktif</b> tertentu', 'Contoh: Maxicuma® <b>40% kurkuminoid</b>', 'Setiap kelompok ada <b>jumlah yang konsisten</b>']),
    vs('KENAPA PENTING?', 'Dengan vs <b>tanpa</b>', 'Tanpa standardisasi', ['Kandungan berubah ikut tanaman & musim', 'Sukar tahu dos sebenar', 'Sukar dibanding dengan kajian'],
       'Dengan standardisasi', ['Kandungan aktif konsisten', 'Dos lebih tepat', 'Selari dengan cara bahan dikaji']),
    text('KUALITI MR-26', 'Kualiti yang <b>disemak</b>',
         ['Bahan <b>berjenama</b> daripada pembekal khusus', 'Ujian makmal SGS: <b>9 steroid & 4 logam berat tidak dikesan</b>', 'Dihasilkan di <b>kilang herba bersijil</b>'], mark=['ok'] * 3),
    T('kh_kaji'), CTA])


# ---------- video 23: Dr. Khairul, 6 bulan (August interview has no captions: captions added here) ----------
KH = tag('KISAH PENGGUNA', 'Dr. Khairul, <span>58</span>', 'PhD · Pensyarah · bukan doktor perubatan')
KH2 = tag('6 BULAN KEMUDIAN', 'Dr. Khairul, <span>58</span>', 'PhD · Pensyarah')
V[23] = dict(slug='pengguna-6-bulan-dr-khairul', seg=[
    hook('KISAH PENGGUNA', 'Pensyarah PhD, 58 tahun. <b>Apa berubah selepas 6 bulan?</b>', 'Seorang pensyarah PhD berumur lima puluh lapan tahun. Apa yang berubah selepas enam bulan?', hs=84, mood='dark',
         sub='Dr. Khairul · PhD · Pensyarah'),
    clip('kh-full.mp4', 51.74, 58.84, KH, *kcaps(51.74), mood='dark'),
    clip('kh-full.mp4', 86.50, 91.34, KH, chip('Tekanan darah 154/100', 1060, 1.5, info=True, i='!'), *kcaps(86.50), mood='dark'),
    clip('kh-full.mp4', 98.28, 102.32, KH, chip('Gula berpuasa 10', 1060, 0.8, info=True, i='!'), *kcaps(98.28), mood='dark'),
    clip('kh-full.mp4', 841.08, 860.78, KH, chip('Bangun malam 2 kali', 1060, 1.5, info=True, i='!'), chip('Dahaga bila gula tinggi', 1150, 13.6, info=True, i='!'), *kcaps(841.08), mood='dark'),
    clip('kh-full.mp4', 680.68, 698.48, KH, *kcaps(680.68), mood='dark'),
    clip('kh-full.mp4', 706.20, 719.54, KH, chip('Kaji produk dulu sebelum guna', 1060, 1.5), *kcaps(706.20)),
    clip('kh-body.mp4', 16.78, 24.76, KH2, chip('Bangun pukul 5 pagi', 1060, 1.0)),
    clip('kh-body.mp4', 44.78, 52.54, KH2, chip('Rasa segar · bacaan 5–7', 1060, 1.5)),
    T('kh_lean'),
    clip('kh-body.mp4', 193.00, 208.02, KH2, chip('Pemulihan ambil masa', 1060, 9.0)),
    clip('kh-body.mp4', 212.04, 217.56, KH2, chip('2 pagi + 2 malam · 6 bulan', 1060, 1.0)),
    bridge(), clip('wawi2.mp4', 11.08, 22.10, logo(), pill('Bantu <span>rintangan insulin</span>', 240, 0.5), pill('Gula → <span>tenaga</span>', 322, 7.0)),
    clip('kh-body.mp4', 296.90, 301.90, KH2), clip('kh-body.mp4', 309.30, 311.90, KH2),
    CTA])


def vlen(f):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))


out = {}
for n in sorted(V):
    v = V[n]
    for i, s in enumerate(v['seg']):
        if s['t'] == 'hook':
            vo = os.path.join(SRC, f'vo-h{n:02d}.mp3') if SRC else None
            s['vo'] = f'vo-h{n:02d}.mp3'
            s['dur'] = round(max(4.2, (vlen(vo) + 0.9) if vo and os.path.exists(vo) else 4.2), 2)
        if s['t'] == 'cta':
            vo = os.path.join(SRC, 'vo-cta.mp3') if SRC else None
            s['dur'] = round(vlen(vo) + 0.5, 2) if vo and os.path.exists(vo) else 7.35
    out[str(n)] = v
with open(os.path.join(HERE, 'specs.js'), 'w') as f:
    f.write('window.SPECS = ' + json.dumps(out, ensure_ascii=False, indent=1) + ';\n')
print('wrote specs.js:', len(out), 'videos')
