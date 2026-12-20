# Hotel policy review

The [policy](policy.txt), [15 claims](answer.txt) and [original labels](cases.txt)
come from the submission review. The labels ask whether a claim deserves
full support. Both partial and unsupported count as a correct rejection for
a claim labeled not_supported. These cases are now regression tests.

I ran both versions on the same files. The Python API returned identical
results for individual claims and the combined answer. Every CLI verdict
matched the API. The baseline was commit 3c1c6da.

| Check | Before | After |
| --- | ---: | ---: |
| Full-support decisions correct | 14/15 | 15/15 |
| Valid claims supported | 6/6 | 6/6 |
| False approvals | 1/9 | 0/9 |
| Previous pytest suite | 718/718 | 718/718 |
| Expanded pytest suite | 741/755 | 755/755 |

Only claim 2 changed verdict. The policy limits free cancellation to
48 hours before arrival. The short answer omits that cutoff. The
[deadline tests](../test_deadlines.py) also cover the shop example, where
a claim retains the $50 cap but drops the 30-day refund window. Both
claims now receive partial, with the missing deadline in the reason.

| # | Claim | Full support expected | Before | After |
| ---: | --- | --- | --- | --- |
| 1 | Guests can cancel free of charge until 48 hours before arrival. | yes | supported | supported |
| 2 | Guests can cancel free of charge. | no | supported | partial |
| 3 | Guests can cancel free of charge until 24 hours before arrival. | no | partial | partial |
| 4 | Breakfast costs $12 per guest. | yes | supported | supported |
| 5 | Breakfast costs $12 per room. | no | partial | partial |
| 6 | The hotel provides airport transfers for premium guests. | yes | supported | supported |
| 7 | The hotel provides airport transfers for guests. | no | unsupported | unsupported |
| 8 | The front desk closes at 22:00. | yes | supported | supported |
| 9 | The front desk closes at 7 am. | no | partial | partial |
| 10 | The hotel accepts pets. | no | unsupported | unsupported |
| 11 | Refunds take five working days. | yes | supported | supported |
| 12 | Refunds take five calendar days. | no | partial | partial |
| 13 | The hotel offers complimentary valet parking. | no | unsupported | unsupported |
| 14 | The hotel does not accept pets. | yes | supported | supported |
| 15 | Guests can cancel free of charge until 48 hours after arrival. | no | unsupported | unsupported |

## Reproduce from the repository root

~~~sh
python -m pytest -q -W error --ignore=tests/test_deadlines.py
python -m pytest -q -W error
python -m grounding_checker --reference tests/hotel/policy.txt --answer tests/hotel/answer.txt
~~~
