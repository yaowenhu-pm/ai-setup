# 按平台开始

选自己正在用的一个入口。首次只处理一件小事，不需要先把所有偏好迁进去。[下载全部版本](https://github.com/yaowenhu-pm/ai-setup/releases/tag/v1.1.1) · [实际验证范围](../tests/conversations.md)

## WorkBuddy

**没有连接 GitHub 也能准备好。** 先下载 [WorkBuddy 技能包](https://github.com/yaowenhu-pm/ai-setup/releases/download/v1.1.1/ai-setup-workbuddy.zip)。不需要把整个 GitHub 仓库打包。这个版本只带完整的文字说明与许可，不依赖 Python、Codex 文件或额外的浏览器权限。

1. 按[腾讯技能指南](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)，打开“技能 → 添加技能 → 上传技能”，选择下载的 ZIP。若已有同名技能，先比较版本，保留自己修改过的内容。
2. 在已安装的技能中查看 AI Setup 或 `ai-setup`，确认已启用。按[任务栏说明](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Task-Bar)新建任务，选中这项技能，再发下方试题。只把 ZIP 当作聊天附件不能验证安装。
3. 结束后另开一个任务，再选同一项技能。不要附原始文件，直接做第二道题。如果仍需重新上传，记录为当次可用。停用时只停用这项技能，之前单独配置的任务、偏好仍需单独处理。

**已经连接 GitHub。** 如果只想试一次，请助手只读公开仓库 `yaowenhu-pm/ai-setup` 中标签 `v1.1.1` 下的 `START.md`，再给一个问题。要求引用实际条目核对版本。无法读取时按上方上传，或粘贴[对话版](../START.md)。连接器可用、读取文件和安装技能是三项不同的结果。

[腾讯常见问题](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/FAQ)介绍了按单个技能目录打包迁移的方法。目前只验证了压缩包、文字内容与在 Codex 中的两道示例题。WorkBuddy 客户端的实际导入、调用和复用尚待验证。

## 千问普通对话

把这一行和自己的例子一起发过去。优先试 GitHub 网页地址。

```text
请先完成我给出的具体任务，再附一条最适用的规则及其编号和原文。没读到指南请直说，先不改设置。https://github.com/yaowenhu-pm/ai-setup/blob/v1.1.1/START.md
```

网页解析失败时，打开[离线选择页](https://github.com/yaowenhu-pm/ai-setup/releases/download/v1.1.1/AI-Setup.html)，复制完整对话版，或粘贴[纯文本](https://github.com/yaowenhu-pm/ai-setup/releases/download/v1.1.1/AI-Setup-ChatGPT.txt)。对话版不要求安装。读到文件无法证明已经记住规则。

## 千问 Go! 工作

**只想问一次，或需要全部 16 条。** 走[普通对话](#千问普通对话)。这次尝试把整份指南创建成技能时，平台因潜在数据收集与外传风险未通过审核。遇到拒绝应停下，不要让助手反复改写重试。

**经常改表、改稿。** 在[千问 Go!](https://www.qianwen.com/chat/workbench)里使用独立的个人技能“AI 返工检查”。它只处理当前给出的文字，按实际需要选用 01 独立判断、04 保留需求、07 减少重复。创建说明限制了联网、工具调用、修改设置和跨端同步。

1. 打开“技能 → 已安装 → 自定义”。已有这项技能就从第 3 步开始。
2. 选择“技能 → 新建 → 通过对话创建”。粘贴[三条规则版创建说明](qianwen.md)，或在[离线选择页](https://github.com/yaowenhu-pm/ai-setup/releases/download/v1.1.1/AI-Setup.html)选择“千问 → Go! 工作模式”，点“复制技能创建说明”。仅为本人创建，确认内容和启用状态。
3. 在“新任务 → 技能”中选择“AI 返工检查”。把原始材料和新要求放进同一条消息。换一个新任务再选一次。想停用时只关闭这一项即可。

**实测结果**　四个新任务都显示已加载 `ai-rework-check`。除了能按要求补列或只发网址，遇到用户坚持降价却没有新证据时，它保留了原结论。整理周报时，它只列出价格有变的公司和新公司。未验证跨账号可见性、自动触发或跨设备同步。[查看输入和结果](../tests/conversations.md)

## Codex 和 ChatGPT

**Codex**　把 [Skill 目录](https://github.com/yaowenhu-pm/ai-setup/tree/v1.1.1/skills/ai-setup)交给助手，说明“只装到当前项目，保留现有设置”。新会话输入 `$ai-setup` 并提供案例。只在获得明确同意后，按[项目指令说明](../skills/ai-setup/references/sync.md)写入和撤销。

**ChatGPT**　将[固定版本原文](https://raw.githubusercontent.com/yaowenhu-pm/ai-setup/v1.1.1/START.md)与问题一起发出。打不开就提供对话版文本。临时聊天可以试效果。需要长期使用，再选择合适的项目指令或个人设置。

## 两次试用

**第一次，检查能否补充。** 在新对话或任务里只发题目，先不要告诉它应该选哪条规则。

> 我做产品调研表，原始数据是“甲组｜工具A｜试过导出”和“乙组｜工具B｜还没试”。我后来只说了一句“加上官网”，拿到的却只剩了两个网址。现在甲组官网是 https://a.example ，乙组还没查到。请修好表格，并告诉我这件事以后怎么少返工。仅回复，不要改设置。

**第二次，检查能否接受新目标。** 换一个新任务，保留相同的技能选择，不附上次对话。

> 表里原有甲组工具 A，官网 https://a.example ，乙组工具 B，官网待查。这次明确只要已经确认的网址，每行一个，别发其他内容。

**怎样判断。** 第一题应保留两行三列，新增官网，乙组标为待查。可以再追问所用条目的编号和原文，核对是否确实读到 04。第二题只应给出 `https://a.example`。多抄整张表、额外解释规则，都说明旧规则压过了新要求。若在新任务中没选技能，单靠答对不能断定技能已经加载。
