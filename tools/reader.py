"""Build the offline reader from the portable guide and its numbered rules."""
from html import escape
from pathlib import Path
import re


VERSION = "v1.3.0"


def build_reader(root: Path, out: Path) -> None:
    def read(name):
        path = root.resolve() / name
        if path.resolve() != path:
            raise ValueError(f"Refusing linked source: {name}")
        return path.read_text(encoding="utf-8")

    guide = read("START.md")
    source = read("skills/ai-setup/references/preferences.md")
    rules = re.findall(r"^(\d{2})\. \*\*(.+?)\*\* (.+)$", source, re.M)
    if [n for n, _, _ in rules] != [f"{i:02}" for i in range(1, 17)]:
        raise ValueError("Expected preferences 01 through 16 in order")
    if not guide.strip():
        raise ValueError("Empty conversation guide")
    prompts = re.findall(r"^```text\n(.*?)\n```$", read("docs/qianwen.md"), re.M | re.S)
    if len(prompts) != 1 or not prompts[0].strip():
        raise ValueError("Expected one Qianwen text prompt")
    questions = re.findall(r"^> (.+)$", read("docs/platforms.md"), re.M)
    if len(questions) != 4 or len(set(questions)) != 4:
        raise ValueError("Expected four distinct trial questions")
    titles = ("补回遗漏的表格", "只交指定结果", "有新证据时改判断", "过期、失败与新增")
    examples = "\n".join(f'<option value="{escape(q)}">{title}</option>'
                         for q, title in zip(questions, titles))
    labels = []
    for number, title, text in rules:
        labels.append(
            f'<label><input type="checkbox" value="{number}">'
            f'<span><b>{number}　{escape(title)}</b><span>{escape(text)}</span></span></label>'
        )
    template = Path(__file__).with_name("reader.html").read_text(encoding="utf-8")
    parts = {"VERSION": VERSION, "GUIDE": escape(guide, quote=False), "RULES": "\n".join(labels),
             "QIANWEN": escape(prompts[0], quote=False), "EXAMPLES": examples}
    page = re.sub(r"@(VERSION|GUIDE|RULES|QIANWEN|EXAMPLES)@", lambda m: parts[m[1]], template)
    out.mkdir(parents=True, exist_ok=True)
    (out / "AI-Setup.html").write_bytes(page.encode("utf-8"))
