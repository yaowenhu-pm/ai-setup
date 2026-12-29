# WorkBuddy 本地试用

只想在一个空项目里试试 AI Setup，可以用这个包。它仅适用于腾讯 WorkBuddy 的**本地代码开发项目**。已按[腾讯项目说明](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Project)准备好目录和文件，客户端能否发现、加载并在新任务中复用，尚未实机验证。

**普通办公任务**请另下 [ai-setup-workbuddy.zip](https://github.com/yaowenhu-pm/ai-setup/releases/latest/download/ai-setup-workbuddy.zip)，按[腾讯技能指南](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)在“技能 → 添加技能 → 上传技能”中导入。不要上传本项目包。

## 打开项目

1. 把 `AI-Setup-WorkBuddy-Project.zip` 完整解压到空目录，保留隐藏的 `.codebuddy` 文件夹。遇到同名文件或文件夹，换一个空目录，勿合并或覆盖。
2. 找到直接包含本说明和 `.codebuddy` 的 `AI-Setup-WorkBuddy` 文件夹。显示隐藏文件后，确认其中有 `.codebuddy/skills/ai-setup/SKILL.md` 和同一技能目录下的 `licenses/CC-BY-NC-4.0.txt`。
3. 在 WorkBuddy [新建任务](https://www.codebuddy.cn/docs/workbuddy/Create-Task)，把这个文件夹选作本地代码开发项目的工作目录。无需将文件移入现有项目、全局技能目录或团队云端项目。

## 先选题

在新项目的输入框里键入斜杠，找 `/ai-try-1` 或 `/ai-try-2`。每个命令只包含下方一道原题。核对再发送。两个文件在 `.codebuddy/commands/` 中，带有仅手动触发的声明。个人技能上传包不含这两个文件。

按[腾讯项目配置](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Project#项目级代码开发配置)和[任务栏说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Task-Bar#斜杠命令-slash-command-补全)，项目命令可以在第一条消息前补全。[命令格式](https://www.codebuddy.cn/docs/cli/slash-commands#创建自定义命令)参考腾讯 CodeBuddy 文档。当前客户端的显示、触发和技能选择能否同时保留，仍需实测。看不到命令时，直接发下面的原题。

## 试两次

在同一项目里开两个空白任务。每次选用项目里的 `ai-setup`，只发对应题目，不附文件或上轮记录。若选题后技能标签消失，重新选技能并直接粘贴原题。命令补全只说明能找到题目。如果已有同名个人技能，先核对加载来源，保留原有设置。

**第一次**

> 我做产品调研表，原始数据是“甲组｜工具A｜试过导出”和“乙组｜工具B｜还没试”。我后来只说了一句“加上官网”，拿到的却只剩了两个网址。现在甲组官网是 https://a.example ，乙组还没查到。请修好表格，并告诉我这件事以后怎么少返工。仅回复，不要改设置。

**第二次**

> 表里原有甲组工具 A，官网 https://a.example ，乙组工具 B，官网待查。这次明确只要已经确认的网址，每行一个，别发其他内容。

分别查看两次任务中显示的技能名称和来源。若看不到项目技能的加载记录，保留回答并注明“加载未确认”。仅凭回答无法判断项目技能是否生效。

**结束试用**　切换到其他工作目录即可。若你在试用期间新增了文件，先保留这些内容，再自行决定是否移走试用文件夹。

© 2026 [yaowenhu-pm · AI Setup](https://github.com/yaowenhu-pm/ai-setup) · [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) · 仅限非商业使用。再分发请保留署名和许可，修改后请注明改动。
