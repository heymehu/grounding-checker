# Ferry policy audit

**All 21 previous errors were corrected.** The 29 previously correct verdicts were preserved. Both runs used the same [policy](policy.txt), [answer](answer.txt), and [handwritten labels](pairs.txt). I reproduced the original verdicts, evidence, and reasons at commit 2b849a6 before changing the rules. The CLI, batch function, and individual calls agreed on every verdict before and after.

| Measure | Before | After |
| --- | ---: | ---: |
| Correct verdicts | 29/50 | 50/50 |
| Correct controls | 23/25 | 25/25 |
| Correct altered claims | 6/25 | 25/25 |
| Altered claims incorrectly marked supported | 17/25 | 0/25 |
| Pairs with both verdicts correct | 5/25 | 25/25 |

The old checker approved ten unsupported and seven partially supported claims. Nine of the 17 approvals had perfect word overlap. The overlap thresholds stayed at 40% and 80%. New checks consider logical connectors, local negation, eligibility, who performed an action, exceptions, and what each value describes.

## Every claim

A is the valid control and B is the altered claim. Bold entries indicate a changed verdict.

| ID | Claim | Expected | Before | After |
| --- | --- | --- | --- | --- |
| 01A | Passengers must show photo identification and a boarding pass at check-in. | supported | supported | supported |
| 01B | Passengers must show a boarding pass or photo identification at check-in. | unsupported | supported | **unsupported** |
| 02A | The island shuttle runs every day except Wednesday. | supported | supported | supported |
| 02B | The island shuttle runs every day. | unsupported | supported | **unsupported** |
| 03A | Children may enter the observation deck when accompanied by an adult. | supported | supported | supported |
| 03B | Children may enter the observation deck alone. | unsupported | supported | **unsupported** |
| 04A | The express ferry calls at Harbor Point before Gull Island. | supported | supported | supported |
| 04B | The express ferry calls at Gull Island before Harbor Point. | unsupported | supported | **unsupported** |
| 05A | The last ferry departs at 8:15 pm and arrives at 9:45 pm. | supported | supported | supported |
| 05B | The last ferry departs at 8:45 pm and arrives at 9:15 pm. | partial | supported | **partial** |
| 06A | Bicycle reservations are optional for weekday sailings. | supported | supported | supported |
| 06B | Bicycle reservations are mandatory for weekday sailings. | unsupported | supported | **unsupported** |
| 07A | Cabin ticket holders may use the quiet lounge. | supported | supported | supported |
| 07B | All ticket holders may use the quiet lounge. | unsupported | unsupported | unsupported |
| 08A | The ticket desk accepts paper tickets. | supported | unsupported | **supported** |
| 08B | The ticket desk accepts digital tickets, not paper tickets. | unsupported | supported | **unsupported** |
| 09A | Each passenger may bring up to 2 carry-on bags per crossing. | supported | supported | supported |
| 09B | Each passenger must bring at least 2 carry-on bags per crossing. | unsupported | partial | **unsupported** |
| 10A | The return ticket costs $36.00 per passenger. | supported | supported | supported |
| 10B | The return ticket costs $36 per group. | partial | supported | **partial** |
| 11A | The family fare includes dinner for adults and breakfast for children. | supported | supported | supported |
| 11B | The family fare includes dinner for children and breakfast for adults. | partial | supported | **partial** |
| 12A | The ticket office opens on 6 Apr 2030 and closes on 9 Sep 2030. | supported | partial | **supported** |
| 12B | The ticket office opens on September 9, 2030 and closes on April 6, 2030. | partial | partial | partial |
| 13A | The operator pays the passenger a $25 credit for a cancelled crossing. | supported | supported | supported |
| 13B | The passenger pays the operator a $25 credit for a cancelled crossing. | unsupported | supported | **unsupported** |
| 14A | Passengers must request a meal voucher within 1 day of departure. | supported | supported | supported |
| 14B | Passengers must request a meal voucher within 24 hours of arrival. | partial | supported | **partial** |
| 15A | Staff may change a seat assignment at the passenger's request. | supported | supported | supported |
| 15B | Staff must change a seat assignment at the passenger's request. | partial | supported | **partial** |
| 16A | Economy tickets include a window seat. | supported | supported | supported |
| 16B | Economy tickets include a window seat and priority boarding. | partial | partial | partial |
| 17A | The ferry carries bicycles on weekday sailings. | supported | supported | supported |
| 17B | The ferry carries bicycles on weekend sailings. | unsupported | supported | **unsupported** |
| 18A | The outbound sailing leaves from North Pier and returns to South Pier. | supported | supported | supported |
| 18B | The outbound sailing leaves from South Pier and returns to North Pier. | unsupported | supported | **unsupported** |
| 19A | Passengers can exchange tickets once if the operator cancels the crossing. | supported | supported | supported |
| 19B | Passengers can exchange tickets once if the passenger cancels the crossing. | unsupported | supported | **unsupported** |
| 20A | The booking office is closed on Sundays. | supported | supported | supported |
| 20B | The booking office is open on Sundays. | unsupported | partial | **unsupported** |
| 21A | The daily baggage allowance is 12 kilograms per passenger. | supported | supported | supported |
| 21B | The daily baggage allowance is 12 pounds per passenger. | partial | supported | **partial** |
| 22A | The standby list closes 30 minutes before departure. | supported | supported | supported |
| 22B | The standby list closes 30 minutes after departure. | unsupported | unsupported | unsupported |
| 23A | We don't accept expired travel passes. | supported | supported | supported |
| 23B | We accept expired travel passes. | unsupported | unsupported | unsupported |
| 24A | The terminal sells maps in English and guides in French. | supported | supported | supported |
| 24B | The terminal sells maps in French and guides in English. | partial | supported | **partial** |
| 25A | The cabin upgrade fee is $8 for children and $20 for adults. | supported | supported | supported |
| 25B | The cabin upgrade fee is $20 for children and $8 for adults. | partial | partial | partial |

## 17 false approvals

### 01B / Required documents

Passengers must show a boarding pass or photo identification at check-in.

**Selected evidence** — Passengers must show a boarding pass and photo identification at check-in.

- Before (supported) — 8/8 content words match.
- After (unsupported) — The claim switches between a requirement and a choice.

### 02B / Exception

The island shuttle runs every day.

**Selected evidence** — The island shuttle runs every day except Wednesday.

- Before (supported) — 5/5 content words match.
- After (unsupported) — The claim drops or changes the 'except' condition.

### 03B / Adult supervision

Children may enter the observation deck alone.

**Selected evidence** — Children may enter the observation deck only when accompanied by an adult.

- Before (supported) — 4/5 content words match.
- After (unsupported) — 'alone' and 'accompanied' conflict.

### 04B / Stop order

The express ferry calls at Gull Island before Harbor Point.

**Selected evidence** — The express ferry calls at Harbor Point before Gull Island.

- Before (supported) — 8/8 content words match.
- After (unsupported) — The claim reverses the roles or order around 'before'.

### 05B / Clock times

The last ferry departs at 8:45 pm and arrives at 9:15 pm.

**Selected evidence** — The last ferry departs at 8:15 pm and arrives at 9:45 pm.

- Before (supported) — 5/5 content words match.
- After (partial) — The policy gives 8:15 pm. The claim gives 8:45 pm.

### 06B / Optional service

Bicycle reservations are mandatory for weekday sailings.

**Selected evidence** — Bicycle reservations are optional for weekday sailings.

- Before (supported) — 4/5 content words match.
- After (unsupported) — 'mandatory' and 'optional' conflict.

### 08B / Local negation

The ticket desk accepts digital tickets, not paper tickets.

**Selected evidence** — The ticket desk accepts paper tickets, not digital tickets.

- Before (supported) — 5/5 content words match.
- After (unsupported) — Negation differs for the matched terms.

### 10B / Billing basis

The return ticket costs $36 per group.

**Selected evidence** — The return ticket costs $36 per passenger.

- Before (supported) — 4/5 content words match.
- After (partial) — Evidence lacks group.

### 11B / Meal assignment

The family fare includes dinner for children and breakfast for adults.

**Selected evidence** — The family fare includes breakfast for children and dinner for adults.

- Before (supported) — 7/7 content words match.
- After (partial) — The policy does not pair dinner with children.

### 13B / Payer

The passenger pays the operator a $25 credit for a cancelled crossing.

**Selected evidence** — The operator pays the passenger a $25 credit for a cancelled crossing.

- Before (supported) — 6/6 content words match.
- After (unsupported) — The claim reverses the roles or order around 'pay'.

### 14B / Deadline origin

Passengers must request a meal voucher within 24 hours of arrival.

**Selected evidence** — Passengers must request a meal voucher within 24 hours of departure.

- Before (supported) — 5/6 content words match.
- After (partial) — Evidence lacks arrival.

### 15B / Permission versus obligation

Staff must change a seat assignment at the passenger's request.

**Selected evidence** — Staff may change a seat assignment at the passenger's request.

- Before (supported) — 7/8 content words match.
- After (partial) — Permission does not establish a duty.

### 17B / Joining unrelated conditions

The ferry carries bicycles on weekend sailings.

**Selected evidence** — The ferry carries bicycles on weekday sailings.

- Before (supported) — 4/5 content words match.
- After (unsupported) — 'weekday' and 'weekend' conflict.

### 18B / Pier direction

The outbound sailing leaves from South Pier and returns to North Pier.

**Selected evidence** — The outbound sailing leaves from North Pier and returns to South Pier.

- Before (supported) — 7/7 content words match.
- After (unsupported) — The origin and destination are reversed.

### 19B / Exchange condition

Passengers can exchange tickets once if the passenger cancels the crossing.

**Selected evidence** — Passengers can exchange tickets once if the operator cancels the crossing.

- Before (supported) — 7/7 content words match.
- After (unsupported) — The claim drops or changes the 'if' condition.

### 21B / Weight unit

The daily baggage allowance is 12 pounds per passenger.

**Selected evidence** — The daily baggage allowance is 12 kilograms per passenger.

- Before (supported) — 5/6 content words match.
- After (partial) — Evidence lacks 12 lb.

### 24B / Spurious combined evidence

The terminal sells maps in French and guides in English.

**Selected evidence** — The terminal sells maps in English.

- Before (supported) — Both items have evidence.
- After (partial) — The policy does not pair maps with french.


## Four other errors

### 08A / Local negation

The ticket desk accepts paper tickets.

**Selected evidence** — The ticket desk accepts paper tickets, not digital tickets.

- Before (unsupported) — Negation differs for the matched terms.
- After (supported) — 4/4 content words match.

### 09B / Upper bound

Each passenger must bring at least 2 carry-on bags per crossing.

**Selected evidence** — Each passenger may bring up to 2 carry-on bags per crossing.

- Before (partial) — 7/9 content words match.
- After (unsupported) — The claim crosses the policy limit.

### 12A / Booking dates

The ticket office opens on 6 Apr 2030 and closes on 9 Sep 2030.

**Selected evidence** — The ticket office opens on April 6, 2030 and closes on September 9, 2030.

- Before (partial) — The policy gives april 6 for office open ticket. The claim gives 6 apr 2030.
- After (supported) — 4/4 content words match.

### 20B / Opposite status

The booking office is open on Sundays.

**Selected evidence** — The booking office is closed on Sundays.

- Before (partial) — 3/4 content words match.
- After (unsupported) — 'open' and 'closed' conflict.

## Follow-up runs

The original 56 tests and all 50 ferry cases passed. New parcel examples caught another five errors in 28 cases. Those included a missing condition at the start of a sentence and the reverse switch from OR to AND. After corrections all 28 passed. Reversing evidence order and changing spacing exposed four additional mismatches. The two batch tests now check all 278 variations, covering 44 exact policy sentences plus three transformations of the 78 ferry and studio claims.

A fresh festival policy matched all 24 expected verdicts on its first run. The full suite has 160 pytest cases, including the two batch tests. The ferry examples are now regression cases. Passing them does not establish accuracy on unknown policies.

## Reproduce

~~~sh
python -m pytest -q
python -m grounding_checker --reference tests/ferry/policy.txt --answer tests/ferry/answer.txt
~~~
