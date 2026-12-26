"""Choosing which files to look at, and reading them safely."""

import os
import subprocess
from pathlib import Path

MAX_BYTES = 5 * 1024 * 1024
SKIP_DIRS = {".git", "node_modules", "target", "__pycache__", ".venv", "venv", "dist", "build"}


def _git_files(directory: Path):
    """Tracked and untracked files that Git does not ignore, or None outside Git."""
    try:
        result = subprocess.run(
            ["git", "-C", str(directory), "ls-files", "-z",
             "--cached", "--others", "--exclude-standard"],
            capture_output=True,
        )
    except FileNotFoundError:
        return None
    if result.returncode != 0:
        return None
    return [directory / os.fsdecode(name) for name in result.stdout.split(b"\0") if name]


def _walk(directory: Path):
    for root, dirs, names in os.walk(directory):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in names:
            yield Path(root) / name


def collect(paths):
    """Expand files and directories into a sorted list without symlinks."""
    found = set()
    for raw in paths:
        path = Path(raw)
        if not path.exists():
            raise FileNotFoundError(f"no such file or directory: {raw}")
        if path.is_dir():
            listed = _git_files(path)
            found.update(_walk(path) if listed is None else listed)
        else:
            found.add(path)
    return sorted(p for p in found if p.is_file() and not p.is_symlink())


def read_text(path: Path):
    """The file's text with line endings untouched, or None if binary or too large."""
    if path.stat().st_size > MAX_BYTES:
        return None
    data = path.read_bytes()
    if b"\0" in data:
        return None
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return None
