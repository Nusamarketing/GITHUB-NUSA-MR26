# MOFU Siri 2 #12 — Kompilasi pengguna (5 video, 9:16, 1080×1920)

Flow setiap video: **Apa kata pengguna** (kad teks + muka pengguna) → 3–4 klip testimoni → **komen pengguna sebenar**
(WhatsApp / Shopee / TikTok / Facebook) → **Apa kata doktor?** → Dr Wawi: bagaimana MR-26 membantu → CTA (VO) → Outro.
Tiada klip testimoni atau tangkapan skrin yang diulang antara video.

| # | Tema | Testimoni (sumber, masa) | Komen | Dr Wawi |
|---|------|--------------------------|-------|---------|
| 1 | Bacaan gula | Razin IV 259.20–272.00 (10 → 9, terus menurun) · Anita UGC 47.44–58.10 (10 botol, bacaan 6) · Azrin UGC 17.00–25.70 (7.8 → 5.5) | WhatsApp 29, Shopee 14, FB 09, WhatsApp 59 | wawi2 0.00–22.10: 4 bahan aktif, rintangan insulin, gula jadi tenaga |
| 2 | Darah tinggi & 3 serangkai | Rashimah IV 172.98–185.20 (darah tinggi makin normal, gula borderline) · Intan IV 141.44–148.94 (160 → 130 → 120) · Khairulzamani IV 150.42–157.05 (2 pagi + 2 malam, lebih segar) | WhatsApp 52, 64, FB 11, WhatsApp 30 | FAQ 29.98–50.90: 4 bioaktif, metabolic reset, gula stabil |
| 3 | Lebih bertenaga | Anita IV 167.50–178.16 (senaman 5–10 → 30–60 min) · Noraini UGC 56.92–69.95 (berjalan tak mengah) · Razin IV 201.38–216.62 (badan ringan, selang 2 jam dari ubat) | WhatsApp 56, TikTok 24, FB 04, FB 06 | wawi3 5.34–34.60: tanda metabolic reset, tenaga, segar, fokus |
| 4 | Tidur, tandas malam & kebas | Anita UGC 71.22–85.45 (tidur nyenyak, kurang ke tandas) · Razin IV 277.68–296.30 (kebas beransur hilang, tidur nyenyak) · Noraini IV 190.08–197.02 (kebas tangan berkurang) | WhatsApp 65, 58, 31, FB 12 | wawi2 176.24–194.15: vitamin C liposomal, antioksida, inflamasi |
| 5 | Dari ragu-ragu ke yakin | Khairulzamani UGC 9.30–24.70 (keluarga ada kencing manis) · Razin IV 248.54–259.10 (semak sijil & kandungan) · Azrin IV 131.40–138.02 (bahan botani) · Rashimah UGC 104.06–118.65 (doktor kata dah okey) | FB 10, FB 13, WhatsApp 42, TikTok 22 | wawi3 118.50–130.40 + 161.60–174.30: gula masuk sel, "kunci" insulin, tenaga |

Muzik: "Epic Inspiration" (AShamaluevMusic) di bawah hasil pengguna; video 5 dibuka dengan "The Long Dark"
(Scott Buckley, CC-BY) semasa Khairulzamani bercerita tentang kencing manis dalam keluarganya, kemudian crossfade ke Epic.
Muzik hampir setara suara di bawah kad senyap, rendah di bawah percakapan.

Tangkapan skrin dalam `assets/c-*.jpg` ialah maklum balas pelanggan dari folder Drive jenama (FB/SHOPEE/TIKTOK/WHATSAPP),
disahkan oleh pemilik jenama sebagai komen sebenar; dipotong hanya untuk membuang nombor telefon dan gelembung yang tidak berkaitan.
Tidak digunakan: komen tentang berhenti insulin/metformin, "hypo", "menyembuhkan", "terbaik", tempoh minggu yang singkat,
dan yang menunjukkan nombor telefon. Klip Dr Wawi w12 tidak digunakan.

```bash
SRC=/path/to/footage OUTRO=/path/to/outro.mp4 ./build.sh            # semua 5 video
SRC=/path/to/footage OUTRO=/path/to/outro.mp4 VID="2 4" ./build.sh   # video tertentu sahaja
```
