# AGENTS.md

Lector is a Claude Code mod that reads replies aloud. A TypeScript hooks module (the UI) talks over a unix socket to a Python daemon (the audio).

## Layout

| Path | What it is |
|---|---|
| `hooks/register.tsx` | The mod: buttons, state, dictation pause, follow-along |
| `player/player.py` | Player daemon and its command line. Python standard library plus the setup venv |
| `scripts/setup.sh` | One-time setup: venv, libraries, model download with checksums |
| `scripts/make_samples.py` | Voice sample page |
| `.claude-plugin/plugin.json` | Manifest and `/config` settings (`userConfig`) |
| `.claude-plugin/marketplace.json` | Makes the repo installable with `/plugin install` |
| `types/index.d.ts` | Types of the state the mod keeps |
| `release-please-config.json` | Release setup |

## Checks

Run both before opening a PR:

```bash
~/.claude/lector/venv/bin/python -I player/player.py selftest   # with the venv: audio checks too
claude plugin validate .
```

CI runs the selftest without the venv, a JSON check and `shellcheck scripts/setup.sh`. Do not run the selftest against the real socket: set `LECTOR_RUN_DIR` to a temp folder when testing the daemon.

## Rules

- Commits and PR titles are Conventional Commits. PRs are squash-merged. Do not edit `version` in `plugin.json` or `CHANGELOG.md`; release-please does.
- Do not commit or push to `main` directly. Open a PR.
- Settings come from `/config` (`userConfig`), never from env vars in a user's profile. `LECTOR_*` env vars are set by the mod for the player only.
- Mod state lives in `atom`s (`$.state`), not module variables, because a hot reload resets those. The `plugin` key is `lector`.
- Hooks must not throw: a failing `ui.render` hook is skipped and the feature vanishes. Message text must not contain control characters or colour escapes.
- Keep the player's per-sentence audio float32 mono at 24000 Hz. Pause works by not feeding the stream; keep it that way.
- No secrets, personal paths or employer names in the repo. It is public.
- Comments: one or two lines, only the non-obvious why.

## Behaviour worth knowing

- While dictating, Claude Code sends a few space key repeats and then only `prompt.change` events with `origin.kind` `engine`. Resume waits for those to go quiet.
- Each session has its own player and socket, `p-<first 8 characters of the session id>.sock`, chosen by `LECTOR_SESSION`. The player stays up between readings: `speak` sends the new text to it, so the voice model loads once. A player from an older version ignores `speak`; the client stops it and starts a new one.
- Readings from different sessions take turns through a shared lock file, `audio.lock` (`gate` in `player.py`). A waiting reading reports state `paused` with `queued: true`. Pausing or finishing gives the lock up; resuming waits for it again.
- Follow-along needs each spoken sentence located in the reply's Markdown (`spans_of` in `player.py`). "See table." and "See code." have no span.
