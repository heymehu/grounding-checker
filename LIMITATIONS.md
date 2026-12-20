# Limits of the current rules

The [audit](tests/inference/RESULTS.md) and [regression tests](tests/test_inference.py)
cover the store closing time, the 120-day pass and the $120 locker total.

## Assumptions

- The deadline check uses the first recognized cutoff on each matched action.
  It handles common phrases with “until”, “within”, “before” and “by”.
  It can miss nested deadlines or a condition stated in a separate sentence.
  Omitting a routine response estimate such as “we reply within two days”
  need not change whether a claim about the service is supported.
- Pronouns are linked locally. The checker looks for a single subject in
  the previous sentence. It uses word endings to estimate singular or plural.
  Irregular plurals, competing objects, and changes of topic can confuse it.
- The written-number parser handles ordinary English whole numbers through
  millions. It recognizes hundreds and larger counts, and smaller numbers
  next to supported time units or dollar and euro names. It does not parse
  arbitrary fractions, decimals in words, or every currency name.
- A simple monthly price is assumed constant for the stated number of months.
  The checker uses decimal arithmetic and twelve months per year. Explicit
  prices for the requested period take priority. Adjustment keywords can block
  a projection even when an additional fee applies to a different product.
  The checker cannot infer the terms of a promotion or a prorated contract.
- Working days mean business days. Counted calendar days are elapsed days.
  The checker does not consult a holiday calendar. Treating reimbursement
  as a refund assumes a shop-like context.

## Additional probes

I ran these separately from the scored policy sets. Each returned partial.

| Reference | Claim | Explanation |
| --- | --- | --- |
| The office serves the store. It closes at 6 pm. | The office closes at 6 pm. | Either location could be the subject of the second sentence. |
| A library card lasts 18 months. | A library card lasts one and a half years. | The parser does not evaluate mixed fractions. |
| A pass costs $10 per month. A $5 fee applies. | A pass costs $125 for twelve months. | The policy does not specify whether the fee is charged once or repeatedly. |

A supported verdict means these rules found no conflict. The audit is a
small, hand-labeled challenge set and does not establish future accuracy.
