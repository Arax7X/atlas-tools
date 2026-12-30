# Atlas Tools

Catch the small things before they reach a commit: stray whitespace, Windows line
endings, leftover merge markers, credentials, and personal email addresses in your history.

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
atlas-tools history          # names and emails your commits expose
atlas-tools summary          # branch, file types, uncommitted count
```

```console
$ atlas-tools check
app.py:1: trailing whitespace
app.py:2: merge conflict marker
2 problem(s) in 1 file(s)
```

Each command takes files or folders and defaults to the current one.
`check`, `secrets`, `history` and `summary` accept `--json`.

Exit codes: `0` clean, `1` problems found, `2` could not run.

## Before you make a repository public

```console
$ atlas-tools history
PUBLIC   Jane Doe <j***@example.com>  4 commit(s), latest 3f9c1a2b7e, author/committer
private  jane <1***@users.noreply.github.com>  12 commit(s), latest a81d0c55f1, author/committer
1 public address(es) in 2 identit(ies)
```

It reads every local branch and tag, including `Co-authored-by` and `Signed-off-by` lines, and who made
each annotated tag. Addresses are masked so that CI logs do not leak them; `--show` prints them in full.
GitHub's private `noreply` addresses pass, and `--allow REGEX` accepts others.

To clean up, write a mailmap and rewrite with
[git-filter-repo](https://github.com/newren/git-filter-repo):

```bash
atlas-tools history --mailmap "jane <1+jane@users.noreply.github.com>" > /tmp/mailmap
git filter-repo --mailmap /tmp/mailmap     # rewrites history: back up first
```

It does not read file contents or commit message text, apart from those two kinds of line.
It also cannot see copies GitHub keeps, such as old pull requests.

## As a pre-commit hook

```yaml
repos:
  - repo: https://github.com/Arax7X/atlas-tools
    rev: v0.3.1
    hooks:
      - id: atlas-check
      - id: atlas-secrets
```

## In GitHub Actions

Problems are marked on the lines of the pull request. Keys are reported by kind and line,
never printed.

```yaml
name: Repository checks
on: pull_request
permissions:
  contents: read
jobs:
  atlas-tools:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0   # needed to see which files the pull request changes
      - uses: Arax7X/atlas-tools@v0.4.0
```

On a pull request only the files it adds or changes are checked. Set `only-changed: false`
to check everything, or `whitespace: false` to look for keys only. It checks the files as
they are now: a key added and removed again within the same pull request is still in Git
history, so revoke any key that was ever committed.

## Good to know

- Files ignored by Git are skipped unless you name them or their folder, as are binary files and files over 5 MB.
- Markdown's two-space line break is kept, and so are trailing tabs in `.tsv` and `.tab` files.
- `fix` never removes merge markers; those need you to choose.
- `fix` leaves `.patch` and `.diff` files alone, and keeps CRLF in `.bat` and `.cmd`
  files and wherever `.gitattributes` or `core.autocrlf` asks for it.
- The secret scan knows a handful of common formats. A clean result does not prove
  there are no secrets. It looks at Git history only with `--history`.
- To allow a known fake value, put `atlas: allow-secret` on that line.

## Development

```bash
python3 -m unittest discover -s tests
```

## License

MIT

## Narrowing a run

```sh
atlas-tools check --ignore '*.min.js'
atlas-tools fix --changed-since origin/main
```

`--changed-since` covers committed, uncommitted and new files (not ones Git ignores). It needs Git 2.30
or newer.

## Protecting files from fix

`atlas-tools fix --ignore '*.snap'` leaves matching files as they are.

## Keys in history

```sh
atlas-tools secrets --history                               # every branch and tag
atlas-tools secrets --history --changed-since origin/main   # only commits not on main
```

Removing a key in a later commit leaves it in Git history. `--history` looks at every line each
commit added and reports the first commit that added each key. Revoke such a key. It does not read
commit messages or binary files. It needs Git 2.31 or newer.
