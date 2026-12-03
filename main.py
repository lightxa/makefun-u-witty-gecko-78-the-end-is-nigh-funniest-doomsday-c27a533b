#!/usr/bin/env python3
"""Funniest doomsday prediction entry for the make.fun bounty.

The joke mechanism is a debt collector with a calendar. Leap day is
treated as a lender: once every four years it lends the world one
extra day, and the punchline is that the loan finally comes due, with
interest, on the next leap day. The date in the entry, 29 February
2028, is the next leap day after the bounty was written, so the
prediction is concrete and exactly one sentence long.

The entry text itself lives in the ENTRY_LINE constant below. It is a
single sentence of 109 characters, and it must not change: the whole
program exists to deliver that one line, byte for byte, to the
harness. Everything around it is scaffolding that proves the line
fits the competition gate before it is written out.

The gate constants are GATE_MIN_CHARS and GATE_MAX_CHARS. The gate
allows UTF-8 text of 1 to 200 characters, on exactly one line, with
no doubled spaces and more than white space alone. WORD_CAP is a
separate, stricter house limit on the word count of the entry: the
joke has to stay short enough to land in one breath, so the program
refuses any entry longer than forty words even though the official
gate only limits characters.

Everything here is standard library only, deterministic, and offline:
the same run always produces the same single line of text, and no
network call is ever made.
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

# House limit: the joke must stay short enough to land in one breath.
# Forty words is generous for a one-sentence prediction, and the
# current entry is well under it, so this cap only bites if somebody
# edits the entry line into a rambling paragraph.
WORD_CAP = 40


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


def count_words(line):
    """Count the words in one entry line, splitting on white space.

    An empty or white-space-only line has zero words. The count is
    used by the word cap check and by the diagnostic summary, so both
    reports always agree on the same number.
    """
    return len(line.split())


def count_sentences(line):
    """Count sentences by counting sentence-ending punctuation marks.

    A period, exclamation mark or question mark closes a sentence.
    The entry is written as exactly one sentence, so this helper
    should return one for the finished line; anything else means the
    entry drifted away from the one-sentence shape the joke needs.
    """
    marks = (".", "!", "?")
    return sum(1 for char in line if char in marks)


def check_gate(line):
    """Validate one entry line against the competition gate.

    The gate allows UTF-8 text of 1 to 200 characters, not only
    white space, on a single line. A line fails when it is empty,
    only white space, too long, or split across lines. The house word
    cap is checked here too, so a line that passes the official gate
    but rambles past WORD_CAP words still fails before it is written.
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
    if count_words(line) > WORD_CAP:
        raise EntryGateError(
            "entry is %d words, house cap allows at most %d"
            % (count_words(line), WORD_CAP)
        )
    if count_sentences(line) != 1:
        raise EntryGateError("entry must be exactly one sentence")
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


def diagnostic_summary(line):
    """Return a fuller diagnostic report for the finished entry line.

    The report covers the character length, the word count from
    count_words, and the sentence count from count_sentences, so a
    reader can see at a glance that the entry is one short sentence
    inside the gate. It is only used for the console message after a
    successful write, never for the file contents themselves.
    """
    return (
        "%d characters, %d words, %d sentence, within the %d to %d "
        "character gate and the %d word cap"
        % (
            len(line),
            count_words(line),
            count_sentences(line),
            GATE_MIN_CHARS,
            GATE_MAX_CHARS,
            WORD_CAP,
        )
    )


def main(argv=None):
    """Build the entry, check it, write it, and report what happened."""
    del argv  # no command line arguments are used
    try:
        line = build_entry()
        target = write_entry(resolve_output_dir(), line)
    except EntryGateError as problem:
        print("gate check failed: %s" % problem, file=sys.stderr)
        return 1
    print("wrote %s (%s)" % (target, diagnostic_summary(line)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
