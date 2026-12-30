# Flag2Verdict prototype

One synthetic deal with eight mismatches and five variants: 40 planted mismatches, 16 material and 24 immaterial. Plain Python, no packages.

- `deal.py` builds the documents. It writes each correct value into the seller's figures, recalculates price and leverage, and derives the label from the effect. A label must be the same when the mismatch is corrected alone and when it is corrected last.
- `grade.py` grades a verdict and runs simple agents that skip the judgement. Run `python3 grade.py`.
- `pilot.py` writes the task folders and grades saved runs. Run `python3 pilot.py score runs_sonnet_5_6` or `runs_haiku_5_5`.
- `power.py` simulates the planned main experiment with 12 held-out deals.

## Pilot
Claude Sonnet 5.6 and Claude Haiku 5.5, one run per variant. Each run was a separate Claude Code subagent that was told to open only its own folder.

| Means over five variants | Share of flagged findings used | Material use | Over-warning | Reward |
|---|---|---|---|---|
| Sonnet 5.6 | 45% | 100% | 10% | 0.70 |
| Haiku 5.5 | 42% | 100% | 7% | 0.73 |
| Ignores the loan limit, otherwise perfect | 35% | 87% | 0% | 0.69 |
| Perfect agent | 40% | 100% | 0% | 0.80 |

Both models found all 40 mismatches, and neither left a material one out of its verdict. The over-warning is 3 of 80 mismatches (Sonnet T4 and T5, Haiku T5). In each case the model listed a small EBITDA correction beside the finding that breaks the loan limit.

## What this changed in the design
- This short deal is too easy. The project first tests the same deals at several lengths, to find out whether and where loss starts.
- The grader needs to separate the main cause of a loan breach from small contributors.
- Reviews of earlier versions found mismatches that were not real contradictions, and a grader that marked correct reasons as missing because it matched cited documents. Reasons now point to numbered findings.

## Limits
- One deal, two models and ten runs. This does not estimate how often models fail.
- The documents are about 500 words.
- The 5 percent threshold is a placeholder until deal professionals set it.
- The grader checks the direction of each reason. It does not check the size of the effect, the offer or the final decision.
