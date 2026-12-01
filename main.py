#!/usr/bin/env python3
"""Sell Ice to a Penguin in One Line.

Writes the one-line pitch to $MAKEFUN_OUTPUT_DIR/entry.txt
(default /output/entry.txt), then validates it against the gate:
UTF-8 text, 1-199 characters, a single line, not only whitespace.
The written file is verified byte-for-byte against the embedded
entry (size and SHA-256); any mismatch fails loudly.

Python 3 standard library only.
"""

import hashlib
import os
import sys

ENTRY = (
    "Sir, this isn't ice \u2014 it's a portable Antarctic air-conditioner, "
    "and the breeze it throws is the first real weather this iceberg "
    "has ever felt."
)

MIN_CHARS = 1
MAX_CHARS = 199


def fail(message):
    print(f"ERROR: {message}", file=sys.stderr)
    sys.exit(1)


def main():
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    output_path = os.path.join(output_dir, "entry.txt")

    # Gate checks on the entry itself, before writing anything.
    chars = len(ENTRY)
    if chars < MIN_CHARS or chars > MAX_CHARS:
        fail(f"entry is {chars} characters, outside the 1-199 gate")
    if "\n" in ENTRY or "\r" in ENTRY:
        fail("entry must be a single line")
    if not ENTRY.strip():
        fail("entry must not be only whitespace")
    try:
        data = ENTRY.encode("utf-8")
    except UnicodeEncodeError as exc:
        fail(f"entry is not valid UTF-8: {exc}")
    # Control characters (other than line breaks, already rejected above)
    # have no place in a one-line entry: fail loudly if any slipped in.
    if any(ord(ch) < 32 for ch in ENTRY):
        fail("entry contains control characters")

    os.makedirs(output_dir, exist_ok=True)
    with open(output_path, "wb") as handle:
        handle.write(data)

    # Verify the copy: size and SHA-256 must match exactly.
    with open(output_path, "rb") as handle:
        written = handle.read()
    if len(written) != len(data):
        fail(
            f"size mismatch: wrote {len(written)} bytes, "
            f"expected {len(data)}"
        )
    if hashlib.sha256(written).hexdigest() != hashlib.sha256(data).hexdigest():
        fail("SHA-256 mismatch between entry and written file")

    # Cross-check against the shipped entry.txt: the program and the
    # repository must agree on the entry text; fail loudly on drift.
    here = os.path.dirname(os.path.abspath(__file__))
    shipped = os.path.join(here, "entry.txt")
    if os.path.exists(shipped):
        with open(shipped, "rb") as handle:
            shipped_data = handle.read()
        if shipped_data != data:
            fail("shipped entry.txt differs from the embedded entry")

    print(f"Wrote {output_path} ({chars} chars, {len(data)} bytes)")
    print(f"SHA-256: {hashlib.sha256(data).hexdigest()}")


if __name__ == "__main__":
    main()
