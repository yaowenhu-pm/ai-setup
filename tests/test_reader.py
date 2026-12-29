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

    def test_reject_misnumbered_rules(self):
        self.rules.write_text(self.rules.read_text(encoding="utf-8").replace(
            "01. **", "02. **"), encoding="utf-8")
        with self.assertRaises(ValueError):
            self.build()
        self.assertFalse((self.out / "AI-Setup.html").exists())


if __name__ == "__main__":
    unittest.main()
