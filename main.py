"""A house cat's formal one-line resignation: at most 25 words, 200 chars."""

import os

LETTER = (
    "Effective immediately, I resign, waiving my two weeks' notice: "
    "the 6 a.m. yowling was overtime and the dog just got promoted "
    "over me."
)


def word_count(text):
    return len(text.split())


def main():
    words = word_count(LETTER)
    assert words <= 25, words
    assert 1 <= len(LETTER) <= 200, len(LETTER)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as f:
        f.write(LETTER + "\n")
    print(words, "words;", len(LETTER), "chars;", LETTER)


if __name__ == "__main__":
    main()
