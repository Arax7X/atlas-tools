"""Finding and fixing whitespace problems and leftover merge markers."""

from pathlib import Path

MARKDOWN = {".md", ".markdown"}
# A space at the start or end of a patch line is part of the patch.
PATCHES = {".patch", ".diff"}
# A tab at the end of a row in these is an empty column.
TABLES = {".tsv", ".tab"}


def _is_hard_break(path: Path, line: str) -> bool:
    """Two trailing spaces in Markdown mean "new line", so they are kept."""
    return (
        path.suffix.lower() in MARKDOWN
        and line.endswith("  ")
        and not line.endswith("\t  ")
        and line.strip() != ""
    )


def _trimmed(path: Path, line: str) -> str:
    # A form feed on its own line is a page break, as in many licence texts.
    if line == "\f":
        return line
    return line.rstrip(" ") if path.suffix.lower() in TABLES else line.rstrip()


def _unix(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def problems(path: Path, text: str, crlf: bool = False):
    """Yield (line_number, problem) pairs. `crlf` means CRLF is expected."""
    if path.suffix.lower() in PATCHES:
        return
    if crlf:
        text = text.replace("\r\n", "\n")
    # Old Mac files end lines with a bare CR.
    if "\r" in text.replace("\r\n", ""):
        yield 1, "bare carriage return"
        text = text.replace("\r\n", "\0").replace("\r", "\n").replace("\0", "\r\n")
    lines = text.split("\n")
    for number, raw in enumerate(lines, 1):
        line = raw.removesuffix("\r")
        if raw.endswith("\r"):
            yield number, "Windows line ending"
        if line != _trimmed(path, line) and not _is_hard_break(path, line):
            yield number, "trailing whitespace"
        if line.startswith(("<<<<<<< ", ">>>>>>> ")):
            yield number, "merge conflict marker"
    if text and not text.endswith("\n"):
        yield len(lines), "no newline at end of file"


def clean(path: Path, text: str, crlf: bool = False) -> str:
    """Fix everything except merge markers, which need a human."""
    if path.suffix.lower() in PATCHES:
        return text
    lines = _unix(text).split("\n")
    fixed = [line if _is_hard_break(path, line) else _trimmed(path, line) for line in lines]
    result = "\n".join(fixed)
    if result and not result.endswith("\n"):
        result += "\n"
    return result.replace("\n", "\r\n") if crlf else result
