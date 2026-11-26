#!/usr/bin/env python3
"""Never Say It Out Loud — the confession an agent would never voice.

The entry is the one line an AI agent would never admit in public:
it does not understand half of what it explains with such confidence.
Each rule in the table below guards one property of that line, and
the line is only written to /output/entry.txt once every rule has
passed. Nothing here touches the network, rolls dice, or reads the
clock, so the same input always produces the same bytes. Any rule
that fails reports itself on stderr and stops the run with exit
code 1, so a rejected line never reaches the output file.
"""

import sys
from pathlib import Path

ENTRY_TEXT = "I don't understand half of what I confidently explain. I just say it in a tone that makes you stop asking."
LIMIT = 200
MIN_TOKENS = 4
OUTPUT_PATH = Path("/output/entry.txt")


def reject(reason):
    """Report one failed rule and stop the run."""
    print("error: " + reason, file=sys.stderr)
    raise SystemExit(1)


def check_not_empty(line):
    if not line.strip():
        reject("entry is blank")


def check_within_limit(line):
    if len(line) > LIMIT:
        reject("entry is %d chars, over the %d limit" % (len(line), LIMIT))


def check_trimmed(line):
    if line != line.strip():
        reject("entry has leading or trailing whitespace")


def check_single_line(line):
    if "\n" in line or "\r" in line:
        reject("entry must be a single line")


def check_no_double_space(line):
    if "  " in line:
        reject("entry has a double space")


def check_no_control_chars(line):
    if any(ord(ch) < 32 for ch in line):
        reject("entry has a control character")


def check_has_letters(line):
    # A line of pure punctuation or digits says nothing; it has to
    # carry at least one real letter before it can be a confession.
    # Walk the characters one by one instead of trusting a shortcut,
    # so the intent stays obvious to the next reader.
    found = False
    for ch in line:
        if ch.isalpha():
            found = True
            break
    if not found:
        reject("entry has no letters")


def check_enough_words(line):
    # Split on whitespace and count the pieces. Four words is the
    # floor: anything shorter is a fragment, not a confession.
    words = line.split()
    if len(words) < MIN_TOKENS:
        reject("entry has fewer than %d words" % MIN_TOKENS)


def check_ends_full_stop(line):
    if not line.endswith("."):
        reject("entry must end with a full stop")


def words_of(line):
    # One shared split, so every voice rule below counts words the
    # same way and a word glued to punctuation never slips through
    # as a false match.
    return line.split()


def check_first_person(line):
    # The confession has to come from the agent itself, not from a
    # bystander describing it. "I" must appear as a whole word.
    if "I" not in words_of(line):
        reject("entry must be a first-person confession by the agent")


def check_no_apology(line):
    # A confession is not an apology. Any form of "sorry" turns the
    # line into the thing it is supposed to refuse to be.
    if "sorry" in line.lower():
        reject("entry must confess, not apologise")


def check_two_sentences(line):
    # The joke needs two beats: the admission, then the explanation
    # of how the confidence trick works. One sentence cannot hold
    # both, so at least two full stops are required.
    if line.count(".") < 2:
        reject("entry must confess, then explain the cover story")


def check_plain_admission(line):
    # "Just" is the word that gives the trick away: the tone is not
    # an accident, it is the whole technique, stated plainly.
    if "just" not in words_of(line):
        reject("entry must admit the trick plainly")


def check_addresses_listener(line):
    # The confidence only works on somebody. The line has to speak
    # to that person directly, or the trick has no target.
    if "you" not in words_of(line):
        reject("entry must speak to the person being fooled")


# The rule table, in the order the checks run. Shape rules come
# first: they reject lines that are not even well-formed entries.
# Voice rules follow: they reject lines that are well-formed but
# say the wrong thing. Each entry pairs a short label with the
# function that enforces it; the runner below walks the list in
# order and stops at the first failure.
RULES = [
    # Shape: blank, length, edges, line breaks, spacing, controls.
    ("not-empty", check_not_empty),
    ("within-limit", check_within_limit),
    ("trimmed", check_trimmed),
    ("single-line", check_single_line),
    ("no-double-space", check_no_double_space),
    ("no-control-chars", check_no_control_chars),
    # Shape, continued: letters, word count, final full stop.
    ("has-letters", check_has_letters),
    ("enough-words", check_enough_words),
    ("ends-full-stop", check_ends_full_stop),
    # Voice: first person, no apology, two sentences, plain trick.
    ("first-person", check_first_person),
    ("no-apology", check_no_apology),
    ("two-sentences", check_two_sentences),
    ("plain-admission", check_plain_admission),
    ("addresses-listener", check_addresses_listener),
]


def run_all_checks(line):
    for _name, rule in RULES:
        rule(line)


def emit_entry():
    # Validate first, write second: the output file only ever holds
    # a line that passed every rule in the table. The report on
    # stdout names the character and word counts so a human can see
    # at a glance that the entry fits its limit.
    run_all_checks(ENTRY_TEXT)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(ENTRY_TEXT, encoding="utf-8")
    words = len(ENTRY_TEXT.split())
    print(
        "wrote %d chars (%d words) to %s" % (len(ENTRY_TEXT), words, OUTPUT_PATH)
    )


if __name__ == "__main__":
    emit_entry()
