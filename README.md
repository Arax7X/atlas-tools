# Atlas Tools

Catch the small things before they reach a commit: stray whitespace, Windows line
endings, leftover merge markers and credentials.

One command, Python only, no dependencies.

## Install

```bash
pipx install git+https://github.com/Arax7X/atlas-tools
```

Or clone and run `./bin/atlas-tools`.

## Use

```bash
atlas-tools check            # report problems with file and line
atlas-tools fix --dry-run    # list what would change
atlas-tools fix              # fix whitespace and line endings
atlas-tools secrets          # look for keys, tokens and webhook URLs
atlas-tools summary          # branch, file types, uncommitted count
```

```console
$ atlas-tools check
app.py:1: trailing whitespace
app.py:2: merge conflict marker
2 problem(s) in 1 file(s)
```

Each command takes files or folders and defaults to the current one.
`check`, `secrets` and `summary` accept `--json`.

Exit codes: `0` clean, `1` problems found, `2` could not run.

## As a pre-commit hook

```yaml
repos:
  - repo: https://github.com/Arax7X/atlas-tools
    rev: v0.2.0
    hooks:
      - id: atlas-check
      - id: atlas-secrets
```

## Good to know

- Files ignored by Git are skipped, as are binary files and files over 5 MB.
- Markdown's two-space line break is kept.
- `fix` never removes merge markers; those need you to choose.
- The secret scan knows a handful of common formats. A clean result does not prove
  there are no secrets, and it does not look at Git history.
- To allow a known fake value, put `atlas: allow-secret` on that line.

## Development

```bash
python3 -m unittest discover -s tests
```

## License

MIT
