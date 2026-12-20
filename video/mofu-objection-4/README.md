# MR-26 MOFU Objection #4: "MR-26 ni mahal ke? Jom kira!"

1080×1080, 30 fps, about 121 s including the outro. File: `mr26-mofu-objection-4.mp4`.

| # | Segment | Source | Content |
|---|---------|--------|---------|
| 1 | Hook | FIZA 6, 92.10–96.95 | "Dah cuba banyak produk, dah banyak habiskan duit…" + text "MR-26 NI MAHAL KE? JOM KIRA!" |
| 2 | Jom kira | graphic + VO Aisyah | Pakej 4+2 = 6 botol, RM219 ÷ 45 hari = RM4.87 sehari, about the price of a nasi lemak, free shipping |
| 3 | Kalau dibiarkan | FT_13C (ad18), 49.30–57.90 | Kaki kebas, buah pinggang merosot, dialisis berpuluh ribu |
| 4 | Cegah vs rawat | graphic + VO Aisyah | RM4.87/hari vs kos rawatan komplikasi, then "Mencegah lebih baik daripada merawat" |
| 5 | Testimoni | Mas Anita (ugc), 47.40–58.15 | "Dah sampai 10 botol… bacaan dah sampai 6" |
| 6 | Testimoni | Rashimah Bee (ugc), 112.34–118.62 | Doktor kata semua dah okey |
| 7 | Apa kata doktor | Dr Wawi (wawi2), 153.42–172.55 | MR-26 bioactives help with insulin resistance, so glucose gets into cells and becomes energy (labels: rintangan insulin, gula masuk sel) |
| 7b | Apa kata doktor | Dr Wawi (wawi2), 176.10–188.98 | Liposomal vitamin C and antioxidants reduce oxidative stress and inflammation (labels: antioksida, radang) |
| 8 | Fiza | FIZA 6, 126.00–133.50 | "Dah penat makan ubat… tackle dari root cause" |
| 9 | Tawaran | graphic + VO Aisyah | Pakej 4 Percuma 2, RM219, free shipping, 60-day money-back guarantee |
| 10 | Outro | outro 1080×1080 | |

## Voiceover
ElevenLabs, voice **Aisyah – Calm Luxury Advertiser** (`G39hcPYhS9Z35hGmF90i`), model `eleven_v4`.
`vo-kira.mp3`, `vo-cegah.mp3` and `vo-tawaran.mp3` are not committed; put them in the SRC folder.
The graphic timings in `graphics.html` follow the word timestamps from ElevenLabs.

## Build
```bash
SRC=/path/to/footage OUTRO=/path/to/outro.mp4 ./build.sh
```
`node render-graphics.js build --stills 1,5,15` (with `ONLY=kira|cegah|tawaran`) renders still frames for checking.
