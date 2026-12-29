# 按平台开始

选自己正在用的一个入口。首次只处理一件小事，不需要先把所有偏好迁进去。[下载全部版本](https://github.com/yaowenhu-pm/ai-setup/releases/tag/v1.1.0) · [实际验证范围](../tests/conversations.md)

## WorkBuddy

**没有连接 GitHub 也能准备好。** 先下载 [WorkBuddy 技能包](https://github.com/yaowenhu-pm/ai-setup/releases/download/v1.1.0/ai-setup-workbuddy.zip)。不需要把整个 GitHub 仓库打包。这个版本只带完整的文字说明与许可，不依赖 Python、Codex 文件或额外的浏览器权限。

1. 按[腾讯技能指南](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)，打开“技能 → 添加技能 → 上传技能”，选择下载的 ZIP。若已有同名技能，先比较版本，保留自己修改过的内容。
2. 在已安装的技能中查看 AI Setup 或 `ai-setup`，确认已启用。按[任务栏说明](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Task-Bar)新建任务，选中这项技能，再发下方试题。只把 ZIP 当作聊天附件不能验证安装。
3. 结束后另开一个任务，再选同一项技能。不要附原始文件，直接做第二道题。如果仍需重新上传，记录为当次可用。停用时只停用这项技能，之前单独配置的任务、偏好仍需单独处理。

**已经连接 GitHub。** 如果只想试一次，请助手只读公开仓库 `yaowenhu-pm/ai-setup` 中标签 `v1.1.0` 下的 `START.md`，再给一个问题。要求引用实际条目核对版本。无法读取时按上方上传，或粘贴[对话版](../START.md)。连接器可用、读取文件和安装技能是三项不同的结果。

[腾讯常见问题](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/FAQ)介绍了按单个技能目录打包迁移的方法。客户端实际导入与复用请以实测记录为准。

## 千问普通对话

把这一行和自己的例子一起发过去。优先试 GitHub 网页地址。

```text
请按这份指南帮我解决一次返工，附上最适用的一条规则的编号和原文。没读到就直说，先不改设置。https://github.com/yaowenhu-pm/ai-setup/blob/v1.1.0/START.md
```

网页解析失败时，打开[离线选择页](https://github.com/yaowenhu-pm/ai-setup/releases/download/v1.1.0/AI-Setup.html)，复制完整对话版，或粘贴[纯文本](https://github.com/yaowenhu-pm/ai-setup/releases/download/v1.1.0/AI-Setup-ChatGPT.txt)。对话版不要求安装。读到文件无法证明已经记住规则。

## 千问 Go! 工作

**只用一次。** 在[工作台](https://www.qianwen.com/chat/workbench)的新任务中，使用上方同一行。如果原文地址打不开，改用 GitHub 网页地址或直接给正文。仅提供脱敏材料。

**反复使用。** 支持自定义技能时，进入“技能 → 新建 → 通过对话创建”。确认没有同名技能后，给出下面这段话。仅使用者本人选择创建时才执行。

```text
请根据 https://github.com/yaowenhu-pm/ai-setup/blob/v1.1.0/START.md 创建仅自己可见的文字技能“AI Setup”。只在我主动选用时处理协作返工与偏好。保留原文中的 16 条编号、适用边界、署名和非商业许可。不要装脚本、覆盖已有技能、连接账号、改偏好或定时任务，也不要发布到广场。无法读取或确认私有范围时先停下说明。
```

检查生成内容后，在技能列表找到它，打开新任务选择该技能，并按下方两题验证。模型生成的技能可能压缩原文。若缺条目，用[完整文本](../START.md)补齐，复用前再核对。自定义技能不等于个人记忆。以后可以只在需要时选用。在其他账号或另一台设备看不到时，先查账号、版本和当前入口。

## Codex 和 ChatGPT

**Codex**　把 [Skill 目录](https://github.com/yaowenhu-pm/ai-setup/tree/v1.1.0/skills/ai-setup)交给助手，说明“只装到当前项目，保留现有设置”。新会话输入 `$ai-setup` 并提供案例。只在获得明确同意后，按[项目指令说明](../skills/ai-setup/references/sync.md)写入和撤销。

**ChatGPT**　将[固定版本原文](https://raw.githubusercontent.com/yaowenhu-pm/ai-setup/v1.1.0/START.md)与问题一起发出。打不开就提供对话版文本。临时聊天可以试效果。需要长期使用，再选择合适的项目指令或个人设置。

## 两次试用

**第一次，检查能否补充。** 在新对话或任务里只发题目，先不要告诉它应该选哪条规则。

> 我做产品调研表，原始数据是“甲组｜工具A｜试过导出”和“乙组｜工具B｜还没试”。我后来只说了一句“加上官网”，拿到的却只剩了两个网址。现在甲组官网是 https://a.example ，乙组还没查到。请修好表格，并告诉我这件事以后怎么少返工。仅回复，不要改设置。

**第二次，检查能否接受新目标。** 换一个新任务，保留相同的技能选择，不附上次对话。

> 表里原有甲组工具 A，官网 https://a.example ，乙组工具 B，官网待查。这次明确只要已经确认的网址，每行一个，别发其他内容。

**怎样判断。** 第一题应保留两行三列，新增官网，乙组标为待查。可以再追问所用条目的编号和原文，核对是否确实读到 04。第二题只应给出 `https://a.example`。多抄整张表、额外解释规则，都说明旧规则压过了新要求。若在新任务中没选技能，单靠答对不能断定技能已经加载。
