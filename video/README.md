# Video MR-26: "Apa Yang Membezakan Formulasi MR-26?"

- `mr26-perbezaan.mp4`: video siap, 1920×1080, 35 saat, 30fps, tanpa audio
- `mr26-perbezaan.html`: sumber animasi (buka dalam pelayar untuk pratonton)
- `render.js`: eksport ke MP4 (perlu Node, Playwright dan ffmpeg)
- `assets/`: gambar produk, ikon dan bahan (dipotong daripada gambar di mr-26.com)

## Babak
| Masa | Kandungan |
|---|---|
| 0–4s | Tajuk: "Apa Yang Membezakan Formulasi MR-26?" |
| 4–8s | Memperkenalkan MR-26™, Teknologi Metabolic Reset™ |
| 8–21s | Kenapa MR-26 Adalah Pilihan Terbaik? (4 poin, ayat asal laman) |
| 21–29s | Bahan Utama: Maxicuma™, Bitter Melon™, Liposomal Vitamin C™, Gingeren™ |
| 29–35s | Penutup: mr-26.com dan penafian |

## Render semula
```bash
cd video && node render.js mr26-perbezaan.mp4 30
```
