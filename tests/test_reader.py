from html import unescape
from pathlib import Path
import importlib.util
import re
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
RULES = Path("skills/ai-setup/references/preferences.md")
spec = importlib.util.spec_from_file_location("reader", ROOT / "tools/reader.py")
reader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reader)


class Reader(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.out = self.root / "export"
        self.rules = self.root / RULES
        self.rules.parent.mkdir(parents=True)
        self.rules.write_bytes((ROOT / RULES).read_bytes())
        self.qianwen = self.root / "docs/qianwen.md"
        self.qianwen.parent.mkdir()
        self.qianwen.write_bytes((ROOT / "docs/qianwen.md").read_bytes())
        self.platforms = self.root / "docs/platforms.md"
        self.platforms.write_bytes((ROOT / "docs/platforms.md").read_bytes())
        self.guide = self.root / "START.md"
        self.guide.write_bytes((ROOT / "START.md").read_bytes())

    def build(self):
        reader.build_reader(self.root, self.out)
        return (self.out / "AI-Setup.html").read_text(encoding="utf-8")

    def test_standalone_reader(self):
        page = self.build()
        self.assertEqual(list(self.out.iterdir()), [self.out / "AI-Setup.html"])
        self.assertNotRegex(page, r"<(?:script|img|iframe)\b[^>]*\bsrc=|<link\b")
        self.assertIn("default-src 'none'", page)
        self.assertEqual(re.findall(r'type="checkbox" value="(\d+)"', page),
                         [f"{n:02}" for n in range(1, 17)])
        for value in re.findall(r"^\d{2}\. \*\*.+?\*\* (.+)$",
                                self.rules.read_text(encoding="utf-8"), re.M):
            self.assertIn(value, unescape(page.split('id="pick">')[1].split("</details>")[0]))
        for label in ("ChatGPT", "Codex", "WorkBuddy", "千问", "本次对话", "当前项目",
                      "个人长期偏好", "CC BY-NC 4.0"):
            self.assertIn(label, page)

    def test_guide_round_trip_and_escaping(self):
        payload = "</textarea><script>alert('unexpected')</script> & @RULES@"
        content = self.guide.read_text(encoding="utf-8") + payload
        self.guide.write_text(content, encoding="utf-8")
        self.rules.write_text(self.rules.read_text(encoding="utf-8").replace(
            "01. **", "01. **<img src=x>"), encoding="utf-8")
        page = self.build()
        full = re.search(r'<textarea id="full"[^>]*>(.*?)</textarea>', page, re.S)[1]
        self.assertEqual(unescape(full), content)
        self.assertNotIn("<img src=x>", page)
        self.assertEqual(page.count("<script>"), 1)

    def test_go_uses_only_the_three_scoped_rules(self):
        page = self.build()
        block = re.search(r'<textarea [^>]*id="goPrompt"[^>]*>(.*?)</textarea>', page, re.S)[1]
        prompt = unescape(block)
        self.assertEqual(prompt, self.qianwen.read_text(encoding="utf-8").split("```text\n")[1].split("\n```")[0])
        self.assertEqual(re.findall(r"^(\d{2}) ", prompt, re.M), ["01", "04", "07"])
        for num, title, rule in re.findall(r"^(\d{2})\. \*\*(.+?)\*\* (.+)$",
                                          self.rules.read_text(encoding="utf-8"), re.M):
            if num in {"01", "04", "07"}:
                self.assertIn(f"{num} {title}：{rule}", prompt)
        for guard in ("仅自己可见", "当前消息", "不联网", "不调用工具", "不创建任务", "禁止自动改写重试", "CC BY-NC 4.0"):
            self.assertIn(guard, prompt)
        self.assertNotIn("START.md", prompt)
        self.assertNotIn("保留原文中的 16 条编号", page)
        self.assertIn("entry = el('goPrompt').value", page)

    def test_trial_uses_short_rules_and_one_unchanged_question(self):
        page = self.build()
        compact = unescape(re.search(r'<textarea [^>]*id="compact"[^>]*>(.*?)</textarea>', page, re.S)[1])
        self.assertNotIn("安装到", compact)
        self.assertIn("不保存设置", compact)
        for n, title, body in re.findall(r"^(\d{2})\. \*\*(.+?)\*\* (.+)$",
                                        self.rules.read_text(encoding="utf-8"), re.M):
            self.assertEqual(compact.count(f"{n} {title}　{body}"), 1)
        questions = re.findall(r"^> (.+)$", self.platforms.read_text(encoding="utf-8"), re.M)
        self.assertEqual(len(questions), 4)
        for question in questions:
            self.assertNotIn(question, compact)
            self.assertLessEqual(len((compact + question).encode("utf-16-le")), 6000)
        first = reader.build_reader(self.root, self.out)
        self.assertEqual(first, compact + questions[0])

    def test_overlong_trial_stops_build(self):
        content = self.platforms.read_text(encoding="utf-8").replace("> 我做", "> " + "例" * 3001, 1)
        self.platforms.write_text(content, encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "3000"):
            self.build()

    def test_prompt_does_not_expand_permissions(self):
        page = self.build()
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        prompt = next(line for line in readme.splitlines() if line.startswith("请只在当前项目安装"))
        self.assertIn(prompt.split("https://")[0], page)
        self.assertIn("停止安装", prompt)
        self.assertIn("不改全局配置", prompt)

    def test_go_prompt_escaping_and_empty_source(self):
        self.qianwen.write_text("```text\n</textarea><script></script>@GUIDE@\n```", encoding="utf-8")
        page = self.build()
        self.assertEqual(page.count("<script>"), 1)
        self.assertIn("&lt;/textarea&gt;&lt;script&gt;&lt;/script&gt;@GUIDE@", page)
        self.qianwen.write_text("", encoding="utf-8")
        with self.assertRaises(ValueError):
            self.build()

    def test_complete_task_before_recommending_a_rule(self):
        prompt = "请按指南完成我的任务。只要结果时按指定格式结束，需要建议时再附一条相关规则及其编号和原文。没读到指南请直说，先不改设置。"
        for text in (self.build(), (ROOT / "README.md").read_text(encoding="utf-8"),
                     (ROOT / "docs/platforms.md").read_text(encoding="utf-8")):
            self.assertIn(prompt, text)

    def test_questions_match_documentation_and_escape_attributes(self):
        payload = '"><img src=x> & @GUIDE@'
        content = self.platforms.read_text(encoding="utf-8").replace("> 我做", "> " + payload, 1)
        self.platforms.write_text(content, encoding="utf-8")
        page = self.build()
        options = page.split('id="example">')[1].split('</select>')[0]
        self.assertNotIn('<img', options)
        self.assertEqual([unescape(x) for x in re.findall(r'value="([^"]+)"', options)],
                         re.findall(r"^> (.+)$", content, re.M))
        self.platforms.write_text(content + "\n> extra question", encoding="utf-8")
        with self.assertRaises(ValueError):
            self.build()

    def test_distinct_workbuddy_links_and_version(self):
        page = self.build()
        release, = set(re.findall(r"v[0-9]+\.[0-9]+\.[0-9]+", page.split('<main>')[0]))
        for key, file in (("download", "ai-setup-workbuddy.zip"), ("codexZip", "ai-setup.zip"), ("projectZip", "AI-Setup-WorkBuddy-Project.zip")):
            link, = re.findall(f'<a [^>]*id="{key}" href="([^"]+)"', page)
            self.assertEqual(link, f"https://github.com/yaowenhu-pm/ai-setup/releases/download/{release}/{file}")

    def test_release_and_entry_links_match_docs(self):
        html = self.build()
        self.assertNotIn("@VERSION@", html)
        for item in (html, (ROOT / "README.md").read_text(encoding="utf-8"),
                     (ROOT / "docs/platforms.md").read_text(encoding="utf-8")):
            self.assertIn("https://yaowenhu.cn/ai-setup/start.txt", item)
            self.assertIn(reader.VERSION, item)
            versions = set(re.findall(r"/(v[0-9]+[.][0-9]+[.][0-9]+)/", item))
            self.assertEqual(versions, {reader.VERSION})
        self.assertNotIn("localStorage", html)
        self.assertNotIn("sessionStorage", html)

    def test_first_use_matches_published_prompt(self):
        page = self.build()
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        first = next(line[2:] for line in readme.splitlines() if line.startswith("> 请做网页末尾"))
        self.assertIn(first, page)
        self.assertIn('id="trial" open', page)
        self.assertNotIn('href="#prefs"', page)
        self.assertNotRegex(page, r"navigator\.clipboard\.read")

    def test_reject_misnumbered_rules(self):
        self.rules.write_text(self.rules.read_text(encoding="utf-8").replace(
            "01. **", "02. **"), encoding="utf-8")
        with self.assertRaises(ValueError):
            self.build()
        self.assertFalse((self.out / "AI-Setup.html").exists())


if __name__ == "__main__":
    unittest.main()
