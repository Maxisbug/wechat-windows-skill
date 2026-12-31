# WeChat Windows Skill / 微信 Windows 只读助手

一个面向 Codex 的开源 Agent Skill，让助手在用户明确指定范围时，从已经登录的 Windows 微信界面或用户提供的聊天片段中查找消息、整理任务、总结聊天、起草回复。

An independent, read-only Codex skill for selected Windows WeChat conversations, with a deterministic, offline transcript search helper. This is **not** an official WeChat integration, a background message monitor, a WeChat database reader, or an automatic reply bot.

## 功能

- 在有授权的 Windows 电脑控制能力时，用微信原生界面查找指定联系人或群聊，并按时间范围查找消息。
- 提取明确的聊天时间、发言人、金额、约定与未完成事项；支持用户提供的截图或聊天片段。
- 使用本地 Python 标准库对选定的 UTF-8 JSONL、CSV 或规范纯文本做精确聊天名称、日期、关键词筛选。
- 生成中文或指定语言的摘要和可复制的回复草稿；**不自动发送**。

## 安装 / Install

需要 Codex 的 Agent Skills 支持。使用支持本机桌面操作的 Codex/ChatGPT 环境才能查看已登录的 Windows 微信；没有桌面操作工具时，可提交选定截图或文本。

下载本仓库或使用 Git clone，进入下载的仓库根目录。如果是在 Windows PowerShell 上安装，复制完整 Skill 文件夹：

```powershell
# 为当前用户的 Codex 项目安装
$target = Join-Path $HOME '.agents\skills'
New-Item -ItemType Directory -Path $target -Force | Out-Null
Copy-Item -LiteralPath '.\skills\wechat-windows' -Destination $target -Recurse
```

若只需要给单个项目使用，把 `skills/wechat-windows` 整个目录复制到那个项目的 `.agents/skills/` 下。

[OpenAI skills installation reference](https://developers.openai.com/api/reference/cli#use-the-cli-from-a-coding-agent) · [Agent Skills specification](https://agentskills.io/specification).

示例请求：

> 使用 $wechat-windows，查看微信「示例宠物群」里 11 月 3 日至 11 月 7 日关于定金的讨论，只总结已经确认的金额和约定，不回复。

> 使用 $wechat-windows，整理我提供的三张微信截图，区分每个人说的内容、已确定事项和待办。给我一个礼貌的回复草稿。

## 离线查找 / Offline search

Python 3.10+，无需第三方依赖，不发出任何网络请求。仅使用用户主动提供的选定文件，不自动扫描文件夹或微信数据目录。按 [输入格式](skills/wechat-windows/references/transcript-format.md) 准备私有文件；不要把真实记录放进本仓库。

```powershell
py -3 skills/wechat-windows/scripts/transcript_search.py --file "C:\Private\selected.jsonl" --format jsonl --chat "示例宠物群" --start 2026-11-03 --end 2026-11-07 --keyword "定金"
```

也可用 `python3` 或兼容的 `python`。JSON 输出包含原文、来源行号、匹配数量和结果截断标志。日期为消息时间戳记载的当地日历日期（不会自动换算时区）。

## 安全及限制 / Security and limitations

本项目与腾讯、微信、OpenAI 或 Muse 无隶属关系，只使用用户明确指定且有权查看的内容。不会登录、提取密码或二维码、读取微信加密数据库、注入进程、逆向工程、自动发送、群发、后台监听、下载或转发聊天附件。不要把私聊内容提交到 GitHub。

UI 路径取决于 Windows 微信版本和助手当前可用的桌面操作能力；仅凭本 Skill 安装不能获得新的电脑控制权限。如果功能不可用，请主动提供需要的消息截图或选定文本。在联网模型中总结聊天时，被选入上下文的文本仍可能经该模型服务处理；离线脚本本身只做本地筛选。

## 验证 / Tests

在仓库根目录执行：

```powershell
py -3 -m unittest discover -s tests -v
```

测试使用合成数据，不读取真实微信记录，也不调用微信。桌面流程需在授权且已经登录的 Windows 微信环境验证；本项目不声称已验证所有微信客户端版本。

## License

MIT, see [LICENSE](LICENSE).
