"""What a repository's commit history reveals about the people in it."""

import re
import subprocess

# One record per commit: hash, author, committer, co-authors and sign-offs.
FORMAT = ("%x1e%H%x00%an%x00%ae%x00%cn%x00%ce"
          "%x00%(trailers:key=Co-authored-by,valueonly,separator=%x1f)"
          "%x00%(trailers:key=Signed-off-by,valueonly,separator=%x1f)")
PRIVATE = re.compile(r"(@users\.noreply\.github\.com|^noreply@[\w.-]+)$", re.IGNORECASE)
CO_AUTHOR = re.compile(r"^\s*(.*?)\s*<([^<>]+)>\s*$")


def is_private(email, allow=()):
    return bool(PRIVATE.search(email)) or any(re.fullmatch(p, email, re.IGNORECASE) for p in allow)


def mask(email):
    local, at, domain = email.partition("@")
    return f"{local[:1]}***{at}{domain}"


def identities(root):
    """Every (name, email) on any ref, newest commit first."""
    result = subprocess.run(
        ["git", "-C", root, "log", "--all", f"--format={FORMAT}"],
        capture_output=True, text=True, errors="replace",
    )
    if result.returncode != 0:
        raise OSError(result.stderr.strip() or f"cannot read history: {root}")

    found = {}
    for record in result.stdout.split("\x1e")[1:]:
        sha, an, ae, cn, ce, co_authors, signers = record.rstrip("\n").split("\x00")
        people = [(an, ae, "author"), (cn, ce, "committer")]
        for role, trailers in (("co-author", co_authors), ("signer", signers)):
            for trailer in trailers.split("\x1f"):
                match = CO_AUTHOR.match(trailer)
                if match:
                    people.append((*match.groups(), role))
        for name, email, role in people:
            entry = found.setdefault(
                (name, email), {"name": name, "email": email, "roles": set(), "shas": []}
            )
            entry["roles"].add(role)
            if sha not in entry["shas"]:
                entry["shas"].append(sha)

    # An annotated tag carries its own name and address, and is pushed with the history.
    tags = subprocess.run(
        ["git", "-C", root, "for-each-ref", "refs/tags",
         "--format=%(*objectname)%00%(taggername)%00%(taggeremail)"],
        capture_output=True, text=True, errors="replace",
    )
    for record in tags.stdout.splitlines():
        sha, name, email = record.split("\x00")
        email = email.strip("<>")
        if not email:
            continue
        entry = found.setdefault(
            (name, email), {"name": name, "email": email, "roles": set(), "shas": []}
        )
        entry["roles"].add("tagger")
        if sha not in entry["shas"]:
            entry["shas"].append(sha)
    return list(found.values())


def is_shallow(root):
    out = subprocess.run(
        ["git", "-C", root, "rev-parse", "--is-shallow-repository"],
        capture_output=True, text=True,
    )
    return out.stdout.strip() == "true"
