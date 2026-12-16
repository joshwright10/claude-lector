# Lector

Lector reads Claude's replies out loud in [Claude Code](https://claude.com/claude-code), with a natural voice that runs entirely on your Mac. Nothing you hear or read leaves your machine.

A lector was the person a cigar factory hired to read to the workers while they worked. This does the same for your terminal session: keep working, keep listening.

It adds one row above the prompt:

```
Text to speech -> Last reply ready   Speak   Auto-read off   1.2x
```

While it is reading, the row shows Pause, the sentence and line buttons, and Stop. It never speaks by itself unless you switch on auto-read for that session.

## What you get

- **A natural local voice.** [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M), an open 82 million parameter voice model, with 28 English voices (British and American, male and female). The macOS `say` voice is the fallback if the model is not installed.
- **Tables and code are skipped.** A table is read as "See table." and a code block as "See code.", so you do not have to sit through them. Links are read as "link", and Markdown symbols are removed.
- **Continuous playback.** The reply is voiced sentence by sentence ahead of what you hear and fed into one audio stream, so there are no gaps between sentences. Pause and Resume are instant and continue from the exact spot.
- **Move by sentence or by line.** Previous and next sentence, previous and next line. Previous works like a music player: more than 2 seconds in, it restarts the current sentence or line first.
- **Speed.** One button cycles 1x, 1.2x, 1.5x and 2x. Speed uses the voice model's own speed setting, not a speed-up applied to the audio afterwards.
- **Auto-read, per session, off by default.** One toggle makes every reply in the current session read itself until you switch it off. A new session starts with it off.
- **It stays out of the way of dictation.** If you hold the spacebar to dictate with Claude Code's voice input, Lector pauses so the microphone does not hear it, and resumes about 4 seconds after you stop talking.
- **Follow along.** While it reads, a `▸` cursor moves along the words in the transcript, and the sentence is highlighted as inline code when it has no Markdown marks in it.

## Requirements

| You need | Notes |
|---|---|
| macOS | Developed and tested on Apple Silicon. Intel Macs and Linux are untested. |
| [Claude Code](https://claude.com/claude-code) with mod support | Developed with versions 2.1.345 to 2.1.348. |
| Python 3.12 | `brew install python@3.12`. 3.11 and 3.13 are tried if 3.12 is missing, but are untested. |
| About 520 MB of disk | 348 MB of voice files and about 170 MB of Python libraries. |
| An internet connection, once | To download the libraries and the voice files during setup. |
| An audio output device | Speakers or headphones. |
| A [Nerd Font](https://www.nerdfonts.com/) in your terminal (optional) | For the button icons. Without one, set the **Button icons** setting to `off` and the buttons show text. |
| Claude Code voice dictation (optional) | Only for the pause-while-dictating feature. |

## Install

Lector has two parts: the Claude Code plugin, and a one-time setup that installs the voice.

**1. Install the plugin.** At the prompt of a Claude Code session:

```
/plugin install lector --marketplace joshwright10/claude-lector
```

Answer `y` to add the marketplace, then choose a scope (user scope makes it available in every project). From a shell, the same thing is:

```bash
claude plugin install lector --marketplace joshwright10/claude-lector
```

**2. Run the one-time setup.** This installs the voice and the audio libraries into `~/.claude/lector`:

```bash
git clone https://github.com/joshwright10/claude-lector.git
cd claude-lector
bash scripts/setup.sh
```

Setup does the following, and is safe to run again:

1. Finds Python 3.12 and creates a private environment in `~/.claude/lector/venv`. Nothing is installed into your system Python.
2. Installs the libraries in [`requirements.txt`](requirements.txt) into that environment.
3. Downloads the two Kokoro model files (about 350 MB) from the [kokoro-onnx releases](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0) and checks each one against a SHA-256 checksum written in the script.
4. Runs the player's self-test and prints your default audio output.

**3. Use it.** Start a Claude Code session and wait for Claude's first reply. The "Text to speech ->" row appears above the prompt once there is a reply to read. Press **Speak**.

If you press Speak before running setup, Lector says so in a message instead of staying silent.

## Using it

| Button | What it does |
|---|---|
| **Speak** | Reads Claude's latest reply from the start. Shown when nothing is being read. |
| **Pause** and **Resume** | Stops and continues from the exact spot. |
| **< Line** and **Line >** | Previous or next line (a paragraph, bullet or heading). |
| **< Sentence** and **Sentence >** | Previous or next sentence. |
| **Stop** | Ends the reading. |
| **1.2x** | Cycles the speed through 1x, 1.2x, 1.5x and 2x for the current session. |
| **Auto-read off / on** | Reads every new reply by itself, for this session only. |

When Claude finishes a new reply, Lector resets, so the row offers **Speak** for the new reply. It does not carry on from the old one. With auto-read on, the new reply starts at once and replaces any reading still going.

The row is hidden until the first reply of a session. Auto-read is switched on from the same row, so it applies from the reply after you switch it on.

## Configure

Open `/config` in Claude Code, choose the **lector** plugin, and change its settings. They are saved in your Claude Code settings file under `pluginConfigs`, and a change takes effect straight away.

| Setting | Default | What it does |
|---|---|---|
| **Voice** | `bm_fable` | The Kokoro voice. `bm_` British male, `bf_` British female, `am_` American male, `af_` American female. 28 in total. |
| **Speed** | `1.2` | The speed each session starts at: `1`, `1.2`, `1.5` or `2`. The Speed button changes it for the current session only. |
| **Pause for dictation** | `on` | Pause while you dictate, and resume about 4 seconds after you stop talking. |
| **Follow along** | `sentence` | `sentence`: cursor plus sentence highlight. `cursor`: cursor only. `off`: nothing is drawn in the transcript. |
| **Button icons** | `on` | Nerd Font icons on the buttons. Set `off` for text only. |

The same settings written by hand, in `~/.claude/settings.json`:

```json
{
  "pluginConfigs": {
    "lector@lector": {
      "options": {
        "voice": "bm_fable",
        "speed": "1.2",
        "pauseOnDictation": "on",
        "icons": "on"
      }
    }
  }
}
```

**Choosing a voice.** From the cloned repository, run this to voice one sentence with every English voice and open a page where you can play them side by side:

```bash
~/.claude/lector/venv/bin/python scripts/make_samples.py
```

Then set **Voice** to the name you like. All the voices are already in the file setup downloaded, so there is nothing more to download.

## How it works

```
Claude Code ──► Lector mod (hooks/register.tsx) ──unix socket──► player daemon (player/player.py) ──► speakers
   reply            buttons, settings,                              voices sentences ahead,
   text             dictation pause                                 feeds one audio stream
```

- **The mod** is a Claude Code hooks module written in TypeScript. It keeps the latest reply, draws the row above the prompt, and sends commands to the player by running `player.py`.
- **The player** is a small background Python process, started by Speak. It splits the reply into sentences, voices them ahead of the play position with Kokoro, and writes the audio into a single [sounddevice](https://python-sounddevice.readthedocs.io/) output stream. Pausing just stops feeding the stream, so Pause, Resume and the step buttons are instant and exact.
- **Why not `afplay`?** The first version played each sentence with macOS `afplay`. Starting it costs 0.7 to 0.9 seconds each time, measured, so every sentence had a gap. One long-lived stream removed the gap.
- **Dictation.** In testing, Claude Code sent a mod only a few space-key repeats at the start of a dictation, no key events after that, and streamed the words into the prompt as you spoke. Lector pauses on the repeating space key and resumes when the dictated text has been quiet for 4 seconds. This is a heuristic, not an official signal. See Limitations.

## Tools and libraries

Everything below is installed on your machine by `scripts/setup.sh`. None of it is included in this repository.

| Tool | Used for | Licence |
|---|---|---|
| [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) | The voice model | Apache 2.0 |
| [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) | Runs Kokoro with ONNX Runtime; source of the downloaded model and voices files | MIT |
| [ONNX Runtime](https://onnxruntime.ai/) | Runs the model | MIT |
| [sounddevice](https://python-sounddevice.readthedocs.io/) (with PortAudio) | The continuous audio output stream | MIT |
| [soundfile](https://python-soundfile.readthedocs.io/) | Reads audio from the `say` fallback | BSD 3-Clause |
| [NumPy](https://numpy.org/) | Audio buffers | BSD 3-Clause |
| [phonemizer](https://github.com/bootphon/phonemizer) and [espeak-ng](https://github.com/espeak-ng/espeak-ng) | Turn text into sounds for Kokoro. Pulled in by kokoro-onnx. | **GPL-3.0-or-later** |
| macOS `say` | Fallback voice when the Kokoro files are missing | Part of macOS |

Notes on licences:

- Lector itself is MIT licensed. It does not contain or copy any code from the packages above.
- `phonemizer` and `espeak-ng` are GPL-3.0-or-later. They are installed by pip into your own private environment as dependencies of kokoro-onnx. If you redistribute a bundle that includes them, read their licences.
- I found no separate licence statement for `voices-v1.0.bin`. It comes from the Kokoro project, whose model is Apache 2.0, but that is an inference and not something the release page states.

## Troubleshooting

**A message says Lector is not set up.** Run `bash scripts/setup.sh` from the cloned repository.

**"The player did not start", or Speak does nothing.** Check that Python can see an audio output:

```bash
~/.claude/lector/venv/bin/python -c "import sounddevice; print(sounddevice.query_devices(kind='output'))"
```

If that fails, check your sound output in System Settings, then run `bash scripts/setup.sh` again.

**The voice sounds like the old robotic macOS voice.** The Kokoro files are missing or damaged, so Lector fell back to `say`. Run `bash scripts/setup.sh`; it re-downloads and verifies them.

**Setup fails with SSL or certificate errors.** This usually means a corporate proxy. Point pip at your certificate bundle, then run setup again: `export PIP_CERT=/path/to/ca-bundle.pem`. Downloads use `curl`, which uses the macOS keychain.

**Buttons show empty boxes.** Your terminal font is not a Nerd Font. Install one, or set **Button icons** to `off`.

**There is a 2 to 3 second wait before the first sound.** That is the model loading. After that, sentences are voiced faster than they play.

**Audio keeps coming out of the old speakers after I connect headphones.** The stream stays on the device it opened with. Press Stop and Speak again. (This is expected from how audio streams work, not tested.)

**It does not pause when I dictate.** Check that **Pause for dictation** is `on` and that you are holding the spacebar in the prompt. Lector looks for the key repeating within 150 milliseconds, which is how a held key behaves.

## Limitations

- English voices only, and tested on macOS with Apple Silicon only.
- Follow along does not scroll the transcript for you. A sentence with bold, links, code or other Markdown marks gets the cursor only, not the highlight. It is a guess from the audio position, so it can be a word off.
- The dictation pause relies on how Claude Code currently behaves while you dictate (key repeats, then streamed text). If that changes, the pause or the 4-second resume may stop working. If you pause for more than 4 seconds in the middle of dictating, it can resume while you are still talking.
- Speed changes apply from the next sentence. The sentence being read finishes at the old speed.
- The row appears only after the first reply of a session.

## Development

```bash
# Player logic, plus an audio check that needs no sound card (run with the setup environment)
~/.claude/lector/venv/bin/python player/player.py selftest

# Check the plugin and marketplace files the way Claude Code reads them
claude plugin validate .
```

Layout:

```
.claude-plugin/plugin.json        the plugin manifest and its settings (userConfig)
.claude-plugin/marketplace.json   makes this repository installable with /plugin install
hooks/register.tsx                the mod: buttons, state, dictation pause
player/player.py                  the player daemon and its command line
scripts/setup.sh                  one-time setup
scripts/make_samples.py           voice sample page
types/index.d.ts                  the types of the state the mod keeps
tsconfig.json                     for type-checking; it extends the type definitions Claude Code writes
                                  into .claude-plugin/types once it has loaded the plugin
```

To run the player's commands by hand, use the setup environment's Python: `~/.claude/lector/venv/bin/python player/player.py speak < some-text.txt`, then `status`, `pause`, `resume`, `step line next`, `speed 1.5`, `stop`.

## Releases

Versions follow [Semantic Versioning](https://semver.org/) and are cut from [Conventional Commits](https://www.conventionalcommits.org/). See [CONTRIBUTING.md](CONTRIBUTING.md). Releases are listed on the repository's Releases page, with a changelog in `CHANGELOG.md`.

## Uninstall

```
/plugin uninstall lector
```

```bash
rm -rf ~/.claude/lector
```

The second command removes the private environment and the voice files, about 520 MB.

## Licence

MIT. See [LICENSE](LICENSE). The voice model and the libraries it uses have their own licences, listed above.
