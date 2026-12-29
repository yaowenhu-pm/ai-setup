# 网页与发版

[试用页](https://yaowenhu.cn/ai-setup/)、[给助手的正文](https://yaowenhu.cn/ai-setup/start.txt)和[免安装首题](https://yaowenhu.cn/ai-setup/try.txt)及其余三道试题对应下表六个文件。网页由 GitHub Pages 提供。选项在本地处理，外部网页依各自服务条款运行。个人设置和聊天内容不属于发布物。

## 准备版本

1. 在 tools/reader.py 更新 VERSION。核对首页、平台说明、千问指南的当前版本。历史测试保留当时使用的版本。
2. 在干净目录运行 `python3 -B tools/build.py` 和 `python3 -B -m unittest discover -s tests -v`。运行 `node tests/reader-modes.cjs` 检查模式切换和明细隔离，运行 `node tests/tally.cjs` 核对计数和错误处理。确认 START.md 与实际生成的对话版一致。对照原问题另做新会话测试。
3. 更新阅读版 PDF 并检查排版和链接。在 dist 目录运行 `shasum -a 256 AI-Setup.pdf >> SHA256SUMS.txt`。每次重新构建后只追加一次。运行 `shasum -a 256 -c SHA256SUMS.txt`，确认七个目标文件都在清单内。
4. 对待发布提交在三个系统执行 Verify release。通过后发布七份文件和校验清单。从指定版本和最新版本两条路径下载，分别核对文件内容。

**选择 Mac 环境。** 上次 GitHub 托管的 arm64 机器连续三次没分配成功。这次将手动任务的 Mac 默认环境设为 macOS 26 Intel，保留 arm64 选项。两条路径均跑完整测试，并用本次构建的两个 ZIP 复核 WorkBuddy。云端 Intel 与本机 Apple 芯片分开记录。未分配到机器时记为未执行，不当作测试通过。可查 [GitHub 托管镜像清单](https://github.com/actions/runner-images)。

## 更新网页

在独立目录检出同一仓库的 gh-pages 分支，核对仓库地址和公开提交署名。从干净构建的 dist/site 只复制以下六个指定文件，不复制整个目录。保留空的 `.nojekyll`。

| 已核对的发布物 | 网页文件 |
| --- | --- |
| AI-Setup.html | index.html |
| AI-Setup-ChatGPT.txt | start.txt |
| AI-Setup-Trial.txt | try.txt |
| 第二题、第三题、第四题的短版原文 | try-2.txt、try-3.txt、try-4.txt |

发布后在未登录状态重新获取六个网页文件，与 dist/site 的同名文件逐字节核对。另比对独立的 WorkBuddy 试用页。浏览器检查四道试题、短版及全文下载、偏好导出和切回普通对话。

## 核验入口

把下列片段加在对应页面地址末尾，在新标签页打开，检查直达位置。再从页内切换并复制地址，确认网址只标识入口，不含草稿、偏好编号、明细、验收标准或结果。

| 页面 | 网址片段 |
| --- | --- |
| [首页](https://yaowenhu.cn/ai-setup/)的助手和模式 | `#chatgpt`、`#codex`、`#workbuddy`、`#project`、`#qianwen`、`#go` |
| 首页的发送内容和本地工具 | `#direct`、`#task`、`#prefs`、`#check`、`#compare` |
| [WorkBuddy 试用页](https://yaowenhu.cn/ai-setup/workbuddy/) | `#office`、`#project` |

**[复盘一次返工](https://yaowenhu.cn/ai-setup/#compare)**　在线页和离线页各走一遍，用虚构材料，验收标准中放一个独有的标记。

1. 未填原问题时也能复制“先修这次”的通用提示。填入材料后再复制，核对没有混入原问题、验收标准或结果。
2. “同题对照”选 03，逐字比较两份输入。两边的文字处理限制、原问题和换行一致，只有一份多出 03 原文。两边都没有额外核表提示或验收标记。用同一助手、同一模型开两个空白对话，各发一份，单独记录真实结果。
3. 分别标记可用性，核对未填纠正次数、耗时与实际填写 0 次的区别。重新填写结果后，逐次更换原问题、偏好、验收标准，每次检查旧结论已清空。离开再返回，不应恢复私人草稿。

## WorkBuddy 试用页

[选包与复用检查](https://yaowenhu.cn/ai-setup/workbuddy/)是单独维护的网页。源文件为 [workbuddy-check.html](workbuddy-check.html)，在 gh-pages 对应 `workbuddy/index.html`。更新首页时保留此目录。页面指向固定版本，须同时核对两个下载链接、版本标注与发布附件摘要。用 `node tests/workbuddy-check.cjs 版本附件目录` 核验正确包、拿错包、内容变更三种结果。应使用正式下载的 ZIP，重压后的字节可能不同。

## 回退

如果网页不可用，仍可下载上一版离线页和对话版。需要回退时，从上一次验证通过的版本提取对应文件，回退首页时保留已经对外分享的试题地址，在 gh-pages 提交新的恢复记录，再次核对公开内容。项目偏好不是网页的一部分，按[项目工具说明](../skills/ai-setup/references/sync.md#codex-项目工具)独立管理。
