# Atlas Tools

Atlas Tools is an original collection of small, dependency-free Bash and Python utilities.

## Utilities

- `scripts/file-check.sh` finds tabs, trailing whitespace, and missing final newlines
- `python/clean_text.py` normalizes line endings and removes trailing whitespace
- `scripts/repo-summary.py` summarizes the current branch and tracked-file types

## Usage

```bash
./scripts/file-check.sh .
python3 python/clean_text.py README.md --check
python3 python/clean_text.py README.md
python3 scripts/repo-summary.py .
```

## Development

```bash
python3 -m unittest discover -s tests -p 'test_*.py'
bash -n scripts/*.sh
```

## Unified launcher

```bash
./bin/atlas-tools file-check .
./bin/atlas-tools clean-text README.md --check
./bin/atlas-tools repo-summary .
```
