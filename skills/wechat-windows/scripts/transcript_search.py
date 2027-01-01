#!/usr/bin/env python3
"""Search explicitly supplied, UTF-8 selected conversation records (offline)."""
from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from datetime import date, datetime
import io
import json
from pathlib import Path
import re
import sys
from typing import Iterable

MAX_BYTES = 8 * 1024 * 1024
FIELDS = ("chat", "timestamp", "sender", "text")
HEADER = re.compile(r"^\[([^\]\r\n]+)\]\s+([^:\r\n：]+)[:：]\s?(.*)$")


class InputError(ValueError):
    pass


@dataclass(frozen=True)
class Message:
    chat: str
    timestamp: str
    sender: str
    text: str
    source_record: int

    @property
    def recorded_date(self) -> date:
        return datetime.fromisoformat(self.timestamp.replace("Z", "+00:00")).date()

    def output(self) -> dict[str, str | int]:
        return {**{key: getattr(self, key) for key in FIELDS},
                "source_record": self.source_record}


def record(obj: object, n: int) -> Message:
    if not isinstance(obj, dict) or any(not isinstance(obj.get(k), str) for k in FIELDS):
        raise InputError(f"Record {n}: expected four string fields.")
    if not obj["chat"].strip() or not obj["sender"].strip():
        raise InputError(f"Record {n}: chat and sender must be nonempty.")
    stamp = obj["timestamp"]
    # Reject date-only and informal/relative timestamps.
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:\d{2})?", stamp):
        raise InputError(f"Record {n}: expected an absolute ISO date/time.")
    try:
        datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    except ValueError:
        raise InputError(f"Record {n}: invalid date/time.") from None
    return Message(*(obj[k] for k in FIELDS), source_record=n)


def parse_jsonl(data: str) -> Iterable[Message]:
    # JSONL records end at LF (including CRLF), not Unicode separators
    # that may legally occur inside JSON string values.
    for n, line in enumerate(data.split("\n"), 1):
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            raise InputError(f"Record {n}: invalid JSON.") from None
        yield record(obj, n)


def parse_csv(data: str) -> Iterable[Message]:
    reader = csv.DictReader(io.StringIO(data, newline=""), strict=True)
    try:
        if reader.fieldnames is None or tuple(reader.fieldnames) != FIELDS:
            raise InputError("CSV requires the exact header chat,timestamp,sender,text.")
        for row in reader:
            if None in row:
                raise InputError(f"Record {reader.line_num}: unexpected CSV columns.")
            yield record(row, reader.line_num)
    except csv.Error:
        raise InputError(f"Record {reader.line_num}: malformed CSV.") from None


def parse_text(data: str, chat: str, confirmed: bool) -> Iterable[Message]:
    if not confirmed:
        raise InputError("Plain text requires --confirm-single-chat.")
    pending: dict[str, str] | None = None
    start_line = 0
    for n, line in enumerate(data.splitlines(), 1):
        match = HEADER.match(line)
        if match:
            if pending:
                yield record(pending, start_line)
            stamp, sender, message = match.groups()
            pending = {"chat": chat, "timestamp": stamp, "sender": sender,
                       "text": message}
            start_line = n
        elif pending is not None:
            pending["text"] += "\n" + line
        elif line.strip():
            raise InputError(f"Record {n}: text preceding first formatted message.")
    if pending:
        yield record(pending, start_line)


def parse_bound(value: str) -> date:
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
            raise ValueError()
        return date.fromisoformat(value)
    except ValueError:
        raise argparse.ArgumentTypeError("Use YYYY-MM-DD.") from None


def parse_limit(value: str) -> int:
    try:
        limit = int(value)
        if not 1 <= limit <= 1000:
            raise ValueError()
        return limit
    except ValueError:
        raise argparse.ArgumentTypeError("Limit must be between 1 and 1000.") from None


def read_input(path: str) -> str:
    try:
        if path == "-":
            raw = sys.stdin.buffer.read(MAX_BYTES + 1)
        else:
            source = Path(path)
            if not source.is_file():
                raise InputError("Input must be a regular user-provided file.")
            with source.open("rb") as stream:
                raw = stream.read(MAX_BYTES + 1)
    except OSError:
        raise InputError("Cannot read input file.") from None
    if len(raw) > MAX_BYTES:
        raise InputError("Input exceeds 8 MiB; select a smaller excerpt.")
    try:
        data = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise InputError("Input is not UTF-8 text.") from None
    if "\x00" in data:
        raise InputError("Binary input is unsupported.")
    return data


def main(argv: list[str] | None = None) -> int:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--file", required=True, help="Selected input file; use - for explicit stdin.")
    cli.add_argument("--format", required=True, choices=("jsonl", "csv", "text"))
    cli.add_argument("--chat", required=True, help="Exact chat label.")
    cli.add_argument("--start", required=True, type=parse_bound, help="Inclusive recorded date.")
    cli.add_argument("--end", required=True, type=parse_bound, help="Inclusive recorded date.")
    cli.add_argument("--keyword", action="append", default=[], help="All supplied terms must match.")
    cli.add_argument("--limit", type=parse_limit, default=100)
    cli.add_argument("--confirm-single-chat", action="store_true",
                     help="Confirm all plaintext rows are from the named chat.")
    args = cli.parse_args(argv)
    if args.start > args.end:
        cli.error("--start must be on or before --end.")
    if not args.chat.strip() or any(not key.strip() for key in args.keyword):
        cli.error("Chat and keywords must be nonempty.")
    try:
        data = read_input(args.file)
        if args.format == "jsonl":
            messages = parse_jsonl(data)
        elif args.format == "csv":
            messages = parse_csv(data)
        else:
            messages = parse_text(data, args.chat, args.confirm_single_chat)
        selected = []
        matched = 0
        keywords = [key.casefold() for key in args.keyword]
        for msg in messages:
            if msg.chat != args.chat or not args.start <= msg.recorded_date <= args.end:
                continue
            searchable = f"{msg.sender}\n{msg.text}".casefold()
            if not all(key in searchable for key in keywords):
                continue
            matched += 1
            if len(selected) < args.limit:
                selected.append(msg.output())
        result = {"source_scope": "user-provided excerpt; not full chat history",
                  "chat": args.chat, "start": args.start.isoformat(),
                  "end": args.end.isoformat(), "matched": matched,
                  "returned": len(selected), "truncated": matched > len(selected),
                  "messages": selected}
        # ASCII escapes on a non-UTF-8 console avoid encoding failures; JSON
        # consumers decode the escapes into the original Unicode content.
        encoding = (sys.stdout.encoding or "").lower().replace("-", "")
        print(json.dumps(result, ensure_ascii=encoding not in ("utf8", "utf8sig", "utf_8"),
                         indent=2))
    except InputError as err:
        print(f"Input error: {err}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
