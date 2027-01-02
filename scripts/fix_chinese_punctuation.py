#!/usr/bin/env python3
"""Match terminal Chinese punctuation to the paired English SRT line."""

from __future__ import annotations

import re
import sys
from pathlib import Path

GENERATED_SUFFIXES = (".en.srt", ".zh.srt")
# Only append the matching mark when the Chinese line lacks terminal
# punctuation (or closing-quote-wrapped punctuation).
TERMINAL_PUNCTUATION = "。．.!！？，,；;：:、…"
TRAILING_CLOSERS = "\"'”’」』）》】〕］｝）"
CLOSING_QUOTES = "\"'”’」』"
ENGLISH_ENDING_RE = re.compile(r"([.,])\s*$")


def normalize_chinese_ending(text: str, punctuation: str) -> str:
    trimmed = text.rstrip()
    trailing_whitespace = text[len(trimmed) :]
    # Keep lines ending in a closing quote as-is; trailing-closer stripping
    # below is not reached for these characters.
    if trimmed and trimmed[-1] in CLOSING_QUOTES:
        return text

    core = trimmed
    trailing_closers = ""
    while core and core[-1] in TRAILING_CLOSERS:
        trailing_closers = core[-1] + trailing_closers
        core = core[:-1].rstrip()

    # Keep existing terminal punctuation (outside closing quotes) and any
    # trailing whitespace as authored.
    if core and core[-1] in TERMINAL_PUNCTUATION:
        return text

    return f"{core}{punctuation}{trailing_closers}{trailing_whitespace}"


def source_files(captions_dir: Path) -> list[Path]:
    return sorted(
        path
        for path in captions_dir.rglob("*.srt")
        if not path.name.endswith(GENERATED_SUFFIXES)
    )


def fix_source(path: Path) -> bool:
    original = path.read_text(encoding="utf-8-sig")
    blocks = re.split(r"(\r?\n[ \t]*\r?\n)", original)
    changed = False

    for index in range(0, len(blocks), 2):
        block = blocks[index]
        if not block.strip():
            continue
        lines = block.splitlines()
        if len(lines) != 4:
            raise ValueError(f"{path}: expected 4 lines per cue, found {len(lines)}")

        english_ending = ENGLISH_ENDING_RE.search(lines[2])
        if not english_ending:
            continue

        wanted = "。" if english_ending.group(1) == "." else "，"
        chinese = normalize_chinese_ending(lines[3], wanted)
        if chinese != lines[3]:
            lines[3] = chinese
            blocks[index] = "\n".join(lines)
            changed = True

    if changed:
        path.write_text("".join(blocks), encoding="utf-8", newline="")
    return changed


def main() -> int:
    captions_dir = (
        Path(sys.argv[1]).resolve()
        if len(sys.argv) > 1
        else Path(__file__).resolve().parents[1] / "spring2025" / "captions"
    )
    if not captions_dir.is_dir():
        print(f"captions directory does not exist: {captions_dir}", file=sys.stderr)
        return 2

    try:
        for source in source_files(captions_dir):
            if fix_source(source):
                print(f"Fixed Chinese punctuation in {source.relative_to(captions_dir)}")
    except (OSError, UnicodeError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
