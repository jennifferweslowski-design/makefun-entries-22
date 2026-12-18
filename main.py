"""Worst advice ever followed, confessed in one line (max 140 chars)."""

import os
from pathlib import Path

ADVICE = "'Nobody reads the slides, just wing it'"
COST = "the CEO read all 40 aloud to the board, including my note: 'pray nobody reads this.'"
LINE = f"{ADVICE} — {COST}"


def emit(text):
    if len(text) > 140 or "\n" in text:
        raise ValueError(f"line breaks the gate: {len(text)} chars")
    target = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    target.mkdir(parents=True, exist_ok=True)
    (target / "entry.txt").write_text(text + "\n", encoding="utf-8")
    return len(text)


if __name__ == "__main__":
    print(emit(LINE), LINE)
