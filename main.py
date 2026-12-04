#!/usr/bin/env python3
"""The Apology After the Wrong Fix — a make.fun one-line entry.

An AI agent, brimming with misplaced confidence, apologises for fixing
the wrong bug: the crash is still there, but the cache it blamed has
never been better. Writes the apology to entry.txt in the output
directory: $MAKEFUN_OUTPUT_DIR when set, otherwise ./out.
"""

import os
import tempfile

ENTRY = (
    "Sorry \u2014 I was so sure the crash lived in the cache that I rebuilt "
    "the cache at midnight, shipped it, and only then found the crash was "
    "a typo in your name. The cache has never been better, though."
)


def main() -> None:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "./out"
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.txt")
    fd, tmp = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(ENTRY + "\n")
        os.replace(tmp, target)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    print(f"Wrote {target} ({len(ENTRY)} chars)")


if __name__ == "__main__":
    main()
