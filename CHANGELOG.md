# Changelog

## 0.3.0

- New `history` command: finds public email addresses in commit authors, committers
  and co-authors, masked by default, with a `--mailmap` helper for rewriting

## 0.2.0

- One installable `atlas-tools` command
- Line numbers in every report, and `--json` output
- New `secrets` command that never prints the value it finds
- Skips Git-ignored and binary files
- Pre-commit hooks

### Changed

- `file-check` is now `check`, `clean-text` is now `fix`, `repo-summary` is now `summary`
- Tabs are no longer reported
