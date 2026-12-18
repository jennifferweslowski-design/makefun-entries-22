"""The text a houseplant sends after a week without water (max 160 chars)."""

import os

DAYS_DRY = 7
TEXT = (
    f"day {DAYS_DRY} without water. i've updated my will: the good "
    "sunlight goes to the fern. the cactus sends regards; he's "
    "thriving, which feels personal."
)


def send(text):
    if not 1 <= len(text) <= 160:
        raise SystemExit(f"over the 160-char cap: {len(text)}")
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, "entry.txt")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text + "\n")
    print(len(text), text)


if __name__ == "__main__":
    send(TEXT)
