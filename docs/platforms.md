# 按平台开始

[在线试用](https://yaowenhu.cn/ai-setup/) · [对话版原文](https://yaowenhu.cn/ai-setup/start.txt) · [下载全部版本](https://github.com/yaowenhu-pm/ai-setup/releases/tag/v1.8.0) · [实际验证范围](../tests/conversations.md)

**有自己的问题。** [只发原问题](https://yaowenhu.cn/ai-setup/#direct)原样复制，包括换行。只根据给定文字改稿、核表，可选[偏好和问题](https://yaowenhu.cn/ai-setup/#task)。需要查网页或操作软件，选[只发偏好](https://yaowenhu.cn/ai-setup/#prefs)，再到助手里说明任务。草稿会隐藏并保留在本页，不随偏好复制或下载。

**遇到返工。** 打开[复盘一次返工](https://yaowenhu.cn/ai-setup/#compare)。复制“先修这次”里的话，发回原对话。同类问题反复出现时，再用“同题对照”。在同一助手、同一模型的两个空白对话各发一份，保持项目、技能和其他设置一致。别把验收标准或上次答案一起发过去。[如何判断结果](guide.md#复盘一次返工)

**先试一道题。** 选助手和题目，点“看原题”确认内容。发到新对话，收到回复再展开“答完再核对”。核对标准不随试题复制或下载。

ChatGPT、Codex 和千问普通对话在线默认“只发一行”。读不到网页，点“改发文字”，题目不变。离线页和 WorkBuddy 默认显示“16 条偏好和试题”。千问 Go! 单独使用三条规则版和原题。

**想测自己的技能。** 选“按当前入口试用”。在对应项目或新任务中先选好技能，再发题。想看全部做法可选“完整指南和试题”。分享试用页网址不会带上草稿或所选偏好。

**不用复制长文。** 在“16 条偏好和试题”或“完整指南和试题”下点“下载试题 TXT”，把文件附给助手，再说“请做文件末尾的题，按原题格式回答，先不改设置。”也可以直接[打开第一题](https://yaowenhu.cn/ai-setup/try.txt)或[下载 AI-Setup-Trial.txt](https://github.com/yaowenhu-pm/ai-setup/releases/download/v1.8.0/AI-Setup-Trial.txt)。附件只供当次试用，不能证明技能已安装。

## WorkBuddy

**试用已下载的技能。** 打开[日常办公](https://yaowenhu.cn/ai-setup/workbuddy/#office)或[本地代码项目](https://yaowenhu.cn/ai-setup/workbuddy/#project)，在浏览器里核对 ZIP 是否与 v1.8.0 一致，文件不会上传。分别开两个新任务，每次只复制一题。根据回答和客户端显示的调用来源填写记录，看不到来源就保留未知。网址只保留场景。切换场景、刷新或离开前，先复制需要保留的记录。

**带自己的问题。** 在[偏好和问题](https://yaowenhu.cn/ai-setup/#task)选情况、填脱敏问题。将预览文字发到“+ → 仅问答”。按照[腾讯任务栏说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Task-Bar)，超过 3000 字符的输入可能折叠。先核对末尾，必要时改用下载的任务 TXT。页面组合文字可离线使用，客户端仍待实测。

[办公入口](https://yaowenhu.cn/ai-setup/#workbuddy) · [本地项目入口](https://yaowenhu.cn/ai-setup/#project)

**只问一次。** 电脑端新建任务，点“+ → [仅问答（Ask）](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Task-Bar#仅问答-ask-模式)”，发“16 条偏好和试题”。不必连接 GitHub。也可尝试[把下载的 TXT 拖入对话](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Task-Bar#拖拽添加文件)，等出现正确的文件卡片再发送。根据[腾讯更新记录](https://www.workbuddy.cn/docs/workbuddy/Changelog)，长文字在不同版本中可能折叠或转为附件，发送前核对。

**在手机上试。** 在 [WorkBuddy App](https://www.workbuddy.cn/docs/workbuddyapp/features/Attachments-and-Skills) 点“+ → 手机文件”，附上试题 TXT，再说“请做文件末尾的题，按原题格式回答，先不改设置。”如果[已连接同一账号的电脑](https://www.workbuddy.cn/docs/workbuddyapp/features/Multidevice)，还可点“+ → 使用技能”，选电脑上已启用的技能。任务由电脑执行，手机独立安装和跨端同步需另行验证。

**需要反复用。** [腾讯技能说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)将对话安装限定在市场技能。AI Setup 提供两个包，按场景选一个即可。已有同名技能先比较差异，保留自己的改动。

| 使用场景 | 下载 | 怎样使用 |
| --- | --- | --- |
| 日常办公 | [技能上传包](https://github.com/yaowenhu-pm/ai-setup/releases/download/v1.8.0/ai-setup-workbuddy.zip) | 在“技能 → 添加技能 → 上传技能”导入 ZIP，在“已安装”确认 `ai-setup` 已启用。 |
| 本地代码开发 | [独立项目包](https://github.com/yaowenhu-pm/ai-setup/releases/download/v1.8.0/AI-Setup-WorkBuddy-Project.zip) | 完整解压到空目录，选择含 README 和隐藏目录的文件夹，按[项目说明](workbuddy-project.md)试两次。请勿把本包上传到技能库。 |

**先确认运行位置。** 测本地技能时选“这台电脑”。在[云电脑](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Cloud-Computer#技能)中使用本地技能会上传文件。[本地代码项目](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Project#项目级代码开发配置)从 `.codebuddy/skills/技能名/SKILL.md` 读取技能，同名时项目级优先。网页版和客户端的个人技能库各自独立。

**项目内直接选题。** 在“这台电脑”打开独立项目后，输入斜杠找 `/ai-try-1` 和 `/ai-try-2`。两条命令各包含一道原题，不含参考答案。[腾讯说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Task-Bar#斜杠命令-slash-command-补全)支持在首条消息前补全项目命令。命令是否出现和技能是否加载是两项检查。若选题后技能标签消失，重新选好技能并粘贴下方原题。日常办公上传包不带命令。

**检查能否复用。** 在两个[新任务](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Task-Bar#选择技能)里分别选择 `ai-setup`，只发[下方原题](#两次试用)，每次一题。核对技能来源、加载记录和答案。停用只影响后续任务，已保存的偏好和定时任务单独处理。

**已连接 GitHub。** 可请助手只读公开仓库 `yaowenhu-pm/ai-setup` 标签 `v1.8.0` 下的 `START.md`，给一个问题，再核对引用条目。读到文件只证明该次读取成功。

**验证范围。** 已按[腾讯常见问题](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/FAQ)核对包结构，两包的技能正文和许可逐字一致。此前使用 Codex 跑过文字包的两道示例题。上述 WorkBuddy 用法依据官方说明，电脑端问答、手机附件、实际导入、调用和复用尚未实测。

## 千问普通对话

**直接处理自己的材料。** 选择[偏好和问题](https://yaowenhu.cn/ai-setup/#task)，把偏好和原稿合成一条文字，另开普通对话发送。只处理你提供的材料，无需创建技能。

**遇到积分提示。** 如果只是想做一道试题，在试用页点“改发文字”，把预览原文发到新对话即可。试用第二题时，网页解析后提示积分不足，改发同一道题的文字就只收到了要求的网址。遇到带表格的回答，逐项核对摘要和明细。[三题首答及限制](../tests/field-checks.md#上线后再测)

打开[千问普通对话入口](https://yaowenhu.cn/ai-setup/#qianwen)，先用“只发一行”，无法读取再点“改发文字”。想用自己的问题测试网页读取，把下面这行和问题一起发给助手。

```text
请按指南完成我的任务。只要结果时按指定格式结束，需要建议时再附一条相关规则及其编号和原文。没读到指南请直说，先不改设置。https://github.com/yaowenhu-pm/ai-setup/blob/v1.8.0/START.md
```

网页打不开或额度不足时，另开普通对话。在[离线选择页](https://github.com/yaowenhu-pm/ai-setup/releases/download/v1.8.0/AI-Setup.html)选“完整指南和试题”，或把[对话版纯文本](https://github.com/yaowenhu-pm/ai-setup/releases/download/v1.8.0/AI-Setup-ChatGPT.txt)和自己的任务一起发出，注明“只依据本条文字回答，不联网，不调用工具”。[此前复测](../tests/field-checks.md#网页原题复测)中，直接发链接未拿到清单，粘贴正文后答对了同一道题。对话版无需安装，能答对不代表已经记住规则。

## 千问 Go! 工作

[打开 Go! 入口](https://yaowenhu.cn/ai-setup/#go)。在此模式下，选择页只展示三条规则版和试题。需要另选偏好，点“切到普通对话，挑选偏好”，不会改变已有技能。

**只想问一次，或需要全部 16 条。** 走[普通对话](#千问普通对话)。这次尝试把整份指南创建成技能时，平台因潜在数据收集与外传风险未通过审核。遇到拒绝应停下，不要让助手反复改写重试。

**经常改表、改稿。** 在[千问 Go!](https://www.qianwen.com/chat/workbench)里使用独立的个人技能“AI 返工检查”。它只处理当前给出的文字，按实际需要选用 01 独立判断、04 保留需求、07 减少重复。创建说明限制了联网、工具调用、修改设置和跨端同步。

1. 打开“技能 → 已安装 → 自定义”。已有这项技能就从第 3 步开始。
2. 选择“技能 → 新建 → 通过对话创建”。粘贴[三条规则版创建说明](qianwen.md)，或在[离线选择页](https://github.com/yaowenhu-pm/ai-setup/releases/download/v1.8.0/AI-Setup.html)选择“千问 → Go! 工作模式”，点“复制技能创建说明”。仅为本人创建，确认内容和启用状态。
3. 在“新任务 → 技能”中选择“AI 返工检查”。把原始材料和新要求放进同一条消息。换一个新任务再选一次。想停用时只关闭这一项即可。

**实测结果**　六个新任务都显示已加载 `ai-rework-check`。除了能按要求补列或只发网址，遇到用户坚持降价却没有新证据时，它保留了原结论。第三家独立客户的需求得到核实时，它依据预先约定的门槛改为建议访谈。整理周报时，它能保留过期、失败和新增的核查项。未验证跨账号可见性、自动触发或跨设备同步。[查看输入和结果](../tests/field-checks.md)

## Codex 和 ChatGPT

**Codex**　在[Codex 入口](https://yaowenhu.cn/ai-setup/#codex)复制安装指令，要求只在当前项目安装 [Skill](https://github.com/yaowenhu-pm/ai-setup/tree/v1.8.0/skills/ai-setup)，保留原设置。新会话输入 `$ai-setup` 并提供案例。如果界面支持，直接从技能列表选中。仅键入名字或答对一次无法证明加载。[查看对照](../tests/paired-trials.md)。只在获得明确同意后，按[项目指令说明](../skills/ai-setup/references/sync.md)写入和撤销。

**旧项目的编码。** 修改项目规则时遇到编码提示，保留原件，按[文件说明](../skills/ai-setup/references/sync.md#codex-项目工具)核对。编码不明时不要让助手反复写入。

**Codex 无法写入。** 如果当前环境限制写入 `.agents`，先用文字版。需要安装时，在有权限的目标项目中将 [Codex 项目技能包](https://github.com/yaowenhu-pm/ai-setup/releases/download/v1.8.0/ai-setup.zip)解压到 `.agents/skills/`，核对 `.agents/skills/ai-setup/SKILL.md`。已有同名目录先比对，不覆盖。不要为绕过限制改装到全局目录。

**ChatGPT**　将[固定版本原文](https://raw.githubusercontent.com/yaowenhu-pm/ai-setup/v1.8.0/START.md)与问题一起发出。打不开就提供对话版文本。临时聊天可以试效果。需要长期使用，再选择合适的项目指令或个人设置。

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
