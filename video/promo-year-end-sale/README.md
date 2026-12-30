# MR-26 Year End Sale: Beli 4 Percuma 3 (9:16, 37 s)

`mr26-year-end-sale-4-percuma-3-9x16.mp4` (1080x1920, 30 fps, -14 LUFS)

## Tawaran dan kiraan
| | Dulu (4 percuma 2) | Year End Sale (4 percuma 3) |
|---|---|---|
| Harga | RM219 | RM219 |
| Botol | 6 | 7 |
| Sebotol | RM36.50 | RM31.29 (jimat RM5.21) |

7 botol x 30 kapsul / 4 kapsul sehari = 52 hari. Terhad kepada 100 orang.

## Skrip (VO Syalala, eleven_v4, `src/b.mp3`)
Harga sama, tapi dapat lebih satu botol! Year End Sale MR-26 dah bermula! Sebelum ni, beli empat, percuma dua. Tapi sekarang, beli empat, percuma TIGA! Harganya? Masih dua ratus sembilan belas ringgit! Jom kira. Dulu enam botol, sebotol tiga puluh enam ringgit lima puluh sen. Sekarang tujuh botol, sebotol cuma lebih kurang tiga puluh satu ringgit! Cukup untuk lima puluh dua hari. Tapi cepat! Promo ni terhad kepada seratus orang sahaja. Klik link di bawah untuk dapatkan MR-26 sekarang!

## Bina semula (dari `work/`)
```bash
npm i --no-save three @fontsource/poppins && mkdir -p c bg
node r3d.js pack 0 3.4 30 c/pack.mp4 && ffmpeg -i c/pack.mp4 -q:v 2 bg/%03d.jpg
node rend.js x && python3 music.py 37 && ./build.sh
```
Teks, harga dan masa setiap babak ada dalam `promo.html`. Muzik dan bunyi dijana oleh `music.py`.
Semak bingkai: `node rend.js stills 1,12,24`.

# Video 2: Feedback pengguna + Year End Sale (54 s)
`mr26-year-end-sale-2-feedback-9x16.mp4`

| Saat | Isi |
|---|---|
| 0-5 | Ramai dah kongsi hasil mereka, jom dengar sendiri |
| 5-22 | Klip hasil sahaja: Azrin 7.8 ke 5.5, Razin 10 ke 9, Intan 160 ke 130 ke 120, Noraini berjalan tak mengah, Anita tidur nyenyak |
| 22-27 | Feedback WhatsApp, Facebook, Shopee, TikTok |
| 27-35 | Bacaan gula turun, darah tinggi makin terkawal, badan lebih ringan (7 tangkapan skrin) |
| 35-54 | Giliran anda, beli 4 percuma 3, RM219, 100 orang, klik link |

VO: `src/t.mp3` (Syalala). Bina semula dari folder ini: `./klip.sh && python3 plan.py`, kemudian dalam `work/`:
```bash
P=testi O=ft T=54.2 node rend.js x && python3 music.py 54.2
T=54.2 O=ft VO=voice.wav OUT=../out2.mp4 ./build.sh
```

# Video 3: Promo sebagai hook, testimoni dan feedback di tengah (59 s)
`mr26-year-end-sale-3-promo-hook-feedback-9x16.mp4`

| Saat | Isi |
|---|---|
| 0-13 | Hook promo: Year End Sale, beli 4 percuma 3, 7 botol RM219, harga sama dapat +1 botol |
| 13-33 | Ramai dah kongsi hasil, kemudian 5 klip hasil (sama seperti Video 2) |
| 33-45 | Feedback WhatsApp, Facebook, Shopee, TikTok |
| 45-59 | Jangan tunggu lagi, ulang tawaran, 100 orang sahaja, klik link |

VO: `src/h.mp3` (pembuka dan penutup) + `src/t.mp3` (bahagian feedback). Bina semula: `./klip.sh && python3 plan3.py`, kemudian dalam `work/` (perlu `bg/` daripada Video 1):
```bash
P=promo3 O=f3 T=59.3 node rend.js x && python3 music.py 59.3
T=59.3 O=f3 VO=voice3.wav OUT=../out3.mp4 ./build.sh
```
