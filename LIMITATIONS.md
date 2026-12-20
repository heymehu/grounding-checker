# Limits of the current rules

The three previously documented paraphrases now pass. The [audit](tests/paraphrases/RESULTS.md)
shows the original evidence and both verdicts. The [regression tests](tests/test_paraphrases.py)
also cover incorrect day types, omitted conditions, negation, and changes to the refund recipient.

## Assumptions to check when using a new policy

- Working days, workdays and business days share a meaning. Counted calendar
  days are ordinary elapsed days. An organization may define these terms
  differently. The checker cannot calculate deadlines from holiday calendars.
- The refund rule covers simple destinations such as a payment method, card,
  account or wallet. It assumes that a reimbursement is a refund in this
  context. It cannot reliably resolve complex instructions with multiple payees.
- A supported verdict means the rules found no conflict. The hand-labeled
  audit covers a small set of English policies.

## Additional probes

I ran these separately from the scored audit. All three returned partial.

| Reference | Claim | What happened |
| --- | --- | --- |
| The store opens at 9 am. It closes at 6 pm. | The store closes at 6 pm. | The checker found the closing time but did not connect “it” to the store. |
| Passes expire after 120 days. | Passes expire after one hundred and twenty days. | The written-number parser covers zero through ninety-nine. It read only the final twenty days. |
| A locker costs $10 per month. | A locker costs $120 for twelve months. | The checker compares stated amounts. It does not multiply the rate or assume that a year has no discounts or additional fees. |
