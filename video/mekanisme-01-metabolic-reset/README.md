# MR-26 Mekanisme #1 — Bagaimana MR-26 Membantu (Metabolic Reset), 9:16

Video mekanisme berdasarkan skrip klien (PROBLEM → SOLUTION). Suara Syalala membaca skrip penuh. Visualnya animasi
mekanisme yang dilukis sendiri (bukan rakaman stok), dan sari kata muncul ikut perkataan yang disebut.

| Fail | Isi |
|---|---|
| `mr26-mekanisme-01-metabolic-reset-dengan-dr-wawi-9x16.mp4` | Problem → Solution → klip Dr Wawi ("jumpa balik kunci dia, boleh buka pintu ni") → CTA → outro |
| `mr26-mekanisme-01-metabolic-reset-tanpa-dr-wawi-9x16.mp4` | Problem → Solution → CTA → outro |

## Babak animasi
**PROBLEM — Apa yang berlaku dalam badan?** (muzik: The Long Dark)
1. Nasi pecah jadi glukosa dan masuk ke saluran darah.
2. Pankreas keluarkan insulin (kunci hijau). Pintu sel terbuka, gula masuk dan jadi tenaga.
3. Rintangan insulin: mangga pada pintu sel, label "kurang sensitif", isyarat insulin tersekat.
4. "Tok! Tok!": insulin mengetuk pintu yang sukar dibuka.
5. Gula bertimbun dalam darah dan meter gula naik merah. Pankreas berdenyut kerja keras.
6. Bacaan gula kekal tinggi.

**SOLUTION — Bagaimana konsep Metabolic Reset berfungsi?** (muzik: Epic Inspiration)
1. Pek MR-26: fokus kepada sokongan fungsi metabolisme badan.
2. Kurkumin (Maxicuma®) dan ekstrak peria.
3. Kurkumin: radang di sekeliling pintu sel padam, isyarat insulin sampai.
4. Ekstrak peria: sensitiviti insulin naik, glukosa diambil oleh sel.
5. Pintu sel mudah terbuka, gula masuk jadi tenaga, sel jadi "sihat" (hijau).
6. Pankreas tak perlu kerja keras. Meter gula turun ke hijau.
7. Penutup: bacaan gula lebih stabil & terkawal, bersama pemakanan, gaya hidup sihat dan rawatan doktor.

## Fail
- `specs.py`: urutan babak dan masa (cue) daripada masa perkataan ElevenLabs (`words/*.txt`).
- `mech.js`: animasi (canvas + label + sari kata). `graphics.html`, `render.js`, `build.py`: pipeline yang sama dengan video lain.

## Bina semula
```
python3 build.py SRC --build BUILD --outro MR-26-outro-1080x1080.mp4
```
SRC perlu ada: `vo-mek-problem.mp3`, `vo-mek-solution.mp3`, `vo-cta.mp3`, `wawi3.mp4`, `music-dark.mp3`, `music-epic.mp3`.

## Peringatan
- Kredit muzik: "The Long Dark" oleh Scott Buckley (CC-BY), "Epic Inspiration" oleh AShamaluevMusic.
- Outro menyebut "169,697+": pastikan ada bukti.
