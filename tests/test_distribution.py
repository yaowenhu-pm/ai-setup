from hashlib import sha256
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
WORKBUDDY_PROJECT = "AI-Setup-WorkBuddy-Project.zip"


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

    def test_reader_guide_quotes_all_rules_exactly(self):
        rules = re.findall(r"^(\d{2})\. \*\*(.+?)\*\* (.+)$", self.start, re.M)
        rows = re.findall(r"^\| (\d{2}) (.+?) \| (.+) \|$",
                          (self.repo / "docs/guide.md").read_text(encoding="utf-8"), re.M)
        self.assertEqual(rules, rows)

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

    def test_workbuddy_skill_is_standalone(self):
        license_name = "ai-setup/licenses/CC-BY-NC-4.0.txt"
        with ZipFile(self.repo / "dist/ai-setup-workbuddy.zip") as archive:
            self.assertEqual(archive.namelist(), ["ai-setup/SKILL.md", license_name])
            self.assertIsNone(archive.testzip())
            for item in archive.infolist():
                self.assertEqual(item.external_attr >> 16, stat.S_IFREG | 0o644)
            self.assertEqual(archive.read(license_name).decode("utf-8"),
                             (self.repo / "skills" / license_name).read_text(encoding="utf-8"))
            skill = archive.read("ai-setup/SKILL.md").decode("utf-8")
        opening, header, body = skill.split("---\n", 2)
        self.assertEqual(opening, "")
        self.assertRegex(header, r"^name: ai-setup\ndescription: [^:<>\n]{1,128}\nlicense: CC-BY-NC-4\.0\n$")
        self.assertRegex(header, r"[\u4e00-\u9fff]")
        self.assertEqual(body.lstrip("\n"), self.start)
        self.assertIn("https://github.com/yaowenhu-pm/ai-setup", body)
        self.assertIn("https://creativecommons.org/licenses/by-nc/4.0/", body)
        self.assertNotRegex(body, r"(?i)\bpython[0-9.]*\b|scripts/preferences\.py|\.codex[/\\]")
        for link in re.findall(r"\]\(([^)\s]+)\)", body):
            self.assertEqual(urlsplit(link).scheme, "https", link)
        for topic in ("独立判断", "跨端", "定时任务", "提醒", "复盘", "休息", "快捷键", "Ego Lite"):
            self.assertIn(topic, body)

    def test_workbuddy_project_has_same_skill_guide_and_two_manual_questions(self):
        out = self.repo / "dist"
        root = "AI-Setup-WorkBuddy"
        prefix = f"{root}/.codebuddy/skills/"
        readme = f"{root}/README.md"
        files = ("ai-setup/SKILL.md", "ai-setup/licenses/CC-BY-NC-4.0.txt")
        commands = [f"{root}/.codebuddy/commands/ai-try-{i}.md" for i in (1, 2)]
        with ZipFile(out / WORKBUDDY_PROJECT) as project, ZipFile(out / "ai-setup-workbuddy.zip") as skill:
            self.assertCountEqual(project.namelist(), [prefix + name for name in files] + [readme] + commands)
            self.assertIsNone(project.testzip())
            for item in project.infolist():
                self.assertEqual(item.external_attr >> 16, stat.S_IFREG | 0o644)
            for name in files:
                self.assertEqual(project.read(prefix + name), skill.read(name))
            guide = project.read(readme).decode("utf-8")
            prompts = [project.read(path).decode("utf-8") for path in commands]
        self.assertEqual(guide, (self.repo / "docs/workbuddy-project.md").read_text(encoding="utf-8"))
        links = re.findall(r"\]\(([^)\s]+)\)", guide)
        self.assertTrue(any(urlsplit(link).hostname == "www.codebuddy.cn" for link in links))
        for link in links:
            url = urlsplit(link)
            self.assertTrue(url.scheme == "https" and url.hostname, link)
        questions = re.findall(r"^> (.+)$", guide, re.M)
        self.assertEqual(len(questions), 2)
        platform = (self.repo / "docs/platforms.md").read_text(encoding="utf-8")
        self.assertEqual(questions, re.findall(r"^> (.+)$", platform, re.M)[:2])
        for idx, (prompt, question) in enumerate(zip(prompts, questions), 1):
            self.assertIn(f"/ai-try-{idx}", guide)
            self.assertEqual(prompt, f"---\ndescription: AI Setup 试题 {idx}\ndisable-model-invocation: true\n---\n\n{question}\n")
            self.assertNotRegex(prompt, r"(?m)^!|\$\{|\x00|\x60|allowed-tools|\$ARGUMENTS")

    def test_public_site_matches_each_short_question(self):
        dist = self.repo / "dist"
        site = dist / "site"
        names = ["try.txt", "try-2.txt", "try-3.txt", "try-4.txt"]
        self.assertCountEqual([p.name for p in site.iterdir()], names + ["index.html", "start.txt"])
        self.assertEqual((site / "start.txt").read_bytes(), (dist / "AI-Setup-ChatGPT.txt").read_bytes())
        self.assertEqual((site / "index.html").read_bytes(), (dist / "AI-Setup.html").read_bytes())
        self.assertEqual((site / names[0]).read_bytes(), (dist / "AI-Setup-Trial.txt").read_bytes())
        guide = (self.repo / "docs/platforms.md").read_text(encoding="utf-8")
        questions = re.findall(r"^> (.+)$", guide, re.M)
        prefix = (site / names[0]).read_text(encoding="utf-8").split("本次问题\n")[0]
        for name, question in zip(names, questions):
            self.assertEqual((site / name).read_bytes(), (prefix + "本次问题\n" + question).encode())

    def test_public_artifacts_exclude_private_data(self):
        parts = [self.start, (self.repo / "dist/AI-Setup-Trial.txt").read_text(encoding="utf-8"), (self.repo / "dist/AI-Setup.html").read_text(encoding="utf-8")]
        parts.extend(p.read_text(encoding="utf-8") for p in (self.repo / "dist/site").glob("try*.txt"))
        for filename in ("ai-setup.zip", "ai-setup-workbuddy.zip", WORKBUDDY_PROJECT):
            with ZipFile(self.repo / "dist" / filename) as archive:
                parts.extend(archive.read(member).decode("utf-8") for member in archive.infolist())
        for text in parts:
            self.assertNotIn("private-test-fixture", text)
            self.assertNotIn(str(self.repo), text)
            self.assertNotRegex(text, r"(?i)/Users/|/home/|[a-z]:[\\/]Users[\\/]|file://|"
                                      r"github_pat_|gh[pousr]_[a-z0-9]{16,}|-----BEGIN [A-Z ]*PRIVATE KEY|"
                                      r"chatgpt\.com/(c|space)/|qianwen\.com/chat/|feishu\.cn/(docx|wiki)/")

    def test_manifest_and_reproducible_assets(self):
        out = self.repo / "dist"
        files = ("AI-Setup-ChatGPT.txt", "AI-Setup.html", "ai-setup-workbuddy.zip", "ai-setup.zip",
                 WORKBUDDY_PROJECT, "AI-Setup-Trial.txt")
        before = {name: (out / name).read_bytes() for name in files}
        manifest = "".join(f"{sha256(data).hexdigest()}  {name}\n" for name, data in before.items())
        self.assertEqual((out / "SHA256SUMS.txt").read_bytes(), manifest.encode("ascii"))
        # Stale files must not enter the checksum list on a subsequent build.
        (out / "local.txt").write_text("private-test-fixture", encoding="utf-8")
        subprocess.run([sys.executable, "-B", "tools/build.py"], cwd=self.repo, check=True)
        self.assertEqual((out / "SHA256SUMS.txt").read_bytes(), manifest.encode("ascii"))
        for name, data in before.items():
            self.assertEqual((out / name).read_bytes(), data, name)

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
