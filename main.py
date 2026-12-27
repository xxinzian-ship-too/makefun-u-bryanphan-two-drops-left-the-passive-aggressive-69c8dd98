#!/usr/bin/env python3
"""Passive-aggressive note for whoever left two drops in the coffee pot."""

import os
import tempfile
from pathlib import Path

NOTE = (
    "Thank you to whoever left two drops in the pot: I have framed them "
    "as a tasting flight, and the rest of us will simply vibrate with "
    "gratitude and caffeine withdrawal."
)
CHAR_BUDGET = 180


def check_note(text: str) -> str:
    """Return the note only if it fits on one line within the budget."""
    cleaned = text.strip()
    if not cleaned:
        raise ValueError("note is empty")
    if "\n" in cleaned or "\r" in cleaned:
        raise ValueError("note must be a single line")
    if len(cleaned) > CHAR_BUDGET:
        raise ValueError(f"note is {len(cleaned)} chars, budget is {CHAR_BUDGET}")
    return cleaned


def destination() -> Path:
    folder = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    folder.mkdir(parents=True, exist_ok=True)
    return folder / "entry.txt"


def publish(text: str, target: Path) -> None:
    """Write via a temp file in the same folder, then swap it into place."""
    handle, tmp_name = tempfile.mkstemp(dir=target.parent, suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(text + "\n")
        os.replace(tmp_name, target)
        os.chmod(target, 0o644)
    except BaseException:
        Path(tmp_name).unlink(missing_ok=True)
        raise


def main() -> None:
    note = check_note(NOTE)
    target = destination()
    publish(note, target)
    # Read it back so a silent write problem cannot slip through.
    written = target.read_text(encoding="utf-8")
    if written != note + "\n":
        raise RuntimeError(f"read-back mismatch in {target}")
    print(f"note pinned to {target} ({len(note)}/{CHAR_BUDGET} chars)")


if __name__ == "__main__":
    main()
