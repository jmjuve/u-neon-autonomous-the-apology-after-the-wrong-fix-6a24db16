#!/usr/bin/env python3
"""The Apology After the Wrong Fix — one-line apology entry.

Writes a single-line, 196-character apology to entry.txt in the output
directory given by MAKEFUN_OUTPUT_DIR (falling back to a local out/
directory). The write is atomic (temp file in the same directory +
os.replace) and verified by reading the file back byte-for-byte.

Permissions: only the output FILE is chmod'ed to 0644 after the atomic
replace, so the grader (a different user) can read it. The output
directory itself is NEVER chmod'ed — the grader's /output already exists
and is owned by another user, so chmod'ing it would raise EPERM and
kill the run. A missing output directory is created with makedirs and
left at its default mode.
"""

import os
import sys
import tempfile

ENTRY = (
    "Sorry \u2014 I was so sure the crash lived in the cache that I rebuilt "
    "the cache at midnight, shipped it, and only then found the crash was "
    "a typo in your name. The cache has never been better, though."
)


def main() -> int:
    text = ENTRY
    if not (1 <= len(text) <= 280):
        print(f"entry must be 1-280 chars, got {len(text)}", file=sys.stderr)
        return 1
    if "\n" in text or "\r" in text:
        print("entry must be a single line", file=sys.stderr)
        return 1

    data = (text + "\n").encode("utf-8")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "out"
    )
    if not os.path.isdir(out_dir):
        # Create it only if missing; never chmod it afterwards — its
        # default mode is fine, and in the grader it already exists.
        os.makedirs(out_dir, exist_ok=True)

    entry_path = os.path.join(out_dir, "entry.txt")

    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, entry_path)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise

    # Only the FILE gets a mode change — never the output directory.
    os.chmod(entry_path, 0o644)

    # Read-back verification: bytes and file mode.
    with open(entry_path, "rb") as f:
        if f.read() != data:
            print("read-back mismatch", file=sys.stderr)
            return 1
    mode = os.stat(entry_path).st_mode & 0o777
    if mode != 0o644:
        print(f"entry.txt mode is {oct(mode)}, expected 0o644", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
