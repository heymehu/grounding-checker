# Known limitations

I ran these additional probes against [the original refund policy](examples/policy.txt)
with the final checker. They are separate from the five new policy datasets.

## A narrower restriction is generalized

> We do not refund fees.

**Observed** — `supported`. Both content words match the selected sentence,
“We do not refund shipping fees.” The policy only rules out refunds for
shipping fees. A reader could take the claim to cover every fee. The checker
misses that dropping the modifier “shipping” changes the scope.

## A synonym is outside the dictionary

> Reimbursements go back to the original payment method.

**Observed** — `partial`. The checker reports that the evidence lacks
“reimbursement”. In this context it conveys the same meaning as “refund”.
The phrase dictionary covers “money back” but has limited vocabulary.

## Spelled-out numbers lose the duration

> You can request a refund within thirty days of delivery.

**Observed** — `partial`. The policy gives 30 days. The quantity parser expects
digits, so “thirty days” becomes two unmatched words.

The checker can help a reviewer find claims to inspect. A supported verdict
means the implemented checks found no conflict. It cannot establish that every
possible reading of a claim follows from the policy.
