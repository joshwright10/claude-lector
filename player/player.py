#!/usr/bin/env python3
"""Lector player. Voices text sentence by sentence and streams it as one continuous audio stream.

Usage: player.py speak   (text on stdin; replaces any current reading)
       player.py pause | resume | stop | status
       player.py step sentence|line next|prev
       player.py speed X        (0.5 to 2, for the current reading)
Each command prints one JSON line: {"state": idle|playing|paused|done, "pos", "total", "isFinal", "speed"}.
A background daemon owns playback; commands reach it over a unix socket. The daemon needs the venv
(numpy, soundfile, sounddevice, kokoro-onnx); the commands themselves need only the standard library.
"""
import json, os, re, socket, subprocess, sys, tempfile, threading, time

DIR = os.environ.get("LECTOR_HOME", os.path.expanduser("~/.claude/lector"))  # venv, models and the socket live here
RUN_DIR = os.environ.get("LECTOR_RUN_DIR", DIR)  # the socket; tests point it elsewhere
_SESSION = re.sub(r"[^0-9a-zA-Z]", "", os.environ.get("LECTOR_SESSION", ""))[:8]  # one player per session
SOCK = os.path.join(RUN_DIR, f"p-{_SESSION}.sock" if _SESSION else "p.sock")  # short path: unix socket paths cap near 100 bytes
VOICE = os.environ.get("LECTOR_SAY_VOICE", "Samantha")  # macOS `say` fallback voice
RATE = os.environ.get("LECTOR_SAY_RATE", "175")  # `say` words per minute at speed 1
KOKORO_VOICE = os.environ.get("LECTOR_VOICE", "bm_fable")
ENGINE = os.environ.get("LECTOR_ENGINE", "auto")  # auto: Kokoro when installed, else say; say: always say
SR = 24000  # the stream's sample rate; Kokoro's own
PAUSE_SENTENCE = 0.15  # seconds of silence after each sentence
PAUSE_LINE = 0.4  # and after the last sentence of a line
SILENCE = 0.01  # sample level below which a voice file counts as silent
IDLE_EXIT_S = 1800  # a finished reading keeps its player this long, so Previous still works
MODELS = os.path.join(DIR, "models")
VENV_PY = os.path.join(DIR, "venv", "bin", "python")
DEVNULL = subprocess.DEVNULL


def get_speed() -> float:
    """Playback speed the mod passes in LECTOR_SPEED (0.5 to 2), else 1.2."""
    try:
        return max(0.5, min(2.0, float(os.environ.get("LECTOR_SPEED", ""))))
    except ValueError:
        return 1.2


def clean(md: str) -> str:
    """Markdown to speakable text. Tables and code blocks become one spoken cue each."""
    out, in_code, in_table = [], False, False
    for line in md.splitlines():
        if line.lstrip().startswith("```"):
            if not in_code:
                out.append("See code.")
            in_code = not in_code
            continue
        if in_code:
            continue
        s = line.strip()
        if s.startswith("|") and s.endswith("|"):
            if not in_table:
                out.append("See table.")
            in_table = True
            continue
        in_table = False
        line = re.sub(r"^\s*#{1,6}\s*", "", line)
        line = re.sub(r"^\s*>\s?", "", line)
        line = re.sub(r"^\s*[-*+]\s+(\[[ xX]\]\s+)?", "", line)
        line = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", line)
        line = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", line)
        line = re.sub(r"https?://\S+", "link", line)
        line = re.sub(r"[*_`~]+", "", line)
        out.append(line)
    return "\n".join(out).strip()


def chunks_of(text: str) -> list:
    """(sentence, line number) pairs, so stepping works by sentence or by line."""
    out = []
    for ln, para in enumerate(text.split("\n")):
        if not re.search(r"\w", para):
            continue
        out += [(s, ln) for s in re.split(r"(?<=[.!?:;])\s+", para.strip()) if re.search(r"\w", s)]
    return out


def target(lines: list, cur: int, elapsed: float, unit: str, direction: str) -> int:
    """Chunk to jump to. len(lines) means past the end. Like a music player, prev first
    restarts the current sentence or line when more than 2 s into it."""
    n = len(lines)
    if unit == "sentence":
        if direction == "next":
            return min(cur + 1, n)
        return cur if elapsed > 2 and cur < n else max(cur - 1, 0)
    starts = [i for i in range(n) if i == 0 or lines[i] != lines[i - 1]]
    if direction == "next":
        return next((i for i in starts if i > cur), n)
    here = max((i for i in starts if i <= min(cur, n - 1)), default=0)
    if cur > here or elapsed > 2:
        return here
    return max((i for i in starts if i < here), default=0)


def _walk(raw: str, i: int, toks: list):
    """From index i (just after a matched word) over the next words, skipping punctuation, Markdown marks and link
    targets between them. Returns the index after the last word, or None when the words do not follow."""
    for t in toks:
        while i < len(raw) and not raw[i].isalnum():
            if raw[i] == "(" and raw[i - 1] == "]":  # a link target: [text](url)
                j = raw.find(")", i)
                if j < 0:
                    return None
                i = j + 1
            else:
                i += 1
        if not raw.startswith(t, i) or re.match(r"\w", raw[i + len(t):i + len(t) + 1]):
            return None
        i += len(t)
    return i


def locate(raw: str, sentence: str, at: int):
    """(start, end) of a spoken sentence in the Markdown source, searching from index `at`, or None."""
    toks = re.findall(r"\w+", sentence)
    if not toks:
        return None
    pos = at
    while True:
        m = re.compile(r"\b" + re.escape(toks[0]) + r"\b").search(raw, pos)
        if not m:
            return None
        end = _walk(raw, m.end(), toks[1:])
        if end is not None:
            start = m.start()
            while start > 0 and raw[start - 1] in "`*_~[(\"'":  # opening marks belong to the sentence
                start -= 1
            while end < len(raw):
                if raw.startswith("](", end):  # a link target after the last word
                    j = raw.find(")", end)
                    end = j + 1 if j > 0 else end + 1
                elif raw[end] in ".!?:;`*_~])\"'":
                    end += 1
                else:
                    break
            return start, end
        pos = m.start() + 1


def spans_of(raw: str, sentences: list) -> list:
    """For each spoken sentence: [start, end, isPlain] in the Markdown source, or None when it is not there
    (the spoken "See table." and "See code." cues). isPlain: no Markdown marks inside, so it can be wrapped."""
    out, at = [], 0
    for s in sentences:
        hit = None if s in ("See table.", "See code.") else locate(raw, s, at)
        if hit:
            at = hit[1]
            out.append([hit[0], hit[1], not re.search(r"[`*_\[\]|<>~]", raw[hit[0]:hit[1]])])
        else:
            out.append(None)
    return out


def shape(samples, rate: int, pause: float):
    """Mono float32 at SR: resampled, silence trimmed from both ends, then a fixed pause added.
    Voices end sentences with up to half a second of silence (bm_fable); a fixed pause is steadier."""
    import numpy as np
    x = np.asarray(samples, dtype=np.float32)
    if x.ndim > 1:
        x = x.mean(axis=1)
    if rate != SR:
        x = np.interp(np.linspace(0, len(x), int(len(x) * SR / rate), endpoint=False),
                      np.arange(len(x)), x).astype(np.float32)
    loud = np.flatnonzero(np.abs(x) > SILENCE)
    if len(loud):
        x = x[max(loud[0] - int(0.03 * SR), 0):loud[-1] + 1]
    return np.concatenate([x, np.zeros(int(pause * SR), dtype=np.float32)])


def say_engine():
    """synth(text, speed, pause) with macOS say: the fallback voice."""
    import soundfile

    def synth(text, speed, pause):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "s.aiff")
            subprocess.run(["say", "-v", VOICE, "-r", str(int(int(RATE) * speed)), "-o", path, "-f", "-"],
                           input=text.encode(), capture_output=True)
            x, r = soundfile.read(path, dtype="float32")
        return shape(x, r, pause)
    return synth


def kokoro_engine():
    """Same shape as say_engine, or None when Kokoro is not installed or fails to load."""
    if ENGINE == "say":
        return None
    try:
        from kokoro_onnx import Kokoro
        k = Kokoro(os.path.join(MODELS, "kokoro-v1.0.onnx"), os.path.join(MODELS, "voices-v1.0.bin"))
    except Exception:
        return None

    def synth(text, speed, pause):
        lang = "en-gb" if KOKORO_VOICE.startswith("b") else "en-us"  # b* voices are British: they need British phonemes
        x, r = k.create(text, voice=KOKORO_VOICE, speed=speed, lang=lang)
        return shape(x, r, pause)
    return synth


def default_output():
    """CoreAudio's current default output device id, or None. Read directly: PortAudio caches its device list."""
    import ctypes
    try:
        ca = ctypes.CDLL("/System/Library/Frameworks/CoreAudio.framework/CoreAudio")
        addr = (ctypes.c_uint32 * 3)(0x644F7574, 0x676C6F62, 0)  # 'dOut', 'glob', main element
        dev, size = ctypes.c_uint32(), ctypes.c_uint32(4)
        ok = ca.AudioObjectGetPropertyData(1, ctypes.byref(addr), 0, None, ctypes.byref(size), ctypes.byref(dev)) == 0
        return dev.value if ok else None
    except Exception:
        return None


class Player:
    """Voices sentences ahead of the play position and feeds them to one open audio stream.
    Pause just stops feeding it, so pause, resume and stepping are instant and exact."""

    def __init__(self, chunks: list, synth=None, open_stream: bool = True, queued: bool = False):
        import numpy as np
        self.np = np
        self.chunks = [t for t, _ in chunks]
        self.lines = [ln for _, ln in chunks]
        self.audio = [None] * len(chunks)  # voiced sentences: float32 arrays at SR
        self.spd = [0.0] * len(chunks)  # the speed each was voiced at
        self.pad = [0] * len(chunks)  # samples of silence ending each sentence, to tell where speech stops
        self.idx = 0  # sentence being played; len(chunks) when finished
        self.off = 0  # samples of it already played
        self.rate = get_speed()
        self.paused = False
        self.queued = queued  # waiting for another session's reading to finish: voiced, but silent
        self.stopped = False
        self.cv = threading.Condition()
        self.stream = None
        if open_stream:
            self._open()
            threading.Thread(target=self._follow_device, daemon=True).start()
        threading.Thread(target=self._voice, args=(synth,), daemon=True).start()

    def _open(self, refresh: bool = False):
        import sounddevice
        if refresh:  # PortAudio only sees the new default device after a restart
            sounddevice._terminate()
            sounddevice._initialize()

        def callback(outdata, frames, time_info, status):
            outdata[:, 0] = self.fill(frames)
        self.stream = sounddevice.OutputStream(samplerate=SR, channels=1, dtype="float32", callback=callback)
        self.stream.start()

    def _follow_device(self):
        """Moves the stream to the new default output (AirPods in or out); the play position is kept."""
        dev = default_output()
        while not self.stopped:
            time.sleep(1)
            now = default_output()
            if now is None or now == dev:
                continue
            dev = now
            try:
                self.stream.stop()
                self.stream.close()
                self._open(refresh=True)
            except Exception:  # a failed switch leaves the old stream; the next change tries again
                pass

    def _voice(self, synth):
        synth = synth or kokoro_engine() or say_engine()
        n = len(self.chunks)
        while True:
            with self.cv:
                while True:
                    if self.stopped:
                        return
                    # the nearest sentence from the play position on that is not voiced at this speed yet
                    i = next((k for k in range(self.idx, n) if self.audio[k] is None or self.spd[k] != self.rate), None)
                    if i is not None:
                        rate = self.rate
                        break
                    self.cv.wait()
            ends_line = i + 1 == n or self.lines[i + 1] != self.lines[i]
            pause = PAUSE_LINE if ends_line else PAUSE_SENTENCE
            try:
                a = synth(self.chunks[i], rate, pause)
            except Exception:  # one bad sentence must not end the reading
                a = self.np.zeros(0, dtype="float32")
            with self.cv:
                if i != self.idx or self.off == 0:  # never swap the audio under a sentence being played
                    self.audio[i] = a
                    self.pad[i] = int(pause * SR)
                self.spd[i] = rate

    def fill(self, frames: int):
        """The next `frames` samples to play: silence while paused, finished, or waiting for a sentence."""
        out = self.np.zeros(frames, dtype="float32")
        with self.cv:
            if self.paused or self.queued or self.stopped:
                return out
            pos = 0
            while pos < frames and self.idx < len(self.chunks):
                a = self.audio[self.idx]
                if a is None:
                    break
                n = min(frames - pos, len(a) - self.off)
                out[pos:pos + n] = a[self.off:self.off + n]
                pos += n
                self.off += n
                if self.off >= len(a):
                    self.idx += 1
                    self.off = 0
        return out

    def pause(self):
        with self.cv:
            self.paused = True

    def resume(self):
        with self.cv:
            self.paused = False

    def set_queued(self, queued: bool):
        with self.cv:
            self.queued = queued

    def set_speed(self, rate: float):
        with self.cv:  # the sentence playing finishes as it is; the ones after are voiced again at the new speed
            self.rate = rate
            self.cv.notify_all()

    def step(self, unit: str, direction: str):
        with self.cv:
            t = target(self.lines, self.idx, self.off / SR, unit, direction)
            self.idx, self.off = min(t, len(self.chunks)), 0
            self.cv.notify_all()

    def stop(self):
        with self.cv:
            self.stopped = True
            self.cv.notify_all()
        if self.stream:
            self.stream.stop()
            self.stream.close()

    def status(self) -> dict:
        with self.cv:
            n = len(self.chunks)
            total = sum(len(a) for a in self.audio if a is not None) / SR
            pos = (sum(len(self.audio[j]) for j in range(min(self.idx, n)) if self.audio[j] is not None) + self.off) / SR
            done = self.idx >= n
            a = self.audio[self.idx] if self.idx < n else None
            frac = 0.0 if a is None else min(1.0, self.off / max(len(a) - self.pad[self.idx], 1))
            return {"state": "done" if done else "paused" if self.paused or self.queued else "playing", "queued": self.queued and not self.paused and not done,
                    "pos": round(pos, 1), "total": round(total, 1), "idx": self.idx, "frac": round(frac, 2),
                    "isFinal": all(self.audio[k] is not None and self.spd[k] == self.rate for k in range(min(self.idx, n), n)),
                    "speed": self.rate}


def gate(p):
    """Holds a lock shared by all sessions while this reading is audible, so readings play one at a time."""
    import fcntl
    with open(os.path.join(RUN_DIR, "audio.lock"), "a") as f:
        while not p.stopped:
            while not p.stopped:
                try:
                    fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except OSError:
                    time.sleep(0.05)
            else:
                return
            p.set_queued(False)
            while not p.stopped and p.idx < len(p.chunks) and not p.paused:
                time.sleep(0.05)
            p.set_queued(True)  # silent from here: resuming or stepping back waits for the lock again
            fcntl.flock(f, fcntl.LOCK_UN)
            while not p.stopped and (p.idx >= len(p.chunks) or p.paused):
                time.sleep(0.05)


_synth = None
_synth_lock = threading.Lock()


def shared_synth(text, speed, pause):
    """One voice engine for every reading this daemon plays; loaded on first use, and one sentence at a time."""
    global _synth
    with _synth_lock:
        if _synth is None:
            _synth = kokoro_engine() or say_engine()
        return _synth(text, speed, pause)


def begin(raw: str):
    """Starts a reading and returns (player, spans), or (None, None) when there is nothing to say."""
    chunks = chunks_of(clean(raw))
    if not chunks:
        return None, None
    p = Player(chunks, synth=shared_synth, queued=True)  # raises when there is no audio output
    threading.Thread(target=gate, args=(p,), daemon=True).start()
    for _ in range(20):  # an unclaimed lock is taken at once: do not report a wait
        if not p.queued:
            break
        time.sleep(0.01)
    return p, spans_of(raw, [t for t, _ in chunks])


def daemon():
    """Plays one reading at a time and stays up between them, so the next one skips the model load."""
    global KOKORO_VOICE
    p, spans = begin(sys.stdin.read())
    if p is None:
        return
    os.makedirs(RUN_DIR, exist_ok=True)
    if os.path.exists(SOCK):
        os.unlink(SOCK)
    srv = socket.socket(socket.AF_UNIX)
    srv.bind(SOCK)
    srv.listen(4)
    srv.settimeout(5)
    idle_since = None
    try:
        while True:
            try:
                conn, _ = srv.accept()
            except socket.timeout:
                if p is None or p.status()["state"] == "done":
                    idle_since = idle_since or time.monotonic()
                    if time.monotonic() - idle_since > IDLE_EXIT_S:
                        break
                else:
                    idle_since = None
                continue
            with conn:
                try:
                    req = json.loads(conn.makefile().readline() or "{}")
                except ValueError:
                    continue
                cmd = req.get("cmd")
                idle = {"state": "idle", "speed": get_speed()}
                if cmd == "speak":
                    if p:
                        p.stop()
                    KOKORO_VOICE = req.get("voice") or KOKORO_VOICE
                    os.environ["LECTOR_SPEED"] = str(req.get("speed") or get_speed())
                    try:
                        p, spans = begin(req.get("text", ""))
                        reply = {**(p.status() if p else {"state": "idle", "speed": get_speed()}), "spoke": True}
                    except Exception:
                        p = spans = None
                        reply = {**idle, "spoke": True, "error": "No audio output is available."}
                elif p is None:
                    reply = {**idle, "speed": req.get("value", get_speed())} if cmd == "speed" else idle
                else:
                    if cmd == "pause":
                        p.pause()
                    elif cmd == "resume":
                        p.resume()
                    elif cmd == "speed":
                        p.set_speed(float(req["value"]))
                    elif cmd == "step":
                        p.step(req["unit"], req["direction"])
                    elif cmd == "stop":
                        p.stop()
                        p = spans = None
                    reply = idle if p is None else p.status()
                    if cmd == "outline" and p:
                        reply["spans"] = spans
                conn.sendall((json.dumps(reply) + "\n").encode())
    finally:
        if p:
            p.stop()
        srv.close()
        if os.path.exists(SOCK):
            os.unlink(SOCK)


def call(req: dict, timeout: float = 3.0):
    s = socket.socket(socket.AF_UNIX)
    s.settimeout(timeout)
    try:
        s.connect(SOCK)
        s.sendall((json.dumps(req) + "\n").encode())
        return json.loads(s.makefile().readline())
    except (OSError, ValueError):
        return None
    finally:
        s.close()


def speak(text: str):
    if not os.path.exists(VENV_PY):  # the venv holds the audio libraries and Kokoro
        return {"state": "idle", "speed": get_speed(),
                "error": "Lector is not set up yet. Run scripts/setup.sh from the repository (see the README)."}
    r = call({"cmd": "speak", "text": text, "voice": KOKORO_VOICE, "speed": get_speed()}, timeout=10)
    if r and r.get("spoke"):  # the running player took it
        return r
    if r is None and os.path.exists(SOCK):
        os.unlink(SOCK)  # stale socket from a crashed daemon
    elif r is not None:
        call({"cmd": "stop"})  # a player from an older version: it ignores speak, so stop it and start afresh
        for _ in range(30):  # the old daemon removes its socket as it exits
            if not os.path.exists(SOCK):
                break
            time.sleep(0.1)
    d = subprocess.Popen([VENV_PY, "-I", os.path.abspath(__file__), "daemon"],
                         stdin=subprocess.PIPE, stdout=DEVNULL, stderr=DEVNULL,
                         start_new_session=True)
    d.stdin.write(text.encode())
    d.stdin.close()
    for _ in range(50):
        st = call({"cmd": "status"})
        if st:
            return st
        time.sleep(0.1)
    return {"state": "idle", "speed": get_speed(),
            "error": "The player did not start. Run scripts/setup.sh again and see Troubleshooting in the README."}


def selftest():
    md = "## Hi\n\nSee [docs](http://x.io) **now**.\n\n| a | b |\n|---|---|\n| 1 | 2 |\n\n```sh\nrm -rf /\n```\n\n- one\n- two"
    assert clean(md) == "Hi\n\nSee docs now.\n\nSee table.\n\nSee code.\n\none\ntwo", clean(md)
    assert chunks_of("A one. B two!\n\n\nC three") == [("A one.", 0), ("B two!", 0), ("C three", 3)]
    assert len(chunks_of("word. " * 200)) == 200
    L = [0, 0, 0, 3, 3, 5]  # three lines of 3, 2 and 1 sentences
    t = target
    assert [t(L, 1, 0, "sentence", "next"), t(L, 5, 0, "sentence", "next")] == [2, 6]
    assert [t(L, 2, 0, "sentence", "prev"), t(L, 2, 5, "sentence", "prev"), t(L, 0, 0, "sentence", "prev")] == [1, 2, 0]
    assert [t(L, 1, 0, "line", "next"), t(L, 3, 0, "line", "next"), t(L, 5, 0, "line", "next")] == [3, 5, 6]
    assert [t(L, 4, 0, "line", "prev"), t(L, 3, 0, "line", "prev"), t(L, 3, 9, "line", "prev"), t(L, 0, 0, "line", "prev")] == [3, 0, 3, 0]
    assert t(L, 6, 0, "line", "prev") == 5  # finished: back to the last line
    raw = "## Plan\n\nSee [docs](http://x.io/a) and **bold** text. Second `code` one.\n\n- A list item here.\n\n```sh\nls\n```\n\nLast one."
    sents = [t for t, _ in chunks_of(clean(raw))]
    assert sents == ["Plan", "See docs and bold text.", "Second code one.", "A list item here.", "See code.", "Last one."], sents
    sp = spans_of(raw, sents)
    assert [raw[a:b] for a, b, _ in (x for x in sp if x)] == ["Plan", "See [docs](http://x.io/a) and **bold** text.",
                                                              "Second `code` one.", "A list item here.", "Last one."]
    edge = "- **Setup:** copy it and remove `~/.claude/old`. Done.\n- `code` first, see [the docs](https://x.io/a)."
    es = [t for t, _ in chunks_of(clean(edge))]
    assert [edge[a:b] for a, b, _ in spans_of(edge, es)] == ["**Setup:**", "copy it and remove `~/.claude/old`.", "Done.", "`code` first, see [the docs](https://x.io/a)."]   # marks at both edges stay inside
    assert [x[2] if x else None for x in sp] == [True, False, False, True, None, True]   # markup inside: not plain; code cue: not found
    assert spans_of("Same. Same.", ["Same.", "Same."]) == [[0, 5, True], [6, 11, True]]   # repeats are found in order
    assert spans_of("nothing here", ["Absent words."]) == [None]
    import ast, builtins  # every name the code reads must be defined somewhere in this file
    tree = ast.parse(open(__file__).read())
    known = set(dir(builtins)) | {"__file__"}
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            known.add(n.name)
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            known |= {a.asname or a.name.split(".")[0] for a in n.names}
        elif isinstance(n, ast.Name) and not isinstance(n.ctx, ast.Load):
            known.add(n.id)
        elif isinstance(n, ast.arg):
            known.add(n.arg)
        elif isinstance(n, ast.ExceptHandler) and n.name:
            known.add(n.name)
    missing = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)} - known
    assert not missing, f"undefined names: {sorted(missing)}"
    try:
        import numpy as np
    except ImportError:
        print("selftest ok (audio checks skipped: run it with the venv python for those)")
        return
    # The audio core with a fake voice and no sound card: 1, 2 and 1 tenths of a second of "1.0" samples.
    p = Player([("a", 0), ("bb", 0), ("c", 1)], synth=lambda text, speed, pause: np.ones(int(0.1 * SR) * len(text), dtype="float32"),
               open_stream=False)
    for _ in range(100):
        if p.status()["isFinal"]:
            break
        time.sleep(0.02)
    total = int(0.4 * SR)
    assert p.status()["total"] == 0.4 and p.status()["state"] == "playing"
    a = p.fill(5000)
    assert a.all() and len(a) == 5000                                      # gapless across the sentence boundary
    p.pause()
    assert not p.fill(100).any() and p.status()["pos"] == round(5000 / SR, 1)  # silent, position kept
    p.resume()
    b = p.fill(total)                                                      # exactly the rest, then silence
    assert b[:total - 5000].all() and not b[total - 5000:].any() and p.status()["state"] == "done"
    p.step("line", "prev")
    assert p.status()["state"] == "playing" and p.status()["pos"] == 0.3   # back to the last line
    p.step("sentence", "prev")
    p.step("sentence", "prev")
    assert p.status()["pos"] == 0.0
    p.stop()
    q = Player([("a", 0)], synth=lambda text, speed, pause: np.ones(100, dtype="float32"), open_stream=False, queued=True)
    for _ in range(100):
        if q.status()["isFinal"]:
            break
        time.sleep(0.02)
    assert q.status()["state"] == "paused" and q.status()["queued"] and not q.fill(50).any()  # waits its turn, silently
    q.set_queued(False)
    assert q.status()["state"] == "playing" and q.fill(50).all()
    q.stop()
    print("selftest ok")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "daemon":
        daemon()
    elif cmd == "selftest":
        selftest()
    elif cmd == "speak":
        print(json.dumps(speak(sys.stdin.read())))
    else:
        req = {"cmd": cmd}
        if cmd == "step":
            req["unit"], req["direction"] = sys.argv[2], sys.argv[3]
        if cmd == "speed":
            req["value"] = max(0.5, min(2.0, float(sys.argv[2])))
        print(json.dumps(call(req) or {"state": "idle", "speed": req.get("value", get_speed())}))


if __name__ == "__main__":
    main()
