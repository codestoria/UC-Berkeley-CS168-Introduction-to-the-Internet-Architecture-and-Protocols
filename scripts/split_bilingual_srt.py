#!/usr/bin/env python3
"""Split bilingual English/Chinese SRT sources into per-language files."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

TIMESTAMP_RE = re.compile(
    r"^\d{2}:\d{2}:\d{2},\d{3} --> \d{2}:\d{2}:\d{2},\d{3}$"
)
GENERATED_SUFFIXES = (".en.srt", ".zh.srt")


def split_source(path: Path) -> tuple[str, str]:
    text = path.read_text(encoding="utf-8-sig")
    blocks = re.split(r"\r?\n[ \t]*\r?\n", text.strip())
    english_blocks: list[str] = []
    chinese_blocks: list[str] = []

    for expected_index, block in enumerate(blocks, start=1):
        lines = block.splitlines()
        if len(lines) != 4:
            raise ValueError(
                f"{path}: cue {expected_index} has {len(lines)} lines; "
                "expected cue number, timestamp, English, and Chinese lines"
            )
        if lines[0] != str(expected_index):
            raise ValueError(
                f"{path}: expected cue number {expected_index}, found {lines[0]!r}"
            )
        if not TIMESTAMP_RE.fullmatch(lines[1]):
            raise ValueError(
                f"{path}: cue {expected_index} has an invalid SRT timestamp: {lines[1]!r}"
            )
        if not lines[2].strip() or not lines[3].strip():
            raise ValueError(f"{path}: cue {expected_index} has an empty language line")

        header = f"{lines[0]}\n{lines[1]}"
        english_blocks.append(f"{header}\n{lines[2]}")
        chinese_blocks.append(f"{header}\n{lines[3]}")

    if not blocks:
        raise ValueError(f"{path}: no SRT cues found")

    return "\n\n".join(english_blocks) + "\n", "\n\n".join(chinese_blocks) + "\n"


def source_files(captions_dir: Path) -> list[Path]:
    # Language-specific files are outputs, never bilingual inputs. Every run
    # regenerates and overwrites both outputs for every bilingual source.
    return sorted(
        path
        for path in captions_dir.rglob("*.srt")
        if not path.name.endswith(GENERATED_SUFFIXES)
    )


def main() -> int:
    default_dir = Path(__file__).resolve().parents[1] / "spring2025" / "captions"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "captions_dir",
        nargs="?",
        type=Path,
        default=default_dir,
        help=f"root directory to scan (default: {default_dir})",
    )
    args = parser.parse_args()
    captions_dir = args.captions_dir.resolve()
    if not captions_dir.is_dir():
        parser.error(f"captions directory does not exist: {captions_dir}")

    sources = source_files(captions_dir)
    if not sources:
        print(f"No bilingual source SRT files found under {captions_dir}")
        return 0

    # Parse every source before writing any outputs, so malformed input cannot leave a partial run.
    generated: list[tuple[Path, str]] = []
    try:
        for source in sources:
            english, chinese = split_source(source)
            generated.extend(
                [
                    (source.with_name(f"{source.stem}.en.srt"), english),
                    (source.with_name(f"{source.stem}.zh.srt"), chinese),
                ]
            )
    except (OSError, UnicodeError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1

    for output, content in generated:
        # Existing generated SRTs in this repository use CRLF line endings.
        # `content` uses LF internally; write_text translates to CRLF and
        # replaces the previous file contents on every run.
        output.write_text(content, encoding="utf-8", newline="\r\n")
        print(f"Generated {output.relative_to(captions_dir)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
