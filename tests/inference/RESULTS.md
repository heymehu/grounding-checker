# Pronouns, written numbers and monthly costs

The baseline is commit 2192b74. I froze the first fix before creating the first
four policies. I wrote the expected verdicts before running each policy. The
first fix scored 71/72, with zero false approvals. For the cycling plan it
picked the $150 annual rate as evidence for a valid $16 monthly claim.
The word "per" influenced the ranking more than the word "monthly".

I changed the ranking to prefer the same item and period, then froze that
version before creating the kitchen policy. It passed all 18 kitchen claims
on its first run. The earlier version scored 16/18 on the same kitchen inputs.
Five further tests extended local pronoun handling to noon, midnight, "its"
and "their". The final verification reran all 90 claims, including the cycling
case. The three original examples are separate from that total.

| Policy | Correct before | Correct after | False approvals before | False approvals after |
| --- | ---: | ---: | ---: | ---: |
| [Pottery](pottery/policy.txt) | 10/18 | 18/18 | 1/11 | 0/11 |
| [Aquarium](aquarium/policy.txt) | 13/18 | 18/18 | 0/10 | 0/10 |
| [Archives](archives/policy.txt) | 9/18 | 18/18 | 0/10 | 0/10 |
| [Cycling](cycling/policy.txt) | 12/18 | 18/18 | 0/10 | 0/10 |
| [Kitchen](kitchen/policy.txt) | 8/18 | 18/18 | 0/9 | 0/9 |
| **Five new policies** | **52/90** | **90/90** | **1/50** | **0/50** |

The baseline supported 10 of 40 valid claims. The final checker supported all
40. A false approval means a supported verdict where the label is partial
or unsupported. The baseline approved "A tool cabinet costs $14." The
pottery policy says $14 per month. The final checker flags the missing period.

For each policy I compared individual and batch API results and matched the
CLI verdicts in order. Both versions passed the previous 560 tests separately.
Adding 68 focused tests and 90 policy claims produced 634/718 before and
718/718 after. The hand-labeled examples target the specific changes and
cannot predict general accuracy.

~~~sh
python -m pytest -q --ignore=tests/test_inference.py
python -m pytest -q -W error
python -m grounding_checker --reference tests/inference/documented/policy.txt --answer tests/inference/documented/answer.txt
~~~

In the audit ZIP, base is the baseline, frozen is the first fix, revised is
the first kitchen run after the billing change, and final is the release.
Each JSON file contains expected and actual verdicts, evidence and reasons.


## Three original examples

[Policy](documented/policy.txt) and [expected labels](documented/cases.txt)

| Claim | Expected | Before | After | Final evidence |
| --- | --- | --- | --- | --- |
| The store closes at 6 pm. | supported | partial | supported | The store opens at 9 am. It closes at 6 pm. |
| Passes expire after one hundred and twenty days. | supported | partial | supported | Passes expire after 120 days. |
| A locker costs $120 for twelve months. | supported | partial | supported | A locker costs $10 per month. |

## Pottery

[Policy](pottery/policy.txt) and [expected labels](pottery/cases.txt)

| Claim | Expected | Before | After | Final evidence |
| --- | --- | --- | --- | --- |
| The pottery workshop closes at 19:00. | supported | partial | supported | The pottery workshop opens at 8 am. It closes at 7 pm. |
| The pottery workshop closes at 8 am. | partial | partial | partial | The pottery workshop opens at 8 am. It closes at 7 pm. |
| The workshop closes at 7 pm. | unsupported | partial | unsupported | The pottery workshop opens at 8 am. It closes at 7 pm. |
| A clay shelf costs $102 for twelve months. | supported | partial | supported | A clay shelf costs $8.50 per month. |
| A clay shelf costs $25.50 for 3 months. | supported | partial | supported | A clay shelf costs $8.50 per month. |
| A clay shelf costs $25.05 for three months. | partial | partial | partial | A clay shelf costs $8.50 per month. |
| A clay shelf costs $8.50 per year. | partial | partial | partial | A clay shelf costs $8.50 per month. |
| A tool cabinet costs $168 for one year. | supported | partial | supported | A tool cabinet costs $14 per month. |
| A tool cabinet costs $102 for 12 months. | partial | partial | partial | A tool cabinet costs $14 per month. |
| A tool cabinet costs $14. | partial | supported | partial | A tool cabinet costs $14 per month. |
| Firing credits expire after one hundred and eighty calendar days. | supported | partial | supported | Firing credits expire after 180 days. |
| Firing credits expire after one hundred and eighty working days. | partial | partial | partial | Firing credits expire after 180 days. |
| Firing credits expire after eighty days. | partial | partial | partial | Firing credits expire after 180 days. |
| The kiln holds one hundred twenty-five tiles. | supported | partial | supported | The kiln holds 125 tiles. |
| The kiln holds one hundred fifty-two tiles. | partial | partial | partial | The kiln holds 125 tiles. |
| Visitors may enter the glazing room with instructor approval. | supported | supported | supported | Visitors may enter the glazing room with instructor approval. |
| Visitors may enter the glazing room. | unsupported | unsupported | unsupported | Visitors may enter the glazing room with instructor approval. |
| We accept clay bags. | unsupported | unsupported | unsupported | We accept sealed clay bags. |

## Aquarium

[Policy](aquarium/policy.txt) and [expected labels](aquarium/cases.txt)

| Claim | Expected | Before | After | Final evidence |
| --- | --- | --- | --- | --- |
| The reef gallery closes at 16:00. | supported | partial | supported | The reef gallery opens at 10 am. It closes at 4 pm. |
| The tide pool closes at 5 pm. | supported | partial | supported | The tide pool opens at 11 am. It closes at 5 pm. |
| The reef gallery closes at 5 pm. | partial | partial | partial | The reef gallery opens at 10 am. It closes at 4 pm. |
| The tide pool closes at 4 pm. | partial | partial | partial | The tide pool opens at 11 am. It closes at 5 pm. |
| Visitor badges expire after 105 days. | supported | partial | supported | Visitor badges cost $12. They expire after one hundred and five days. |
| Visitor badges expire after 15 weeks. | supported | partial | supported | Visitor badges cost $12. They expire after one hundred and five days. |
| Visitor badges expire after 5 days. | partial | partial | partial | Visitor badges cost $12. They expire after one hundred and five days. |
| Visitor badges expire after 105 business days. | partial | partial | partial | Visitor badges cost $12. They expire after one hundred and five days. |
| An aquarium membership costs $19 per month. | supported | supported | supported | An aquarium membership costs $19 per month. |
| An aquarium membership costs $228 for 12 months. | partial | partial | partial | An aquarium membership costs $19 per month. |
| An aquarium membership costs $19 per year. | partial | partial | partial | An aquarium membership costs $19 per month. |
| Staff review group requests within four business days. | supported | supported | supported | Staff review group requests within 4 working days. |
| Staff review group requests within four calendar days. | partial | partial | partial | Staff review group requests within 4 working days. |
| Each tour accepts one hundred and ten visitors. | supported | partial | supported | Each tour accepts 110 visitors. |
| Each tour accepts one hundred visitors. | partial | partial | partial | Each tour accepts 110 visitors. |
| The summer exhibit starts on 2029-06-12. | supported | supported | supported | The summer exhibit starts on June 12, 2029. |
| The summer exhibit starts on December 6, 2029. | partial | partial | partial | The summer exhibit starts on June 12, 2029. |
| The restaurant offers vegan pizza. | unsupported | unsupported | unsupported | (none) |

## Archives

[Policy](archives/policy.txt) and [expected labels](archives/cases.txt)

| Claim | Expected | Before | After | Final evidence |
| --- | --- | --- | --- | --- |
| The reading room does not open on Sunday. | supported | unsupported | supported | The reading room opens on Monday. It does not open on Sunday. |
| The reading room opens on Sunday. | unsupported | partial | unsupported | The reading room opens on Monday. It does not open on Sunday. |
| The reading room opens on Monday. | supported | supported | supported | The reading room opens on Monday. |
| Archive cards expire after three hundred and sixty-five days. | supported | unsupported | supported | Archive cards cost $4. They expire after 365 days. |
| Archive cards expire after three hundred fifty-six days. | partial | unsupported | partial | Archive cards cost $4. They expire after 365 days. |
| Archive cards expire after sixty-five days. | partial | partial | partial | Archive cards cost $4. They expire after 365 days. |
| A digitization plan costs $153 for a year. | supported | partial | supported | A digitization plan costs $12.75 a month. |
| A digitization plan costs $306 for two years. | supported | partial | supported | A digitization plan costs $12.75 a month. |
| A digitization plan costs $150 for twelve months. | partial | partial | partial | A digitization plan costs $12.75 a month. |
| A digitization plan costs $12.75 for six months. | partial | partial | partial | A digitization plan costs $12.75 a month. |
| The archive accepts 1,250 pages. | supported | unsupported | supported | The archive accepts one thousand two hundred and fifty pages. |
| The archive accepts 250 pages. | partial | unsupported | partial | The archive accepts one thousand two hundred and fifty pages. |
| The archive accepts one thousand five hundred and twenty pages. | partial | partial | partial | The archive accepts one thousand two hundred and fifty pages. |
| Couriers deliver scans within two working days. | supported | supported | supported | Couriers deliver scans within 2 business days. |
| Couriers deliver scans within two days. | partial | partial | partial | Couriers deliver scans within 2 business days. |
| We do not accept manuscripts. | unsupported | unsupported | unsupported | We do not accept damaged manuscripts. |
| The catalog upgrade costs two hundred and forty dollars. | supported | partial | supported | The catalog upgrade costs $240. |
| The catalog upgrade costs two hundred and fourteen dollars. | partial | partial | partial | The catalog upgrade costs $240. |

## Cycling

[Policy](cycling/policy.txt) and [expected labels](cycling/cases.txt)

| Claim | Expected | Before | After | Final evidence |
| --- | --- | --- | --- | --- |
| The cycle depot closes at 22:00. | supported | partial | supported | The cycle depot opens at 6 am. It closes at 10 pm. |
| The cycle depot closes at 6 am. | partial | partial | partial | The cycle depot opens at 6 am. It closes at 10 pm. |
| Bike permits expire after 210 days. | supported | partial | supported | Bike permits cost $25. They expire after two hundred and ten days. |
| Bike permits expire after thirty weeks. | supported | partial | supported | Bike permits cost $25. They expire after two hundred and ten days. |
| Bike permits expire after ten days. | partial | partial | partial | Bike permits cost $25. They expire after two hundred and ten days. |
| Bike permits expire after two hundred and ten working days. | partial | partial | partial | Bike permits cost $25. They expire after two hundred and ten days. |
| The commuter plan costs $16 per month. | supported | partial | supported | The commuter plan costs $16 monthly. |
| The commuter plan costs $150 per year. | supported | supported | supported | The commuter plan costs $150 per year. |
| The commuter plan costs $192 for twelve months. | partial | partial | partial | The commuter plan costs $150 per year. |
| The commuter plan costs $192 per year. | partial | partial | partial | The commuter plan costs $150 per year. |
| The commuter plan costs $16 per year. | partial | partial | partial | The commuter plan costs $150 per year. |
| The repair stand accepts 120 bikes per week. | supported | unsupported | supported | The repair stand accepts one hundred and twenty bikes per week. |
| The repair stand accepts 20 bikes per week. | partial | unsupported | partial | The repair stand accepts one hundred and twenty bikes per week. |
| We do not refund fees. | unsupported | unsupported | unsupported | We do not refund late fees. |
| Members can borrow helmets. | unsupported | unsupported | unsupported | Members can borrow helmets with staff approval. |
| Members can borrow helmets with staff approval. | supported | supported | supported | Members can borrow helmets with staff approval. |
| The distance challenge starts on 2030-04-05. | supported | supported | supported | The distance challenge starts on April 5, 2030. |
| The distance challenge starts on May 4, 2030. | partial | partial | partial | The distance challenge starts on April 5, 2030. |

## Kitchen

[Policy](kitchen/policy.txt) and [expected labels](kitchen/cases.txt)

| Claim | Expected | Before | After | Final evidence |
| --- | --- | --- | --- | --- |
| The teaching kitchen closes at 20:00. | supported | partial | supported | The teaching kitchen opens at 7 am. It closes at 8 pm. |
| The teaching kitchen closes at 7 am. | partial | partial | partial | The teaching kitchen opens at 7 am. It closes at 8 pm. |
| Kitchen licenses expire after three hundred days. | supported | unsupported | supported | Kitchen licenses cost $50. They expire after 300 days. |
| Kitchen licenses expire after three hundred business days. | partial | unsupported | partial | Kitchen licenses cost $50. They expire after 300 days. |
| The baker plan costs $25 per month. | supported | partial | supported | The baker plan costs $25 a month. |
| The baker plan costs $270 for twelve months. | supported | partial | supported | The baker plan costs $270 annually. |
| The baker plan costs two hundred and seventy dollars per year. | supported | unsupported | supported | The baker plan costs $270 annually. |
| The baker plan costs $300 for twelve months. | partial | partial | partial | The baker plan costs $270 annually. |
| The baker plan costs $25 annually. | partial | partial | partial | The baker plan costs $270 annually. |
| The baker plan costs $270 monthly. | partial | partial | partial | The baker plan costs $25 a month. |
| A freezer drawer costs $75 for a year. | supported | partial | supported | A freezer drawer costs $6.25 per month. |
| A freezer drawer costs $37.50 for six months. | supported | partial | supported | A freezer drawer costs $6.25 per month. |
| A freezer drawer costs $37.05 for 6 months. | partial | partial | partial | A freezer drawer costs $6.25 per month. |
| The pantry accepts 1,400 cans. | supported | unsupported | supported | The pantry accepts one thousand four hundred cans. |
| The pantry accepts 400 cans. | partial | unsupported | partial | The pantry accepts one thousand four hundred cans. |
| Trainees may use the mixer. | unsupported | unsupported | unsupported | Trainees may use the mixer with supervisor approval. |
| The booking desk replies within 3 business days. | supported | supported | supported | The booking desk replies within three working days. |
| The booking desk replies within 3 calendar days. | partial | partial | partial | The booking desk replies within three working days. |
