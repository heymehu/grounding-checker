# Three errors I reproduced

I ran these examples against [the sample policy](examples/policy.txt). The first
two use `check(policy, answer)`. The third uses the optional omission check.

### An invented detail slips through

> Refunds go back to the original payment method worldwide.

**Observed** — `supported`, with 6 of 7 content words matching.
The policy specifies the payment method but gives no geographic scope. I would mark
this `partial`. One extra word can change the meaning while leaving overlap above 80%.

### A paraphrase loses its evidence

> Ask for your money back within 30 days of delivery.

**Observed** — `unsupported`, with 1 of 4 content words matching the selected
evidence. The refund request window is correct. The checker treats the duration
separately and misses the connection between “money back” and “refund”.

### The omission check flags a fact that was present

```sh
python -m grounding_checker --reference examples/policy.txt --answer examples/supported.txt --check-omissions
```

**Observed** — All three claims were supported, but the omission report listed
three policy sentences. The answer only left out the payment method and
the holiday exchange deadline. The refund sentence begins with “Customers” in
the policy and “You” in the answer. The reverse check drops “You” as a stopword
and counts only 3 of 4 policy words, even though the cap and window both match.
