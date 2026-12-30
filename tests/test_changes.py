"""Changed-files filtering and GitHub annotations."""

import subprocess
import unittest

from tests.test_tools import FAKE_AWS, Repo, run


class Changes(Repo):
    def git(self, *args):
        subprocess.run(
            ["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@example.test",
             "-c", "commit.gpgsign=false", *args],
            check=True, capture_output=True,
        )

    def commit(self, name, text):
        self.write(name, text)
        self.git("add", "-A")
        self.git("commit", "-qm", name)

    def test_only_changed_files_are_marked(self):
        self.git("init", "-q")
        self.commit("old.txt", f"{FAKE_AWS}\n")
        self.commit("sub/new ü.txt", f"a\n{FAKE_AWS}\n")
        code, out = run("secrets", "--github", "--changed-since", "HEAD~1", str(self.root))
        self.assertEqual(code, 1, out)
        self.assertIn("new ü.txt,line=2,title=atlas-tools::", out)
        self.assertNotIn("old.txt", out)
        self.assertNotIn(FAKE_AWS, out)

    def test_work_that_is_not_committed_counts_as_changed(self):
        self.git("init", "-q")
        self.commit("edited.txt", "a\n")
        self.commit("staged.txt", "a\n")
        self.commit("old.txt", "a \n")
        self.write("edited.txt", "a \n")
        self.write("staged.txt", "a \n")
        self.git("add", "staged.txt")
        self.write("new.txt", "a \n")
        code, out = run("check", "--changed-since", "HEAD", str(self.root))
        self.assertEqual(code, 1, out)
        for name in ("edited.txt", "staged.txt", "new.txt"):
            self.assertIn(name, out)
        self.assertNotIn("old.txt", out)

    def test_unknown_base_is_not_a_clean_result(self):
        self.git("init", "-q")
        self.commit("a.txt", "a\n")
        self.assertEqual(run("secrets", "--changed-since", "no-such-ref", str(self.root))[0], 2)


if __name__ == "__main__":
    unittest.main()
