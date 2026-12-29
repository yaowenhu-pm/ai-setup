"""Build the offline reader from the portable guide and its numbered rules."""
from html import escape
from pathlib import Path
import json
import re


VERSION = "v1.8.0"


def build_reader(root: Path, out: Path, *, publish_site=False) -> str:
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
    compact = (
        "AI Setup · 仅本次试用\n"
        "请按末尾题目的要求交付，只参考下方适用的偏好。只用本条材料，不联网，不调用工具，不保存设置。\n\n"
        + "\n".join(f"{n} {title}　{text}" for n, title, text in rules)
        + "\n\n节选自 yaowenhu-pm · https://github.com/yaowenhu-pm/ai-setup "
          "· CC BY-NC 4.0 https://creativecommons.org/licenses/by-nc/4.0/ · 仅限非商业使用。\n\n本次问题\n"
    )
    # WorkBuddy can collapse pastes longer than 3000 characters.
    if any(len((compact + q).encode("utf-16-le")) // 2 > 3000 for q in questions):
        raise ValueError("Compact trial exceeds 3000 characters")
    labels = []
    for number, title, text in rules:
        labels.append(
            f'<label><input type="checkbox" value="{number}">'
            f'<span><b>{number}　{escape(title)}</b><span>{escape(text)}</span></span></label>'
        )
    template = Path(__file__).with_name("reader.html").read_text(encoding="utf-8")
    trials = {"try.txt" if i == 1 else f"try-{i}.txt": compact + q
              for i, q in enumerate(questions, 1)}
    tally = Path(__file__).with_name("tally.js").read_text(encoding="utf-8")
    compare = Path(__file__).with_name("compare.js").read_text(encoding="utf-8")
    choices = "\n".join(f'<option value="{n}">{n}　{escape(title)}</option>'
                        for n, title, _ in rules)
    scores = "\n".join(f"""<fieldset><legend>{side}　{label}</legend>
<label>最终结果<select id="score{side}" aria-label="{side} 最终结果" autocomplete="off"><option value="">尚未核对</option><option value="yes">可用</option><option value="no">不可用</option></select></label>
<label>纠正次数<input type="text" inputmode="numeric" autocomplete="off" id="redo{side}" aria-label="{side} 纠正次数" placeholder="选填"></label>
<label>总耗时（分钟）<input type="text" inputmode="decimal" autocomplete="off" id="time{side}" aria-label="{side} 总耗时（分钟）" placeholder="选填"></label>
</fieldset>""" for side, label in (("A", "不加偏好"), ("B", "只加一条")))
    if any("</script" in part.lower() for part in (tally, compare)):
        raise ValueError("Unsafe embedded script")
    parts = {"COMPARE": compare, "CHOICES": choices, "SCORES": scores,
             "TALLY": tally, "TRIAL_FILES": json.dumps(list(trials)), "COMPACT": escape(compact, quote=False), "VERSION": VERSION,
             "GUIDE": escape(guide, quote=False), "RULES": "\n".join(labels),
             "QIANWEN": escape(prompts[0], quote=False), "EXAMPLES": examples}
    page = re.sub(r"@(COMPARE|CHOICES|SCORES|TALLY|TRIAL_FILES|COMPACT|VERSION|GUIDE|RULES|QIANWEN|EXAMPLES)@", lambda m: parts[m[1]], template)
    out.mkdir(parents=True, exist_ok=True)
    (out / "AI-Setup.html").write_bytes(page.encode("utf-8"))
    if publish_site:
        site = out / "site"
        site.mkdir(exist_ok=True)
        for name, text in {"index.html": page, "start.txt": guide, **trials}.items():
            (site / name).write_bytes(text.encode("utf-8"))
    return trials["try.txt"]
