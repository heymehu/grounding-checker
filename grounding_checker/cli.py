"""Command-line interface for two UTF-8 text files."""

import argparse
from itertools import zip_longest
from pathlib import Path
from textwrap import wrap

from .checker import Result, check


def print_table(results: list[Result]) -> None:
    widths = (28, 11, 28, 23)

    def row(*cells: str) -> None:
        columns = [wrap(cell, width) for cell, width in zip(cells, widths)]
        for line in zip_longest(*columns, fillvalue=""):
            print(" | ".join(value.ljust(w) for value, w in zip(line, widths)).rstrip())

    row("Claim", "Verdict", "Evidence", "Reason")
    divider = "-+-".join("-" * width for width in widths)
    for result in results:
        print(divider)
        row(result.claim, result.verdict, result.evidence or "(none)", result.reason)
    if not results:
        print("No claims found.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Check answer claims against a policy.")
    parser.add_argument("--reference", type=Path, required=True, help="policy file")
    parser.add_argument("--answer", type=Path, required=True, help="answer file")
    parser.add_argument(
        "--check-omissions",
        action="store_true",
        help="treat each policy sentence as required and flag gaps",
    )
    args = parser.parse_args()
    try:
        reference = args.reference.read_text(encoding="utf-8-sig")
        answer = args.answer.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as error:
        parser.error(str(error))
    print_table(check(reference, answer))
    if args.check_omissions:
        # Reverse the comparison to check coverage of the policy.
        gaps = [r.claim for r in check(answer, reference) if r.verdict != "supported"]
        print(f"\nMissing or incomplete policy sentences ({len(gaps)})")
        for sentence in gaps:
            print(f"- {sentence}")
