"""Cat's out-of-office auto-reply: one line to /output/entry.txt."""

import os

LINE = (
    "Out of office until Monday. I am covering for my human: all "
    "meetings cancelled, all boxes mine, and urgent mail gets a "
    "3 a.m. reply typed by sitting on the keyboard."
)
CAP = 200


def main():
    assert 1 <= len(LINE) <= CAP, len(LINE)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as f:
        f.write(LINE + "\n")
    print(len(LINE), LINE)


if __name__ == "__main__":
    main()
