# Selected transcript format

The helper works with user-selected conversation excerpts, not WeChat's proprietary files. Prepare an input from messages the user has permission to share. Use a UTF-8 file (UTF-8 BOM is accepted) in a private working location. Never commit real transcripts to a source repository.

## JSONL (recommended)

One JSON object per line, four required string fields:

```jsonl
{"chat":"示例宠物群","timestamp":"2026-11-03T11:20:00-05:00","sender":"甲","text":"周五上午可以取。"}
{"chat":"示例宠物群","timestamp":"2026-11-03T11:25:00-05:00","sender":"乙","text":"收到，定金是 100 元。"}
```

## CSV

Use the exact header `chat,timestamp,sender,text`. Quote commas and multiline fields according to CSV rules.

```csv
chat,timestamp,sender,text
示例宠物群,2026-11-03 11:20,甲,周五上午可以取。
示例宠物群,2026-11-03 11:25,乙,"收到，定金是 100 元。"
```

## Plain text (explicitly formatted excerpt only)

Use `[YYYY-MM-DD HH:MM] Sender: message` or ISO timestamp in square brackets; additional non-header lines are appended to the preceding message. Confirm that every supplied line belongs to the named chat, then explicitly pass `--confirm-single-chat`. This is a small interchange format, not a claim about any version's copy/export format. A quoted line that looks like a message header is ambiguous in plain text; use JSONL to preserve it as part of the enclosing message, or clarify the message boundaries before interpreting it.

```text
[2026-11-03 11:20] 甲: 周五上午可以取。
[2026-11-03 11:25] 乙: 收到。
定金是 100 元。
```

## Boundaries

- `--chat` is an exact match; `--start` and `--end` are inclusive calendar dates as recorded in each timestamp (no implicit timezone conversion).
- `--keyword` may be repeated; all keywords must be contained in the sender or text (Unicode case-insensitive).
- `--limit` defaults to 100 output messages; maximum 1,000. Results preserve source order. `matched`, `returned` and `truncated` indicate the excerpt's coverage. A truncated result is not necessarily the latest messages; inspect timestamps and expand the returned matches within the authorized scope before concluding what was finally agreed.
- Unknown/invalid timestamps, missing fields and malformed rows are rejected in full with source record number and a generic reason (no transcript preview in errors). Do not guess timestamps or treat an incomplete source as an exhaustive history.
- Output is written to stdout only. Keep the source and output in a private session or location; pass only the portion needed to the model.
