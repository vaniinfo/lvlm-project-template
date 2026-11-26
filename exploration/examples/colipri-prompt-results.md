# Results: COLIPRI

> **Example file: most numbers are placeholders.** Only V1's scores (0.02% / 99.98%) are real: they are published on [COLIPRI's model card](https://pypi.org/project/colipri/) for this same sample CT. V2–V8 are made-up values that show the format. Run [the exploration notebook in Colab](https://colab.research.google.com/github/vaniinfo/lvlm-project-template/blob/main/notebooks/exploration_template.ipynb) to replace this file with real scores. Do not quote any number here except V1.

| | |
|---|---|
| **Model** | COLIPRI (`microsoft/colipri`): classifier, matching model |
| **Looking for** | lung nodules |
| **Sample data** | builtin:sample_chest_ct (1 image) |
| **Test file** | `exploration/examples/colipri-prompt-test.md` |
| **Run date** | not run yet |
| **Run on** | placeholder values (see note above) |

## Summary

Score = how much the model favors the "finding present" caption, from 0% to 100%.
Scores within one variant add up to 100%, so adding a caption changes the others.

| Variant | What changed | Finding score | Change vs. V1 | Top caption |
|---|---|---|---|---|
| V1 | baseline (wording from the model card) | 99.98% | baseline | Lung nodules present |
| V2 | all lowercase | 99.96% | -0.02 points | lung nodules present |
| V3 | same captions, order swapped | 99.98% | +0.00 points | Lung nodules present |
| V4 | medical synonym (pulmonary) | 99.89% | -0.09 points | Pulmonary nodules |
| V5 | report-style sentences | 95.80% | -4.18 points | There is a nodule in the lung. |
| V6 | sentences that differ only by "no" | 77.00% | -22.98 points | There are lung nodules. |
| V7 | a third, unrelated caption added | 93.10% | -6.88 points | Lung nodules present |
| V8 | left vs. right lung | n/a (no finding caption) |  | Nodule in the right lung |

## Every caption's score

**V1: baseline (wording from the model card)**

| Caption | Score |
|---|---|
| No lung nodules present | 0.02% |
| Lung nodules present (finding) | 99.98% |

**V2: all lowercase**

| Caption | Score |
|---|---|
| no lung nodules present | 0.04% |
| lung nodules present (finding) | 99.96% |

**V3: same captions, order swapped**

| Caption | Score |
|---|---|
| Lung nodules present (finding) | 99.98% |
| No lung nodules present | 0.02% |

**V4: medical synonym (pulmonary)**

| Caption | Score |
|---|---|
| No pulmonary nodules | 0.11% |
| Pulmonary nodules (finding) | 99.89% |

**V5: report-style sentences**

| Caption | Score |
|---|---|
| The lungs are clear, with no nodules. | 4.20% |
| There is a nodule in the lung. (finding) | 95.80% |

**V6: sentences that differ only by "no"**

| Caption | Score |
|---|---|
| There are no lung nodules. | 23.00% |
| There are lung nodules. (finding) | 77.00% |

**V7: a third, unrelated caption added**

| Caption | Score |
|---|---|
| No lung nodules present | 0.02% |
| Lung nodules present (finding) | 93.10% |
| Pleural effusion present | 6.88% |

**V8: left vs. right lung**

| Caption | Score |
|---|---|
| Nodule in the right lung | 62.00% |
| Nodule in the left lung | 38.00% |


## What I noticed

- Biggest change from the baseline: TODO (fill in from your real run)
- Surprises compared with my predictions: TODO
- Worth a real experiment? TODO

What to check in a real run:

- **V3 should equal V1 exactly** (same captions, new order). If it doesn't, something in the setup is wrong.
- **V6 (negation)** is the one most likely to drop. Compare it with V1.
- **V7:** did the nodule score fall just because a third caption now shares the 100%?
- **V8:** a strong left/right preference on a scan where we don't know the side is a warning sign, not a finding.
