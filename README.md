# AI Setup

**[直接试用](https://yaowenhu.cn/ai-setup/)**　你说“再加一列官网”，助手却把原表丢了。打开[复盘一次返工](https://yaowenhu.cn/ai-setup/#compare)，复制“先修这次”里的话，发回原对话。无需把聊天记录贴进网页，也不用安装技能。

[八个做法](docs/guide.md) · [平台操作](docs/platforms.md) · [十页 PDF](https://github.com/yaowenhu-pm/ai-setup/releases/download/v1.8.0/AI-Setup.pdf) · [离线选择页](https://github.com/yaowenhu-pm/ai-setup/releases/download/v1.8.0/AI-Setup.html) · [扩展计划](docs/roadmap.md) · [限非商业使用](LICENSE)

**同样的问题反复出现时**，再试“同题对照”。贴入脱敏原问题，选一条偏好。用同一助手和模型开两个空白对话，各发一份。两份都只处理给定文字，只差这一条偏好。先看结果能不能用，再比较纠正次数和总耗时。[看一个例子](docs/guide.md#复盘一次返工)

[四道题的实测](tests/one-rule.md#本轮结果)中，两组都完成了三道。剩下的快捷键题，补齐设备约定后两组都答对了。遇到同一个遗漏，先查材料里有没有写清关键事实。

## 一句话开始

有现成问题，先直接问。用下面三个入口时，先核对预览，再复制给助手。

| 入口 | 什么时候用 | 复制的内容 |
| --- | --- | --- |
| [只发原问题](https://yaowenhu.cn/ai-setup/#direct) | 一次性提问，或想先测原问法 | 原样复制，保留换行，不加规则。 |
| [偏好和问题](https://yaowenhu.cn/ai-setup/#task) | 根据给定文字改稿、核对表格 | 选中的偏好、脱敏原稿和要求。仅限本次对话，不联网、不调用工具。 |
| [只发偏好](https://yaowenhu.cn/ai-setup/#prefs) | 已在助手里交代任务，或需要联网、操作软件 | 只带规则和适用范围。原稿隐藏并保留在本页，切回即可继续编辑。 |

**[在本地核对进度](https://yaowenhu.cn/ai-setup/#check)**　要检查 AI 的汇总，点“试用示例”，或从表格复制“事项编号、对象、状态、分组”四列。看处理了多少件事、完整处理了多少个对象、还漏了谁。明细不会加入发给助手的问题。[格式与边界](docs/guide.md#核对进度)

**先试一道题**　把下面一行发给能读网页的助手，看看它会怎样修复一张表。试用页的“看原题”和“答完再核对”供你查看，核对标准不会写进试题或 TXT。

> 请做网页末尾的题，按原题格式回答，先不改设置。https://yaowenhu.cn/ai-setup/try.txt

[首题](https://yaowenhu.cn/ai-setup/try.txt)已分别在 ChatGPT、千问和 Codex 测过一次。Codex 当时借助已连接的 Ego Lite 打开网页。若助手读不到网址，点试用页的“改发文字”，在新对话发整段，或[下载首题 TXT](https://github.com/yaowenhu-pm/ai-setup/releases/download/v1.8.0/AI-Setup-Trial.txt)。

**想让助手参考完整指南**　把下面一行和任务一起发。部分助手只会概括网页，链接本身不授权安装、修改设置或读取私人资料。

```text
请按这份指南处理我的问题，没读到请直说。先不改设置。https://yaowenhu.cn/ai-setup/start.txt
```

**选用哪种方式**　[ChatGPT](https://yaowenhu.cn/ai-setup/#chatgpt) · [Codex](https://yaowenhu.cn/ai-setup/#codex) · [WorkBuddy 办公](https://yaowenhu.cn/ai-setup/#workbuddy) · [本地代码项目](https://yaowenhu.cn/ai-setup/#project) · [千问普通对话](https://yaowenhu.cn/ai-setup/#qianwen) · [千问 Go!](https://yaowenhu.cn/ai-setup/#go)

只做一次简短任务，直接问就好。[四道数字题的 16 次首答](tests/case-timing.md)中，直接问和加 03 各 8 次都能交付。此前的[项目技能对照](tests/paired-trials.md)也没有观察到纠正次数减少。经常漏项、需要复用偏好或担心改错已有设置时，再选下面的方式。

**用 WorkBuddy**　想先试一次，在电脑端选“仅问答”，或从手机端添加 TXT。要核对 ZIP 和两次新任务的调用来源，按场景打开试用页。

- [日常办公](https://yaowenhu.cn/ai-setup/workbuddy/#office)　下载[技能上传包](https://github.com/yaowenhu-pm/ai-setup/releases/download/v1.8.0/ai-setup-workbuddy.zip)，在“技能 → 添加技能 → 上传技能”导入。
- [本地代码项目](https://yaowenhu.cn/ai-setup/workbuddy/#project)　解压[独立项目包](https://github.com/yaowenhu-pm/ai-setup/releases/download/v1.8.0/AI-Setup-WorkBuddy-Project.zip)，打开项目目录，输入斜杠查找 `/ai-try-1` 和 `/ai-try-2`。

两种入口都无需先连 GitHub。已核对文件，命令和技能在客户端的实际行为待验证。[按场景选包](docs/platforms.md#workbuddy)

**用 Codex**　在目标项目发送下面一行。如果项目限制写入，先用试题体验。确认安装后在新对话中输入 `$ai-setup`，说一件你想改进的事。

```text
请只在当前项目安装这个 Skill。已有同名技能先比对，相同则复用，有差异先列出，不覆盖。若项目目录不可写，停止安装，给出项目包下载地址和免安装试用方法。不改全局配置、个人偏好或定时任务。https://github.com/yaowenhu-pm/ai-setup/tree/v1.8.0/skills/ai-setup
```

**用 ChatGPT 或其他能读链接的助手**　复制这一行，然后给出一个真实例子。

```text
请按指南完成我的任务。只要结果时按指定格式结束，需要建议时再附一条相关规则及其编号和原文。没读到指南请直说，先不改设置。https://raw.githubusercontent.com/yaowenhu-pm/ai-setup/v1.8.0/START.md
```

**用千问普通对话**　把这一行和具体任务一起发出。若读取后提示额度不足，另开普通对话，直接粘贴[对话版正文](START.md)和问题。[查看两种方式的实测结果](tests/field-checks.md#网页原题复测)。

```text
请按指南完成我的任务。只要结果时按指定格式结束，需要建议时再附一条相关规则及其编号和原文。没读到指南请直说，先不改设置。https://github.com/yaowenhu-pm/ai-setup/blob/v1.8.0/START.md
```

**用千问 Go!**　想反复检查文字时，按[三条规则版](docs/qianwen.md)创建个人技能。已有“AI 返工检查”，直接在“新任务 → 技能”中选用。它只处理你这次给出的文字，覆盖独立判断、保留需求、减少重复。

**助手打不开链接**　下载[对话版文本](https://github.com/yaowenhu-pm/ai-setup/releases/download/v1.8.0/AI-Setup-ChatGPT.txt)，将文件或正文和问题一起发给助手。也可以在[离线选择页](https://github.com/yaowenhu-pm/ai-setup/releases/download/v1.8.0/AI-Setup.html)挑一条偏好，先在本次对话试用。

**换一道题**　在[试用页](https://yaowenhu.cn/ai-setup/)选择“我想试”，也可以直接查看[只交网址](https://yaowenhu.cn/ai-setup/try-2.txt)、[改变判断](https://yaowenhu.cn/ai-setup/try-3.txt)、[增量核查](https://yaowenhu.cn/ai-setup/try-4.txt)的原文。粘贴后核对网址末尾或偏好编号。若内容不对，回到已选中的原文手动复制，或选文字版下载 TXT。

> 我的调研表原来有“甲组｜工具 A｜试过导出”和“乙组｜工具 B｜还没试”。后来我说“加上官网”，它却删掉了原来的内容。甲组官网是 https://a.example ，乙组还没查到。帮我修好表格，以后怎么少返工？

你应该拿回一张保留原有数据的四列表格，乙组的官网标为待查。随后助手可以建议一条规则，让后续补充默认保留此前要求。若只想修这一次，到这里就可以结束。再试一次“这次只要甲组的网址”，应只得到网址。

## 可以选哪些

| 遇到的问题 | 可以用的做法 |
| --- | --- |
| 说过的要求总要再说 | [从 16 条偏好中选](skills/ai-setup/references/preferences.md)，保留补充要求、独立判断或纠错复测。 |
| 换端后又要重新设置 | [按账号和设备核对](skills/ai-setup/references/sync.md)，保留差异，可以修改和撤销。 |
| 定时任务太多，提醒又太频繁 | [检查任务与通知](skills/ai-setup/references/tasks.md)，分别看是否执行、是否及时、是否值得打扰。 |
| 工作日反复收到同一条提醒 | [只提醒值得打断的变化](docs/guide.md#四减少打扰)，从真正需要决策的时间倒推。 |
| 想知道哪里能更好地用 AI | [复盘一件真实工作](skills/ai-setup/references/coach.md)，改进问法，识别助手失误。 |
| 任务越做越多，重要的事没推进 | [判断什么值得亲自做](docs/guide.md#六选择工作)，先决定谁会用结果，再判断可以省下哪些工作。 |
| 换电脑就要重新适应 | [Mac 和 Windows 的五个快捷键](skills/ai-setup/references/desktop.md)，包括微信后台全局截屏。 |
| 经常跨站找资料 | [Ego Lite 与官方技能](skills/ai-setup/references/ego-lite.md)，从一个公开网页开始。 |

## 安装与撤销

**装过旧版**　直接打开网页或下载新版离线页。v1.7.0 的 Codex 和 WorkBuddy 三个包都可继续用。已装 v1.6.0 的 WorkBuddy 办公包或独立项目包也无需重装。使用旧版 Codex 项目工具时，先比对脚本和说明，保留自己的改动。遇到混合编码或空字符，请看[处理方法](skills/ai-setup/references/sync.md#codex-项目工具)。

**预览再修改**　从 v1.3.0 起，修改、撤销已有项目偏好都要用本次预览返回的标记。假如你预览后，另一个会话新增了 07，旧预览就不能删掉它。遇到不一致，先看新变化再决定如何合并。[查看预览、确认与撤销步骤](skills/ai-setup/references/sync.md#codex-项目工具)

**Codex**　也可以将 [Skill 压缩包](https://github.com/yaowenhu-pm/ai-setup/releases/download/v1.8.0/ai-setup.zip)解压到目标项目的 `.agents/skills/`，确认有 `.agents/skills/ai-setup/SKILL.md`。更新前先比较差异。要停用，移出该技能目录即可。若此前另外写过偏好或设置过任务，按[保存与撤销](skills/ai-setup/references/sync.md)和[定时任务](skills/ai-setup/references/tasks.md)分别处理。

**ChatGPT 等对话助手**　提供 [START.md](START.md) 和任务，或上传打包后的纯文本文件。先看当次结果，再决定是否保存。当前助手不支持写入时，用它给出的短文本合并个人指令。

**WorkBuddy**　下载 [WorkBuddy 专用包](https://github.com/yaowenhu-pm/ai-setup/releases/download/v1.8.0/ai-setup-workbuddy.zip)，按[腾讯官方说明](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)走“技能 → 添加技能 → 上传技能”，在新任务中选用。这个入口无需先连接 GitHub。压缩包结构已核对，WorkBuddy 实际导入与调用仍待验证。若无法导入，用对话版。

**千问**　[千问 Go!](docs/platforms.md#千问-go-工作) 的个人技能在六个新任务中均已加载。它能保留仍有效的要求，也能在证据变化时修正原结论。完整版创建技能未通过平台审核。若需要全部 16 条，请走普通对话。停用时只关闭该自定义技能。

## 维护

[同题对照与复测](tests/field-checks.md)记录技能在哪些情况下有帮助，以及哪些题不装也能做对。查看[以往实测](tests/conversations.md)。助手能答对一次，仍需另行核对偏好是否保存、其他设备是否同步、提醒是否真正送达。参见[内容与平台计划](docs/roadmap.md)。[网页更新说明](docs/publish.md)列出了发布文件和回退步骤。

**构建**　修改 `skills/ai-setup/references/` 后运行 `python3 tools/build.py` 在 dist/site 生成网页和四道公开试题。另有试题 TXT、对话版文本、离线选择页、Codex 技能包、WorkBuddy 上传包与独立项目包，以及这六份文件的校验清单。阅读版 PDF 单独排版并在发布时追加校验。项目偏好工具需要 Python 3.9 或更新版本，只依赖标准库。用 `python3 -m unittest discover -s tests` 检查，再运行 `node tests/reader-modes.cjs` 验证试用页。Windows 装有 Python 启动器时可用 `py -3` 替代 `python3`。

## 隐私与许可

只提供本次任务需要的脱敏材料。不要提交私人聊天、设备配置或账号凭据。项目文件可能被团队成员看到。

源码公开，**限非商业使用**。代码采用 PolyForm Noncommercial 1.0.0，内容和文档采用 CC BY-NC 4.0。商用请另行获取许可。第三方工具沿用各自条款。
