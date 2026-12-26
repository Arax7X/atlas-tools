"""Finding and fixing whitespace problems and leftover merge markers."""

from pathlib import Path

MARKDOWN = {".md", ".markdown"}


def _is_hard_break(path: Path, line: str) -> bool:
    """Two trailing spaces in Markdown mean "new line", so they are kept."""
    return (
        path.suffix.lower() in MARKDOWN
        and line.endswith("  ")
        and not line.endswith("\t  ")
        and line.strip() != ""
    )


def problems(path: Path, text: str):
    """Yield (line_number, problem) pairs."""
    lines = text.split("\n")
    for number, raw in enumerate(lines, 1):
        line = raw.removesuffix("\r")
        if raw.endswith("\r"):
            yield number, "Windows line ending"
        if line != line.rstrip() and not _is_hard_break(path, line):
            yield number, "trailing whitespace"
        if line.startswith(("<<<<<<< ", ">>>>>>> ")):
            yield number, "merge conflict marker"
    if text and not text.endswith("\n"):
        yield len(lines), "no newline at end of file"


def clean(path: Path, text: str) -> str:
    """Fix everything except merge markers, which need a human."""
    lines = text.replace("\r\n", "\n").split("\n")
    fixed = [line if _is_hard_break(path, line) else line.rstrip() for line in lines]
    result = "\n".join(fixed)
    if result and not result.endswith("\n"):
        result += "\n"
    return result
