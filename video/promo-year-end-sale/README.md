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
