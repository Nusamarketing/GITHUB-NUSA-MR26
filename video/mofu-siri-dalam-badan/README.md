# Siri "Dalam Badan" (4 video, 9:16, 1080x1920)

Gaya sama dengan `../mofu-apa-berlaku-dalam-badan` (3D + VO Syalala + Dr. Wawi + pengguna sebenar + tawaran + CTA "Klik link di bawah untuk dapatkan MR-26 sekarang!").

| # | Fail | Tempoh | Pengguna |
|---|------|--------|----------|
| 1 | `...-1-kenapa-cepat-letih` | 93 s | Anita, Noraini, Razin |
| 2 | `...-2-terjaga-malam-kebas` | 93 s | Anita, Razin, Noraini |
| 3 | `...-3-isi-dalam-kapsul` | 91 s | Khairulzamani, Razin, Azrin |
| 4 | `...-4-lepas-makan-nasi` | 87 s | Rashimah, Intan, Khairulzamani |

## Semak sebelum siaran
- Jaminan wang dikembalikan 60 hari: sahkan dengan polisi refund kedai.
- Video 2: "semua tu dah hilang" (kebas, tidur, tandas). Video 4: tekanan darah 160 > 130 > 120, "makin normal". Risiko ditolak semakan iklan.

## Bina semula
1. Rakaman (branch `claude/adoring-euler-ub1414`, `video/mofu-s2-12-kompilasi-pengguna`): `-3-` jadi `src/k1.mp4`, `-4-` jadi `k2.mp4`, `-5-` jadi `k3.mp4`, `-2-` jadi `k4.mp4`.
2. `npm i three @fontsource/poppins` dalam `work/`; render setiap babak: `node r3d.js <babak> 0 <saat> 30 c/<babak>.mp4`. Tempoh setiap babak ada dalam `dur` di `mk.py`.
3. Untuk video N: buat folder `wN/` (setara `work/`), salin `ov.html rov.js build.py music.py`, pautkan `c` dan `node_modules`, salin `fix-N.json` sebagai `fix.json`.
4. `python3 work/mk.py N wN`, kemudian dalam `wN/`: `python3 music.py; node rov.js; python3 build.py` menghasilkan `out.mp4`.

`fix.json` membuang bingkai kad atau orang lain di hujung klip sumber.
