# Paraphrase audit

The baseline is commit ffdf94e. I froze the revised checker before writing
the four new policies. For each policy, I wrote the labels before running
either version. The frozen checker and the shipped code produced identical
results, including evidence and reasons. The three previously documented
examples are separate from the 72 new claims.

| Policy | Correct before | Correct after | False approvals before | False approvals after |
| --- | ---: | ---: | ---: | ---: |
| [Repair](repair/policy.txt) | 12/18 | 18/18 | 0/10 | 0/10 |
| [Orchard](orchard/policy.txt) | 10/18 | 18/18 | 0/10 | 0/10 |
| [Translation](translation/policy.txt) | 10/18 | 18/18 | 1/12 | 0/12 |
| [Marina](marina/policy.txt) | 14/18 | 18/18 | 0/12 | 0/12 |
| **New policies** | **46/72** | **72/72** | **1/44** | **0/44** |

Correct approvals rose from 7/28 to 28/28. A false approval is a supported
verdict where the label is partial or unsupported. The sole baseline false
approval was “Refunds may go to the wallet.” The translation policy specifies
the project wallet. Dropping “project” broadens the destination. Of the 26
corrections, 21 concern valid claims and four distinguish partial from
unsupported. The remaining one removes that false approval.

For each policy I checked that single-claim and batch API results matched,
and that the CLI printed the same verdicts in order. The original 446 tests
passed separately on both versions. With 42 targeted checks and these 72
additional claims, pytest passed 506/560 before and 560/560 after.
These hand-labeled challenges do not establish accuracy on arbitrary policies.

Run the Python commands from the repository root.

~~~sh
python -m pytest -q --ignore=tests/test_paraphrases.py
python -m pytest -q -W error
python -m grounding_checker --reference tests/paraphrases/translation/policy.txt --answer tests/paraphrases/translation/answer.txt
~~~

The raw audit archive contains CLI transcripts and JSON results for base
(the baseline), frozen (the first run), and final (the shipped code).


## Three original examples

[Policy](documented/policy.txt) and [expected labels](documented/cases.txt)

| Claim | Expected | Before | After | Final evidence |
| --- | --- | --- | --- | --- |
| The original payment method receives the refund. | supported | unsupported | supported | Refunds go back to the original payment method. |
| Support replies to emails within two working days. | supported | partial | supported | Support replies to emails within 2 business days. |
| You can request a refund within thirty calendar days of delivery. | supported | partial | supported | Customers can request a refund of up to $50 within 30 days of delivery. |

## Repair

[Policy](repair/policy.txt) and [expected labels](repair/cases.txt)

| Claim | Expected | Before | After | Final evidence |
| --- | --- | --- | --- | --- |
| Technicians review repair requests within three working days. | supported | partial | supported | Technicians review repair requests within 3 business days. |
| Technicians review repair requests within 3 workdays. | supported | partial | supported | Technicians review repair requests within 3 business days. |
| Technicians review repair requests within 3 calendar days. | partial | partial | partial | Technicians review repair requests within 3 business days. |
| Technicians review repair requests within four working days. | partial | partial | partial | Technicians review repair requests within 3 business days. |
| Customers can collect repaired watches within fourteen calendar days of notification. | supported | partial | supported | Customers can collect repaired watches within fourteen days of notification. |
| Customers can collect repaired watches within 2 weeks of notification. | supported | supported | supported | Customers can collect repaired watches within fourteen days of notification. |
| Customers can collect repaired watches within fourteen business days of notification. | partial | partial | partial | Customers can collect repaired watches within fourteen days of notification. |
| The original debit card receives the reimbursement. | supported | unsupported | supported | Refunds go back to the original debit card. |
| Refunds are credited to the original debit card. | supported | partial | supported | Refunds go back to the original debit card. |
| The debit card receives the refund. | unsupported | unsupported | unsupported | Refunds go back to the original debit card. |
| The original credit card receives the refund. | partial | unsupported | partial | Refunds go back to the original debit card. |
| The original debit card does not receive the refund. | unsupported | unsupported | unsupported | Refunds go back to the original debit card. |
| We do not refund fees. | unsupported | unsupported | unsupported | We do not refund inspection fees. |
| The repair desk closes at 18:00. | supported | supported | supported | The repair desk opens at 9 am and closes at 6 pm. |
| The repair desk closes at 9 am. | partial | partial | partial | The repair desk opens at 9 am and closes at 6 pm. |
| Battery service costs $12. | partial | partial | partial | Battery service costs $18 and strap fitting costs $12. |
| We replace cracked straps with customer approval. | supported | supported | supported | We replace cracked straps with customer approval. |
| We replace cracked straps. | unsupported | unsupported | unsupported | We replace cracked straps with customer approval. |

## Orchard

[Policy](orchard/policy.txt) and [expected labels](orchard/cases.txt)

| Claim | Expected | Before | After | Final evidence |
| --- | --- | --- | --- | --- |
| The orchard reviews picking permits within 5 business days. | supported | partial | supported | The orchard reviews picking permits within five working days. |
| The orchard reviews picking permits within five calendar days. | partial | partial | partial | The orchard reviews picking permits within five working days. |
| The orchard reviews picking permits within seven working days. | partial | partial | partial | The orchard reviews picking permits within five working days. |
| Season passes expire after four weeks. | supported | partial | supported | Season passes expire after 28 calendar days. |
| Season passes expire after twenty-eight days. | supported | partial | supported | Season passes expire after 28 calendar days. |
| Season passes expire after twenty-eight workdays. | partial | partial | partial | Season passes expire after 28 calendar days. |
| Refunds go to the family account within two calendar days. | supported | unsupported | supported | The family account receives refunds within 48 hours. |
| Reimbursements are returned to the family account within 48 hours. | supported | unsupported | supported | The family account receives refunds within 48 hours. |
| Refunds go to the family account within two business days. | partial | unsupported | partial | The family account receives refunds within 48 hours. |
| Refunds go to the account within 48 hours. | unsupported | unsupported | unsupported | The family account receives refunds within 48 hours. |
| We issue entry badges within one business day. | supported | partial | supported | We issue entry badges within 1 working day and mail maps within 3 calendar days. |
| We mail maps within seventy-two hours. | supported | partial | supported | We issue entry badges within 1 working day and mail maps within 3 calendar days. |
| We issue entry badges within three calendar days. | partial | partial | partial | We issue entry badges within 1 working day and mail maps within 3 calendar days. |
| We mail maps within one business day. | partial | partial | partial | We issue entry badges within 1 working day and mail maps within 3 calendar days. |
| Children may enter the greenhouse. | unsupported | unsupported | unsupported | Children may enter the greenhouse with staff permission. |
| The pear harvest starts on 2029-09-06. | supported | supported | supported | The pear harvest starts on September 6, 2029. |
| The pear harvest starts on 2029-06-09. | partial | partial | partial | The pear harvest starts on September 6, 2029. |
| We accept baskets. | unsupported | unsupported | unsupported | We accept reusable baskets. |

## Translation

[Policy](translation/policy.txt) and [expected labels](translation/cases.txt)

| Claim | Expected | Before | After | Final evidence |
| --- | --- | --- | --- | --- |
| Editors check transcripts within two business days. | supported | partial | supported | Editors check transcripts within 2 working days. |
| Editors check transcripts within 48 hours. | partial | partial | partial | Editors check transcripts within 2 working days. |
| Editors check transcripts within 2 days. | partial | partial | partial | Editors check transcripts within 2 working days. |
| We deliver certified translations within ten days. | supported | partial | supported | We deliver certified translations within ten calendar days. |
| We deliver certified translations within ten working days. | partial | partial | partial | We deliver certified translations within ten calendar days. |
| We deliver translations within 10 days. | unsupported | unsupported | unsupported | We deliver certified translations within ten calendar days. |
| The project wallet may receive refunds. | supported | unsupported | supported | Refunds may go to the project wallet. |
| The project wallet will receive refunds. | partial | unsupported | partial | Refunds may go to the project wallet. |
| The project wallet receives refunds. | partial | unsupported | partial | Refunds may go to the project wallet. |
| Refunds may go to the wallet. | unsupported | supported | unsupported | Refunds may go to the project wallet. |
| We do not refund fees. | unsupported | unsupported | unsupported | We do not refund notarization fees. |
| We review corrections on working days. | supported | partial | supported | We review corrections on business days. |
| Standard service costs $15. | supported | supported | supported | Rush service costs $35 and standard service costs $15. |
| Rush service costs $15. | partial | partial | partial | Rush service costs $35 and standard service costs $15. |
| Clients can request revisions within seven calendar days after delivery. | supported | partial | supported | Clients can request revisions within 7 days after delivery. |
| Clients can request revisions within seven calendar days before delivery. | unsupported | unsupported | unsupported | Clients can request revisions within 7 days after delivery. |
| Clients send transcripts to editors. | unsupported | unsupported | unsupported | Editors send transcripts to clients. |
| The lobby has a coffee machine. | unsupported | unsupported | unsupported | (none) |

## Marina

[Policy](marina/policy.txt) and [expected labels](marina/cases.txt)

| Claim | Expected | Before | After | Final evidence |
| --- | --- | --- | --- | --- |
| The registered bank account receives refunds if the berth is cancelled. | supported | unsupported | supported | Refunds are sent to the registered bank account if the berth is cancelled. |
| The registered bank account receives refunds. | unsupported | unsupported | unsupported | Refunds are sent to the registered bank account if the berth is cancelled. |
| The bank account receives refunds if the berth is cancelled. | unsupported | unsupported | unsupported | Refunds are sent to the registered bank account if the berth is cancelled. |
| Refunds go to the registered bank account if the berth is renewed. | unsupported | unsupported | unsupported | Refunds are sent to the registered bank account if the berth is cancelled. |
| The marina wallet does not receive refunds. | supported | unsupported | supported | Refunds are not returned to the marina wallet. |
| The marina wallet receives refunds. | unsupported | unsupported | unsupported | Refunds are not returned to the marina wallet. |
| Refunds go to the marina wallet. | unsupported | unsupported | unsupported | Refunds are not returned to the marina wallet. |
| Staff review launch permits within one working day. | supported | partial | supported | Staff review launch permits within one business day. |
| Staff review launch permits within 24 hours. | partial | partial | partial | Staff review launch permits within one business day. |
| Dock passes expire after three weeks. | supported | partial | supported | Dock passes expire after twenty-one calendar days. |
| Dock passes expire after twenty-one working days. | partial | partial | partial | Dock passes expire after twenty-one calendar days. |
| We accept inspection forms. | unsupported | unsupported | unsupported | We accept signed inspection forms. |
| The marina office closes at 17:00. | supported | supported | supported | The marina office opens at 7 am and closes at 5 pm. |
| The marina office opens at 5 pm. | partial | partial | partial | The marina office opens at 7 am and closes at 5 pm. |
| Owners must show a permit and a license. | unsupported | unsupported | unsupported | Owners must show a permit or a license. |
| We refund key deposits. | supported | supported | supported | We refund key deposits but do not refund fuel fees. |
| We refund fuel fees. | unsupported | unsupported | unsupported | We refund key deposits but do not refund fuel fees. |
| We do not refund deposits. | unsupported | unsupported | unsupported | We refund key deposits but do not refund fuel fees. |
