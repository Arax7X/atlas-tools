import contextlib
import io
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from atlas_tools import secrets, whitespace
from atlas_tools.cli import main

# Assembled at run time so this file does not look like it holds real tokens.
FAKE_GITHUB = "ghp_" + "a" * 36
FAKE_AWS = "AKIA" + "Q" * 16


def run(*argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = main(list(argv))
    return code, out.getvalue()


class Repo(unittest.TestCase):
    """A temporary folder to run commands against."""

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def write(self, name, data):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data.encode() if isinstance(data, str) else data)
        return path


class Tools(Repo):
    def test_check_reports_line_numbers(self):
        self.write("a.py", "x = 1 \ny = 2\r\n<<<<<<< HEAD\nz")
        code, out = run("check", "--json", str(self.root))
        found = {(f["line"], f["problem"]) for f in json.loads(out)["findings"]}
        self.assertEqual(code, 1)
        self.assertEqual(found, {
            (1, "trailing whitespace"), (2, "Windows line ending"),
            (3, "merge conflict marker"), (4, "no newline at end of file"),
        })

    def test_fix_makes_check_pass_and_keeps_markdown_breaks(self):
        code_file = self.write("a.py", "x = 1 \r\ny = 2")
        doc = self.write("a.md", "first  \nsecond \n")
        self.assertEqual(run("fix", "--dry-run", str(self.root))[0], 1)
        self.assertEqual(code_file.read_bytes(), b"x = 1 \r\ny = 2")
        run("fix", str(self.root))
        self.assertEqual(code_file.read_bytes(), b"x = 1\ny = 2\n")
        self.assertEqual(doc.read_bytes(), b"first  \nsecond\n")
        self.assertEqual(run("check", str(self.root))[0], 0)

    def test_binary_files_are_left_alone(self):
        image = self.write("a.bin", b"\x00\x01 \r\n")
        run("fix", str(self.root))
        self.assertEqual(image.read_bytes(), b"\x00\x01 \r\n")

    def test_git_ignored_files_are_skipped(self):
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        self.write(".gitignore", "out/\n")
        self.write("out/big.txt", "trailing \n")
        self.assertEqual(run("check", str(self.root))[0], 0)

    def test_secrets_are_located_but_never_printed(self):
        self.write("env", f"A={FAKE_GITHUB}\nB={FAKE_AWS}\n")
        code, out = run("secrets", str(self.root))
        self.assertEqual(code, 1)
        self.assertIn("env:1: GitHub token", out)
        self.assertIn("env:2: AWS access key", out)
        self.assertNotIn(FAKE_GITHUB, out)
        self.assertNotIn(FAKE_AWS, out)

    def test_a_line_can_be_allowed(self):
        self.assertEqual(list(secrets.find(f"{FAKE_AWS}  # atlas: allow-secret")), [])

    def test_missing_path_is_an_error(self):
        self.assertEqual(run("check", str(self.root / "nope"))[0], 2)

    def test_summary(self):
        subprocess.run(["git", "init", "-q", "-b", "main", str(self.root)], check=True)
        self.write("a.py", "")
        code, out = run("summary", "--json", str(self.root))
        self.assertEqual((code, json.loads(out)["uncommitted"]), (0, 1))

    def test_empty_file_is_fine(self):
        self.assertEqual(list(whitespace.problems(Path("e"), "")), [])

class GitLab(unittest.TestCase):
    def test_gitlab_token_is_found(self):
        value = "glpat-" + "a1" * 10
        self.assertEqual(list(secrets.find(value)), [(1, "GitLab token")])

class Ignore(Repo):
    def test_ignored_files_are_left_out(self):
        (self.root / "a.min.js").write_text("x  \n", encoding="utf-8")
        self.assertEqual(run("check", str(self.root))[0], 1)
        self.assertEqual(run("check", str(self.root), "--ignore", "*.min.js")[0], 0)

class FixChanged(Repo):
    def test_old_files_are_left_alone(self):
        def git(*args):
            subprocess.run(["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@t",
                            *args], check=True, capture_output=True)
        git("init", "-q")
        (self.root / "old.txt").write_text("a  \n", encoding="utf-8")
        git("add", "-A")
        git("commit", "-qm", "one")
        git("tag", "base")
        (self.root / "new.txt").write_text("b  \n", encoding="utf-8")
        git("add", "-A")
        git("commit", "-qm", "two")
        run("fix", str(self.root), "--changed-since", "base")
        self.assertEqual((self.root / "old.txt").read_text(encoding="utf-8"), "a  \n")
        self.assertEqual((self.root / "new.txt").read_text(encoding="utf-8"), "b\n")

class FixIgnore(unittest.TestCase):
    def test_ignored_file_is_not_touched(self):
        import contextlib, io, tempfile
        from pathlib import Path
        from atlas_tools.cli import main
        with tempfile.TemporaryDirectory() as folder:
            keep = Path(folder) / "keep.txt"
            keep.write_bytes(b"a   \n")
            with contextlib.redirect_stdout(io.StringIO()):
                main(["fix", folder, "--ignore", "keep.txt"])
            self.assertEqual(keep.read_bytes(), b"a   \n")


class DocumentedKeys(unittest.TestCase):
    def test_the_aws_documentation_key_is_not_a_leak(self):
        example = "AKIA" + "IOSFODNN7" + "EXAMPLE"
        real = "AKIA" + "Q" * 16
        self.assertEqual(list(secrets.find(f"key = {example}")), [])
        self.assertEqual(list(secrets.find(f"{example} {real}")), [(1, "AWS access key")])


if __name__ == "__main__":
    unittest.main()


class IgnoredFolders(Repo):
    def test_a_folder_name_leaves_out_everything_inside(self):
        self.write("vendor/lib/a.py", "x \n")
        self.write("src/vendor.py", "y \n")
        for glob in ("vendor", "vendor/", "vendor/lib"):
            out = run("check", "--ignore", glob, str(self.root))[1]
            self.assertNotIn("a.py", out, glob)
            self.assertIn("vendor.py", out, glob)
        run("fix", "--ignore", "vendor", str(self.root))
        self.assertEqual((self.root / "vendor/lib/a.py").read_bytes(), b"x \n")
