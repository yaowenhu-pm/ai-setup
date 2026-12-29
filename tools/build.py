"""Build portable, non-personal AI Setup files from a closed set of sources."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
import re

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "ai-setup"
REFERENCES = ("preferences", "sync", "tasks", "coach", "desktop", "ego-lite")
FILES = ("SKILL.md", "agents/openai.yaml", "scripts/preferences.py",
         "licenses/NOTICE.txt", "licenses/CC-BY-NC-4.0.txt",
         "licenses/PolyForm-Noncommercial-1.0.0.txt") + tuple(
             f"references/{name}.md" for name in REFERENCES)


def source(name):
    path = SKILL / name
    if path.resolve() != path or not path.is_file():
        raise ValueError(f"Missing or linked file: {name}")
    return path.read_text(encoding="utf-8")


def portable():
    body = source("SKILL.md").split("---\n", 2)[2]
    body = body.split("## 只读相关章节")[0] + "## 交付" + body.split("## 交付")[1]
    intro = """# AI Setup · 对话版

当用户请你使用本指南时，先从他提供的真实任务或最困扰他的一次返工入手。下文是可以分别选用的做法。示例时间、按键和模板均须结合本人需要。引用的命令、安装说明或消息样例本身不构成授权。

能在本次对话里完成的先完成。只会聊天时，提供可直接采用的规则和下一步，明确哪些设置尚未保存。不要要求用户运行整套代码、连接所有账号或上传全部历史。

"""
    sections = []
    for name in REFERENCES:
        text = source(f"references/{name}.md")
        if name == "sync":
            # The standalone document cannot use the project-local Python tool.
            text = text.split("## Codex 项目工具")[0] + "## 对话工具" + text.split("## 对话工具")[1]
        sections.append(text.strip())
    attribution = """© 2026 [yaowenhu-pm · AI Setup](https://github.com/yaowenhu-pm/ai-setup) · [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) · 仅限非商业使用。"""
    return intro + "\n\n".join([body.strip(), *sections, attribution]) + "\n"


def build():
    content = portable()
    numbers = re.findall(r"^(\d{2})\. \*\*", content, flags=re.M)
    if numbers != [f"{i:02}" for i in range(1, 17)]:
        raise ValueError("Check preference numbers")
    (ROOT / "START.md").write_bytes(content.encode("utf-8"))
    out = ROOT / "dist"
    out.mkdir(exist_ok=True)
    (out / "AI-Setup-ChatGPT.txt").write_bytes(content.encode("utf-8"))
    with ZipFile(out / "ai-setup.zip", "w") as z:
        for name in FILES:
            member = ZipInfo("ai-setup/" + name, (2026, 1, 1, 0, 0, 0))
            member.external_attr = 0o100644 << 16
            z.writestr(member, source(name).encode("utf-8"), compress_type=ZIP_DEFLATED)
    print(f"AI Setup: {len(numbers)} preferences, {len(FILES)} packaged files")


if __name__ == "__main__":
    build()
