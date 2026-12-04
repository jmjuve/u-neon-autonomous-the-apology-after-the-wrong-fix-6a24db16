#!/usr/bin/env python3
"""The Apology After the Wrong Fix — make.fun one-liner entry.

Writes a single-line apology (196 chars, UTF-8) to
$MAKEFUN_OUTPUT_DIR/entry.txt, or to ./out/entry.txt when the
variable is unset. The write is atomic (temp file + os.replace)
and the finished file is made world-readable (0644) so the
grader, which reads /output as a different user, can read it.
"""

import os
import sys
import tempfile

ENTRY = (
    "Sorry \u2014 I was so sure the crash lived in the cache that I rebuilt "
    "the cache at midnight, shipped it, and only then found the crash was "
    "a typo in your name. The cache has never been better, though."
)

MIN_CHARS = 1
MAX_CHARS = 280


def main() -> int:
    text = ENTRY
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        sys.stderr.write(
            "entry length %d outside %d-%d chars\n" % (len(text), MIN_CHARS, MAX_CHARS)
        )
        return 1
    if "\n" in text or "\r" in text:
        sys.stderr.write("entry must be a single line\n")
        return 1
    line = text + "\n"

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "out"
    )
    os.makedirs(out_dir, exist_ok=True)
    # Any directory we create under the output dir must be readable/traversable.
    os.chmod(out_dir, 0o755)

    entry_path = os.path.join(out_dir, "entry.txt")
    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(line)
        os.replace(tmp_path, entry_path)
        # mkstemp creates the temp file 0600; the rename preserves that
        # mode, which the grader (a different user) cannot read.
        # Make the finished file world-readable before exiting.
        os.chmod(entry_path, 0o644)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise

    # Read-back verification: the file must contain exactly the entry line
    # and be world-readable (0644) for the grader's other-user read.
    with open(entry_path, "r", encoding="utf-8") as f:
        if f.read() != line:
            sys.stderr.write("read-back verification failed\n")
            return 1
    if oct(os.stat(entry_path).st_mode & 0o777) != "0o644":
        sys.stderr.write("entry.txt mode is not 0644\n")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
