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

## Video 5: "60 hari dalam badan" (90 s)
`mr26-dalam-badan-5-60-hari-9x16.mp4`. Satu VO dari awal sampai habis, garis masa Hari 1, 7, 14, 30, 45–60, watak rangka lutsinar 3D, sari kata menyala setiap perkataan. Tiada rakaman orang sebenar.
- Susun: `python3 work/mk60.py wN`, kemudian langkah 4 di atas tetapi guna `build60.py` sebagai `build.py` (tanpa `fix.json`).
- Babak tambahan (saat): h_take 4, h_cap 2.8, h_run 5.5, h_stairs 2.2, h_sleep 3.5, h_wake 2.5, shield 4.6, cal 2.7, cal_x 3.3.
- Ayat "ada pengguna" merujuk testimoni Razin (2 minggu: badan ringan, naik tangga; sebulan: tidur nyenyak) dan komen WhatsApp (segar bila bangun tidur).
