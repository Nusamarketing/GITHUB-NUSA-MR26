# MR-26 TOFU #1 — Bahaya Diabetes (9:16)

Video kesedaran masalah (problem aware) bagi penghidap kencing manis. Hook dibuka dengan keratan akhbar Malaysia.

**Output:** `mr26-tofu-01-bahaya-diabetes-9x16.mp4` (1080×1920, 30 fps, -14 LUFS, outro di hujung)

## Aliran

| # | Bahagian | Isi | Muzik |
|---|---|---|---|
| 1 | Hook | VO Syalala: "Ramai sangka kencing manis cuma gula tinggi. Tapi tengok apa yang akhbar laporkan." 3 keratan akhbar disusun bertindih | The Long Dark |
| 2 | Keratan akhbar | Utusan Malaysia: 3.6 juta hidap diabetes, separuh belum tahu | The Long Dark |
| 3 | Keratan akhbar | Harian Metro: 52% pesakit dialisis menghidap kencing manis (data 2022) | The Long Dark |
| 4 | Keratan akhbar | Berita Harian: 1 daripada 5 orang dewasa sakit kencing manis (potong anggota) | The Long Dark |
| 5 | Keratan akhbar | Harian Metro: diabetes & kesihatan seksual lelaki | The Long Dark |
| 6 | Keratan akhbar | Utusan Malaysia, 12 Mei 2022: kencing manis tak terkawal, gagal saringan haji | The Long Dark |
| 7 | Punca | Gula darah yang tak terkawal bertahun-tahun | The Long Dark → Epic |
| 8 | Kenali MR-26 | 4 bahan botani, satu formulasi | Epic Inspiration |
| 9 | Bagaimana membantu | Dr. Wawi: 4 bioaktif, rintangan insulin, gula masuk sel jadi tenaga | Epic Inspiration |
| 10 | Testimoni | Azrin (7.8 → 5.5), Anita (10 botol, bacaan 6), Razin (bacaan terus menurun) | Epic Inspiration |
| 11 | CTA + outro | Kenali formulasi MR-26 | Epic Inspiration |

## Prinsip kandungan
- Setiap slaid keratan menyebut hanya apa yang dilaporkan artikel itu, bersama nama akhbar.
- MR-26 tidak dikatakan mencegah atau merawat komplikasi dalam keratan (buah pinggang, potong anggota, mati pucuk).
  Bahagian MR-26 hanya menyebut rintangan insulin dan penggunaan gula oleh sel.

## Peringatan
- Keratan akhbar ialah hak cipta akhbar masing-masing. Untuk iklan berbayar, ada risiko hak cipta.
- Lesen ElevenLabs pakej percuma: naik taraf sebelum guna secara komersial.
- Kredit muzik: "The Long Dark" oleh Scott Buckley (CC-BY), "Epic Inspiration" oleh AShamaluevMusic.
- Outro menyebut "169,697+": pastikan ada bukti.

## Bina semula
```
python3 build.py SRC --build BUILD --outro MR-26-outro-1080x1080.mp4
```
SRC perlu ada: `vo-tofu01.mp3`, `vo-cta.mp3`, `wawi2.mp4`, `azrin.mp4`, `anita-ugc.mp4`, `razin-iv.mp4`, `music-dark.mp3`, `music-epic.mp3`.
