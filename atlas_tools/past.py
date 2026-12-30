"""Looking for credentials in what earlier commits added."""

import re
import subprocess
from pathlib import Path

from . import secrets

HUNK = re.compile(r"^@@ .*? \+(\d+)")


def added_lines(path: str, since=None):
    """Yield (commit, file, line number, text) for every line a commit added, oldest first.

    `path` is a folder or file in a repository. `since` leaves out what that commit
    already contains.
    """
    target = Path(path)
    folder, only = (target, ".") if target.is_dir() else (target.parent, target.name)
    command = [
        "git", "-C", str(folder), "-c", "core.quotepath=false", "log", "--reverse",
        "--date-order", "--patch", "--unified=0", "--diff-merges=first-parent", "--no-renames",
        "--no-color", "--no-ext-diff", "--no-textconv", "--src-prefix=a/", "--dst-prefix=b/",
        "--relative", "--format=commit %H",
        *(["--end-of-options", f"{since}..HEAD"] if since else ["--all"]),
        "--", only,
    ]
    with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as git:
        commit, file, number, in_header = "", "", 0, False
        for raw in git.stdout:
            line = raw.decode("utf-8", "replace").rstrip("\r\n")
            if line.startswith("commit "):
                commit, in_header = line[7:], False
            elif line.startswith("diff --git "):
                in_header = True
            elif line.startswith("@@ "):
                match = HUNK.match(line)
                number, in_header = int(match[1]) if match else 0, False
            elif in_header:
                if line.startswith("+++ b/"):
                    file = line[6:].rstrip("\t")
            elif line.startswith("+"):
                yield commit, file, number, line[1:]
                number += 1
        error = git.stderr.read().decode("utf-8", "replace").strip()
    if git.returncode != 0:
        raise OSError(error or f"cannot read history: {path}")


def find(path: str, since=None):
    """Keys that commits added, each reported once, where it first appeared."""
    seen = set()
    for commit, file, number, text in added_lines(path, since):
        for _line, kind in secrets.find(text):
            # The same line is added again by merges and by copies of a commit.
            if (file, kind, text.strip()) not in seen:
                seen.add((file, kind, text.strip()))
                yield {"commit": commit, "file": file, "line": number, "problem": kind}
