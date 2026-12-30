"""Cases found by running the tool on messy input."""

import json
import subprocess
import unittest

from atlas_tools import secrets
from tests.test_tools import FAKE_AWS, Repo, run


class Awkward(Repo):
    def test_patches_are_never_rewritten(self):
        patch = self.write("a.patch", "@@ -1 +1 @@\n context\n \n+x\n")
        before = patch.read_bytes()
        self.assertEqual(run("check", str(self.root))[0], 0)
        run("fix", str(self.root))
        self.assertEqual(patch.read_bytes(), before)

    def test_batch_files_keep_crlf(self):
        script = self.write("a.bat", "echo hi \r\n")
        run("fix", str(self.root))
        self.assertEqual(script.read_bytes(), b"echo hi\r\n")
        self.assertEqual(run("check", str(self.root))[0], 0)

    def test_gitattributes_crlf_is_respected(self):
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        self.write(".gitattributes", "*.ps1 text eol=crlf\n")
        script = self.write("a.ps1", "x\r\n")
        self.assertEqual(run("check", str(self.root))[0], 0)
        run("fix", str(self.root))
        self.assertEqual(script.read_bytes(), b"x\r\n")

    def test_bare_carriage_returns_are_fixed_completely(self):
        old = self.write("mac.txt", "a \rb\r")
        self.assertEqual(run("check", str(self.root))[0], 1)
        run("fix", str(self.root))
        self.assertEqual(old.read_bytes(), b"a\nb\n")

    def test_secrets_in_utf16_and_latin1_files_are_found(self):
        self.write("w.txt", f"key={FAKE_AWS}\n".encode("utf-16"))
        self.write("l.txt", f"caf\xe9 {FAKE_AWS}\n".encode("latin-1"))
        code, out = run("secrets", "--json", str(self.root))
        self.assertEqual((code, len(json.loads(out)["findings"])), (1, 2))

    def test_files_that_cannot_be_checked_are_named(self):
        self.write("l.txt", "caf\xe9 \n".encode("latin-1"))
        self.assertIn("not checked", run("check", str(self.root))[1])

    def test_summary_from_a_subfolder_covers_the_repository(self):
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        self.write("a.py", "")
        self.write("sub/b.py", "")
        subprocess.run(["git", "-C", str(self.root), "add", "-A"], check=True)
        out = run("summary", "--json", str(self.root / "sub"))[1]
        self.assertEqual(json.loads(out)["files"], 2)

    def test_more_key_formats(self):
        for key in [
            "-----BEGIN ENCRYPTED " + "PRIVATE KEY-----",
            "sk-ant-" + "a1" * 30,
            "sk-proj-" + "a1" * 30,
            "npm_" + "a" * 36,
        ]:
            self.assertEqual(len(list(secrets.find(key))), 1, key[:8])


class Tables(Repo):
    def test_empty_columns_at_the_end_of_a_row_are_kept(self):
        table = self.write("a.tsv", "name\tphone\tnote\nann\t\t\n\t\t\n")
        self.assertEqual(run("check", str(self.root))[0], 0)
        self.write("b.tsv", "bob\t\t \n")
        self.assertEqual(run("check", str(self.root))[0], 1)
        run("fix", str(self.root))
        self.assertEqual(table.read_bytes(), b"name\tphone\tnote\nann\t\t\n\t\t\n")
        self.assertEqual((self.root / "b.tsv").read_bytes(), b"bob\t\t\n")


class IgnoredFolder(Repo):
    def test_a_named_ignored_folder_is_checked(self):
        subprocess.run(["git", "-C", str(self.root), "init", "-q"], check=True)
        self.write(".gitignore", "dist/\n")
        self.write("dist/app.js", f"key = '{FAKE_AWS}'\n")
        self.assertEqual(run("secrets", str(self.root))[0], 0)
        self.assertEqual(run("secrets", str(self.root / "dist"))[0], 1)


if __name__ == "__main__":
    unittest.main()
