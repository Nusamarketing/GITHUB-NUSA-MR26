# MR-26 MOFU Siri 2 #1: "MR-26 ni selamat ke digunakan?"

1080×1080, 30 fps, about 84.5 s including the outro. File: `mr26-mofu-s2-01-selamat.mp4`.

| # | Segment | Source | Content |
|---|---------|--------|---------|
| 1 | Hook | graphic + VO | "MR-26 ni selamat ke digunakan? Jom tengok buktinya." |
| 2 | Persediaan botani | graphic + VO | 4 main ingredients with clinical studies |
| 3 | Bukti makmal | graphic + VO | SGS report: 9 steroids and 4 heavy metals not detected |
| 4 | Testimoni | Noraini (iv), 216.66–231.90 | "Ni bukan ubat, ni supplement… ubat doktor boleh makan… mudah saja, tak ada apa-apa" |
| 5 | Testimoni | Rashimah Bee (iv), 172.90–185.22 | "Dah amalkan 2 bulan… kita tak takut lah" |
| 6 | Fiza | FAQIH_FIZATIJANI_01 (ad16), 26.40–35.30 | "Kalau ada ubat doktor, teruskan… MR-26 melengkapi rutin penjagaan" |
| 7 | Ringkasan | graphic + VO | Botanical, lab tested, keep taking doctor's medicine, 1–2 hours apart |
| 8 | Outro | outro 1080×1080 | |

## Voiceover
ElevenLabs, voice **Aisyah – Calm Luxury Advertiser** (`G39hcPYhS9Z35hGmF90i`), model `eleven_v4`.
`vo-hook.mp3`, `vo-bahan.mp3`, `vo-sgs.mp3` and `vo-penutup.mp3` are not committed; put them in the SRC folder.

The NutraIngredients USA Awards image from the site is left out. The site does not say what MR-26 won.

## Build
```bash
SRC=/path/to/footage OUTRO=/path/to/outro.mp4 ./build.sh
```

Versi 9:16 (1080×1920, frame penuh rakaman asal, grafik disusun semula untuk skrin menegak):

```bash
FORMAT=9x16 SRC=/path/to/footage OUTRO=/path/to/outro.mp4 ./build.sh
```
