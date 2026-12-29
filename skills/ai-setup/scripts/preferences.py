"""Select AI Setup rules and maintain one reversible project AGENTS.md block."""
import argparse
from codecs import BOM_UTF8
import difflib
import hashlib
import os
from pathlib import Path
import re
import stat
import sys
import tempfile


RULES = Path(__file__).resolve().parents[1] / "references" / "preferences.md"
BLOCK = re.compile(
    rb"^<!-- ai-setup:begin v1 (new|line|joined) ([0-9a-f]{64}) -->(\r?\n)"
    rb"(.+?)^<!-- ai-setup:end -->\3", re.M | re.S
)


def select(ids):
    entries = {}
    for line in RULES.read_text(encoding="utf-8").splitlines():
        match = re.fullmatch(r"([0-9]{2})\. \*\*[^*]+\*\* .+", line)
        if match:
            key = match[1]
            if key in entries:
                raise ValueError("来源文件中的编号重复")
            entries[key] = line
    keys = [key.strip() for key in ids.split(",")]
    if len(set(keys)) != len(keys) or any(key not in entries for key in keys):
        raise ValueError("请用不重复的有效编号，例如 01,04")
    return "".join(entries[key] + "\n" for key in sorted(keys))


def render(origin, newline, body):
    # Remember the separator we added so removal can restore a missing final newline.
    prefix = newline if origin == b"joined" else b""
    check = hashlib.sha256(origin + newline + body).hexdigest().encode()
    header = b"<!-- ai-setup:begin v1 " + origin + b" " + check + b" -->"
    return prefix + header + newline + body + b"<!-- ai-setup:end -->" + newline


def is_utf8_text(raw):
    # BOM-less UTF-16 with ASCII text also decodes as UTF-8, but contains NULs.
    try:
        return "\x00" not in raw.decode("utf-8")
    except UnicodeDecodeError:
        return False


def split(data):
    raw = data or b""
    markers = re.findall(rb"<!--\s*ai-setup\s*:", raw, re.I)
    if not markers:
        origin = b"new" if data is None else b"line"
        if raw and not raw.endswith(b"\n"):
            origin = b"joined"
        return raw, b"", b"", origin, b"\r\n" if b"\r\n" in raw else b"\n"
    # An editor can add a UTF-8 BOM immediately before the first marker.
    # Keep the BOM with the user's bytes, outside the managed block.
    prefix = BOM_UTF8 if raw.startswith(BOM_UTF8) else b""
    raw = raw[len(prefix):]
    conflict = "托管区被改动或标记有冲突，请先人工核对。文件未修改"
    match = BLOCK.search(raw)
    if len(markers) != 2 or not match:
        raise ValueError(conflict)
    origin, _, newline, body = match.groups()
    start = match.start() - (len(newline) if origin == b"joined" else 0)
    if start < 0 or not is_utf8_text(body):
        raise ValueError(conflict)
    block = raw[start:match.end()]
    if block != render(origin, newline, body):
        # Accept only a full LF/CRLF checkout conversion of a valid v1 block.
        other = b"\n" if newline == b"\r\n" else b"\r\n"
        prior = render(origin, other, body.replace(newline, other))
        if block != prior.replace(other, newline):
            raise ValueError(conflict)
    return prefix + raw[:start], body, raw[match.end():], origin, newline


def read(path):
    if path.name != "AGENTS.md" or path.is_symlink():
        raise ValueError("目标必须是明确指定的项目 AGENTS.md，不能是符号链接")
    home = Path.home()
    global_dirs = [home, home / ".codex", Path(os.getenv("CODEX_HOME") or home / ".codex")]
    if path.parent.resolve() in {d.resolve() for d in global_dirs}:
        raise ValueError("此工具只修改项目指令，不写个人全局指令")
    if not path.parent.is_dir():
        raise ValueError("项目目录不存在")
    if not path.exists():
        return None
    if not path.is_file():
        raise ValueError("目标不是普通文件")
    return path.read_bytes()


def save(path, original, updated):
    if read(path) != original:
        raise ValueError("目标有并发修改，请重新预览")
    if updated is None:
        path.unlink()
        return
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as file:
        temp = Path(file.name)
        try:
            file.write(updated)
            file.close()
            if original is not None:
                temp.chmod(stat.S_IMODE(path.stat().st_mode))
            if read(path) != original:
                raise ValueError("目标有并发修改，请重新预览")
            os.replace(temp, path)
        finally:
            temp.unlink(missing_ok=True)


def preview_token(path, body, desired):
    # Bind the reviewed change to this project, without recording unrelated instructions.
    target = os.fsencode(os.path.normcase(path.resolve()))
    return hashlib.sha256(b"\0".join((target, body, desired))).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("action", choices=["preview", "apply", "verify", "remove", "export"])
    parser.add_argument("--target", type=Path, help="项目中的 AGENTS.md 路径")
    parser.add_argument("--ids", help="完整目标编号集，例如 01,04")
    parser.add_argument("--remove", action="store_true", help="配合 preview 预览整段撤销")
    parser.add_argument("--expect", help="核对 preview 输出的标记后再更改或撤销")
    args = parser.parse_args()
    action, path = args.action, args.target
    if (path is None) != (action == "export"):
        parser.error("export 不接受 --target，其余操作须指定 --target")
    if args.remove and (action != "preview" or args.ids is not None):
        parser.error("--remove 只用于 preview 且不能同时指定 --ids")
    if args.expect is not None and action not in ("apply", "remove"):
        parser.error("--expect 只用于 apply 或 remove")
    if action == "remove" and args.ids is not None:
        parser.error("remove 撤销整个托管区。只保留部分条目请用 apply 并指定保留的编号")
    if args.ids is None and not args.remove and action not in ("remove", "verify"):
        parser.error("请用 --ids 指定全部希望保留的编号")
    selected = select(args.ids) if args.ids is not None else None
    if action == "export":
        sys.stdout.write(selected)
        return 0

    original = read(path)
    legacy = bool(original) and not is_utf8_text(original)
    if legacy:
        # Earlier versions could append a UTF-8 block to a non-UTF-8 file.
        # Still allow a checked removal without decoding or rewriting its surroundings.
        if action != "remove" and not args.remove:
            raise ValueError(
                "AGENTS.md 含非 UTF-8 字节或 NUL，文件未修改。请先备份。"
                "如有旧版托管区，先用 preview --remove 核对撤销。确认原编码后再另存为 UTF-8"
            )
        print("AGENTS.md 含非 UTF-8 字节或 NUL。仅允许核对并撤销完整托管区，不转换原文编码。",
              file=sys.stderr)
    before, body, after, origin, newline = split(original)
    needs_separator = origin == b"joined" and before and after and not before.endswith(b"\n")
    if legacy and needs_separator:
        # An ASCII line break could split a UTF-16 code unit.
        raise ValueError("旧版托管区前后都有正文，无法确定换行编码。请先人工核对，文件未修改")
    desired = selected.encode().replace(b"\n", newline) if selected else b""
    if action == "verify":
        if not body or (desired and body != desired):
            print("未找到托管区或与指定规则不符", file=sys.stderr)
            return 1
        print("托管区文件核验通过。新会话行为尚需单独验证")
    elif desired == body:
        print("无变化")
    elif action == "preview":
        # The diff intentionally excludes all surrounding project instructions.
        sys.stdout.writelines(difflib.unified_diff(
            body.decode().splitlines(True), desired.decode().splitlines(True),
            fromfile="现有托管区", tofile="拟写入托管区", n=max(len(body), len(desired))
        ))
        print("--expect", preview_token(path, body, desired))
    elif body and args.expect is None:
        plan = "--remove" if action == "remove" else f"--ids {args.ids}"
        raise ValueError(f"已有托管区，请对同一目标执行 preview {plan}，核对后带上 --expect。文件未修改")
    elif args.expect is not None and args.expect != preview_token(path, body, desired):
        raise ValueError("预览标记不匹配。请重新预览，核对项目、现有偏好和拟改内容。文件未修改")
    elif action == "remove":
        # A separator that we supplied now belongs between two user rules.
        if needs_separator:
            before += newline
        remaining = before + after
        save(path, original, None if not remaining and origin == b"new" else remaining)
        print("已撤销托管区")
    else:
        save(path, original, before + render(origin, newline, desired) + after)
        print("已写入项目文件，请在新会话验证行为")
    return 0


if __name__ == "__main__":
    # A redirected Windows stream can use a code page unable to encode Chinese.
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    sys.stderr.reconfigure(encoding="utf-8", newline="\n")
    try:
        sys.exit(main())
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        sys.exit(2)
