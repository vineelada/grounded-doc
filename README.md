# Policy answer checker

## Run the tests

```sh
python3 -m unittest -v
```

## How it works

The checker splits the answer into claims and compares each claim with the single best-matching policy sentence. It removes stopwords, then scores the share of the claim's key words that appear in that sentence. Scores of 0.8 or higher are `supported`, 0.4 to below 0.8 are `unclear`, and below 0.4 are `unsupported`. A number mismatch or a difference in negation forces `unsupported`. Each result includes the matched sentence as evidence.

## Example results

| Case | Claim | Verdict | Score | Evidence sentence |
|---|---|---:|---:|---|
| supported | Customers can return items within 28 days of delivery. | supported | 1.000 | Customers can return items within 28 days of delivery. |
| supported | Refunds are paid to the original payment method within 10 working days. | supported | 1.000 | Refunds are paid to the original payment method within 10 working days. |
| unsupported | Customers can return items within 30 days of delivery. | unsupported | 0.833 | Customers can return items within 28 days of delivery. |
| unsupported | Gift cards can be returned for a full refund. | unsupported | 0.600 | Sale items and gift cards cannot be returned. |
| in_between | Items must be unused and in their original packaging to qualify. | supported | 1.000 | Items must be unused and in their original packaging to qualify. |
| in_between | We also offer free exchanges on all items. | unsupported | 0.143 | Customers can return items within 28 days of delivery. |

## What I found

The 30-day claim scored 0.833 and would have been `supported` without the number check. The gift card claim scored 0.600 and would have been `unclear` without the negation check.

## Known limitations

Paraphrases can be missed, such as “a month” versus “28 days.” Evidence for unsupported claims can also be an unrelated sentence; for example, the free-exchanges claim matched the 28-day return rule.

## What I'd change with more time

I’d use embeddings or a small NLI model so the checker compares meaning, not just words.
