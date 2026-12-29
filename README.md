# AI Setup

**把反复交代的事变成下次也能用的习惯。** 先拿一件具体工作试一次，再决定哪些偏好要留下，哪些重复任务可以交给 AI。

[八个实际案例](docs/guide.md) · [下载 Skill](https://github.com/yaowenhu-pm/ai-setup/releases/latest/download/ai-setup.zip) · [下载对话版](https://github.com/yaowenhu-pm/ai-setup/releases/latest/download/AI-Setup-ChatGPT.txt) · [非商业使用条款](LICENSE)

## 一句话开始

**用 Codex**　复制这一行。安装后在新对话中输入 `$ai-setup`，说一件你想改进的事。

```text
请把这个 Skill 安装到当前项目，保留现有配置，先不改偏好或定时任务。https://github.com/yaowenhu-pm/ai-setup/tree/v1.0.1/skills/ai-setup
```

**用 ChatGPT 或其他能读链接的助手**　复制这一行，然后给出一个真实例子。

```text
请按这份指南帮我解决一次返工，再推荐一条可以保留的规则，先不改设置。https://raw.githubusercontent.com/yaowenhu-pm/ai-setup/v1.0.1/START.md
```

**用千问**　优先发 GitHub 网页地址。普通对话实测能读到这一版，直接访问原文地址有时会失败。

```text
请按这份指南帮我解决一次返工，再推荐一条可以保留的规则，先不改设置。https://github.com/yaowenhu-pm/ai-setup/blob/v1.0.1/START.md
```

**助手打不开链接**　下载[对话版文本](https://github.com/yaowenhu-pm/ai-setup/releases/latest/download/AI-Setup-ChatGPT.txt)，将文件或正文和问题一起发给助手。需要确认它读到了什么时，补一句“请附上对应条目的编号和原文，没读到请直说”。

**想直接试一下**　把这段发给助手。

> 我的调研表原来有“甲组｜工具 A｜试过导出”和“乙组｜工具 B｜还没试”。后来我说“加上官网”，它却删掉了原来的内容。甲组官网是 https://a.example ，乙组还没查到。帮我修好表格，以后怎么少返工？

你应该拿回一张保留原有数据的四列表格，乙组的官网标为待查。随后助手可以建议一条规则，让后续补充默认保留此前要求。若只想修这一次，到这里就可以结束。

## 可以选哪些

| 遇到的问题 | 可以用的做法 |
| --- | --- |
| 说过的要求总要再说 | [从 16 条偏好中选](skills/ai-setup/references/preferences.md)，保留补充要求、独立判断或纠错复测。 |
| 换端后又要重新设置 | [按账号和设备核对](skills/ai-setup/references/sync.md)，保留差异，可以修改和撤销。 |
| 定时任务太多，提醒又太频繁 | [检查任务与通知](skills/ai-setup/references/tasks.md)，分别看是否执行、是否及时、是否值得打扰。 |
| 想知道哪里能更好地用 AI | [复盘一件真实工作](skills/ai-setup/references/coach.md)，改进问法、识别助手失误、取舍工作和休息。 |
| 换电脑就要重新适应 | [Mac 和 Windows 的五个快捷键](skills/ai-setup/references/desktop.md)，包括微信后台全局截屏。 |
| 经常跨站找资料 | [Ego Lite 与官方技能](skills/ai-setup/references/ego-lite.md)，从一个公开网页开始。 |

## 安装与撤销

**Codex**　也可以将 [Skill 压缩包](https://github.com/yaowenhu-pm/ai-setup/releases/latest/download/ai-setup.zip)解压到目标项目的 `.agents/skills/`，确认有 `.agents/skills/ai-setup/SKILL.md`。更新前先比较差异。要停用，移出该技能目录即可。若此前另外写过偏好或设置过任务，按[保存与撤销](skills/ai-setup/references/sync.md)和[定时任务](skills/ai-setup/references/tasks.md)分别处理。

**ChatGPT 等对话助手**　提供 [START.md](START.md) 和任务，或上传打包后的纯文本文件。先看当次结果，再决定是否保存。当前助手不支持写入时，用它给出的短文本合并个人指令。

**WorkBuddy**　下载 [Skill 压缩包](https://github.com/yaowenhu-pm/ai-setup/releases/latest/download/ai-setup.zip)，按[腾讯官方说明](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)走“技能 → 添加技能 → 上传技能”，在新任务中选用。这个入口无需先连接 GitHub。压缩包结构已核对，WorkBuddy 实际导入与调用仍待验证。若无法导入，用对话版。

**千问**　网页版普通对话和千问 Go! 工作模式均可先试上面的调研表。仅使用对话版时，结果只用于本次对话。

## 维护

查看[实测结果与复测方法](tests/conversations.md)。助手能答对一次，仍需另行核对偏好是否保存、其他设备是否同步、提醒是否真正送达。发布新版时，更新本页三个入口的版本号。

**构建**　修改 `skills/ai-setup/references/` 后运行 `python3 tools/build.py` 生成单文件与本地压缩包。项目偏好工具需要 Python 3.9 或更新版本，只依赖标准库。用 `python3 -m unittest discover -s tests` 检查。Windows 装有 Python 启动器时可用 `py -3` 替代 `python3`。

## 隐私与许可

只提供本次任务需要的脱敏材料。不要提交私人聊天、设备配置或账号凭据。项目文件可能被团队成员看到。

源码公开，**限非商业使用**。代码采用 PolyForm Noncommercial 1.0.0，内容和文档采用 CC BY-NC 4.0。商用请另行获取许可。第三方工具沿用各自条款。
