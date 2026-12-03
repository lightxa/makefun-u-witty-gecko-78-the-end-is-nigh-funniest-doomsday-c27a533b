#!/usr/bin/env python3
"""Funniest doomsday prediction entry for the make.fun bounty.

The program writes exactly one line to ``entry.txt`` inside the
output directory. The line names the day the world ends and gives a
short funny reason, and the two halves are one idea: leap day returns
to collect the extra day it lent us, with interest.

Everything here is standard library only, deterministic, and offline:
the same run always produces the same single line of text.
"""

import os
import sys
from pathlib import Path


ENTRY_LINE = (
    "The world ends on 29 February 2028, when leap day returns to "
    "collect the extra day it lent us, plus interest."
)

GATE_MIN_CHARS = 1
GATE_MAX_CHARS = 200


class EntryGateError(ValueError):
    """Raised when the entry line breaks the competition's entry gate."""


def resolve_output_dir():
    """Return the directory entry.txt belongs in.

    The harness may point us elsewhere through MAKEFUN_OUTPUT_DIR;
    otherwise the entry lands in /output.
    """
    chosen = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if not chosen:
        chosen = "/output"
    return Path(chosen)


def check_gate(line):
    """Validate one entry line against the competition gate.

    The gate allows UTF-8 text of 1 to 200 characters, not only
    white space, on a single line. A line fails when it is empty,
    only white space, too long, or split across lines.
    """
    if not isinstance(line, str):
        raise EntryGateError("entry must be text, not %s" % type(line).__name__)
    if "\n" in line or "\r" in line:
        raise EntryGateError("entry must be a single line")
    if not line.strip():
        raise EntryGateError("entry must not be only white space")
    if not GATE_MIN_CHARS <= len(line) <= GATE_MAX_CHARS:
        raise EntryGateError(
            "entry is %d characters, gate allows %d to %d"
            % (len(line), GATE_MIN_CHARS, GATE_MAX_CHARS)
        )
    if "  " in line:
        raise EntryGateError("entry must not contain doubled spaces")
    return line


def build_entry():
    """Return the prediction line after it passes its own gate check."""
    return check_gate(ENTRY_LINE)


def write_entry(output_dir, line):
    """Write the validated line to entry.txt under output_dir."""
    target_dir = Path(output_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    target_file = target_dir / "entry.txt"
    target_file.write_text(line + "\n", encoding="utf-8")
    return target_file


def summarise(line):
    """Return a short human-readable summary of the finished entry."""
    words = line.split()
    return "%d characters, %d words, one line" % (len(line), len(words))


def main(argv=None):
    """Build the entry, check it, write it, and report what happened."""
    del argv  # no command line arguments are used
    try:
        line = build_entry()
        target = write_entry(resolve_output_dir(), line)
    except EntryGateError as problem:
        print("gate check failed: %s" % problem, file=sys.stderr)
        return 1
    print("wrote %s (%s)" % (target, summarise(line)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
