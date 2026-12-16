# Contributing

## Commits and versions

Commits follow [Conventional Commits](https://www.conventionalcommits.org/). The version is worked out from them, not edited by hand.

| Prefix | Example | Version bump (before 1.0) |
|---|---|---|
| `fix:` | `fix: resume after a long pause` | patch |
| `feat:` | `feat: add a sentence highlight` | minor |
| `feat!:` or a `BREAKING CHANGE:` footer | `feat!: rename a setting` | minor (major after 1.0) |
| `docs:`, `chore:`, `ci:`, `test:`, `refactor:` | `docs: fix a typo` | none |

Open pull requests against `main` and squash-merge them. The PR title must be a conventional commit, and a check enforces it.

## Releases

[release-please](https://github.com/googleapis/release-please) keeps a "release PR" open on `main`. It holds the next version and the changelog. Merging it creates the tag, the GitHub release, and updates `version` in `.claude-plugin/plugin.json` and `CHANGELOG.md`.

## Checks

```bash
python3 -I player/player.py selftest
claude plugin validate .
```
