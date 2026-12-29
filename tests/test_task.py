from html.parser import HTMLParser
from pathlib import Path
import re
import runpy
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class Markup(HTMLParser):
    def __init__(self, page):
        super().__init__()
        self.tags = []
        self.feed(page)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


class TaskReader(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        reader = runpy.run_path(str(ROOT / "tools/reader.py"))
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            reader["build_reader"](ROOT, out, publish_site=True)
            cls.page = (out / "site/index.html").read_text(encoding="utf-8")
            cls.offline = (out / "AI-Setup.html").read_text(encoding="utf-8")
        cls.tags = Markup(cls.page).tags

    def test_task_link_opens_the_same_reader(self):
        self.assertEqual(self.offline, self.page)
        self.assertFalse({"task","check"} & {a.get("id") for _, a in self.tags})
        self.assertTrue("#task" in self.page, "Missing #task route")
        for filename in ("README.md", "docs/guide.md"):
            text = (ROOT / filename).read_text(encoding="utf-8")
            self.assertTrue("https://yaowenhu.cn/ai-setup/#task" in text, filename)
            self.assertTrue("https://yaowenhu.cn/ai-setup/#check" in text, filename)

    def test_task_and_preview_start_empty(self):
        for field in ("taskInput", "tallyInput", "preview"):
            matches = [a for tag, a in self.tags if tag == "textarea" and a.get("id") == field]
            self.assertEqual(len(matches), 1, field)
            attrs = matches[0]
            empty = rf"""<textarea\b[^>]*\bid=["']{field}["'][^>]*>\s*</textarea>"""
            self.assertIsNotNone(re.search(empty, self.page), field)
            if field != "preview":
                self.assertNotIn("readonly", attrs)
                self.assertEqual(attrs.get("autocomplete"), "off")
                self.assertEqual(attrs.get("spellcheck"), "false")
            else:
                self.assertIn("readonly", attrs)

    def test_draft_stays_local(self):
        csp, = [a["content"] for tag, a in self.tags if tag == "meta"
                and a.get("http-equiv", "").lower() == "content-security-policy"]
        directives = {k: v for k, *v in (d.split() for d in csp.split(";") if d.strip())}
        for name in ("default-src", "form-action", "connect-src"):
            sources = directives.get(name, directives["default-src"] if name == "connect-src" else [])
            self.assertEqual(sources, ["'none'"], name)
        # Inspect executable code only. The embedded guide contains user-facing examples.
        scripts = "\n".join(re.findall(r"<script\b[^>]*>(.*?)</script>", self.page, re.S))
        self.assertTrue("taskInput" in scripts, "Missing task input handling")
        self.assertNotRegex(scripts, r"\b(?:innerHTML|outerHTML|insertAdjacentHTML|localStorage|"
                                     r"sessionStorage|indexedDB|sendBeacon|XMLHttpRequest|WebSocket)\b"
                                     r"|\bfetch\s*\(|clipboard\s*\.\s*read(?:Text)?\b|document\.cookie")

    def test_compare_route_and_private_defaults(self):
        self.assertNotIn("compare", {v.get("id") for _, v in self.tags})
        self.assertIn('href="#compare"', self.page)
        for name in ("README.md", "docs/guide.md", "docs/platforms.md"):
            self.assertIn("https://yaowenhu.cn/ai-setup/#compare",
                          (ROOT / name).read_text(encoding="utf-8"))
        for field in ("standardNote", "previewA", "previewB", "recordText",
                      "timeA", "timeB", "scoreA", "scoreB", "redoA", "redoB"):
            attrs, = [v for _, v in self.tags if v.get("id") == field]
            self.assertEqual(attrs["autocomplete"], "off", field)
            if field.startswith("preview") or field == "recordText":
                self.assertIn("readonly", attrs)

    def test_compare_choices_match_numbered_preferences(self):
        choices = self.page.split('id="compareRule"')[1].split("</select>")[0]
        names = re.findall(r'<option value="(\d\d)">([^<]+)</option>', choices)
        source = ROOT / "skills/ai-setup/references/preferences.md"
        titles = re.findall(r"^(\d\d)\. \*\*(.+?)\*\*", source.read_text(encoding="utf-8"), re.M)
        self.assertEqual(names, [(n, n + "　" + title) for n, title in titles])
        self.assertEqual(len(names), 16)
