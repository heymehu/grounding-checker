# Shipping fees, refund vocabulary and written durations

The policy says "We do not refund shipping fees." The broad claim "We do
not refund fees." is unsupported because the sentence says nothing about
other types of fees. The old checker approved it on a two-word match.

## How the comparison ran

The baseline was commit 8f2a65e. I saved a copy of the first fix before
writing the kennel, climbing and market policies. I labeled all 54 claims
before running either version. The first fix passed 54/54. A separate
probe found that the reversed wording "fees for shipping" still allowed
a blanket rule. I extended the modifier check and saved a second copy
before writing and labeling the planetarium policy. The revised checker
passed that policy on its first run. The first fix alone scored 16/18
on that policy and falsely supported two fee claims.

I compared batch and individual Python results and checked every CLI verdict.
The same input files went to each version. False support means a supported
verdict for a claim labeled partial or unsupported. Each row counts a claim
in one policy, even if other policies use similar wording. These are targeted,
handwritten challenges. They do not estimate performance in production.

| Policy | Correct before | Correct after | False support before | False support after |
| --- | ---: | ---: | ---: | ---: |
| [Kennel](kennel/policy.txt) | 12/18 | 18/18 | 3/11 | 0/11 |
| [Climbing](climbing/policy.txt) | 11/18 | 18/18 | 4/10 | 0/10 |
| [Market](market/policy.txt) | 11/18 | 18/18 | 5/10 | 0/10 |
| [Planetarium](planetarium/policy.txt) | 12/18 | 18/18 | 5/10 | 0/10 |
| **Four fresh policies** | **46/72** | **72/72** | **17/41** | **0/41** |

The original examples are separate from those totals. The 343 existing tests
passed on both versions. With the same 103 new tests added to both versions,
the baseline passed 402/446 and the final checker passed 446/446. The 103
additions comprise 31 targeted tests and the 72 new policy cases.

Run from the project root with Python 3.10 or newer.

~~~sh
python -m pytest -q --ignore=tests/test_scope.py
python -m pytest -q -W error
python -m grounding_checker --reference tests/scope_audit/planetarium/policy.txt --answer tests/scope_audit/planetarium/answer.txt
~~~

The separate audit archive labels the baseline files as base, the first
fix as frozen, and the shipped version as final. JSON files include the
expected verdict, observed verdict, evidence, claim and reason.


## Original examples

[Policy](documented/policy.txt) and [expected labels](documented/cases.txt)

| Claim | Expected | Before | After | Final reason |
| --- | --- | --- | --- | --- |
| We do not refund fees. | unsupported | supported | unsupported | The claim drops the restriction 'shipping'. |
| Reimbursements go back to the original payment method. | supported | partial | supported | 6/6 content words match. |
| You can request a refund within thirty days of delivery. | supported | partial | supported | 3/3 content words match. |

## Kennel

[Policy](kennel/policy.txt) and [expected labels](kennel/cases.txt)

| Claim | Expected | Before | After | Final reason |
| --- | --- | --- | --- | --- |
| We do not refund grooming fees. | supported | supported | supported | 3/3 content words match. |
| We do not refund fees. | unsupported | supported | unsupported | The claim drops the restriction 'grooming'. |
| Fees are not refundable. | unsupported | partial | unsupported | The claim drops the restriction 'grooming'. |
| We refund grooming fees. | unsupported | unsupported | unsupported | Negation differs for the matched terms. |
| We accept sealed food containers. | supported | supported | supported | 4/4 content words match. |
| We accept food containers. | unsupported | supported | unsupported | The claim drops the restriction 'sealed'. |
| We accept containers. | unsupported | supported | unsupported | The claim drops the restriction 'sealed food'. |
| Dogs may enter the playroom with staff approval. | supported | supported | supported | 5/5 content words match. |
| Dogs may enter the playroom. | unsupported | unsupported | unsupported | The claim drops or changes the 'with' requirement. |
| Reimbursements go back to the original debit card. | supported | partial | supported | 6/6 content words match. |
| Reimbursements go back to the original credit card. | partial | partial | partial | Evidence lacks credit. |
| The kennel closes at 9 pm. | supported | supported | supported | 2/2 content words match. |
| The kennel closes at 6 am. | partial | partial | partial | The policy says 'the kennel closes at 9 pm'. The claim gives 06:00. |
| We review applications within fourteen business days. | supported | partial | supported | 2/2 content words match. |
| We review applications within fourteen days. | partial | partial | partial | Evidence lacks 2 weeks. |
| We review applications within forty business days. | partial | partial | partial | Evidence lacks 40 business days. |
| An overnight stay costs $65. | supported | supported | supported | 3/3 content words match. |
| An overnight stay costs $56. | partial | partial | partial | Evidence lacks $56. |

## Climbing

[Policy](climbing/policy.txt) and [expected labels](climbing/cases.txt)

| Claim | Expected | Before | After | Final reason |
| --- | --- | --- | --- | --- |
| Certified instructors may borrow rescue ropes. | supported | supported | supported | 5/5 content words match. |
| Instructors may borrow rescue ropes. | unsupported | supported | unsupported | The claim drops the restriction 'certified'. |
| Certified instructors may borrow ropes. | unsupported | supported | unsupported | The claim drops the restriction 'rescue'. |
| We replace damaged helmets. | supported | supported | supported | 3/3 content words match. |
| We replace helmets. | unsupported | supported | unsupported | The claim drops the restriction 'damaged'. |
| We do not accept paper passes. | supported | supported | supported | 3/3 content words match. |
| We do not accept passes. | unsupported | supported | unsupported | The claim drops the restriction 'paper'. |
| Day passes expire after 1 day. | supported | partial | supported | 4/4 content words match. |
| Day passes expire after 12 hours. | partial | partial | partial | Evidence lacks 12 hours. |
| We issue refunds within twenty-one days. | supported | partial | supported | 2/2 content words match. |
| We issue refunds within two weeks. | partial | unsupported | partial | Evidence lacks 2 weeks. |
| The training room opens on 2028-03-04. | supported | supported | supported | 3/3 content words match. |
| The training room opens on 2028-04-03. | partial | partial | partial | Evidence lacks 2028-04-03. |
| Members must show a badge or a photo ID. | supported | supported | supported | 6/6 content words match. |
| Members must show a badge and a photo ID. | unsupported | unsupported | unsupported | The claim switches between a requirement and a choice. |
| The desk lends shoes to visitors. | supported | supported | supported | 4/4 content words match. |
| Visitors lend shoes to the desk. | unsupported | unsupported | unsupported | The policy assigns 'lend' to a different participant. |
| The gym has a sauna. | unsupported | unsupported | unsupported | No shared content words. |

## Market

[Policy](market/policy.txt) and [expected labels](market/cases.txt)

| Claim | Expected | Before | After | Final reason |
| --- | --- | --- | --- | --- |
| We refund electricity deposits. | supported | supported | supported | 3/3 content words match. |
| We refund deposits. | unsupported | supported | unsupported | The claim drops the restriction 'electricity'. |
| We do not refund stall reservation fees. | supported | supported | supported | 4/4 content words match. |
| We do not refund reservation fees. | unsupported | supported | unsupported | The claim drops the restriction 'stall'. |
| We do not refund fees. | unsupported | supported | unsupported | The claim drops the restriction 'stall reservation'. |
| Weekend vendors can reserve corner stalls. | supported | supported | supported | 5/5 content words match. |
| Vendors can reserve corner stalls. | unsupported | supported | unsupported | The claim drops the restriction 'weekend'. |
| Weekend vendors can reserve stalls. | unsupported | supported | unsupported | The claim drops the restriction 'corner'. |
| We review requests within three days. | supported | partial | supported | 2/2 content words match. |
| We review requests within seventy-one hours. | partial | partial | partial | Evidence lacks 71 hours. |
| Reimbursements go back to the vendor account. | supported | partial | supported | 5/5 content words match. |
| Reimbursements go back to the vendor account immediately. | partial | partial | partial | Evidence lacks immediately. |
| The market office opens at 08:00. | supported | supported | supported | 3/3 content words match. |
| The market office opens at 4 pm. | partial | partial | partial | The policy says 'the market office opens at 8 am'. The claim gives 16:00. |
| Vendors pay $10 for chairs. | supported | supported | supported | 3/3 content words match. |
| Vendors pay $25 for chairs. | partial | partial | partial | The policy says 'vendors pay $10 for chairs'. The claim gives $25. |
| The market accepts applications until 12 November 2027. | supported | supported | supported | 4/4 content words match. |
| The market accepts applications from November 12, 2027. | unsupported | unsupported | unsupported | The claim switches a start time and an end time. |

## Planetarium

[Policy](planetarium/policy.txt) and [expected labels](planetarium/cases.txt)

| Claim | Expected | Before | After | Final reason |
| --- | --- | --- | --- | --- |
| We do not refund narration headset fees. | supported | supported | supported | 4/4 content words match. |
| We do not refund fees. | unsupported | supported | unsupported | The claim drops the restriction 'narration headsets'. |
| We do not refund headset fees. | unsupported | supported | unsupported | The claim drops the restriction 'narration'. |
| We accept digital tickets. | supported | supported | supported | 3/3 content words match. |
| We accept tickets. | unsupported | supported | unsupported | The claim drops the restriction 'digital'. |
| School groups can reserve morning shows. | supported | supported | supported | 5/5 content words match. |
| Groups can reserve morning shows. | unsupported | supported | unsupported | The claim drops the restriction 'school'. |
| School groups can reserve shows. | unsupported | supported | unsupported | The claim drops the restriction 'morning'. |
| We send refunds within 2 days. | supported | partial | supported | 2/2 content words match. |
| We send refunds within forty-nine hours. | partial | partial | partial | Evidence lacks 49 hours. |
| The dome closes at 19:00. | supported | supported | supported | 2/2 content words match. |
| The dome closes at 10 am. | partial | partial | partial | The policy says 'the dome closes at 7 pm'. The claim gives 10:00. |
| Visitors may enter the control room with staff permission. | supported | supported | supported | 6/6 content words match. |
| Visitors may enter the control room. | unsupported | unsupported | unsupported | The claim drops or changes the 'with' requirement. |
| The winter program starts on 2028-12-09. | supported | supported | supported | 3/3 content words match. |
| The winter program starts on December 9, 2029. | partial | partial | partial | Evidence lacks 2029-12-09. |
| Star charts cost $3. | supported | supported | supported | 3/3 content words match. |
| Star charts cost $6. | partial | partial | partial | The policy says 'star charts cost $3'. The claim gives $6. |
