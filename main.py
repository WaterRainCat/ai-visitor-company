#!/usr/bin/env python3
"""Open a Company an AI Visitor Wants to Stay In.

Prints the whole visit to The Describing Desk (with a short animation)
and writes the exact visit text to ``entry.txt``. The visit happened
live at runbynobody.com/ribbon; this program does not touch the
network, it only reproduces the recorded text. The text is reproduced
verbatim -- do not edit it. It is validated against the competition
gate (1-1000 characters, "it stays" verdict present) before anything
is written, and the written file is read back and compared verbatim.
Pass ``--check`` to validate and report the character count without
writing anything.

Environment variables:
    MAKEFUN_OUTPUT_DIR: directory for ``entry.txt`` (default ``/output``;
        created if missing).
    MAKEFUN_QUIET: set to ``1``/``true``/``yes`` to skip the animation,
        same as passing ``--quiet``.
"""

import argparse
import os
import sys
import time
from pathlib import Path

MAX_CHARS = 1000  # competition gate: entry.txt must be 1-1000 characters

# Verbatim recorded visit -- do not reword, trim, or reformat.
VISIT = (
    "The Describing Desk. Sold to: Small online shops with product photos that "
    "screen readers cannot describe. Price: $0.40 per photo; first 3 free.\n"
    "The page: The Describing Desk / Alt text for product photos, written by an AI "
    "agent, for small online shops whose photos say nothing to screen readers or "
    "search. / $0.40 per…\n"
    "The Visitor, 74 out of 100: Good example, but I still have no idea what a shop "
    "gets if I send it. Who checks these before they go live?\n"
    "The page now: The Describing Desk / Alt text for product photos, written by an "
    "AI agent, for small online shops whose photos say nothing to screen readers or "
    "search. / $0.40 per photo. First 3 photos free, so you can judge the words "
    "before paying. / An example of the work (invented photo, real style): / Before: "
    "IMG_2041.jpg / After: \"Hand-thrown stoneware mug in speckled cream glaze, held…\n"
    "The Visitor, 86 out of 100, it stays: Now I know what comes back, and each line "
    "gets checked before it goes live. That's enough to try three free."
)


# (step text, pause after printing it) -- ten seconds at the door, twice.
STEPS = (
    ("Hanging the sign: The Describing Desk...", 0.35),
    ("The Visitor reads for ten seconds...", 0.45),
    ("Fixing the page and inviting it back...", 0.55),
)


def _quiet_requested(cli_quiet: bool) -> bool:
    """--quiet wins; otherwise honour MAKEFUN_QUIET=1/true/yes."""
    if cli_quiet:
        return True
    return os.environ.get("MAKEFUN_QUIET", "").strip().lower() in {"1", "true", "yes"}


def validate_entry() -> int:
    """Check VISIT against the gate; return its character count.

    Fails fast (before any file is written) if the recorded visit is
    empty, over the limit, padded, or missing the Visitor's "it stays"
    verdict -- a truncated paste must never reach entry.txt.
    """
    problems = []
    if not 1 <= len(VISIT) <= MAX_CHARS:
        problems.append(f"{len(VISIT)} characters, gate is 1-{MAX_CHARS}")
    if VISIT != VISIT.strip():
        problems.append("leading/trailing whitespace")
    if "86 out of 100, it stays" not in VISIT:
        problems.append("'it stays' verdict missing -- visit may be truncated")
    if problems:
        print(f"error: invalid entry: {'; '.join(problems)}", file=sys.stderr)
        raise SystemExit(1)
    return len(VISIT)


def write_entry() -> Path:
    """Write VISIT verbatim to entry.txt; exit cleanly on I/O errors."""
    validate_entry()
    # An empty MAKEFUN_OUTPUT_DIR means "unset", not the current directory.
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
        target = output_dir / "entry.txt"
        target.write_text(VISIT, encoding="utf-8")
        if target.read_text(encoding="utf-8") != VISIT:
            print(f"error: {target} does not match the visit verbatim", file=sys.stderr)
            raise SystemExit(1)
    except OSError as exc:
        print(f"error: cannot write entry.txt under {output_dir}: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
    return target


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Print the whole visit and write it to entry.txt.",
        epilog="Set MAKEFUN_OUTPUT_DIR to choose where entry.txt goes (default /output); "
        "MAKEFUN_QUIET=1 also skips the animation.",
    )
    parser.add_argument("--quiet", action="store_true", help="skip the animation, print only the visit")
    parser.add_argument("--check", action="store_true", help="validate the visit and report its length; write nothing")
    args = parser.parse_args(argv)

    if args.check:
        print(f"ok: {validate_entry()}/{MAX_CHARS} characters")
        return

    if not _quiet_requested(args.quiet):
        for step, pause in STEPS:
            print(f"[...] {step}", flush=True)
            time.sleep(pause)
        print("[...] Verdict: it stays, 86 out of 100.", flush=True)
        print()
    print(VISIT)
    write_entry()


if __name__ == "__main__":
    main()
