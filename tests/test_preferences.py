import os
from codecs import BOM_UTF8, BOM_UTF16_LE
from pathlib import Path
import re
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

    def cli(self, *args, expected=0, error=None, **env):
        result = subprocess.run(
            [sys.executable, "-B", str(TOOL), *args], cwd=self.root,
            capture_output=True, encoding="utf-8",
            env=dict(os.environ, CODEX_HOME=str(self.root / "codex-home"), **env),
        )
        self.assertEqual(result.returncode, expected, result.stderr or result.stdout)
        if error is not None:
            self.assertIn(error, result.stderr)
        return result.stdout

    def change(self, action, ids=None, expected=0, token=None):
        extra = ["--ids", ids] if ids is not None else []
        if token is not None:
            extra += ["--expect", token]
        return self.cli(action, "--target", self.path, *extra, expected=expected)

    def preview_token(self, ids=None, **env):
        plan = ["--remove"] if ids is None else ["--ids", ids]
        result = self.cli("preview", "--target", self.path, *plan, **env)
        tokens = re.findall(r"^--expect ([0-9a-f]{64})$", result, re.M)
        self.assertEqual(len(tokens), 1, result)
        return tokens[0]

    def test_unversioned_commands_cannot_overwrite_or_remove(self):
        self.change("apply", "01,07")
        original = self.path.read_bytes()
        for action, ids in (("apply", "01,04"), ("remove", None)):
            with self.subTest(action=action):
                self.change(action, ids, expected=2)
                self.assertEqual(self.path.read_bytes(), original)

    def test_stale_preview_does_not_drop_another_sessions_rule(self):
        # A previews 01,04. B adds 07. A must not silently discard B's work.
        self.change("apply", "01")
        stale = self.preview_token("01,04")
        stale_removal = self.preview_token()
        self.change("apply", "01,07", token=self.preview_token("01,07"))
        original = self.path.read_bytes()
        self.change("apply", "01,04", token=stale, expected=2)
        self.change("remove", token=stale_removal, expected=2)
        self.assertEqual(self.path.read_bytes(), original)
        self.change("verify", "01,07")
        self.change("apply", "01,04,07", token=self.preview_token("01,04,07"))
        self.change("verify", "01,04,07")

    def test_preview_is_specific_to_target_and_requested_change(self):
        self.change("apply", "01")
        original = self.path.read_bytes()
        token = self.preview_token("01,04")
        self.change("apply", "04", token=token, expected=2)
        self.change("remove", token=token, expected=2)
        other = self.root / "second" / "AGENTS.md"
        other.parent.mkdir()
        other.write_bytes(original)
        self.cli("apply", "--target", other, "--ids", "01,04", "--expect", token, expected=2)
        self.assertEqual(other.read_bytes(), original)
        self.assertEqual(self.path.read_bytes(), original)
        self.change("apply", "04,01", token=token)
        self.change("apply", "01,04", token=token)  # Retry after success.
        remove = self.preview_token()
        self.change("remove", token=remove)
        self.change("remove", token=remove)
        self.change("apply", "01,04", token=token, expected=2)
        self.assertFalse(self.path.exists())

    def test_export_preview_and_fresh_install(self):
        text = self.cli("export", "--ids", "04,01")
        self.assertEqual([row[:2] for row in text.splitlines()], ["01", "04"])
        self.assertIn("独立判断", text)
        self.assertIn("保留需求", text)
        self.assertIn("保留需求", self.change("preview", "04"))
        self.change("verify", expected=1)
        self.assertEqual(list(self.root.iterdir()), [])
        self.change("apply", "04,01", token=self.preview_token("01,04"))
        self.assertIn(text.encode(), self.path.read_bytes())
        self.change("verify", "01,04")
        self.change("verify", "04", expected=1)
        self.change("verify")
        stat = self.path.stat()
        self.change("apply", "01,04")
        self.assertEqual(stat.st_ino, self.path.stat().st_ino)
        self.change("remove", token=self.preview_token())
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
                self.change("apply", "16", token=self.preview_token("16"))
                self.change("verify", "16")
                self.assertNotIn("独立判断", self.path.read_text(encoding="utf-8"))
                self.change("remove", token=self.preview_token())
                self.assertEqual(self.path.read_bytes(), original)
                if os.name != "nt":
                    self.assertEqual(self.path.stat().st_mode & 0o777, 0o640)

    def test_refuse_mixed_encoding_on_first_write(self):
        # Preview, apply and verify used to succeed despite a UTF-8 block in a
        # UTF-16 or GBK file. BOM-less UTF-16 can even decode as UTF-8 with NULs.
        for original in (BOM_UTF16_LE + "保留原规则\r\n".encode("utf-16le"),
                         "保留原规则\r\n".encode("gbk"),
                         "Existing rules\r\n".encode("utf-16le")):
            self.path.write_bytes(original)
            for action in ("preview", "apply", "verify"):
                with self.subTest(original=original, action=action):
                    self.cli(action, "--target", self.path, "--ids", "01,04",
                             expected=2, error="UTF-8")
                    self.assertEqual(self.path.read_bytes(), original)

    def test_legacy_mixed_encoding_only_allows_reviewed_removal(self):
        # Recreate v1.4.0 by attaching an intact block to the original bytes.
        # A file ending in UTF-16LE LF has a final NUL, so v1.4.0 added a separator.
        for original, seed in ((BOM_UTF16_LE + "项目\r\n".encode("utf-16le"), b"old"),
                               ("保留原规则\r\n".encode("gbk"), b"old\r\n"),
                               ("Text\r\n".encode("utf-16le"), b"old")):
            with self.subTest(original=original):
                self.path.write_bytes(seed)
                self.change("apply", "01")
                legacy = original + self.path.read_bytes()[len(seed):]
                self.path.write_bytes(legacy)
                for action in ("preview", "apply", "verify"):
                    self.cli(action, "--target", self.path, "--ids", "01",
                             expected=2, error="UTF-8")
                    self.assertEqual(self.path.read_bytes(), legacy)
                self.change("remove", expected=2)
                self.assertEqual(self.path.read_bytes(), legacy)
                token = self.preview_token()
                edited = legacy.replace(b"01.", b"02.")
                self.path.write_bytes(edited)
                self.change("remove", token=token, expected=2)
                self.assertEqual(self.path.read_bytes(), edited)
                self.path.write_bytes(legacy)
                self.change("remove", token=token)
                self.assertEqual(self.path.read_bytes(), original)

    def test_legacy_removal_never_guesses_separator_encoding(self):
        # Joining UTF-16LE text with a single ASCII LF leaves an odd number of bytes.
        self.path.write_bytes(b"seed")
        self.change("apply", "01")
        block = self.path.read_bytes()[len(b"seed"):]
        legacy = BOM_UTF16_LE + "首行\r\n".encode("utf-16le") + block
        self.path.write_bytes(legacy)
        token = self.preview_token()
        edited = legacy + "尾行\r\n".encode("utf-16le")
        self.path.write_bytes(edited)
        for args in (("preview", "--remove"), ("remove", "--expect", token)):
            self.cli(*args, "--target", self.path, expected=2, error="换行编码")
            self.assertEqual(self.path.read_bytes(), edited)

    def test_editor_adds_utf8_bom_before_first_marker(self):
        for newline in (b"\n", b"\r\n"):
            with self.subTest(newline=newline):
                self.path.unlink(missing_ok=True)
                self.change("apply", "01")
                block = self.path.read_bytes().replace(b"\n", newline)
                later = "追加规则".encode() + newline
                self.path.write_bytes(BOM_UTF8 + block + later)
                self.change("verify", "01")
                self.change("apply", "04", token=self.preview_token("04"))
                self.change("verify", "04")
                self.assertTrue(self.path.read_bytes().startswith(BOM_UTF8 + b"<!--"))
                self.change("remove", token=self.preview_token())
                self.assertEqual(self.path.read_bytes(), BOM_UTF8 + later)

    def test_user_additions_survive(self):
        self.change("apply", "01")
        token = self.preview_token("04")
        self.path.write_bytes(b"other private text\n" + self.path.read_bytes() + b"after")
        diff = self.change("preview", "04")
        self.assertNotIn("other private text", diff)
        self.assertIn("-01.", diff)
        self.assertIn("+04.", diff)
        self.change("apply", "04", token=token)
        deletion = self.cli("preview", "--remove", "--target", self.path)
        self.assertNotIn("other private text", deletion)
        self.assertIn("-04.", deletion)
        self.change("remove", token=self.preview_token())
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
            self.change("remove", token=self.preview_token())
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
            token = self.preview_token()
            self.path.write_bytes(converted.replace(b"01.", b"02."))
            self.change("remove", token=token, expected=2)
            self.path.write_bytes(converted)
            self.change("remove", token=token)
            self.assertEqual(self.path.read_bytes(), original.replace(old, new))

    def test_redirected_output_on_legacy_windows_code_page(self):
        # An unencodable status message used to report failure after a successful write.
        env = {"PYTHONIOENCODING": "cp1252"}
        self.assertIn("独立判断", self.cli("export", "--ids", "01", **env))
        self.cli("apply", "--target", self.path, "--ids", "01", **env)
        self.assertTrue(self.path.exists())
        self.cli("remove", "--target", self.path, "--expect", self.preview_token(**env), **env)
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
        self.change("preview", expected=2)
        self.cli("preview", "--target", self.path, "--ids", "01", "--remove", expected=2)
        self.cli("apply", "--target", self.path, "--remove", expected=2)
        self.change("apply", "01", token="bad", expected=2)
        self.change("preview", "01", token="0" * 64, expected=2)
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
