# SKRIP 10 AM — HyperFrames edit (MR26)

Video talking-head 1080x1920 (2:24) dengan caption BM ikut perkataan + grafik untuk setiap babak.

- `src/index.template.html` — reka bentuk & animasi (GSAP). Edit di sini.
- `transcript.json` — transkrip whisper (medium, BM) yang telah dibetulkan ejaan. Edit teks/masa caption di sini.
- `build.py` — jana `index.html` daripada template + transkrip: `python3 build.py`
- Video sumber `SKRIP 10 AM.mp4` (H.264) tidak dicommit (terlalu besar) — letak dalam folder ini sebelum preview/render.

```bash
python3 build.py
npx hyperframes check
npx hyperframes render -o renders/SKRIP-10AM-edit.mp4
```
