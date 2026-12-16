#!/usr/bin/env python3
"""Voices one sentence with every English Kokoro voice and opens a page to compare them.

Run it with the Lector environment's Python (setup.sh creates it):
    ~/.claude/lector/venv/bin/python scripts/make_samples.py
The page and the audio files are written to ~/.claude/lector/samples.
"""
import html, os, subprocess, sys

import soundfile
from kokoro_onnx import Kokoro

HOME = os.environ.get("LECTOR_HOME", os.path.expanduser("~/.claude/lector"))
OUT = os.path.join(HOME, "samples")
TEXT = "Here is a short sample of how this voice reads a reply. The change is in the second file, and all of the tests pass."
GROUPS = [("af_", "American, female"), ("am_", "American, male"), ("bf_", "British, female"), ("bm_", "British, male")]

os.makedirs(OUT, exist_ok=True)
kokoro = Kokoro(os.path.join(HOME, "models/kokoro-v1.0.onnx"), os.path.join(HOME, "models/voices-v1.0.bin"))
voices = sorted(v for v in kokoro.get_voices() if v.startswith(tuple(p for p, _ in GROUPS)))

sections = []
for prefix, title in GROUPS:
    rows = []
    for voice in (v for v in voices if v.startswith(prefix)):
        lang = "en-gb" if voice.startswith("b") else "en-us"  # British voices need British phonemes
        samples, rate = kokoro.create(TEXT, voice=voice, speed=1.0, lang=lang)
        soundfile.write(os.path.join(OUT, voice + ".wav"), samples, rate)
        rows.append(f'<div class="row"><code>{voice}</code><audio controls preload="none" src="{voice}.wav"></audio></div>')
        print("made", voice, flush=True)
    sections.append(f"<h2>{html.escape(title)}</h2>" + "".join(rows))

page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Lector: English voices</title>
<style>
body{{font:16px/1.5 -apple-system,system-ui,sans-serif;max-width:640px;margin:2rem auto;padding:0 1rem;color:#1b1b1b}}
h2{{margin:1.6rem 0 .4rem;font-size:1.05rem;border-bottom:1px solid #ccc;padding-bottom:.2rem}}
.row{{display:flex;align-items:center;gap:1rem;margin:.25rem 0}} code{{width:7.5rem}} audio{{flex:1;height:34px}} .note{{color:#555}}
</style></head><body>
<h1>Lector: English voices</h1>
<p class="note">The same sentence in every voice, at normal speed: <em>{html.escape(TEXT)}</em></p>
<p class="note">To use one, open <code>/config</code> in Claude Code, choose the <b>lector</b> plugin, and set <b>Voice</b> to the name on the left.</p>
{"".join(sections)}
</body></html>"""
path = os.path.join(OUT, "index.html")
open(path, "w").write(page)
print("Page written:", path)
if sys.platform == "darwin":
    subprocess.run(["open", path])
