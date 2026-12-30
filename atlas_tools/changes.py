"""Limiting a scan to what a change touches, and marking findings on GitHub."""

import os
import subprocess
from pathlib import Path


def changed_files(paths, base: str):
    """Resolved paths of files under `paths` added or changed since `base`."""
    changed = set()
    for raw in paths:
        path = Path(raw)
        folder, only = (path, ".") if path.is_dir() else (path.parent, path.name)
        # The files are read as they are now, so edits that are not committed yet count,
        # and so do new files that Git has not been told about.
        for command in (
            ["diff", "--name-only", "-z", "--diff-filter=ACMR", "--relative",
             "--merge-base", "--end-of-options", base, "--", only],
            ["ls-files", "-z", "--others", "--exclude-standard", "--", only],
        ):
            result = subprocess.run(["git", "-C", str(folder), *command], capture_output=True)
            if result.returncode != 0:
                reason = result.stderr.decode("utf-8", "replace").strip()
                raise OSError(f"couldn't compare with {base!r} "
                              f"(in GitHub Actions, check out with fetch-depth: 0): {reason}")
            changed.update((folder / os.fsdecode(name)).resolve()
                           for name in result.stdout.split(b"\0") if name)
    return changed


def _escape(text: str, is_property: bool = False) -> str:
    text = text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
    if is_property:
        text = text.replace(":", "%3A").replace(",", "%2C")
    return text


def annotation(level: str, message: str, file: str, line: int = 1) -> str:
    """A workflow command that GitHub shows on the line of a pull request."""
    name = _escape(Path(file).as_posix(), True)
    return f"::{level} file={name},line={line},title=atlas-tools::{_escape(message)}"
