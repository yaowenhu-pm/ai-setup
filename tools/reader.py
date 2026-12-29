"""Build the offline reader from the portable guide and its numbered rules."""
from html import escape
from pathlib import Path
import re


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
    labels = []
    for number, title, text in rules:
        labels.append(
            f'<label><input type="checkbox" value="{number}">'
            f'<span><b>{number}　{escape(title)}</b><span>{escape(text)}</span></span></label>'
        )
    template = Path(__file__).with_name("reader.html").read_text(encoding="utf-8")
    parts = {"GUIDE": escape(guide, quote=False), "RULES": "\n".join(labels)}
    page = re.sub(r"@(GUIDE|RULES)@", lambda m: parts[m[1]], template)
    out.mkdir(parents=True, exist_ok=True)
    (out / "AI-Setup.html").write_bytes(page.encode("utf-8"))
