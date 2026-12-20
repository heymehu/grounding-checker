# Two errors I reproduced

I ran these examples against [the sample policy](examples/policy.txt). The first
uses `check(policy, answer)`. The second uses the optional omission check.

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
