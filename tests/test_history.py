import io
import json
import os
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path

from atlas_tools.cli import main
from tests.test_tools import run

PUBLIC = "jane.doe@example.com"
PRIVATE = "1+jane@users.noreply.github.com"


class History(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = temporary.name
        self.git("init", "-q", "-b", "main")

    def git(self, *args, email=PRIVATE, name="jane"):
        env = dict(os.environ, GIT_AUTHOR_NAME=name, GIT_AUTHOR_EMAIL=email,
                   GIT_COMMITTER_NAME=name, GIT_COMMITTER_EMAIL=email,
                   GIT_CONFIG_GLOBAL=os.devnull)
        subprocess.run(["git", "-C", self.root, *args], check=True, env=env, capture_output=True)

    def commit(self, message="c", **who):
        self.git("commit", "-q", "--allow-empty", "-m", message, **who)

    def test_private_history_passes(self):
        self.commit()
        self.assertEqual(run("history", self.root)[0], 0)

    def test_public_address_on_another_branch_is_found_and_masked(self):
        self.commit()
        self.git("switch", "-q", "-c", "old")
        self.commit(email=PUBLIC, name="Jane Doe")
        self.git("switch", "-q", "main")
        code, out = run("history", self.root)
        self.assertEqual(code, 1)
        self.assertIn("PUBLIC   Jane Doe <j***@example.com>", out)
        self.assertNotIn(PUBLIC, out)
        self.assertIn(PUBLIC, run("history", "--show", self.root)[1])

    def test_a_removed_key_is_still_found_in_history(self):
        key = "AKIA" + "ABCDEFGHIJKLMNOP"
        file = Path(self.root, "my config.txt")
        for text in ("a\n", f"a\nkey = {key}\n", "a\n"):
            file.write_text(text)
            self.git("add", "-A")
            self.git("commit", "-q", "-m", "c")
        self.assertEqual(run("secrets", self.root)[0], 0)
        code, out = run("secrets", "--history", "--json", self.root)
        found = json.loads(out)["findings"]
        self.assertEqual(code, 1)
        self.assertEqual([(f["file"], f["line"], f["problem"]) for f in found],
                         [("my config.txt", 2, "AWS access key")])
        self.assertNotIn(key, out)
        self.assertEqual(run("secrets", "--history", "--ignore", "*.txt", self.root)[0], 0)
        # Only the last commit: it removed the key and added nothing.
        self.assertEqual(
            run("secrets", "--history", "--changed-since", "HEAD~1", self.root)[0], 0)
        self.assertEqual(
            run("secrets", "--history", "--changed-since", "HEAD~2", self.root)[0], 1)
        self.assertEqual(run("secrets", "--history", "--changed-since", "nope", self.root)[0], 2)

    def test_co_authors_are_checked(self):
        self.commit(f"c\n\nCo-authored-by: Sam <{PUBLIC}>")
        code, out = run("history", "--json", self.root)
        sam = [p for p in json.loads(out)["identities"] if p["name"] == "Sam"][0]
        self.assertEqual((code, sam["roles"], sam["exposed"]), (1, ["co-author"], True))

    def test_signed_off_by_is_checked(self):
        self.commit(f"c\n\nSigned-off-by: Sam <{PUBLIC}>")
        code, out = run("history", self.root)
        self.assertEqual(code, 1)
        self.assertIn("Sam <j***@example.com>", out)
        self.assertIn("signer", out)

    def test_the_address_on_a_tag_is_checked(self):
        self.commit()
        self.git("tag", "-a", "v1", "-m", "v1", email=PUBLIC, name="Jane Doe")
        code, out = run("history", self.root)
        self.assertEqual(code, 1)
        self.assertIn("Jane Doe <j***@example.com>  1 commit(s)", out)
        self.assertIn("tagger", out)

    def test_allow(self):
        self.commit(email=PUBLIC)
        self.assertEqual(run("history", "--allow", r".*@example\.com", self.root)[0], 0)

    def test_a_bad_allow_pattern_is_not_a_finding(self):
        self.commit(email=PUBLIC)
        error = io.StringIO()
        with redirect_stderr(error), self.assertRaises(SystemExit) as stop:
            main(["history", "--allow", "*@example.com", self.root])
        self.assertEqual(stop.exception.code, 2)
        self.assertIn("not a valid pattern", error.getvalue())

    def test_mailmap_rewrites_the_public_identity(self):
        self.commit(email=PUBLIC, name="Jane Doe")
        code, out = run("history", "--mailmap", f"jane <{PRIVATE}>", self.root)
        self.assertEqual((code, out), (0, f"jane <{PRIVATE}> Jane Doe <{PUBLIC}>\n"))
        Path(self.root, ".mailmap").write_text(out)
        mapped = subprocess.run(["git", "-C", self.root, "log", "--format=%aN <%aE>"],
                                capture_output=True, text=True, check=True).stdout
        self.assertEqual(mapped.strip(), f"jane <{PRIVATE}>")

    def test_not_a_repository(self):
        with tempfile.TemporaryDirectory() as empty:
            self.assertEqual(run("history", empty)[0], 2)


if __name__ == "__main__":
    unittest.main()
