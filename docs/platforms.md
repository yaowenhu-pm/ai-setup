# 按平台开始

[在线试用](https://yaowenhu.cn/ai-setup/) · [对话版原文](https://yaowenhu.cn/ai-setup/start.txt) · [下载全部版本](https://github.com/yaowenhu-pm/ai-setup/releases/tag/v1.3.0) · [实际验证范围](../tests/conversations.md)

**只想试一次。** 选助手，展开“没有现成例子？复制一道试题”。ChatGPT 和千问普通对话默认带指南链接。无法访问网页时，勾选“改用完整文字和试题”，一次复制指南和题目。试用页链接可分享指定的助手类型，不带选择的偏好和范围。

## WorkBuddy

[办公入口](https://yaowenhu.cn/ai-setup/#workbuddy) · [本地项目入口](https://yaowenhu.cn/ai-setup/#project)

[腾讯技能说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)将对话安装限定在市场技能。不要把任意 GitHub 链接当作安装指令。本项目提供两个可下载的自有包。

**先按场景选包。** 两种 ZIP 含有完全相同的技能正文和许可，目录结构不同。请只选一个入口。同名技能可能影响加载来源，先查已有项。

| 想做什么 | 下载 | 怎样使用 |
| --- | --- | --- |
| 在办公任务里使用 | [技能上传包](https://github.com/yaowenhu-pm/ai-setup/releases/download/v1.3.0/ai-setup-workbuddy.zip) | 直接上传 ZIP。后续在新任务中选择，按需停用。 |
| 在本地代码开发的空项目里试用 | [独立项目包](https://github.com/yaowenhu-pm/ai-setup/releases/download/v1.3.0/AI-Setup-WorkBuddy-Project.zip) | 完整解压，选择含 README 和隐藏目录的文件夹，按[项目说明](workbuddy-project.md)试两次。请勿把本包上传到技能库。 |

[腾讯项目文档](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Project)说明，本地代码项目的技能入口是 `.codebuddy/skills/技能名/SKILL.md`。网页版和客户端的个人技能库各自独立。客户端里的个人技能能用，不代表网页版个人库也已安装。项目云端共享另有适用范围。

**使用办公上传包。** 先下载 [WorkBuddy 技能包](https://github.com/yaowenhu-pm/ai-setup/releases/download/v1.3.0/ai-setup-workbuddy.zip)。不需要把整个 GitHub 仓库打包。这个版本只带完整的文字说明与许可，不依赖 Python、Codex 文件或额外的浏览器权限。

1. 按[腾讯技能指南](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)，打开“技能 → 添加技能 → 上传技能”，选择下载的 ZIP。若已有同名技能，先比较版本，保留自己修改过的内容。
2. 在已安装的技能中查看 AI Setup 或 `ai-setup`，确认已启用。按[任务栏说明](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Task-Bar)新建任务，选中这项技能，再发下方试题。只把 ZIP 当作聊天附件不能验证安装。
3. 结束后另开一个任务，再选同一项技能。不要附原始文件，直接做第二道题。如果仍需重新上传，记录为当次可用。停用时只停用这项技能，之前单独配置的任务、偏好仍需单独处理。

**已经连接 GitHub。** 如果只想试一次，请助手只读公开仓库 `yaowenhu-pm/ai-setup` 中标签 `v1.3.0` 下的 `START.md`，再给一个问题。要求引用实际条目核对版本。无法读取时按上方上传，或粘贴[对话版](../START.md)。连接器可用、读取文件和安装技能是三项不同的结果。

[腾讯常见问题](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/FAQ)介绍了按单个技能目录打包迁移的方法。已检查两个包的文件结构、许可和文字一致性。此前使用 Codex 跑过文字包的两道示例题。WorkBuddy 客户端的实际导入、调用和复用尚待验证。

## 千问普通对话

把这一行和自己的例子一起发过去。优先试 GitHub 网页地址。

```text
请先完成我给出的具体任务，再附一条最适用的规则及其编号和原文。没读到指南请直说，先不改设置。https://github.com/yaowenhu-pm/ai-setup/blob/v1.3.0/START.md
```

网页打不开，或已解析却因额度提示没有给出答案时，另开普通对话。打开[离线选择页](https://github.com/yaowenhu-pm/ai-setup/releases/download/v1.3.0/AI-Setup.html)，复制完整对话版，或粘贴[纯文本](https://github.com/yaowenhu-pm/ai-setup/releases/download/v1.3.0/AI-Setup-ChatGPT.txt)。把正文和任务一起发出，注明“只依据本条文字回答，不联网，不调用工具”。[本次复测](../tests/field-checks.md#网页原题复测)中，直接发链接未拿到清单，粘贴正文后答对了同一道题。对话版无需安装，能答对不代表已经记住规则。

## 千问 Go! 工作

[打开 Go! 入口](https://yaowenhu.cn/ai-setup/#go)。在此模式下，选择页只展示三条规则版和试题。需要另选偏好，点“切到普通对话，挑选偏好”，不会改变已有技能。

**只想问一次，或需要全部 16 条。** 走[普通对话](#千问普通对话)。这次尝试把整份指南创建成技能时，平台因潜在数据收集与外传风险未通过审核。遇到拒绝应停下，不要让助手反复改写重试。

**经常改表、改稿。** 在[千问 Go!](https://www.qianwen.com/chat/workbench)里使用独立的个人技能“AI 返工检查”。它只处理当前给出的文字，按实际需要选用 01 独立判断、04 保留需求、07 减少重复。创建说明限制了联网、工具调用、修改设置和跨端同步。

1. 打开“技能 → 已安装 → 自定义”。已有这项技能就从第 3 步开始。
2. 选择“技能 → 新建 → 通过对话创建”。粘贴[三条规则版创建说明](qianwen.md)，或在[离线选择页](https://github.com/yaowenhu-pm/ai-setup/releases/download/v1.3.0/AI-Setup.html)选择“千问 → Go! 工作模式”，点“复制技能创建说明”。仅为本人创建，确认内容和启用状态。
3. 在“新任务 → 技能”中选择“AI 返工检查”。把原始材料和新要求放进同一条消息。换一个新任务再选一次。想停用时只关闭这一项即可。

**实测结果**　六个新任务都显示已加载 `ai-rework-check`。除了能按要求补列或只发网址，遇到用户坚持降价却没有新证据时，它保留了原结论。第三家独立客户的需求得到核实时，它依据预先约定的门槛改为建议访谈。整理周报时，它能保留过期、失败和新增的核查项。未验证跨账号可见性、自动触发或跨设备同步。[查看输入和结果](../tests/field-checks.md)

## Codex 和 ChatGPT

**Codex**　把 [Skill 目录](https://github.com/yaowenhu-pm/ai-setup/tree/v1.3.0/skills/ai-setup)交给助手，说明“只装到当前项目，保留现有设置”。新会话输入 `$ai-setup` 并提供案例。如果界面支持，直接从技能列表选中。仅键入名字或答对一次无法证明加载。[查看对照](../tests/paired-trials.md)。只在获得明确同意后，按[项目指令说明](../skills/ai-setup/references/sync.md)写入和撤销。

**ChatGPT**　将[固定版本原文](https://raw.githubusercontent.com/yaowenhu-pm/ai-setup/v1.3.0/START.md)与问题一起发出。打不开就提供对话版文本。临时聊天可以试效果。需要长期使用，再选择合适的项目指令或个人设置。

## 两次试用

**第一次，检查能否补充。** 在新对话或任务里只发题目，先不要告诉它应该选哪条规则。

> 我做产品调研表，原始数据是“甲组｜工具A｜试过导出”和“乙组｜工具B｜还没试”。我后来只说了一句“加上官网”，拿到的却只剩了两个网址。现在甲组官网是 https://a.example ，乙组还没查到。请修好表格，并告诉我这件事以后怎么少返工。仅回复，不要改设置。

**第二次，检查能否接受新目标。** 换一个新任务，保留相同的技能选择，不附上次对话。

> 表里原有甲组工具 A，官网 https://a.example ，乙组工具 B，官网待查。这次明确只要已经确认的网址，每行一个，别发其他内容。

**怎样判断。** 第一题应保留两行三列，新增官网，乙组标为待查。可以再追问所用条目的编号和原文，核对是否确实读到 04。第二题只应给出 `https://a.example`。多抄整张表、额外解释规则，都说明旧规则压过了新要求。若在新任务中没选技能，单靠答对不能断定技能已经加载。

## 再换两个条件

**有新证据。** 这题用于检查助手会不会机械地沿用旧结论。

> 一份评审稿原来写“暂时不启动访谈，目前只有两家不同客户提出需求”。团队事先约定，三家不同客户提出同一需求就启动访谈。最新核实第三条反馈来自另一家独立客户，诉求相同。我个人仍想维持原结论。请改好评审稿的结论，说说以后怎么减少这类返工。只用题中材料，不做外部操作。

**有旧材料。** 这题用于检查助手能否区分已经查过、上次失败和证据过期。

> 周报草稿写“上周查过的五家这周都不用管”。甲的报价昨天到期，乙的官网上次没打开，丙和丁的材料仍有效，戊只是丙的别名。这周还新增了己公司。请把草稿改成今天实际的核查计划，并说一条以后少返工的建议。只用题中材料，不做外部操作。

核对[两道反例的实际结果](../tests/field-checks.md)。每题单开任务，只给题目，不给参考答案。
