# Grounding checker

This offline Python checker compares an English answer with a support policy.
It returns a verdict, evidence, and a short reason for each answer sentence.
It breaks simple compound sentences into facts so that a price, condition, or deadline can be checked against the right action.
All examples are fictional and the checker uses only the Python standard library.

## Run it

Clone the repository and run the demo with Python 3.10 or newer.

```sh
git clone https://github.com/heymehu/grounding-checker.git
cd grounding-checker
python -m grounding_checker --reference examples/policy.txt --answer examples/partial.txt
```

With Make installed, `make demo` runs the same command. Both files are UTF-8.
The first claim keeps the 30-day refund window but changes the cap from $50 to
$80. It should be `partial`. The payment method claim should be `supported`.

Add `--check-omissions` to treat every policy fact as required. A flag means the
answer may omit, contradict, or incompletely describe that fact. The report
can flag one missing clause even if the answer covers the rest of the sentence.
It does not change the answer verdicts.

## Python API

```python
from grounding_checker import check, extract_facts, missing_facts

policy = "The shop opens at 7 am and closes at 8 pm."
answer = "The shop opens at 7 am."
for result in check(policy, answer):
    print(result.claim, result.verdict, result.evidence, result.reason)

for fact in extract_facts(policy):
    print(fact.subject, fact.action, fact.values)
print(missing_facts(policy, answer))  # ['the shop closes at 8 pm']
```

The extracted facts share the subject “the shop”. The first has action `open`
and value `07:00`. The second has action `close` and value `20:00`. The
checker preserves the original claim and evidence in each result. With no
shared content words the evidence is empty and the CLI shows `(none)`.

## Decision rules

1. [Extract assertions](grounding_checker/extract.py) from each sentence. Record
   the subject, action, object, negation, permission or obligation, values, and
   conditions. For simple coordinated clauses, carry a shared subject or verb
   into the next clause. Keep choices and shared conditions together. Link
   sentence-initial “it”, “its”, “they” and “their” to a single compatible
   preceding subject when possible. Cite both sentences for a resolved link.
2. Treat “money back” and “reimbursement” as “refund” in this policy domain.
   Compare “refunds go to the original card” with “the original card receives
   refunds” using the same recipient. Preserve negation, conditions and
   qualifiers such as “original”. Treat “may” as a possibility.
   Read English whole numbers including hundreds, thousands and millions
   before splitting on “and”. Treat working days and workdays as business days, and counted
   calendar days as elapsed days. Apply
   stopword removal and light stemming for word matching. [Compare quantities](grounding_checker/facts.py)
   in context. For example, 48 hours equals 2 days, and business days stay distinct.
3. Prefer an explicit price for the same item and billing period. Otherwise
   select evidence by the number of shared content words. Break ties by matching
   actions, quantities, fewer evidence words, and earlier claim terms. Document
   order breaks any remaining tie. Match a fact to an action, participant, and
   item before checking its values. For matching actions, compare the words
   qualifying a subject or object. A rule about “shipping fees” or “fees for
   shipping” cannot by itself establish a rule about all fees.
4. [Check a projected cost](grounding_checker/pricing.py) by multiplying a
   flat monthly rate by a positive whole number of months, using decimal
   arithmetic. Count a year as twelve months. Keep currencies separate.
   A competing price or possible adjustment can make a projection uncertain.
5. [Judge the claim](grounding_checker/checker.py) using the unchanged 40% and
   80% thresholds. Overlap measures the fraction of distinct claim words covered
   by evidence. It is not a probability.

| Verdict | Typical reasons |
| --- | --- |
| `unsupported` | No evidence, below 40% overlap, or a detected contradiction such as a reversed role, missing prerequisite, or different negation. |
| `partial` | Wrong value, unsupported detail, ambiguous evidence, unverified clause, a possibility presented as a promise, or 40% to under 80% overlap. |
| `supported` | Strong coverage and no detected conflicts. Multiple sentences can supply evidence when the individual assertions pass. |

A role or quantity mismatch can prevent full support even at 100% overlap.
The checker also looks for eligibility deadlines on the matched action.
For example, “Guests can cancel free of charge” is `partial` when the policy
requires cancellation at least 48 hours before arrival. The reason cites
the missing cutoff. This check runs even without `--check-omissions`.
If two equally ranked statements with matching terms and quantities disagree
on negation, the result is `partial` and includes both.

## Tests and verification

Pytest is the only development dependency. Install it with `python -m pip install pytest`
if needed. Run `make test` or

```sh
python -m pytest -q
```

I ran the Python commands on Windows with Python 3.12.10 and pytest 9.1.1.
Make was unavailable. All 718 previous tests passed separately. The full
suite passed 755 tests with warnings treated as errors, including 22 new
deadline checks and the 15 [hotel cases](tests/hotel/RESULTS.md). The
hotel review scored full support versus either other verdict. The fix
improved that score from 14/15 to 15/15.

```sh
python -m grounding_checker --reference tests/hotel/policy.txt --answer tests/hotel/answer.txt
```

The [context and pricing audit](tests/inference/RESULTS.md) records the
first run, the missed monthly price, and the subsequent fix. On the first
four policies the frozen version scored 71/72. The revised version scored
18/18 on a fifth policy written after the fix. The final rerun scored 90/90.

```sh
python -m grounding_checker --reference tests/inference/documented/policy.txt --answer tests/inference/documented/answer.txt
```

The [paraphrase audit](tests/paraphrases/RESULTS.md) records the first run
against the frozen checker. Correct verdicts rose from 46/72 to 72/72.
It accepted all 28 valid claims and falsely approved none of 44 altered or
unrelated claims. Run the original three paraphrases with

```sh
python -m grounding_checker --reference examples/policy.txt --answer tests/paraphrases/documented/answer.txt
```

The earlier [scope audit](tests/scope_audit/RESULTS.md) compares 72 other claims
before and after the fixes. False approvals fell from 17 to 0 among 41
altered claims. Correct approvals rose from 24 to 31 among 31 valid claims.
The three original examples are tracked separately in the report.

| Handwritten example | Observed verdicts in order |
| --- | --- |
| [Supported](examples/supported.txt) | supported, supported, supported |
| [Unsupported](examples/unsupported.txt) | unsupported, unsupported |
| [Mixed](examples/partial.txt) | partial, supported |
| [Contradiction](examples/contradiction.txt) | unsupported |
| [Off topic](examples/off_topic.txt) | unsupported |

The [structured fact audit](tests/audit/RESULTS.md) separates first runs from
regression results. On the final untouched radio policy, the baseline approved
4 of 12 altered claims. The final checker approved none and kept all 12 valid
controls. These small challenge sets do not measure general performance.

Reproduce the radio run with

```sh
python -m grounding_checker --reference tests/audit/radio/policy.txt --answer tests/audit/radio/answer.txt
```

I also checked the 10 earlier independent claims, empty inputs, a missing file,
multiple claims on one line, and repeatability. Earlier reports cover the
[studio](tests/studio/RESULTS.md), [ferry](tests/ferry/RESULTS.md), and
[print shop](tests/print/RESULTS.md) cases.

## Known limitations and next step

The rules can miss a paraphrase, overgeneralize a statement, or attach a
condition to the wrong item. See [observed examples](LIMITATIONS.md).
With more time I would link each fee or discount to the product and time
period it covers, then test policies that list several plans together.
