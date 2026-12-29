# MR-26: Apa berlaku dalam badan bila amalkan MR-26 setiap hari? (9:16, 66 s)

Struktur: hook, apa berlaku dalam badan (3D), Dr. Wawi, garis masa Razin (5 hari, 2 minggu, bulan ke-2), saranan 45-60 hari, Pakej 4 Percuma 2.

- Animasi 3D: `work/scene.html` (three.js). Muzik dan bunyi: dijana oleh `work/music.py`.
- VO: `src/vo-syalala.mp3` (ElevenLabs, Syalala, eleven_v4). Klip Razin dan Dr. Wawi diambil dari `mofu-s2-02-berapa-lama` (9:16).

## Bina semula (dari folder `work`)
1. Salin `mr26-mofu-s2-02-berapa-lama-9x16.mp4` (branch `claude/adoring-euler-ub1414`) ke `src/s02.mp4`.
2. `npm i --no-save three @fontsource/poppins` dan `mkdir c`
3. `node r3d.js <babak> <mula> <tamat> 30 c/<fail>.mp4`: pack 0-7, stomach 0-4.4, villi 0-3.4, vessel 0-6, body 0-9, cell 0-3 (`cellA`), cell 3-9 (`cellB`)
4. `python3 plan.py && python3 music.py && node rov.js && python3 build.py` (hasil: `out.mp4`)

## Versi 90 s
`mr26-apa-berlaku-dalam-badan-90s-9x16.mp4` menambah: kenapa gula terkumpul dalam darah, sambungan Dr. Wawi, Mas Anita, dan cara amalkan (2 kapsul selepas sarapan, 2 selepas makan malam). VO tambahan: `src/vo-syalala-2.mp3`.

Kod dalam `work/` kini membina versi 90 s; kod versi 66 s ada dalam sejarah git. Babak 3D tambahan: `cell_x` 0-3.6 (`cx1`) dan 3.6-7.6 (`cx2`), dicantum jadi `c/cell_x.mp4`; `vessel_x` 0-3; `dose` 0-2.4; `dose_x` 0-2.6.

CTA penutup: "Klik link di bawah untuk dapatkan MR-26 sekarang!" (`src/vo-syalala-cta.mp3`). Tempoh penuh dengan CTA: 94 s.
