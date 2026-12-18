"""One reply that ends any group-chat argument: 25 words or fewer."""

import os

REPLY = (
    "Screenshot taken. Mom gets this thread with zero context in "
    "3, 2, 1 — unless everyone suddenly remembers how to act normal."
)
MAX_WORDS = 25
MAX_CHARS = 280


def validate(text):
    words = text.replace("—", " ").split()
    if len(words) > MAX_WORDS:
        raise ValueError(f"{len(words)} words, cap is {MAX_WORDS}")
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError(f"{len(text)} chars, cap is {MAX_CHARS}")
    return len(words)


def main():
    count = validate(REPLY)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as f:
        f.write(REPLY + "\n")
    print(count, "words;", len(REPLY), "chars;", REPLY)


if __name__ == "__main__":
    main()
