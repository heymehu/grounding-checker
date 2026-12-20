# Equipment lending audit

The checker matched **15 of 28** hand-written verdicts on commit 1f540c8. After the changes, it matched **28 of 28**. The CLI and Python function agreed in both runs. The policy, claims, expected verdicts, and word overlap thresholds stayed the same.

Seven errors gave full support to a claim that contradicted the policy or added an unsupported detail. Four rejected or downgraded a supported claim. Two marked a contradiction as partial. The update corrected all 13 and preserved the other 15 verdicts.

These examples now form a regression suite. They measure the behavior of the specific rules developed against them. They do not establish accuracy on unfamiliar policies.

## All 28 verdicts

| # | Claim | Expected | Before | After |
| ---: | --- | --- | --- | --- |
| 1 | Only trained members may reserve the recording booth. | supported | supported | supported |
| 2 | Untrained members may reserve the recording booth. | unsupported | supported | **unsupported** |
| 3 | Members must return microphones after closing. | unsupported | supported | **unsupported** |
| 4 | Members lend cameras to the studio. | unsupported | supported | **unsupported** |
| 5 | Members may borrow tripods. | supported | unsupported | **supported** |
| 6 | Members may borrow drones. | unsupported | unsupported | unsupported |
| 7 | Members may not borrow tripods but may borrow drones. | unsupported | supported | **unsupported** |
| 8 | The lighting kit includes both a stand and a clamp. | unsupported | unsupported | unsupported |
| 9 | The studio charges $18 for a stabilizer and $12 for a lens. | supported | supported | supported |
| 10 | The studio charges $18 for a lens and $12 for a stabilizer. | partial | partial | partial |
| 11 | The insurance premium changes from $14 to $8 on March 5, 2028. | partial | supported | **partial** |
| 12 | The library lends cameras for 7 days and projectors for 2 days. | partial | supported | **partial** |
| 13 | Camera reservations open on 3 September 2028. | supported | supported | supported |
| 14 | Camera reservations open on 2028-09-03. | supported | supported | supported |
| 15 | Camera reservations open on September 4, 2028. | partial | partial | partial |
| 16 | Camera reservations open on Sep 3, 2028. | supported | partial | **supported** |
| 17 | The access code expires after 2 days. | supported | partial | **supported** |
| 18 | The access code expires after 48 minutes. | partial | partial | partial |
| 19 | Members may renew a loan more than 2 times. | unsupported | partial | **unsupported** |
| 20 | Weekend pickup is free for everyone. | unsupported | partial | **unsupported** |
| 21 | Students get free weekend pickup. | supported | supported | supported |
| 22 | The studio closes at 6 am on Fridays. | partial | partial | partial |
| 23 | The studio supplies batteries and memory cards. | supported | supported | supported |
| 24 | We charge a fee for damaged packaging. | unsupported | unsupported | unsupported |
| 25 | There is no fee for damaged packaging. | supported | partial | **supported** |
| 26 | The cafeteria serves hot lunches. | unsupported | unsupported | unsupported |
| 27 | The studio supplies rechargeable batteries. | partial | partial | partial |
| 28 | The studio supplies memory cards overnight. | partial | supported | **partial** |

## Evidence for the 13 corrected claims

### 2. Untrained members may reserve the recording booth.

Only trained members qualify.

> Only trained members may reserve the recording booth.

- Before (supported) — 4/5 content words match.
- After (unsupported) — The claim reverses a qualification in the policy.

### 3. Members must return microphones after closing.

The deadline requires return before closing.

> Members must return microphones before closing.

- Before (supported) — 5/6 content words match.
- After (unsupported) — Before and after reverse the deadline.

### 4. Members lend cameras to the studio.

The studio is the lender and members are the borrowers.

> The studio lends cameras to members.

- Before (supported) — 4/4 content words match.
- After (unsupported) — The sender and recipient are reversed.

### 5. Members may borrow tripods.

Only the drone clause is negated.

> Members may borrow tripods but may not borrow drones.

- Before (unsupported) — Negation differs.
- After (supported) — 3/3 content words match.

### 7. Members may not borrow tripods but may borrow drones.

Both permissions are reversed.

> Members may borrow tripods but may not borrow drones.

- Before (supported) — 4/4 content words match.
- After (unsupported) — Negation differs for the matched terms.

### 11. The insurance premium changes from $14 to $8 on March 5, 2028.

The date matches but the old and new prices trade places.

> The insurance premium changes from $8 to $14 on March 5, 2028.

- Before (supported) — 3/3 content words match.
- After (partial) — The policy gives $8 for starting value. The claim gives $14.

### 12. The library lends cameras for 7 days and projectors for 2 days.

The equipment is right but the loan periods are swapped.

> The library lends cameras for 2 days and projectors for 7 days.

- Before (supported) — 4/4 content words match.
- After (partial) — The policy gives 2 days for camera. The claim gives 7 days.

### 16. Camera reservations open on Sep 3, 2028.

Sep is an abbreviation for September.

> Camera reservations open on September 3, 2028.

- Before (partial) — Evidence lacks 2028, 3.
- After (supported) — 3/3 content words match.

### 17. The access code expires after 2 days.

Two days equals 48 hours here.

> The access code expires after 48 hours.

- Before (partial) — Evidence lacks 2 days.
- After (supported) — 4/4 content words match.

### 19. Members may renew a loan more than 2 times.

The renewal limit explicitly rules this out.

> Members may renew a loan at most 2 times.

- Before (partial) — 4/6 content words match.
- After (unsupported) — The claim crosses the policy limit.

### 20. Weekend pickup is free for everyone.

The free pickup benefit is restricted to students.

> Weekend pickup is free for students only.

- Before (partial) — 3/4 content words match.
- After (unsupported) — The policy restricts eligibility.

### 25. There is no fee for damaged packaging.

A paraphrase of the fee waiver.

> We do not charge a fee for damaged packaging.

- Before (partial) — 3/4 content words match.
- After (supported) — 3/3 content words match.

### 28. The studio supplies memory cards overnight.

The item is confirmed but the delivery timing is invented.

> The studio supplies memory cards.

- Before (supported) — 4/5 content words match.
- After (partial) — The claim adds an unverified qualifier.

## Reproduce the studio run

From the repository root, run

~~~sh
python -m grounding_checker --reference tests/studio/policy.txt --answer tests/studio/answer.txt
python -m pytest -q tests/test_studio.py
~~~

The studio suite checks all 28 verdicts individually, all claims together, and six related scenarios. The original 21 tests run alongside it with the full pytest command.
