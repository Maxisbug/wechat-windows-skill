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

在 Codex 中可以直接使用内置 `$skill-installer`，要求从 `Maxisbug/wechat-windows-skill` 安装 `skills/wechat-windows`。如果使用 Windows 上已安装的官方 helper，可在 PowerShell 中执行（首次安装）：

```powershell
$helper = Join-Path $HOME '.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py'
py -3 $helper --repo Maxisbug/wechat-windows-skill --path skills/wechat-windows --ref main --method download
```

也可以将 `main` 换成已核验的 Git commit SHA，以固定版本。若 helper 不存在，或 Codex 使用自定义安装目录，按当前客户端的 Skill 安装方式操作。手动安装时，从下载的仓库根目录复制完整的 `skills/wechat-windows` 文件夹到该客户端支持的用户或项目 Skill 目录（例如 `$HOME/.agents/skills` 或项目的 `.agents/skills/`）。不要同时在多个有效目录安装同名 Skill。

更新前先检查已有安装位置、备份个人修改，并把新版本下载到独立目录验证；官方 helper 遇到同名目录会拒绝覆盖。确认无误后只替换该 Skill 的旧目录，保留备份以供回退。之后在新会话检查 `$wechat-windows` 是否可用。安装成功不代表能够访问微信桌面；没有本地工具权限时使用截图或文本即可。

[OpenAI skills guide](https://learn.chatgpt.com/docs/build-skills) · [Agent Skills specification](https://agentskills.io/specification).

示例请求：

> 使用 $wechat-windows，查看微信「示例宠物群」里 11 月 3 日至 11 月 7 日关于定金的讨论，只总结已经确认的金额和约定，不回复。

> 使用 $wechat-windows，整理我提供的三张微信截图，区分每个人说的内容、已确定事项和待办。给我一个礼貌的回复草稿。

## 离线查找 / Offline search

Python 3.10+，无需第三方依赖，不发出任何网络请求。仅使用用户主动提供的选定文件，不自动扫描文件夹或微信数据目录。按 [输入格式](skills/wechat-windows/references/transcript-format.md) 准备私有文件；不要把真实记录放进本仓库。

```powershell
py -3 skills/wechat-windows/scripts/transcript_search.py --file "C:\Private\selected.jsonl" --format jsonl --chat "示例宠物群" --start 2026-11-03 --end 2026-11-07 --keyword "定金"
```

也可用 `python3` 或兼容的 `python`。JSON 输出包含原文、来源行号、匹配数量和结果截断标志。日期为消息时间戳记载的当地日历日期（不会自动换算时区）。

### 无需登录微信的合成演示 / Synthetic demo

把以下虚构消息保存为 UTF-8 的 `demo.jsonl`（不是实际聊天记录）：

```jsonl
{"chat":"虚构取货群","timestamp":"2026-11-04T09:00:00-05:00","sender":"小林","text":"订金 C$20，周六上午取？"}
{"chat":"虚构取货群","timestamp":"2026-11-04T09:08:00-05:00","sender":"小周","text":"订金 C$20 可以，改周日 16:00 行吗？还没付款。"}
{"chat":"虚构取货群","timestamp":"2026-11-04T09:16:00-05:00","sender":"小林","text":"确认周日 16:00，收到订金后我回消息。"}
{"chat":"虚构取货群备份","timestamp":"2026-11-04T09:18:00-05:00","sender":"小林","text":"已收到订金 C$80。"}
```

在仓库根目录执行：

```powershell
py -3 skills/wechat-windows/scripts/transcript_search.py --file demo.jsonl --format jsonl --chat "虚构取货群" --start 2026-11-04 --end 2026-11-04
```

预期：匹配 3 条，类似名称的群聊被排除。该聊天确认周日 16:00 取货、订金 C$20 尚未显示已支付。添加 `--limit 2` 会返回前 2 条且 `truncated: true`；此时不能把缺少最后一条确认的输出当作完整讨论。

## 安全及限制 / Security and limitations

本项目与腾讯、微信、OpenAI 或 Muse 无隶属关系，只使用用户明确指定且有权查看的内容。不会登录、提取密码或二维码、读取微信加密数据库、注入进程、逆向工程、自动发送、群发、后台监听、下载或转发聊天附件。不要把私聊内容提交到 GitHub。

UI 路径取决于 Windows 微信版本和助手当前可用的桌面操作能力；仅凭本 Skill 安装不能获得新的电脑控制权限。如果功能不可用，请主动提供需要的消息截图或选定文本。在联网模型中总结聊天时，被选入上下文的文本仍可能经该模型服务处理；离线脚本本身只做本地筛选。

## 验证 / Tests

在仓库根目录执行：

```powershell
py -3 -m unittest discover -s tests -v
```

测试使用合成数据，不读取真实微信记录，也不调用微信。已在 Windows Python 3.14.5 上用内置 helper 对固定版本进行独立目录安装、验证文件和重复安装拒绝覆盖，并运行 13 项离线测试；这不代表已验证 Codex 实际调用、截图识别、微信 GUI 或手机远程桌面路径。

## License

MIT, see [LICENSE](LICENSE).
