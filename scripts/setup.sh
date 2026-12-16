#!/usr/bin/env bash
# One-time setup for Lector: a private Python environment, the audio and voice libraries, and the
# Kokoro voice model. Everything goes into ~/.claude/lector. Safe to run again: it only fetches what is missing.
set -euo pipefail

LECTOR_HOME="${LECTOR_HOME:-$HOME/.claude/lector}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RELEASE="https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0"
MODEL="kokoro-v1.0.onnx"
MODEL_SHA="7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5"   # 325,532,387 bytes
VOICES="voices-v1.0.bin"
VOICES_SHA="bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d"  # 28,214,398 bytes

step() { printf '\n==> %s\n' "$*"; }
sha() { shasum -a 256 "$1" | cut -d' ' -f1; }

if [ "$(uname -s)" != "Darwin" ]; then
  echo "Note: Lector is only tested on macOS. Continuing anyway." >&2
fi

step "Looking for Python"
PY=""
for candidate in python3.12 python3.11 python3.13; do
  if command -v "$candidate" >/dev/null 2>&1; then PY="$(command -v "$candidate")"; break; fi
done
if [ -z "$PY" ]; then
  echo "Python 3.12 was not found. Install it first, for example: brew install python@3.12" >&2
  exit 1
fi
echo "Using $PY ($("$PY" --version))"
case "$("$PY" --version)" in
  "Python 3.12."*) ;;
  *) echo "Note: Lector is tested with Python 3.12. Other versions may work but are untested." ;;
esac

step "Creating the private environment in $LECTOR_HOME/venv"
mkdir -p "$LECTOR_HOME/models"
[ -x "$LECTOR_HOME/venv/bin/python" ] || "$PY" -m venv "$LECTOR_HOME/venv"
"$LECTOR_HOME/venv/bin/pip" install --quiet -r "$HERE/requirements.txt"
echo "Libraries installed."

fetch() {  # fetch <file> <sha256>: download into the models folder unless it is already there and verified
  local file="$LECTOR_HOME/models/$1"
  if [ -f "$file" ] && [ "$(sha "$file")" = "$2" ]; then
    echo "$1 is already present and verified."
    return
  fi
  echo "Downloading $1 ..."
  rm -f "$file.part"
  curl -fL --retry 3 --progress-bar -o "$file.part" "$RELEASE/$1"
  if [ "$(sha "$file.part")" != "$2" ]; then
    rm -f "$file.part"
    echo "The checksum of $1 does not match, so it was deleted. Run this script again." >&2
    exit 1
  fi
  mv "$file.part" "$file"
}

step "Fetching the Kokoro voice files (about 350 MB, one time)"
fetch "$VOICES" "$VOICES_SHA"
fetch "$MODEL" "$MODEL_SHA"

step "Checking the player and your audio output"
"$LECTOR_HOME/venv/bin/python" -I "$HERE/player/player.py" selftest
"$LECTOR_HOME/venv/bin/python" -I - <<'PY'
import sounddevice
print("Default audio output:", sounddevice.query_devices(kind="output")["name"])
PY

cat <<EOF

Lector is set up.

Next:
  1. In Claude Code run: /plugin install lector --marketplace joshwright10/claude-lector
     (skip this if you already installed the plugin)
  2. Start a session and wait for Claude's first reply. A "Text to speech ->" row appears above the prompt.
  3. Press Speak.

To hear every voice before you choose one:
  $LECTOR_HOME/venv/bin/python $HERE/scripts/make_samples.py
EOF
