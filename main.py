"""Self-incriminating bug-report subject line, written to /output/entry.txt."""

import os

SUBJECT = (
    "[CRITICAL] App deleted my thesis after I clicked 'clean up "
    "everything' twice — please restore it from the backup I also "
    "deleted to save space"
)


def check(subject):
    words = subject.split()
    assert subject == subject.strip()
    assert 1 <= len(subject) <= 200, len(subject)
    assert len(words) >= 8, "too terse to confess anything"
    return subject


def main():
    line = check(SUBJECT)
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "entry.txt"), "w", encoding="utf-8") as fh:
        fh.write(line + "\n")
    print(len(line), line)


main()
