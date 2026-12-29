import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


TOOL = Path(__file__).resolve().parents[1] / "skills/ai-setup/scripts/preferences.py"


class Preferences(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.path = self.root / "AGENTS.md"

    def cli(self, *args, expected=0, **env):
        result = subprocess.run(
            [sys.executable, "-B", str(TOOL), *args], cwd=self.root,
            capture_output=True, encoding="utf-8",
            env=dict(os.environ, CODEX_HOME=str(self.root / "codex-home"), **env),
        )
        self.assertEqual(result.returncode, expected, result.stderr or result.stdout)
        return result.stdout

    def change(self, action, ids=None, expected=0):
        extra = ["--ids", ids] if ids is not None else []
        return self.cli(action, "--target", self.path, *extra, expected=expected)

    def test_export_preview_and_fresh_install(self):
        text = self.cli("export", "--ids", "04,01")
        self.assertEqual([row[:2] for row in text.splitlines()], ["01", "04"])
        self.assertIn("独立判断", text)
        self.assertIn("保留需求", text)
        self.assertIn("保留需求", self.change("preview", "04"))
        self.change("verify", expected=1)
        self.assertEqual(list(self.root.iterdir()), [])
        self.change("apply", "04,01")
        self.assertIn(text.encode(), self.path.read_bytes())
        self.change("verify", "01,04")
        self.change("verify", "04", expected=1)
        self.change("verify")
        stat = self.path.stat()
        self.change("apply", "01,04")
        self.assertEqual(stat.st_ino, self.path.stat().st_ino)
        self.change("remove")
        self.change("remove")
        self.assertFalse(self.path.exists())

    def test_edit_and_restore_exact_bytes(self):
        for original in (b"", b"old", b"old\n", b"a\r\nb", b"\xef\xbb\xbfabc\r\n"):
            with self.subTest(original=original):
                self.path.write_bytes(original)
                self.path.chmod(0o640)
                self.change("apply", "01,04")
                self.assertTrue(self.path.read_bytes().startswith(original))
                if b"\r\n" in original:
                    self.assertNotIn(b"\n", self.path.read_bytes().replace(b"\r\n", b""))
                self.change("apply", "16")
                self.change("verify", "16")
                self.assertNotIn("独立判断", self.path.read_text(encoding="utf-8"))
                self.change("remove")
                self.assertEqual(self.path.read_bytes(), original)
                if os.name != "nt":
                    self.assertEqual(self.path.stat().st_mode & 0o777, 0o640)

    def test_user_additions_survive(self):
        self.change("apply", "01")
        self.path.write_bytes(b"other private text\n" + self.path.read_bytes() + b"after")
        diff = self.change("preview", "04")
        self.assertNotIn("other private text", diff)
        self.assertIn("-01.", diff)
        self.assertIn("+04.", diff)
        self.change("apply", "04")
        self.change("remove")
        self.assertEqual(self.path.read_bytes(), b"other private text\nafter")

    def test_removing_block_keeps_later_rules_on_separate_lines(self):
        # The original file had no final newline when the block was added.
        for newline in (b"\n", b"\r\n"):
            original = b"first" + newline + "原有规则".encode()
            appended = "外部追加规则".encode() + newline
            self.path.write_bytes(original)
            self.change("apply", "01")
            with self.path.open("ab") as out:
                out.write(appended)
            self.change("remove")
            self.assertEqual(self.path.read_bytes(), original + newline + appended)

    def test_checkout_converts_all_line_endings(self):
        # Git may convert line endings on checkout. Actual rule edits must still fail.
        for old, new in ((b"\n", b"\r\n"), (b"\r\n", b"\n")):
            original = b"first" + old + b"second"
            self.path.write_bytes(original)
            self.change("apply", "01,04")
            converted = self.path.read_bytes().replace(old, new)
            self.path.write_bytes(converted)
            self.change("verify", "01,04")
            self.path.write_bytes(converted.replace(b"01.", b"02."))
            self.change("remove", expected=2)
            self.path.write_bytes(converted)
            self.change("remove")
            self.assertEqual(self.path.read_bytes(), original.replace(old, new))

    def test_redirected_output_on_legacy_windows_code_page(self):
        # An unencodable status message used to report failure after a successful write.
        env = {"PYTHONIOENCODING": "cp1252"}
        self.assertIn("独立判断", self.cli("export", "--ids", "01", **env))
        self.cli("apply", "--target", self.path, "--ids", "01", **env)
        self.assertTrue(self.path.exists())
        self.cli("remove", "--target", self.path, **env)
        self.assertFalse(self.path.exists())

    def test_corrupt_or_duplicate_markers(self):
        self.change("apply", "01")
        clean = self.path.read_bytes()
        for damaged in (clean + clean, clean.replace(b"01.", b"02."), clean[:-8],
                        b"".join(clean.splitlines(True)[1:]), clean.replace(b"new", b"line")):
            self.path.write_bytes(damaged)
            for action, ids in (("apply", "04"), ("remove", None), ("verify", None)):
                self.change(action, ids, expected=2)
                self.assertEqual(damaged, self.path.read_bytes())

    def test_explicit_scope_and_valid_input(self):
        self.cli("apply", "--ids", "01", expected=2)
        self.cli("export", "--target", self.path, "--ids", "01", expected=2)
        for invalid in (None, "", "01,", "01,01", "x", "1", "99"):
            self.change("apply", invalid, expected=2)
        self.change("remove", "04", expected=2)
        self.cli("apply", "--target", "other.md", "--ids", "01", expected=2)
        self.assertEqual(list(self.root.iterdir()), [])
        (self.root / "codex-home").mkdir()
        self.cli("apply", "--target", "codex-home/AGENTS.md", "--ids", "01", expected=2)
        self.assertFalse((self.root / "codex-home/AGENTS.md").exists())

    def test_symlink_rejected(self):
        dest = self.root / "other.md"
        dest.write_bytes(b"old")
        try:
            self.path.symlink_to(dest)
        except OSError as error:
            self.skipTest(str(error))
        self.change("apply", "04", expected=2)
        self.assertEqual(dest.read_bytes(), b"old")


if __name__ == "__main__":
    unittest.main()
