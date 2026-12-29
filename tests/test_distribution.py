from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
SECTIONS = ("preferences", "sync", "tasks", "coach", "desktop", "ego-lite")


class Distribution(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.repo = Path(tmp.name).resolve()
        for folder in ("tools", "skills", "docs", "tests"):
            shutil.copytree(ROOT / folder, cls.repo / folder, symlinks=True)
        for name in ("README.md", "LICENSE"):
            shutil.copyfile(ROOT / name, cls.repo / name)
        cls.skill = cls.repo / "skills/ai-setup"
        # A local file beside public sources must not enter the bundle.
        (cls.skill / ".env.test").write_text("private-test-fixture", encoding="utf-8")
        subprocess.run([sys.executable, "-B", "tools/build.py"], cwd=cls.repo, check=True)
        cls.start = (cls.repo / "START.md").read_text(encoding="utf-8")

    def test_portable_exports_match_sources(self):
        self.assertEqual(self.start, (ROOT / "START.md").read_text(encoding="utf-8"))
        self.assertEqual(self.start.encode(), (self.repo / "dist/AI-Setup-ChatGPT.txt").read_bytes())
        skill = (self.skill / "SKILL.md").read_text(encoding="utf-8").split("---\n", 2)[2]
        for section in re.split(r"(?ms)^## 只读相关章节\n.*?(?=^## 交付)", skill):
            self.assertIn(section.strip(), self.start)
        for name in SECTIONS:
            source = (self.skill / f"references/{name}.md").read_text(encoding="utf-8")
            if name == "sync":  # Project-only commands don't belong in chat.
                source = re.sub(r"(?ms)^## Codex 项目工具\n.*?(?=^## 对话工具)", "", source)
            self.assertEqual(self.start.count(source.strip()), 1, name)
        self.assertNotIn("scripts/preferences.py", self.start)

    def test_preferences_and_shortcuts(self):
        numbers = re.findall(r"^(\d\d)\. \*\*.+?\*\* \S", self.start, re.M)
        self.assertEqual(numbers, [f"{i:02d}" for i in range(1, 17)])
        shortcuts = re.findall(r"^\| ([^|]+) \| Option \+ ([A-Z]) \| Alt \+ ([A-Z]) \|",
                               self.start, re.M)
        expected = {"最小化": "S", "最大化与还原": "X", "留边居中": "Z",
                    "关闭当前窗口": "C", "微信全局截屏": "A"}
        self.assertCountEqual(shortcuts, [(action, key, key) for action, key in expected.items()])

    def test_examples_do_not_merge_separate_complaints(self):
        # Check the source of the v1.0.0 regression. Live responses need a separate test.
        for source in (self.start, (self.skill / "references/preferences.md").read_text(encoding="utf-8")):
            example, = [line for line in source.splitlines() if "再加官网" in line]
            self.assertIn("04", example)
            self.assertNotIn("10", example)
            self.assertNotIn("格式", example)
            self.assertIn("示例不代表用户的经历", source)

    def test_zip_has_only_public_files(self):
        files = ["SKILL.md", "agents/openai.yaml", "scripts/preferences.py", "licenses/NOTICE.txt"]
        files.extend(f"references/{name}.md" for name in SECTIONS)
        for license_name in ("CC-BY-NC", "PolyForm-Noncommercial"):
            license_file, = self.skill.glob(f"licenses/{license_name}-[0-9]*.txt")
            files.append(license_file.relative_to(self.skill).as_posix())
        with ZipFile(self.repo / "dist/ai-setup.zip") as archive:
            # Match whole names including the root. Reject duplicates, extra paths and traversal.
            self.assertCountEqual(archive.namelist(), [f"ai-setup/{path}" for path in files])
            for item in archive.infolist():
                self.assertFalse(stat.S_ISLNK(item.external_attr >> 16), item.filename)
                source = self.repo / "skills" / item.filename
                self.assertEqual(archive.read(item), source.read_text(encoding="utf-8").encode(),
                                 item.filename)

    def test_local_markdown_links(self):
        for doc in self.repo.rglob("*.md"):
            for link in re.findall(r"\]\(([^)\s]+)\)", doc.read_text(encoding="utf-8")):
                url = urlsplit(link)
                if url.scheme or url.netloc or not url.path:
                    continue
                with self.subTest(doc=doc.relative_to(self.repo), link=link):
                    target = (doc.parent / unquote(url.path)).resolve()
                    self.assertTrue(target.is_relative_to(self.repo) and target.exists())


if __name__ == "__main__":
    unittest.main()
