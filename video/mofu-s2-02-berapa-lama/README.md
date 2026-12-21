# MR-26 MOFU Siri 2 #2: "Berapa lama perlu amalkan MR-26?"

1080×1080, 30 fps, about 112 s including the outro. File: `mr26-mofu-s2-02-berapa-lama.mp4`.

| # | Segment | Source | Content |
|---|---------|--------|---------|
| 1 | Hook | graphic + VO | "Berapa lama perlu amalkan MR-26? Ramai tanya soalan ni." |
| 2 | Kenapa perlu masa | graphic + VO | Metabolism doesn't change in a day; the key is consistency, 4 capsules a day |
| 3 | Razin | razin deman iv, 317.62–339.25 | "Dalam masa 5 hari… lepas 2 minggu badan rasa ringan…" (chips: 5 HARI, 2 MINGGU) |
| 4 | Razin | razin deman iv, 344.95–351.82 | "Bila dah masuk bulan yang kedua, turun pada 6" (chip: BULAN KE-2) |
| 5–6 | Mas Anita | mas anita iv, 113.28–117.82 + 129.30–133.28 | "Dalam dua minggu bacaan turun… dulu 10, 11, sekarang 6" |
| 7–8 | Pengguna | MULTI_05 (ad13), 25.25–31.35 + 39.35–45.00 | "Minggu pertama… bulan pertama setengah… 178/108 turun ke 144/89" |
| 9 | Dr Wawi | "3.mp4" (wawi3), 161.55–174.55 | Once metabolism resets, glucose gets into cells and becomes energy; the body feels more active |
| 10 | Saranan | graphic + VO | At least 45–60 days; Pakej 4+2 lasts 45 days; 60-day money-back guarantee |
| 11 | Outro | outro 1080×1080 | |

## Voiceover
ElevenLabs, voice **Aisyah – Calm Luxury Advertiser** (`G39hcPYhS9Z35hGmF90i`), model `eleven_v4`.
`vo-hook.mp3`, `vo-kenapa.mp3` and `vo-penutup.mp3` are not committed; put them in the SRC folder.
The graphic timings (`T` in `graphics.html`) follow the word timestamps from ElevenLabs. The graphic lengths in `build.sh` follow the voiceover lengths.

## Build
```bash
SRC=/path/to/footage OUTRO=/path/to/outro.mp4 ./build.sh
```

Versi 9:16 (1080×1920, frame penuh rakaman asal, grafik disusun semula untuk skrin menegak):

```bash
FORMAT=9x16 SRC=/path/to/footage OUTRO=/path/to/outro.mp4 ./build.sh
```
