# Grounding checker

This small Python tool checks an AI-written answer against an English support policy.
It labels each answer sentence `supported`, `partial`, or `unsupported` and shows the closest evidence and a short reason.
It runs offline using only the Python standard library.
The examples use a fictional store policy.

## Run the demo

From the repository root, use Python 3.10 or newer.

```sh
python -m grounding_checker --reference examples/policy.txt --answer examples/partial.txt
```

With Make installed, `make demo` runs the same command. Use `make demo PYTHON=python3` if needed.

The first claim keeps the 30-day window but raises the cap from $50 to $80, so it gets
`partial`. The second claim correctly says where the refund goes and gets `supported`.

Add `--check-omissions` to review missing information separately. This treats every
policy sentence as required and runs the comparison in reverse. A flagged sentence
may be absent, incomplete, contradicted, or simply phrased differently. These flags
do not change the answer verdicts.

## Use the function

```python
from grounding_checker import check

results = check("We do not refund shipping fees.", "We refund shipping fees.")
for result in results:
    print(result.claim, result.verdict, result.evidence, result.reason)
```

`check(reference, answer)` accepts two strings and returns a list of `Result` objects
in answer order. The CLI reads UTF-8 files. With no shared content words, the
evidence string is empty and the table shows `(none)`.

## How it decides

1. Split on line breaks or sentence-ending punctuation followed by whitespace.
   Ignore blank parts.
2. Extract numbers, percentages, money, durations, dates, times, and common weights. Keep each
   fact together so `30 days` cannot match `$30`. Normalize money such as `$50.00` to `$50`.
   Treat `February 10, 2027`, `10 Feb. 2027`, and `2027-02-10` as the same date.
   Compare whole minutes, hours, days, and weeks in equivalent units. Keep business
   days separate. Treat `6:15 pm` as `18:15` and `5 kilograms` as `5 kg`. Count
   repeated quantities so a claim cannot reuse one dimension for both sides.
3. Keep a copy of the sentence for checking conditions, logical connectors, and
   the order of events. Track negation across simple clauses separated by “but”,
   a semicolon, a comma before a negative phrase, or “and” between some clauses
   with their own verbs. For word matching, remove
   stopwords, trim a few word endings, and count each remaining word once.
4. Pick the policy sentence sharing the most content words. Break ties by matching
   facts, then by fewer content words, then by coverage of earlier claim terms.
   Document order breaks any remaining tie.
5. Divide the number of shared words by the number of distinct content words in
   the claim. Apply the first matching rule below.

| Condition | Verdict |
| --- | --- |
| No shared words or less than 40% overlap | `unsupported` |
| A rule detects conflicting roles, negation, logical connectors, conditions, or limits | `unsupported` |
| A value belongs to a different item, a change runs backwards, or a fact is missing | `partial` |
| Two matching policy sentences jointly cover a simple list | `supported` |
| An item lacks evidence, a possibility becomes a promise or duty, or the claim adds unexplained content words | `partial` |
| Overlap is at least 40% but below 80% | `partial` |
| At least 80% overlap and all checks pass | `supported` |

The thresholds are named constants in [checker.py](grounding_checker/checker.py).
The overlap fraction measures word coverage. Unmatched content words normally
prevent full support, even at 80% or higher. The common verbs “get” and “receive”
can pass that check. A daily schedule with named weekday exceptions can also
support a specific day outside those exceptions.

For lists of charges or durations, the checker splits the sentence at separators such as
“and” or a comma. It pairs each value with nearby words and looks for a unique
best match in the evidence. Reordering a $10 deposit and a $20 cleaning fee
preserves both pairs. Swapping the prices changes the verdict to `partial`.
For simple count limits the checker compares a specific quantity with the
threshold. A rule for orders over 100 copies covers 101 copies and excludes 100.

## Tests and verification

The only test dependency is pytest. If needed, install it with `python -m pip install pytest`.
Run `make test` or use the command directly.

```sh
python -m pytest -q
```

I ran the Python commands on Windows with Python 3.12.10 and pytest 9.1.1.
All 218 tests passed. Make was unavailable on that machine, so I ran both recipes directly.

| Handwritten answer | Observed verdicts in order |
| --- | --- |
| [Supported](examples/supported.txt) | supported, supported, supported |
| [Unsupported](examples/unsupported.txt) | unsupported, unsupported |
| [Mixed](examples/partial.txt) | partial, supported |
| [Contradiction](examples/contradiction.txt) | unsupported |
| [Off topic](examples/off_topic.txt) | unsupported |

The original suite includes 16 more cases covering money, counts, units, and dates.
The studio suite adds 28 hand-labeled claims, one batch test, and six follow-up
checks. [See the before and after verdicts](tests/studio/RESULTS.md). The labels
were set before the first audit. These cases now serve as regression tests.

Run the 28 claims together with

```sh
python -m grounding_checker --reference tests/studio/policy.txt --answer tests/studio/answer.txt
```

The [ferry audit](tests/ferry/RESULTS.md) adds 25 pairs of valid and altered
claims. The checker matched 29 of 50 labels before the changes and 50 afterward.
False approvals fell from 17 to zero on these inputs. Run the same batch with

```sh
python -m grounding_checker --reference tests/ferry/policy.txt --answer tests/ferry/answer.txt
```

The 54 [follow-up tests](tests/test_variations.py) cover 28 parcel cases, 24
festival claims, and two batch tests for capitalization, whitespace, reference
order, and exact policy statements. The festival cases passed on their first
run. These results describe the tested inputs. They do not measure accuracy on
arbitrary policies.

The [print shop audit](tests/print/RESULTS.md) adds 40 claims and 18 follow-up
tests. It found 12 false approvals and three other label errors in the first
40 claims. After the fixes all 40 matched the original labels. The previous
160 tests also passed separately.

```sh
python -m grounding_checker --reference tests/print/policy.txt --answer tests/print/answer.txt
```

I also reran the CLI and function on a separate policy.
Both matched the expected verdicts on all 10 claims, including swapped fees and
an equivalent date. I checked empty inputs, missing files, multiple claims on
one line, and repeatability. The omission check flagged four sentences for the
mixed answer and zero when the policy was compared with itself.

## Known limitations

The checker normally selects one sentence. It can join two positive sentences for
a simple list when they start with the same two words, contain no numeric facts,
and each part of the claim fits one sentence. It can miss paraphrases, accept an invented detail,
and misread negation. Value matching can miss swaps
when several amounts share one phrase or the labels tie. Dates like `02/10/2027`
are compared literally because month and day order depends on locale.
See [two errors reproduced with the sample policy](LIMITATIONS.md).

## With more time

I would split compound sentences into smaller claims so each part could have its
own evidence. That would let a reviewer see which part of a long sentence needs a correction.
