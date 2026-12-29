"""Build portable, non-personal AI Setup files from a closed set of sources."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
import re
from reader import build_reader

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "ai-setup"
REFERENCES = ("preferences", "sync", "tasks", "coach", "desktop", "ego-lite")
FILES = ("SKILL.md", "agents/openai.yaml", "scripts/preferences.py",
         "licenses/NOTICE.txt", "licenses/CC-BY-NC-4.0.txt",
         "licenses/PolyForm-Noncommercial-1.0.0.txt") + tuple(
             f"references/{name}.md" for name in REFERENCES)
WORKBUDDY_HEADER = """---
name: ai-setup
description: 用真实任务改进 AI 协作，按需整理长期偏好、跨端同步、定时提醒、工作复盘和桌面操作。用户只想试用时不修改设置。
license: CC-BY-NC-4.0
---

"""


def source(name, root=SKILL):
    path = root / name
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


def package(path, files, root="ai-setup"):
    with ZipFile(path, "w") as z:
        for name, content in files:
            member = ZipInfo(f"{root}/{name}", (2026, 1, 1, 0, 0, 0))
            member.create_system = 3  # Stable Unix permissions on every build host.
            member.external_attr = 0o100644 << 16
            z.writestr(member, content.encode("utf-8"), compress_type=ZIP_DEFLATED)


def build():
    content = portable()
    numbers = re.findall(r"^(\d{2})\. \*\*", content, flags=re.M)
    if numbers != [f"{i:02}" for i in range(1, 17)]:
        raise ValueError("Check preference numbers")
    (ROOT / "START.md").write_bytes(content.encode("utf-8"))
    out = ROOT / "dist"
    out.mkdir(exist_ok=True)
    chat = out / "AI-Setup-ChatGPT.txt"
    codex = out / "ai-setup.zip"
    workbuddy = out / "ai-setup-workbuddy.zip"
    project = out / "AI-Setup-WorkBuddy-Project.zip"
    chat.write_bytes(content.encode("utf-8"))
    trial = out / "AI-Setup-Trial.txt"
    trial.write_bytes(build_reader(ROOT, out, publish_site=True).encode("utf-8"))
    package(codex, ((name, source(name)) for name in FILES))
    # The standalone skill needs no scripts, additional references or private paths.
    license_path = "licenses/CC-BY-NC-4.0.txt"
    skill_files = (("SKILL.md", WORKBUDDY_HEADER + content), (license_path, source(license_path)))
    package(workbuddy, skill_files)
    # Share the exact same two files without collecting anything from a local project.
    project_files = [(f".codebuddy/skills/ai-setup/{name}", text) for name, text in skill_files]
    guide = source("docs/workbuddy-project.md", root=ROOT)
    project_files.append(("README.md", guide))
    # Only the two public questions, verbatim. No answer key, inline shell or tool grants.
    questions = re.findall(r"^> (.+)$", guide, re.M)
    expected = re.findall(r"^> (.+)$", source("docs/platforms.md", root=ROOT), re.M)
    if len(questions) != 2 or questions != expected[:2]:
        raise ValueError("WorkBuddy trials must match the first two questions")
    for i, q in enumerate(questions, 1):
        if re.search(r"[!@$`\x00]", q):
            raise ValueError("WorkBuddy commands require plain text")
        text = (f"---\ndescription: AI Setup 试题 {i}\n"
                f"disable-model-invocation: true\n---\n\n{q}\n")
        project_files.append((f".codebuddy/commands/ai-try-{i}.md", text))
    package(project, project_files, root="AI-Setup-WorkBuddy")
    assets = (chat, out / "AI-Setup.html", workbuddy, codex, project, trial)
    sums = "".join(f"{sha256(path.read_bytes()).hexdigest()}  {path.name}\n"
                   for path in assets)
    (out / "SHA256SUMS.txt").write_bytes(sums.encode("ascii"))
    print(f"AI Setup: {len(numbers)} preferences, {len(assets)} release assets and SHA256SUMS.txt")


if __name__ == "__main__":
    build()
