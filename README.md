# AI Setup

**把反复交代的事变成下次也能用的习惯。** 先拿一件具体工作试一次，再决定哪些偏好要留下，哪些重复任务可以交给 AI。

[读完整案例](docs/guide.md) · [给聊天助手的单文件](START.md) · [Codex 技能目录](skills/ai-setup) · [非商业使用条款](LICENSE)

## 先试一句

把下面这句话和项目链接一起交给能读网页的助手。如果手上是本地文件，上传 `START.md` 和自己的例子就可以开始。

> 请读取 AI Setup，用我接下来给的一个实际问题演示怎样减少返工。先解决眼前的问题，再建议哪些规则值得保留。先不改我的任何设置。

**例如**　“我让 AI 给调研表加一列官网，它却丢掉了原来的团队和试用记录。” 给出相关的两行样本即可。助手应先补回原字段，无法核实的内容留空标明，再给你一条可以在下次沿用的规则。

## 可以选哪些

| 遇到的问题 | 可以用的做法 |
| --- | --- |
| 说过的要求总要再说 | [从 16 条偏好中选](skills/ai-setup/references/preferences.md)，保留补充要求、独立判断或纠错复测。 |
| 换端后又要重新设置 | [按账号和设备核对](skills/ai-setup/references/sync.md)，保留差异，可以修改和撤销。 |
| 定时任务太多，提醒又太频繁 | [检查任务与通知](skills/ai-setup/references/tasks.md)，分别看是否执行、是否及时、是否值得打扰。 |
| 想知道哪里能更好地用 AI | [复盘一件真实工作](skills/ai-setup/references/coach.md)，改进问法、识别助手失误、取舍工作和休息。 |
| 换电脑就要重新适应 | [Mac 和 Windows 的五个快捷键](skills/ai-setup/references/desktop.md)，包括微信后台全局截屏。 |
| 经常跨站找资料 | [Ego Lite 与官方技能](skills/ai-setup/references/ego-lite.md)，从一个公开网页开始。 |

## 怎么用

**Codex**　交给支持安装 Skill 的 Codex 安装本项目的 `skills/ai-setup` 目录。也可以将该目录放入目标项目的 `.agents/skills/`。在新对话输入 `$ai-setup` 和具体问题。安装不会自动写入偏好或启用定时任务。

**ChatGPT 等对话助手**　提供 [START.md](START.md) 和任务，或上传打包后的纯文本文件。先看当次结果，再决定是否保存。当前助手不支持写入时，用它给出的短文本合并个人指令。

**维护**　修改 `skills/ai-setup/references/` 后运行 `python3 tools/build.py` 生成单文件与本地压缩包。项目偏好工具需要 Python 3.9 或更新版本，只依赖标准库。用 `python3 -m unittest discover -s tests` 检查。Windows 装有 Python 启动器时可用 `py -3` 替代 `python3`。

## 隐私与许可

只提供本次任务需要的脱敏材料。不要提交私人聊天、设备配置或账号凭据。项目文件可能被团队成员看到。

源码公开，**限非商业使用**。代码采用 PolyForm Noncommercial 1.0.0，内容和文档采用 CC BY-NC 4.0。商用请另行获取许可。第三方工具沿用各自条款。
