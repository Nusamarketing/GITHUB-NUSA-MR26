#!/usr/bin/env python3
"""Build index.html from src/index.template.html + transcript.json (word-level captions)."""
import json, pathlib
here = pathlib.Path(__file__).parent
words = json.loads((here / "transcript.json").read_text())
slim = [{"text": w["text"], "start": round(w["start"], 3), "end": round(w["end"], 3)} for w in words]
html = (here / "src" / "index.template.html").read_text().replace("__WORDS__", json.dumps(slim, ensure_ascii=False).replace("</", "<\\/"))
(here / "index.html").write_text(html)
print(f"index.html written with {len(slim)} words")
