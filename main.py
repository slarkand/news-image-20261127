#!/usr/bin/env python3
"""Rebuild the newspaper front page for Friday, 27 November 2026.

This entry is one picture: the front page of "THE WORLD TODAY",
summing up the day's world news in six stories. The picture itself
lives in this folder as plain base64 text (see entry.png.b64),
because the repository only holds text files.

Running this script turns that text back into the picture and drops
it into the output folder:

    python3 main.py

The result is /output/entry.png, a 1024x1024 PNG. The output folder
can be moved with the MAKEFUN_OUTPUT_DIR environment variable.
"""

import base64
import hashlib
import os
import pathlib


# The picture, stored as one long line of base64 text.
SOURCE_FILE = pathlib.Path(__file__).with_name("entry.png.b64")

# Where the rebuilt picture goes; the harness may point elsewhere.
OUTPUT_FOLDER = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
OUTPUT_FILE = pathlib.Path(OUTPUT_FOLDER) / "entry.png"

# The eight bytes every real PNG starts with. Checked after decoding
# so a truncated or damaged source file fails loudly instead of
# silently writing a picture no viewer can open.
PNG_MAGIC = bytes([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A])

# A 1024x1024 front page is never this small; anything below the
# floor means the base64 text was cut short.
MIN_PICTURE_BYTES = 10_000


def rebuild_front_page() -> pathlib.Path:
    """Decode entry.png.b64 and write the picture to the output folder."""
    encoded_text = SOURCE_FILE.read_text(encoding="ascii").strip()
    picture_bytes = base64.b64decode(encoded_text, validate=True)

    if not picture_bytes.startswith(PNG_MAGIC):
        raise ValueError("decoded entry.png.b64 is not a PNG image")
    if len(picture_bytes) < MIN_PICTURE_BYTES:
        raise ValueError("decoded entry.png.b64 looks truncated")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_bytes(picture_bytes)

    fingerprint = hashlib.sha256(picture_bytes).hexdigest()
    print(f"wrote {OUTPUT_FILE} ({len(picture_bytes)} bytes, sha256 {fingerprint})")
    return OUTPUT_FILE


if __name__ == "__main__":
    rebuild_front_page()
