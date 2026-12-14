import argparse
import sys
from pathlib import Path


def clean_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [line.rstrip() for line in text.splitlines()]
    result = "\n".join(lines)
    if text.endswith("\n"):
        result += "\n"
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Clean whitespace in text files.")
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--check", action="store_true", help="Report changes without writing")
    args = parser.parse_args()

    changed = 0
    for path in args.paths:
        if not path.is_file():
            print(f"Missing file: {path}", file=sys.stderr)
            return 1
        original = path.read_text(encoding="utf-8")
        cleaned = clean_text(original)
        if cleaned != original:
            changed += 1
            if args.check:
                print(f"Needs cleanup: {path}")
            else:
                path.write_text(cleaned, encoding="utf-8")
                print(f"Cleaned: {path}")
    return 1 if args.check and changed else 0


if __name__ == "__main__":
    raise SystemExit(main())
