#!/usr/bin/env python3
import argparse
import subprocess
from collections import Counter
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Summarize a Git repository.")
    parser.add_argument("root", nargs="?", default=".")
    args = parser.parse_args()
    root = Path(args.root).resolve()

    if not (root / ".git").exists():
        print(f"Not a Git repository: {root}")
        return 1

    branch = subprocess.run(
        ["git", "-C", str(root), "branch", "--show-current"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    files = subprocess.run(
        ["git", "-C", str(root), "ls-files"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.splitlines()
    extensions = Counter(Path(file).suffix or "[no extension]" for file in files)

    print(f"Branch: {branch or '(detached)'}")
    print(f"Tracked files: {len(files)}")
    print("Extensions:")
    for extension, count in extensions.most_common(10):
        print(f"  {extension}: {count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
