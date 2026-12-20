# Limits of the current rules

The three errors from the previous note now have [regression tests](tests/test_scope.py).
The [audit](tests/scope_audit/RESULTS.md) records both verdicts for each claim.
The checker now rejects the general claim about all fees, recognizes
“reimbursements” in this domain, and reads “thirty days” as 30 days.

## Additional probes

I ran these separately against [the shop policy](examples/policy.txt) with
the revised checker. They are outside the four scored policy sets.

| Claim | Observed verdict | Why a reviewer may disagree |
| --- | --- | --- |
| The original payment method receives the refund. | unsupported | The policy says refunds go back to the original payment method. The parser treats the new subject as a different participant. |
| Support replies to emails within two working days. | partial | The time parser knows “business days”. A reader may intend “working days” to mean the same thing. |
| You can request a refund within thirty calendar days of delivery. | partial | The policy says “30 days”. The checker leaves “calendar days” unresolved, even when the writer uses that phrase to clarify ordinary days. |

## Where to be careful

The scope check compares simple phrases attached to the same action.
It cannot resolve arbitrary nested clauses or references across sentences.
Treating reimbursement as a refund assumes a shop-like policy. An employer's
expense reimbursement could have a different meaning. Spelled-out duration
support covers English numbers from zero through ninety-nine and a limited
list of units. The checker does not convert an unspecified month to 30 days.

A supported verdict means the implemented rules found no conflict. These
small, hand-labeled examples cannot establish accuracy on future policies.
