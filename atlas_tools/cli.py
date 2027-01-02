import argparse
import json
import os
import re
import subprocess
import sys
from collections import Counter
from fnmatch import fnmatch
from pathlib import Path

from . import __version__, history, past, secrets, whitespace
from .changes import annotation, changed_files
from .files import MAX_BYTES, SECRET_MAX_BYTES, collect, read_loose, read_text, unreadable, wants_crlf


def _ignored(path, roots, globs):
    """A glob matches a file's path or name, or a folder inside what is being scanned."""
    # "./vendor", as a shell completes it, means "vendor".
    globs = [g.removeprefix("./") for g in globs]
    folders = []
    for root in map(Path, roots):
        if root.is_dir() and path.is_relative_to(root):
            parts = path.relative_to(root).parts[:-1]
            folders += parts
            folders += ["/".join(parts[:n]) for n in range(2, len(parts) + 1)]
    return any(
        fnmatch(path.as_posix(), g) or fnmatch(path.name, g)
        or any(fnmatch(folder, g.rstrip("/")) for folder in folders)
        for g in globs
    )


def _scan(paths, finder, reader=read_text, limit=MAX_BYTES, since=None, ignore=()):
    findings, checked, skipped = [], 0, []
    files = collect(paths)
    if since:
        changed = changed_files(paths, since)
        files = [p for p in files if p.resolve() in changed]
    files = [p for p in files if not _ignored(p, paths, ignore)]
    for path in files:
        text = reader(path)
        if text is None:
            if unreadable(path, limit):
                skipped.append(str(path))
            continue
        checked += 1
        findings += [
            {"file": str(path), "line": line, "problem": problem}
            for line, problem in finder(path, text)
        ]
    return findings, checked, skipped


def _report(findings, checked, skipped, as_json, github=False):
    if github:
        for f in findings:
            print(annotation("error", f["problem"], f["file"], f["line"]))
        for name in skipped:
            print(annotation("warning", "not checked (not UTF-8 or too large)", name))
        print(f"{len(findings)} problem(s) in {checked} file(s)")
    elif as_json:
        print(json.dumps(
            {"checked": checked, "skipped": skipped, "findings": findings}, indent=2))
    else:
        for f in findings:
            print(f"{f['file']}:{f['line']}: {f['problem']}")
        for name in skipped:
            print(f"not checked (not UTF-8 or too large): {name}", file=sys.stderr)
        print(f"{len(findings)} problem(s) in {checked} file(s)")
    return 1 if findings else 0


def _problems(path, text):
    return whitespace.problems(path, text, "\r\n" in text and wants_crlf(path))


def check(args):
    found = _scan(args.paths, _problems, since=args.changed_since, ignore=args.ignore)
    return _report(*found, args.json, args.github)


def scan_past(args):
    findings = []
    for path in args.paths:
        if not Path(path).exists():
            raise FileNotFoundError(f"no such file or directory: {path}")
        folder = Path(path) if Path(path).is_dir() else Path(path).parent
        if history.is_shallow(str(folder)):
            print("atlas-tools: shallow clone, older commits are not checked "
                  "(in GitHub Actions, check out with fetch-depth: 0)", file=sys.stderr)
            return 2
        findings += [
            f for f in past.find(path, args.changed_since)
            if not _ignored(folder / f["file"], [folder], args.ignore)
        ]
    if args.json:
        print(json.dumps({"findings": findings}, indent=2))
    else:
        for f in findings:
            where = f"{f['problem']}, added in commit {f['commit'][:10]}"
            if args.github:
                print(annotation("error", where, f["file"], f["line"]))
            else:
                print(f"{f['file']}:{f['line']}: {where}")
        print(f"{len(findings)} key(s) in history")
    return 1 if findings else 0


def scan_secrets(args):
    if args.history:
        return scan_past(args)
    found = _scan(args.paths, lambda _path, text: secrets.find(text),
                  read_loose, SECRET_MAX_BYTES, args.changed_since, args.ignore)
    return _report(*found, args.json, args.github)


def fix(args):
    changed = 0
    files = collect(args.paths)
    if args.changed_since:
        changed_paths = changed_files(args.paths, args.changed_since)
        files = [p for p in files if p.resolve() in changed_paths]
    files = [p for p in files if not _ignored(p, args.paths, args.ignore)]
    for path in files:
        text = read_text(path)
        if text is None:
            continue
        cleaned = whitespace.clean(path, text, "\r\n" in text and wants_crlf(path))
        if cleaned != text:
            changed += 1
            if not args.dry_run:
                path.write_bytes(cleaned.encode("utf-8"))
            print(f"{'would fix' if args.dry_run else 'fixed'}: {path}")
    print(f"{changed} file(s) {'need fixing' if args.dry_run else 'fixed'}")
    return 1 if args.dry_run and changed else 0


def summary(args):
    def git(*command):
        return subprocess.run(
            ["git", "-C", args.root, *command], capture_output=True, text=True, errors="replace"
        )

    top = git("rev-parse", "--show-toplevel")
    if top.returncode != 0:
        print(f"not a Git repository: {args.root}", file=sys.stderr)
        return 2
    args.root = top.stdout.strip()
    branch = git("branch", "--show-current").stdout.strip() or "(detached)"
    files = [f for f in git("ls-files", "-z").stdout.split("\0") if f]
    types = Counter(Path(f).suffix or "[no extension]" for f in files).most_common(10)
    uncommitted = len(git("status", "--porcelain").stdout.splitlines())
    if args.json:
        print(json.dumps({"branch": branch, "files": len(files),
                          "uncommitted": uncommitted, "types": dict(types)}, indent=2))
    else:
        print(f"Branch: {branch}\nTracked files: {len(files)}\nUncommitted: {uncommitted}")
        for extension, count in types:
            print(f"  {extension}: {count}")
    return 0


def show_history(args):
    if history.is_shallow(args.root):
        print("atlas-tools: shallow clone, older commits are not checked", file=sys.stderr)
        return 2
    people = history.identities(args.root)
    exposed = [p for p in people if not history.is_private(p["email"], args.allow)]

    if args.mailmap:
        replacement = args.mailmap.strip()
        if not history.CO_AUTHOR.match(replacement):
            print('atlas-tools: --mailmap needs "Name <email>"', file=sys.stderr)
            return 2
        # A mailmap has to hold the real addresses, so nothing is masked here.
        for p in exposed:
            print(f"{replacement} {p['name']} <{p['email']}>")
        return 0

    rows = [
        {
            "name": p["name"],
            "email": p["email"] if args.show else history.mask(p["email"]),
            "roles": sorted(p["roles"]),
            "commits": len(p["shas"]),
            "latest": p["shas"][0][:10],
            "exposed": p in exposed,
        }
        for p in people
    ]
    if args.json:
        print(json.dumps({"identities": rows}, indent=2))
    else:
        for r in rows:
            label = "PUBLIC " if r["exposed"] else "private"
            print(f"{label}  {r['name']} <{r['email']}>  "
                  f"{r['commits']} commit(s), latest {r['latest']}, {'/'.join(r['roles'])}")
        print(f"{len(exposed)} public address(es) in {len(rows)} identit(ies)")
    return 1 if exposed else 0


def _pattern(text):
    try:
        re.compile(text)
    except re.error as error:
        raise argparse.ArgumentTypeError(f"not a valid pattern: {text!r} ({error})") from None
    return text


def main(argv=None):
    parser = argparse.ArgumentParser(prog="atlas-tools", description="Small repository checks.")
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, handler, help_text in [
        ("check", check, "report whitespace problems and merge markers"),
        ("secrets", scan_secrets, "look for credentials"),
        ("fix", fix, "fix whitespace and line endings"),
    ]:
        sub = commands.add_parser(name, help=help_text)
        sub.add_argument("paths", nargs="*", default=["."])
        sub.set_defaults(handler=handler)
        if name == "secrets":
            sub.add_argument("--history", action="store_true",
                             help="look at every line commits added, including ones removed since")
        if name == "fix":
            sub.add_argument("--dry-run", action="store_true", help="only list files")
            sub.add_argument("--ignore", action="append", default=[], metavar="GLOB",
                             help="leave matching files alone; can be repeated")
            sub.add_argument("--changed-since", metavar="REF",
                             help="only files added or changed since this commit or branch")
        else:
            output = sub.add_mutually_exclusive_group()
            output.add_argument("--json", action="store_true")
            output.add_argument("--github", action="store_true",
                                help="print findings as GitHub Actions annotations")
            sub.add_argument("--ignore", action="append", default=[], metavar="GLOB",
                             help="leave out matching files; can be repeated")
            sub.add_argument("--changed-since", metavar="REF",
                             help="only files added or changed since this commit or branch")
    sub = commands.add_parser("summary", help="branch, files and types")
    sub.add_argument("root", nargs="?", default=".")
    sub.add_argument("--json", action="store_true")
    sub.set_defaults(handler=summary)

    sub = commands.add_parser("history", help="names and emails your commits expose")
    sub.add_argument("root", nargs="?", default=".")
    sub.add_argument("--allow", action="append", default=[], metavar="REGEX", type=_pattern,
                     help="treat matching addresses as fine to publish")
    sub.add_argument("--show", action="store_true", help="print addresses in full")
    sub.add_argument("--mailmap", metavar='"NAME <EMAIL>"',
                     help="print a mailmap replacing public identities with this one")
    sub.add_argument("--json", action="store_true")
    sub.set_defaults(handler=show_history)

    args = parser.parse_args(argv)
    try:
        return args.handler(args)
    except BrokenPipeError:
        raise
    except OSError as error:
        print(f"atlas-tools: {error}", file=sys.stderr)
        return 2


def run():
    """main(), but quiet when the reader of a pipe stops early, as `head` does."""
    # Redirected output on Windows cannot hold every letter that a file name can.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    try:
        code = main()
        sys.stdout.flush()
        return code
    except BrokenPipeError:
        # Send what is still buffered nowhere, so that exiting stays quiet too.
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        return 141
