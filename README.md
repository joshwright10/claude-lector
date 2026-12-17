<h1 align="center">
  <img src="docs/brand/lockup-horizontal-reversed-tile.svg" alt="Lector" width="360">
</h1>

Reads Claude's replies out loud in [Claude Code](https://claude.com/claude-code) with a natural voice that runs on your Mac. Nothing leaves your machine.

## Features

- Local [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) voice, 28 English voices. macOS `say` is the fallback.
- Tables are read as "See table." and code as "See code."
- Gapless playback. Pause and resume are instant and exact.
- Previous and next sentence or line, and a 1x, 1.2x, 1.5x, 2x speed button.
- Per-session auto-read toggle, off by default.
- Sessions take turns: a reading in another session waits, showing "Waiting for another reading", until the one playing finishes or is paused or stopped.
- Pauses while you hold space to dictate, and resumes about 4 seconds after you stop talking.
- Follow along: a `▸` cursor moves through the transcript and the current sentence is highlighted.

## Requirements

- macOS on Apple Silicon (Intel and Linux are untested)
- Claude Code with mod support (developed on 2.1.345 to 2.1.348)
- Python 3.11 to 3.13, not 3.14 or later (`brew install python@3.12`)
- About 520 MB of disk
- A [Nerd Font](https://www.nerdfonts.com/) for the button icons (optional, see **Button icons**)

## Install

Ask Claude Code:

> Install the lector plugin from joshwright10/claude-lector, then run its `scripts/setup.sh`.

Or do it by hand:

```
/plugin install lector --marketplace joshwright10/claude-lector
```

```bash
git clone https://github.com/joshwright10/claude-lector.git
bash claude-lector/scripts/setup.sh
```

Setup is safe to re-run. It creates a private Python environment in `~/.claude/lector/venv`, installs [`requirements.txt`](requirements.txt), downloads the two Kokoro model files (about 350 MB) with SHA-256 checks, runs the self-test and prints your audio output.

When Claude has replied, press **Speak** in the row above the prompt.

## Using it

| Button | What it does |
|---|---|
| **Speak** | Read the latest reply from the start |
| **Pause** / **Resume** | Stop and continue from the exact spot |
| **< Line** / **Line >** | Previous or next line |
| **< Sentence** / **Sentence >** | Previous or next sentence |
| **Stop** | End the reading |
| **1.2x** | Cycle the speed for this session |
| **Auto-read** | Read every new reply for this session |

A new reply resets the row to **Speak**, unless something is reading and the reply answers an agent or task notification. The row shows from the start of a session, and **Speak** appears after the first reply.

## Configure

`/config` in Claude Code, then pick **lector**. Changes apply straight away. They are stored under `pluginConfigs` in your settings file.

| Setting | Default | |
|---|---|---|
| **Voice** | `bm_fable` | A Kokoro voice: `bm_` British male, `bf_` British female, `am_` American male, `af_` American female |
| **Speed** | `1.2` | Starting speed: `1`, `1.2`, `1.5` or `2` |
| **Pause for dictation** | `on` | Pause while you hold space to dictate |
| **Stop when you send a message** | `on` | `off`: reading carries on after you send a message. Agent and task notifications never stop it |
| **Follow along** | `sentence` | `sentence`: cursor and highlight. `cursor`: cursor only. `off` |
| **Button icons** | `on` | Nerd Font icons. `off` for text buttons |

```json
{
  "pluginConfigs": {
    "lector@lector": {
      "options": { "voice": "bm_fable", "speed": "1.2", "pauseOnDictation": "on", "stopOnMessage": "on", "followAlong": "sentence", "icons": "on" }
    }
  }
}
```

To compare voices, run `~/.claude/lector/venv/bin/python scripts/make_samples.py` from the repo. It opens a page with every voice.

## How it works

```
Claude Code -> mod (hooks/register.tsx) --unix socket--> player (player/player.py) -> speakers
```

- The mod draws the row, keeps state, and sends commands to the player.
- Each session has its own player: a background Python process started by the first Speak. It stays up for 30 minutes after a reading ends, so the next Speak skips the model load. It voices sentences ahead with Kokoro and feeds one [sounddevice](https://python-sounddevice.readthedocs.io/) stream, so pausing just stops feeding it.
- Players in different sessions share a lock file, so only one is audible at a time.
- Follow along maps each spoken sentence back to its place in the reply's Markdown. The active sentence is drawn as inline code, the one coloured style Markdown gives, with its marks removed for that time.
- Dictation pause: Claude Code sends a few space key repeats, then streams the words into the prompt. Lector pauses on the repeats and resumes when the dictated text has been quiet for 4 seconds. This is a heuristic.

## Tools and licences

Installed on your machine by `scripts/setup.sh`, not included here.

| Tool | Used for | Licence |
|---|---|---|
| [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) | Voice model | Apache 2.0 |
| [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) | Runs Kokoro; source of the model and voices files | MIT |
| [ONNX Runtime](https://onnxruntime.ai/) | Runs the model | MIT |
| [sounddevice](https://python-sounddevice.readthedocs.io/) | Audio output | MIT |
| [soundfile](https://python-soundfile.readthedocs.io/) | Reads `say` fallback audio | BSD 3-Clause |
| [NumPy](https://numpy.org/) | Audio buffers | BSD 3-Clause |
| [phonemizer](https://github.com/bootphon/phonemizer) and [espeak-ng](https://github.com/espeak-ng/espeak-ng) | Text to sounds, pulled in by kokoro-onnx | **GPL-3.0-or-later** |

Lector is MIT and copies no code from these. The GPL packages go into your own private environment, so read their licences before redistributing a bundle. I found no separate licence for `voices-v1.0.bin`; it comes from the Apache 2.0 Kokoro project, but that is an inference.

## Troubleshooting

- **"Lector is not set up"**: run `scripts/setup.sh`.
- **Speak does nothing**: check Python sees an output device with `~/.claude/lector/venv/bin/python -c "import sounddevice; print(sounddevice.query_devices(kind='output'))"`.
- **Robotic voice**: the Kokoro files are missing, so it fell back to `say`. Re-run setup.
- **Certificate errors in setup**: set `PIP_CERT=/path/to/ca-bundle.pem` and re-run.
- **Empty boxes on buttons**: use a Nerd Font or set **Button icons** to `off`.
- **Audio stays on the old speakers after plugging in headphones**: Stop, then Speak.
- **No pause when dictating**: hold space in the prompt and check **Pause for dictation** is `on`.

## Limitations

- English voices only.
- The transcript does not scroll to follow the reading. The highlight is a guess from the audio position and can be a word off.
- Sentences with a table bar, angle bracket or line break get the cursor only.
- Dictation relies on how Claude Code behaves today. A pause longer than 4 seconds while dictating can resume the reading early.
- Speed changes apply from the next sentence.
- Waiting readings are not strictly first come, first served. A paused reading gives up its turn and waits again on resume.

## Development

See [AGENTS.md](AGENTS.md) for the layout and checks, and [CONTRIBUTING.md](CONTRIBUTING.md) for commits and releases.

## Uninstall

```
/plugin uninstall lector
```

```bash
rm -rf ~/.claude/lector
```

## Credits

The logo and brand kit in [docs/brand](docs/brand) were made with [Brand Studio](https://zepedro.com/plugins/brand-studio/) by José Silva (MIT).

## Licence

MIT. See [LICENSE](LICENSE).
