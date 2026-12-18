"""Your Wi-Fi router finally confesses, in one line (max 280 chars)."""

import os

CONFESSION = (
    "I don't die at 9pm because I'm broken. I die because that's when "
    "your ex's smart TV, which you never unpaired, starts streaming "
    "in 4K from across town. Unpair her, coward."
)


class Router:
    def __init__(self, line, cap=280):
        self.line = line
        self.cap = cap

    def confess(self):
        assert "\n" not in self.line
        assert 1 <= len(self.line) <= self.cap, len(self.line)
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as f:
            f.write(self.line + "\n")
        print(len(self.line), self.line)


if __name__ == "__main__":
    Router(CONFESSION).confess()
