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
2. Extract numbers, percentages, currency amounts, durations, and dates. Keep each
   fact together so `30 days` cannot match `$30`. Normalize money such as `$50.00` to `$50`.
   Treat `February 10, 2027`, `10 Feb. 2027`, and `2027-02-10` as the same date.
   Compare whole minutes, hours, days, and weeks in equivalent units. Keep business
   days separate.
3. Track negation across simple clauses separated by “but” or a semicolon.
   Remove stopwords and trim a few word endings.
   Count each remaining word once.
4. Pick the policy sentence sharing the most content words. Break ties by matching
   facts, then by fewer content words, then by document order.
5. Divide the number of shared words by the number of distinct content words in
   the claim. Apply the first matching rule below.

| Condition | Verdict |
| --- | --- |
| No shared words or less than 40% overlap | `unsupported` |
| A rule detects a contradiction in negation, roles, timing, eligibility, or a limit | `unsupported` |
| A value belongs to a different item, a change runs backwards, or a fact is missing | `partial` |
| Two matching policy sentences jointly cover a simple list | `supported` |
| A list lacks evidence or the claim adds a flagged qualifier such as “overnight” | `partial` |
| Overlap is at least 40% but below 80% | `partial` |
| At least 80% overlap and all checks pass | `supported` |

The thresholds are named constants in [checker.py](grounding_checker/checker.py).
They are simple heuristics. The overlap fraction measures word coverage.

For lists of charges or durations, the checker splits the sentence at separators such as
“and” or a comma. It pairs each value with nearby words and looks for a unique
best match in the evidence. Reordering a $10 deposit and a $20 cleaning fee
preserves both pairs. Swapping the prices changes the verdict to `partial`.

## Tests and verification

The only test dependency is pytest. If needed, install it with `python -m pip install pytest`.
Run `make test` or use the command directly.

```sh
python -m pytest -q
```

I ran the Python commands on Windows with Python 3.12.10 and pytest 9.1.1.
All 56 tests passed. Make was unavailable on that machine, so I ran both recipes directly.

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

I also reran the CLI and function on a separate policy.
Both matched the expected verdicts on all 10 claims, including swapped fees and
an equivalent date. I checked empty inputs, missing files, multiple claims on
one line, and repeatability. The omission check flagged four sentences for the
mixed answer and zero when the policy was compared with itself.

## Known limitations

The checker normally selects one sentence. It can join two positive sentences for
a simple list when they share at least two words and together match all the content
words, with no numeric facts. It can miss paraphrases, accept an invented detail,
and misread negation. Value matching can miss swaps
when several amounts share one phrase or the labels tie. Dates like `02/10/2027`
are compared literally because month and day order depends on locale.
See [three errors reproduced with the sample policy](LIMITATIONS.md).

## With more time

I would split compound sentences into smaller claims so each part could have its
own evidence. That would let a reviewer see which part of a long sentence needs a correction.
