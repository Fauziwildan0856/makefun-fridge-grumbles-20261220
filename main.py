# SPDX-License-Identifier: MIT
"""Write the fridge's 2 a.m. grumble to entry.txt and verify it strictly.

The entry is a single-line complaint in the fridge's own voice: a tally of
six night visits, zero meals, and one cheese-sniffer holding a grudge.
"""

import os
import sys
from pathlib import Path

ENTRY = "2 a.m., six visits, zero meals — five stared, and one sniffed the cheese like it owed him money."
MIN_CHARS = 1
MAX_CHARS = 139


def fail(message: str) -> int:
    print(f"error: {message}", file=sys.stderr)
    return 1


def main() -> int:
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        return fail(f"cannot create output directory {output_dir}: {exc}")

    entry_path = output_dir / "entry.txt"
    payload = ENTRY.encode("utf-8")
    try:
        entry_path.write_bytes(payload)
        written = entry_path.read_bytes()
    except OSError as exc:
        return fail(f"cannot write/read {entry_path}: {exc}")

    if written.startswith(b"\xef\xbb\xbf"):
        return fail("entry.txt starts with a UTF-8 BOM")
    if written != payload:
        return fail("read-back bytes differ from the intended entry")
    try:
        text = written.decode("utf-8")
    except UnicodeDecodeError as exc:
        return fail(f"entry.txt is not valid UTF-8: {exc}")
    if text != ENTRY:
        return fail("read-back text differs from ENTRY")
    if "\n" in text or "\r" in text:
        return fail("entry must be a single line with no newline")
    if text != text.strip():
        return fail("entry must not have leading or trailing whitespace")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in text):
        return fail("entry must not contain control characters")
    # Reject invisible format characters (zero-width spaces/joiners, BOM
    # mid-text) that could make the rendered line differ from its bytes.
    if any(ord(ch) in (0x200B, 0x200C, 0x200D, 0xFEFF) for ch in text):
        return fail("entry must not contain zero-width or format characters")
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        return fail(f"entry length {len(text)} outside {MIN_CHARS}-{MAX_CHARS} characters")

    print(f"wrote {entry_path} ({len(text)} characters, {len(payload)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
