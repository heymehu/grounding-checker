# Print shop policy audit

The baseline was commit 3cf6b3d. I wrote 20 pairs of claims and their expected verdicts before running the checker. Each pair has a supported control (A) and a changed claim (B). The [policy](policy.txt), [answers](answer.txt), and [labels with explanations](pairs.txt) were identical across runs. The CLI, batch function, and individual calls agreed.

| Measure | Before | After |
| --- | ---: | ---: |
| All correct verdicts | 25/40 | 40/40 |
| Valid controls recognized | 20/20 | 20/20 |
| Altered claims labeled correctly | 5/20 | 20/20 |
| Altered claims incorrectly approved | 12/20 | 0/20 |
| Other label errors | 3 | 0 |
| Existing pytest cases | 160/160 | 160/160 |

All 12 false approvals had 100% content-word overlap. The changes preserve the 40% and 80% thresholds. The checker now compares the order of logical connectors, assignments to specific actors, repeated quantities, strict limits, and whether the answer turns a possibility into a promise.

## All 40 verdicts

Bold entries changed. The 25 previously correct verdicts stayed the same.

| ID | Claim | Expected | Before | After |
| --- | --- | --- | --- | --- |
| 01A | A print order requires a manuscript and either a cover template or a cover file. | supported | supported | supported |
| 01B | A print order requires a manuscript or either a cover file or a cover template. | unsupported | supported | **unsupported** |
| 02A | A print order requires a manuscript and either a cover file or a cover template. | supported | supported | supported |
| 02B | A print order requires either a manuscript or a cover file and a cover template. | unsupported | supported | **unsupported** |
| 03A | The author approves the designer's proof. | supported | supported | supported |
| 03B | The designer approves the author's proof. | unsupported | supported | **unsupported** |
| 04A | The editor reviews the author's notes. | supported | supported | supported |
| 04B | The author reviews the editor's notes. | unsupported | supported | **unsupported** |
| 05A | Customers may receive a replacement for damaged books. | supported | supported | supported |
| 05B | Customers will receive a replacement for damaged books. | partial | supported | **partial** |
| 06A | The print shop accepts corrections until noon on Monday. | supported | supported | supported |
| 06B | The print shop accepts corrections from noon on Monday. | unsupported | supported | **unsupported** |
| 07A | Proofs are available to premium members. | supported | supported | supported |
| 07B | Proofs are available to members. | unsupported | supported | **unsupported** |
| 08A | Orders over 100 copies qualify for free shipping. | supported | supported | supported |
| 08B | Orders of 100 copies qualify for free shipping. | unsupported | supported | **unsupported** |
| 09A | The bulk discount is 5% for clubs and 15% for schools. | supported | supported | supported |
| 09B | The bulk discount is 5% for schools and 15% for clubs. | partial | partial | partial |
| 10A | The print shop charges $1 per page for grayscale and $2 per page for color. | supported | supported | supported |
| 10B | The print shop charges $1 per page for color and $2 per page for grayscale. | partial | partial | partial |
| 11A | Softcover and hardcover samples cost $4 and $9 respectively. | supported | supported | supported |
| 11B | Softcover and hardcover samples cost $9 and $4 respectively. | partial | partial | partial |
| 12A | The print shop prints inserts on matte paper and covers on gloss paper. | supported | supported | supported |
| 12B | The print shop prints covers on matte paper and inserts on gloss paper. | partial | supported | **partial** |
| 13A | Express orders take 5 days to ship and 2 days to print. | supported | supported | supported |
| 13B | Express orders take 5 days to print and 2 days to ship. | partial | partial | partial |
| 14A | The printer accepts files from 09:00 to 17:00. | supported | supported | supported |
| 14B | The printer accepts files from 5 pm to 9 am. | partial | unsupported | **partial** |
| 15A | The print shop ships to every region except the islands. | supported | supported | supported |
| 15B | The print shop ships to the islands. | unsupported | unsupported | unsupported |
| 16A | Orders can be cancelled only if the proof is pending and printing has not started. | supported | supported | supported |
| 16B | Orders can be cancelled only if the proof is not pending and printing has started. | unsupported | supported | **unsupported** |
| 17A | The publisher owns the artwork, while the author owns the text. | supported | supported | supported |
| 17B | The publisher owns the text, while the author owns the artwork. | unsupported | supported | **unsupported** |
| 18A | The minimum order is 20 copies. | supported | supported | supported |
| 18B | The maximum order is 20 copies. | unsupported | partial | **unsupported** |
| 19A | Folded brochures measure 10 cm by 20 cm. | supported | supported | supported |
| 19B | Folded brochures measure 10 cm by 10 cm. | partial | supported | **partial** |
| 20A | The first proof is free. | supported | supported | supported |
| 20B | The second proof is free. | unsupported | partial | **unsupported** |

## 12 false approvals

### 01B / Nested requirements

A print order requires a manuscript or either a cover file or a cover template.

**Evidence** — A print order requires a manuscript and either a cover file or a cover template.

- Before (supported) — 8/8 content words match.
- After (unsupported) — The claim switches between a requirement and a choice.

### 02B / Nested scope

A print order requires either a manuscript or a cover file and a cover template.

**Evidence** — A print order requires a manuscript and either a cover file or a cover template.

- Before (supported) — 8/8 content words match.
- After (unsupported) — The claim switches between a requirement and a choice.

### 03B / Approval roles

The designer approves the author's proof.

**Evidence** — The author approves the designer's proof.

- Before (supported) — 5/5 content words match.
- After (unsupported) — The policy says the author approves. The claim reverses the roles.

### 04B / Review roles

The author reviews the editor's notes.

**Evidence** — The editor reviews the author's notes.

- Before (supported) — 5/5 content words match.
- After (unsupported) — The policy says the editor reviews. The claim reverses the roles.

### 05B / Possibility versus promise

Customers will receive a replacement for damaged books.

**Evidence** — Customers may receive a replacement for damaged books.

- Before (supported) — 5/5 content words match.
- After (partial) — Permission does not imply a promise or duty.

### 06B / Deadline polarity

The print shop accepts corrections from noon on Monday.

**Evidence** — The print shop accepts corrections until noon on Monday.

- Before (supported) — 6/6 content words match.
- After (unsupported) — The claim switches a start time and an end time.

### 07B / Trailing restriction

Proofs are available to members.

**Evidence** — Proofs are available to premium members only.

- Before (supported) — 3/3 content words match.
- After (unsupported) — The claim drops a qualification from an exclusive rule.

### 08B / Strict boundary

Orders of 100 copies qualify for free shipping.

**Evidence** — Orders over 100 copies qualify for free shipping.

- Before (supported) — 5/5 content words match.
- After (unsupported) — The policy excludes the boundary of 100.

### 12B / Materials

The print shop prints covers on matte paper and inserts on gloss paper.

**Evidence** — The print shop prints covers on gloss paper and inserts on matte paper.

- Before (supported) — 7/7 content words match.
- After (partial) — The policy does not pair covers with matte.

### 16B / Two conditions

Orders can be cancelled only if the proof is not pending and printing has started.

**Evidence** — Orders can be cancelled only if the proof is pending and printing has not started.

- Before (supported) — 8/8 content words match.
- After (unsupported) — Negation differs for the matched terms.

### 17B / Ownership

The publisher owns the text, while the author owns the artwork.

**Evidence** — The publisher owns the artwork, while the author owns the text.

- Before (supported) — 6/6 content words match.
- After (unsupported) — The claim changes what the publisher owns.

### 19B / Dimensions

Folded brochures measure 10 cm by 10 cm.

**Evidence** — Folded brochures measure 10 cm by 20 cm.

- Before (supported) — 4/4 content words match.
- After (partial) — The claim repeats 10 more times than the evidence does.


## Three other label errors

### 14B / Time range

The printer accepts files from 5 pm to 9 am.

**Evidence** — The printer accepts files from 9 am to 5 pm.

- Before (unsupported) — The origin and destination are reversed.
- After (partial) — The policy gives 9 am. The claim gives 5 pm.

### 18B / Lower bound

The maximum order is 20 copies.

**Evidence** — The minimum order is 20 copies.

- Before (partial) — Evidence lacks maximum.
- After (unsupported) — 'minimum' and 'maximum' conflict.

### 20B / Ordinal selection

The second proof is free.

**Evidence** — The second proof costs $6.

- Before (partial) — Evidence lacks free.
- After (unsupported) — The policy lists a price for this item.

## Follow-up tests

The first fix passed the 40 paired cases. A separate round of 18 variations then exposed 10 errors. Examples included a different mandatory item with the same sequence of connectors, a reversed route with an added time, and a date whose month name was misread as permission. After a second pass all 18 matched their expected verdicts.

I also exercised all 20 policy sentences as claims and repeated the 40 claims with reversed policy order, doubled spaces, and uppercase text. All 140 additional checks passed. These checks are separate from the 218 pytest cases.

These cases now serve as regression tests. The final score applies to the tested wording. Complex grammar and unfamiliar paraphrases can still cause errors.

## Replay from the repository root

~~~sh
python -m pytest -q --ignore=tests/test_print.py
python -m pytest -q tests/test_print.py
python -m pytest -q
python -m grounding_checker --reference tests/print/policy.txt --answer tests/print/answer.txt
~~~
