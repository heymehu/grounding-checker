# Structured fact audit

**On first exposure to the four held-out policies, false approvals fell from 15 of 47 to 4 of 47.** Correct verdicts rose from 63 of 94 to 87 of 94. The final radio policy was evaluated only after the shipped implementation was frozen. All 24 radio verdicts matched the prewritten labels.

## How to read the results

I wrote these fictional policies and assigned labels before running them. The claims deliberately stress swapped roles, prices, days, obligations, and omissions. Each policy has equal numbers of supported and altered claims. I counted an approval as false whenever the checker returned supported on a partial or unsupported claim. The denominator is the number of altered claims.

The baseline was commit 6ed907f. Laundry was used for development. I wrote garden and academy after freezing the first refactor. I then fixed five errors and froze a second build before writing the produce policy. That run exposed two more errors. I corrected them before freezing the shipping build and writing the radio policy. No checker changes followed the radio run. First-run columns use the version available before the respective labels were tested. This is a sequence of evaluations, not a single fixed model benchmark.

## Exact verdict matches

| Policy | Baseline | First refactor run | Shipped code |
| --- | ---: | ---: | ---: |
| [Laundry](laundry/policy.txt) (development) | 18/26 | 26/26 | 26/26 |
| [Garden](garden/policy.txt) | 16/22 | 21/22 | 22/22 |
| [Academy](academy/policy.txt) | 16/24 | 20/24 | 24/24 |
| [Produce](produce/policy.txt) | 15/24 | 22/24 | 24/24 |
| [Radio](radio/policy.txt) | 16/24 | 24/24 | 24/24 |
| **Held-out total** | 63/94 | 87/94 | 94/94 |

## False approvals among altered claims

| Policy | Baseline | First refactor run | Shipped code |
| --- | ---: | ---: | ---: |
| [Laundry](laundry/policy.txt) (development) | 5/13 | 0/13 | 0/13 |
| [Garden](garden/policy.txt) | 3/11 | 1/11 | 0/11 |
| [Academy](academy/policy.txt) | 4/12 | 2/12 | 0/12 |
| [Produce](produce/policy.txt) | 4/12 | 1/12 | 0/12 |
| [Radio](radio/policy.txt) | 4/12 | 0/12 | 0/12 |
| **Held-out total** | 15/47 | 4/47 | 0/47 |

## Correct approvals among all approvals (precision)

| Policy | Baseline | First refactor run | Shipped code |
| --- | ---: | ---: | ---: |
| [Laundry](laundry/policy.txt) (development) | 11/16 | 13/13 | 13/13 |
| [Garden](garden/policy.txt) | 9/12 | 11/12 | 11/11 |
| [Academy](academy/policy.txt) | 9/13 | 11/13 | 12/12 |
| [Produce](produce/policy.txt) | 9/13 | 11/12 | 12/12 |
| [Radio](radio/policy.txt) | 9/13 | 12/12 | 12/12 |
| **Held-out total** | 36/51 | 45/49 | 47/47 |

All 218 pre-existing tests passed. The 120 policy examples are now regression cases alongside five new tests of extracted fields, negation, omission detection, ambiguity, and amount mismatches. All 343 passed. Perfect scores on the final replay include cases used during development. See [remaining limitations](../../LIMITATIONS.md) for a separate false approval outside this audit.

## What the first runs missed

- **Garden** — Volunteers water the beds. Expected unsupported, returned supported. 3/3 content words match.
- **Academy** — The placement test is available in French or Spanish. Expected supported, returned partial. The policy does not pair available with french.
- **Academy** — The placement test is available in Italian. Expected unsupported, returned partial. The policy does not pair available with italian.
- **Academy** — Students may change their class once. Expected unsupported, returned supported. 4/4 content words match.
- **Academy** — The student emails the timetable to the registrar. Expected unsupported, returned supported. 4/4 content words match.
- **Produce** — The orchard packs pears on Saturday. Expected supported, returned partial. The policy assigns a different day to ''.
- **Produce** — The delivery team sorts the fruit. Expected unsupported, returned supported. 4/4 content words match.

## All 120 claims

In each run, CLI verdicts matched the Python batch and individual calls. The final reason comes from the checker. Links include the exact input and expected labels.

### Laundry

[Policy](laundry/policy.txt) · [Answer](laundry/answer.txt) · [Labels](laundry/cases.txt)

| Claim | Expected | Baseline | First run | Final | Final reason |
| --- | --- | --- | --- | --- | --- |
| We collect linen on Monday and return linen on Thursday. | supported | supported | supported | supported | 5/5 content words match. |
| We collect linen on Thursday and return linen on Monday. | partial | supported | partial | partial | The day belongs to a different service or item. |
| Members pay $11 for coats. | supported | supported | supported | supported | 3/3 content words match. |
| Members pay $6 for coats. | partial | partial | partial | partial | The policy says 'members pay $11 for coats'. The claim gives $6. |
| The laundry charges $7 per bag for delivery. | supported | supported | supported | supported | 5/5 content words match. |
| The laundry charges $4 per bag for delivery. | partial | partial | partial | partial | The policy says 'the laundry charges $7 per bag for delivery'. The claim gives $4. |
| Customers can ask for their money back within 2 weeks of collection. | supported | partial | supported | supported | 4/4 content words match. |
| Customers can ask for their money back within 3 weeks of collection. | partial | partial | partial | partial | Evidence lacks 3 weeks. |
| The driver hands the receipt to the customer. | supported | supported | supported | supported | 4/4 content words match. |
| The customer hands the receipt to the driver. | unsupported | supported | unsupported | unsupported | The policy assigns 'hand' to a different participant. |
| The customer signs the form. | supported | supported | supported | supported | 3/3 content words match. |
| The driver signs the form. | unsupported | supported | unsupported | unsupported | The policy assigns 'sign' to a different participant. |
| Express cleaning is available with a prepaid voucher. | supported | supported | supported | supported | 5/5 content words match. |
| Express cleaning is available. | unsupported | supported | unsupported | unsupported | The claim drops or changes the 'only with' requirement. |
| Shirts are cleaned in 24 hours. | supported | supported | supported | supported | 2/2 content words match. |
| Shirts are cleaned in 3 days. | partial | partial | partial | partial | The policy says 'shirts are cleaned in 1 day'. The claim gives 3 days. |
| The laundry replaces buttons for free. | supported | unsupported | supported | supported | 4/4 content words match. |
| The laundry replaces buttons for $3. | partial | unsupported | partial | partial | Evidence lacks $3. |
| The counter accepts cash. | supported | supported | supported | supported | 3/3 content words match. |
| The counter accepts checks. | unsupported | unsupported | unsupported | unsupported | Negation differs for the matched terms. |
| The laundry offers pressing and stain removal. | supported | supported | supported | supported | Each fact has evidence. |
| The laundry offers stain removal and embroidery. | partial | partial | partial | partial | Evidence lacks embroidery. |
| If a garment is lost, we issue store credit. | supported | supported | supported | supported | 6/6 content words match. |
| We issue store credit. | unsupported | unsupported | unsupported | unsupported | The claim drops or changes the 'if' requirement. |
| The shop closes at 20:00. | supported | supported | supported | supported | 2/2 content words match. |
| The shop closes at 7 am. | partial | supported | partial | partial | The policy says 'the shop closes at 8 pm'. The claim gives 07:00. |

### Garden

[Policy](garden/policy.txt) · [Answer](garden/answer.txt) · [Labels](garden/cases.txt)

| Claim | Expected | Baseline | First run | Final | Final reason |
| --- | --- | --- | --- | --- | --- |
| Volunteers water the trees. | supported | supported | supported | supported | 3/3 content words match. |
| Volunteers water the beds. | unsupported | supported | supported | unsupported | The policy assigns a different object to 'water'. |
| The garden sells mulch for $3. | supported | supported | supported | supported | 3/3 content words match. |
| The garden sells mulch for $8. | partial | partial | partial | partial | The policy says 'the garden sells mulch for $3'. The claim gives $8. |
| The coordinator gives the key to the caretaker. | supported | supported | supported | supported | 4/4 content words match. |
| The caretaker gives the key to the coordinator. | unsupported | unsupported | unsupported | unsupported | The policy assigns 'give' to a different participant. |
| The seed kiosk closes at 16:15. | supported | partial | supported | supported | 3/3 content words match. |
| The seed kiosk closes at 6:30 am. | partial | supported | partial | partial | The policy says 'the seed kiosk closes at 4:15 pm'. The claim gives 06:30. |
| The garden provides tools for free. | supported | unsupported | supported | supported | 4/4 content words match. |
| The garden provides tools for $5. | partial | unsupported | partial | partial | Evidence lacks $5. |
| Guests may enter the greenhouse with a member. | supported | supported | supported | supported | 4/4 content words match. |
| Guests may enter the greenhouse. | unsupported | supported | unsupported | unsupported | The claim drops or changes the 'only with' requirement. |
| If they attend orientation, residents may reserve a plot. | supported | supported | supported | supported | 6/6 content words match. |
| Residents may reserve a plot. | unsupported | unsupported | unsupported | unsupported | The claim drops or changes the 'if' requirement. |
| The west gate is open on Sunday. | supported | supported | supported | supported | 4/4 content words match. |
| The west gate is open on Saturday. | unsupported | unsupported | unsupported | unsupported | The claim drops or changes the 'except' requirement. |
| The garden collects leaves on Tuesday. | supported | supported | supported | supported | 4/4 content words match. |
| The garden collects leaves on Friday. | partial | partial | partial | partial | The day belongs to a different service or item. |
| Volunteers may use the shed. | supported | supported | supported | supported | 3/3 content words match. |
| Volunteers may use the pump. | unsupported | unsupported | unsupported | unsupported | Negation differs for the matched terms. |
| The garden supplies spades and gloves. | supported | supported | supported | supported | Each fact has evidence. |
| The garden supplies gloves and boots. | partial | partial | partial | partial | Evidence lacks boot. |

### Academy

[Policy](academy/policy.txt) · [Answer](academy/answer.txt) · [Labels](academy/cases.txt)

| Claim | Expected | Baseline | First run | Final | Final reason |
| --- | --- | --- | --- | --- | --- |
| The academy offers a $50 discount for tutors. | supported | supported | supported | supported | 4/4 content words match. |
| The academy offers a $30 discount for tutors. | partial | partial | partial | partial | The policy says 'the academy offers a $50 discount for tutors'. The claim gives $30. |
| Students can ask for their money back within 3 weeks of enrollment. | supported | partial | supported | supported | 4/4 content words match. |
| Students can ask for their money back within 4 weeks of enrollment. | partial | partial | partial | partial | Evidence lacks 4 weeks. |
| The registrar signs the certificate. | supported | supported | supported | supported | 3/3 content words match. |
| The examiner signs the certificate. | unsupported | supported | unsupported | unsupported | The policy assigns 'sign' to a different participant. |
| The school issues invoices on Thursday. | supported | supported | supported | supported | 4/4 content words match. |
| The school issues invoices on Monday. | partial | partial | partial | partial | The day belongs to a different service or item. |
| Private coaching costs $40.00 per hour. | supported | supported | supported | supported | 5/5 content words match. |
| Private coaching costs $40 per lesson. | partial | partial | partial | partial | Evidence lacks lesson. |
| The placement test is available in French or Spanish. | supported | partial | partial | supported | 5/5 content words match. |
| The placement test is available in Italian. | unsupported | partial | partial | unsupported | The requested option is outside the listed choices. |
| The speaking test ends at 11:00. | supported | partial | supported | supported | 3/3 content words match. |
| The speaking test ends at 10 am. | partial | supported | partial | partial | The policy says 'the speaking test ends at 11 am'. The claim gives 10:00. |
| Evening classes require headphones and a workbook. | supported | supported | supported | supported | 5/5 content words match. |
| Evening classes require a workbook or headphones. | unsupported | unsupported | unsupported | unsupported | The claim switches between a requirement and a choice. |
| Students may change their class once with written approval. | supported | supported | supported | supported | 6/6 content words match. |
| Students may change their class once. | unsupported | supported | supported | unsupported | The claim drops or changes the 'with' requirement. |
| The school accepts applications until 12 Jun 2032. | supported | supported | supported | supported | 4/4 content words match. |
| The school accepts applications from 12 Jun 2032. | unsupported | unsupported | unsupported | unsupported | The claim switches a start time and an end time. |
| The registrar emails the timetable to the student. | supported | supported | supported | supported | 4/4 content words match. |
| The student emails the timetable to the registrar. | unsupported | supported | supported | unsupported | The policy assigns 'email' to a different participant. |
| If the tutor is absent, the school may offer a second lesson. | supported | supported | supported | supported | 7/7 content words match. |
| The school will offer a second lesson if the tutor is absent. | partial | partial | partial | partial | Permission does not imply a promise or duty. |

### Produce

[Policy](produce/policy.txt) · [Answer](produce/answer.txt) · [Labels](produce/cases.txt)

| Claim | Expected | Baseline | First run | Final | Final reason |
| --- | --- | --- | --- | --- | --- |
| The orchard packs pears on Saturday. | supported | supported | partial | supported | 4/4 content words match. |
| The orchard packs pears on Wednesday. | partial | partial | partial | partial | The day belongs to a different service or item. |
| The weekly box costs $29 for a large box. | supported | supported | supported | supported | 4/4 content words match. |
| The weekly box costs $18 for a large box. | partial | partial | partial | partial | The policy says 'the weekly box costs $29 for a large box'. The claim gives $18. |
| The grower sends the invoice to the buyer. | supported | supported | supported | supported | 4/4 content words match. |
| The buyer sends the invoice to the grower. | unsupported | unsupported | unsupported | unsupported | The policy assigns 'send' to a different participant. |
| The buyer returns the crate to the grower. | supported | supported | supported | supported | 4/4 content words match. |
| The grower returns the crate to the buyer. | unsupported | supported | unsupported | unsupported | The policy assigns 'return' to a different participant. |
| Subscribers can ask for their money back within 1 week of pickup. | supported | partial | supported | supported | 4/4 content words match. |
| Subscribers can ask for their money back within 1 week of shipping. | partial | unsupported | partial | partial | Evidence lacks shipping. |
| Extra herbs are available with a paid subscription. | supported | supported | supported | supported | 5/5 content words match. |
| Extra herbs are available. | unsupported | supported | unsupported | unsupported | The claim drops or changes the 'only with' requirement. |
| The orchard delivers to homes. | supported | supported | supported | supported | 3/3 content words match. |
| The orchard delivers to offices. | unsupported | unsupported | unsupported | unsupported | Negation differs for the matched terms. |
| The farm stall closes at 15:30. | supported | partial | supported | supported | 3/3 content words match. |
| The farm stall closes at 8:45 am. | partial | supported | partial | partial | The policy says 'the farm stall closes at 3:30 pm'. The claim gives 08:45. |
| The packing team sorts the fruit. | supported | supported | supported | supported | 4/4 content words match. |
| The delivery team sorts the fruit. | unsupported | supported | supported | unsupported | The policy assigns 'sort' to a different participant. |
| Orders of 13 boxes qualify for free delivery. | supported | supported | supported | supported | The quantity meets the stated limit. |
| Orders of 12 boxes qualify for free delivery. | unsupported | unsupported | unsupported | unsupported | The policy excludes the boundary of 12. |
| We replace damaged pears for free. | supported | unsupported | supported | supported | 4/4 content words match. |
| We replace damaged pears for $2. | partial | unsupported | partial | partial | Evidence lacks $2. |
| If they notify the orchard before Friday, customers may skip a delivery. | supported | supported | supported | supported | 8/8 content words match. |
| Customers may skip a delivery if they notify the orchard after Friday. | unsupported | unsupported | unsupported | unsupported | 'before' and 'after' conflict. |

### Radio

[Policy](radio/policy.txt) · [Answer](radio/answer.txt) · [Labels](radio/cases.txt)

| Claim | Expected | Baseline | First run | Final | Final reason |
| --- | --- | --- | --- | --- | --- |
| The presenter reads the news. | supported | supported | supported | supported | 3/3 content words match. |
| The presenter selects the music. | unsupported | supported | unsupported | unsupported | The policy assigns 'select' to a different participant. |
| The station broadcasts interviews on Sunday. | supported | supported | supported | supported | 4/4 content words match. |
| The station broadcasts interviews on Wednesday. | partial | supported | partial | partial | The day belongs to a different service or item. |
| The producer sends the script to the presenter. | supported | supported | supported | supported | 4/4 content words match. |
| The presenter sends the script to the producer. | unsupported | unsupported | unsupported | unsupported | The policy assigns 'send' to a different participant. |
| The station charges $80 for a regional announcement. | supported | supported | supported | supported | 4/4 content words match. |
| The station charges $35 for a regional announcement. | partial | partial | partial | partial | The policy says 'the station charges $80 for a regional announcement'. The claim gives $35. |
| Community groups can ask for their money back within 2 weeks of cancellation. | supported | partial | supported | supported | 5/5 content words match. |
| Community groups can request a refund within 4 weeks of cancellation. | partial | partial | partial | partial | Evidence lacks 4 weeks. |
| The station offers a repeat broadcast with written permission. | supported | supported | supported | supported | 6/6 content words match. |
| The station offers a repeat broadcast. | unsupported | supported | unsupported | unsupported | The claim drops or changes the 'only with' requirement. |
| The station doesn't broadcast political advertisements. | supported | supported | supported | supported | 4/4 content words match. |
| The station broadcasts political advertisements. | unsupported | unsupported | unsupported | unsupported | Negation differs for the matched terms. |
| Listeners may enter the monthly contest once per household. | supported | supported | supported | supported | 7/7 content words match. |
| Listeners may enter the monthly contest once per listener. | partial | partial | partial | partial | The policy does not pair once with listener. |
| The request line closes at 18:00. | supported | partial | supported | supported | 3/3 content words match. |
| The request line closes at 09:00. | partial | supported | partial | partial | The policy says 'the request line closes at 6 pm'. The claim gives 09:00. |
| The station provides transcripts for free. | supported | unsupported | supported | supported | 4/4 content words match. |
| The station provides transcripts for $4. | partial | unsupported | partial | partial | Evidence lacks $4. |
| The station publishes playlists and program notes. | supported | supported | supported | supported | Each fact has evidence. |
| The station publishes playlists and listener addresses. | partial | partial | partial | partial | Evidence lacks addresse, listener. |
| The archive retains recordings for 6 months after broadcast. | supported | supported | supported | supported | 5/5 content words match. |
| The archive retains recordings for 6 months before broadcast. | unsupported | unsupported | unsupported | unsupported | 'before' and 'after' conflict. |
