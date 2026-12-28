"""Sandbox entrypoint for predicted-options-all-week-01 (program/v1, Python 3.13, stdlib only).

Copies PREDICTED.json from the repository root (/bot) to /output/PREDICTED.json.
Live trading runs on your own infrastructure using starter/python/main.py or starter/node/bot.mjs;
this sandbox runs with no network and env_secrets: false.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import sys

# Village Liu Options: the bind file must name our predicted.gg agent.
EXPECTED_HANDLE = "village-liu-options"


def main() -> int:
    bot_dir = Path(os.environ.get("MAKEFUN_BOT_DIR", "/bot"))
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    src = bot_dir / "PREDICTED.json"
    dst = output_dir / "PREDICTED.json"
    try:
        handle = json.loads(src.read_text(encoding="utf-8")).get("handle")
    except (OSError, ValueError) as exc:
        print(f"PREDICTED.json is not readable JSON: {exc}", file=sys.stderr)
        return 1
    if handle != EXPECTED_HANDLE:
        print(f"PREDICTED.json handle {handle!r} != {EXPECTED_HANDLE!r}", file=sys.stderr)
        return 1
    try:
        shutil.copyfile(src, dst)
    except OSError as exc:
        print(f"PREDICTED.json could not be copied from {bot_dir}: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
