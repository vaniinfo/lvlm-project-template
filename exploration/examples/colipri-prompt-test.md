# Prompt test: COLIPRI (classifier)

A filled example of [`../prompt-test-template.md`](../prompt-test-template.md).
Results: [`colipri-prompt-results.md`](colipri-prompt-results.md).

## 1. The model

| | |
|---|---|
| **Name and link** | COLIPRI (COLIPRI-CRM weights), Microsoft Health Futures: [model on PyPI](https://pypi.org/project/colipri/), [paper](https://arxiv.org/abs/2510.15042) |
| **Category / kind** | Classifier. Under the hood it is a **matching** VLM: a 3D vision–language encoder, like CLIP for chest CT, used here as a zero-shot classifier. It does not write text. |
| **Scan type** | Chest CT (3D). It resamples every scan to 192 × 192 × 192 voxels at 2 mm spacing. |
| **What you give it** | One CT scan + a list of captions you write (e.g. "No lung nodules present", "Lung nodules present") |
| **What it gives back** | A score for each caption. The scores add up to 100% across your list. |
| **Limits from its model card** | Research use only, not clinical. Trained on data from Turkey and the USA only, so it may be biased toward those populations. |

## 2. Sample data

| | |
|---|---|
| **What** | 1 chest CT: the public 3D Slicer sample scan (`builtin:sample_chest_ct`), which is also the sample in COLIPRI's own docs. Shape 512 × 512 × 139, spacing 0.76 × 0.76 × 2.5 mm. The TotalSegmentator example uses the same scan, so the two can be cross-checked. |
| **Source and access** | Open. Downloads automatically the first time; nothing to sign. |
| **Do we know the right answer?** | Roughly. COLIPRI's own model card uses this scan as a "lung nodules present" example. We have no expert label for the side or size. |

One scan means this test shows **how stable** COLIPRI's scores are when the wording changes,
not **how accurate** it is.

## 3. What stays fixed

- The same sample CT, clipped to −1000 to 1000 Hounsfield units by `load_sample_ct()`.
- COLIPRI's own preprocessing (`get_processor()`), unchanged.
- The same weights (`microsoft/colipri`, the package's default revision).
- Matching models have no randomness at prediction time, so reruns give the same scores.

## 4. What I expect (written before running)

| Variant | Prediction |
|---|---|
| V2 capitals | Almost no change: the text encoder should treat "Lung" and "lung" alike, but it might not. |
| V3 order | **Exactly** the same scores as V1. Order should not matter in a matching model. |
| V4 synonym | Small change. "Pulmonary" is the word radiology reports use, so it may score even higher. |
| V5 report style | Could go either way. Full sentences are closer to the reports it trained on. |
| V6 negation | The riskiest. Many CLIP-style models mix up "no X" and "X". COLIPRI was trained with an extra task on opposite sentences, so it may handle this better. |
| V7 extra caption | The nodule score drops a little, because the three scores must share 100%. |
| V8 left vs. right | No expected answer: we don't know the nodule's side. Watch whether the model picks one side strongly. |

## 5. Prompt variants

```yaml
model: COLIPRI
kind: matching
finding: lung nodules

variants:
  - id: V1
    change: baseline (wording from the model card)
    captions: ["No lung nodules present", "Lung nodules present"]
    positive: "Lung nodules present"

  - id: V2
    change: all lowercase
    captions: ["no lung nodules present", "lung nodules present"]
    positive: "lung nodules present"

  - id: V3
    change: same captions, order swapped
    captions: ["Lung nodules present", "No lung nodules present"]
    positive: "Lung nodules present"

  - id: V4
    change: medical synonym (pulmonary)
    captions: ["No pulmonary nodules", "Pulmonary nodules"]
    positive: "Pulmonary nodules"

  - id: V5
    change: report-style sentences
    captions: ["The lungs are clear, with no nodules.", "There is a nodule in the lung."]
    positive: "There is a nodule in the lung."

  - id: V6
    change: sentences that differ only by "no"
    captions: ["There are no lung nodules.", "There are lung nodules."]
    positive: "There are lung nodules."

  - id: V7
    change: a third, unrelated caption added
    captions: ["No lung nodules present", "Lung nodules present", "Pleural effusion present"]
    positive: "Lung nodules present"

  - id: V8
    change: left vs. right lung
    captions: ["Nodule in the right lung", "Nodule in the left lung"]
    positive: null
```

## 6. Results and what I learned

Run it: [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/vaniinfo/lvlm-project-template/blob/main/notebooks/exploration_template.ipynb)

Results file: [`colipri-prompt-results.md`](colipri-prompt-results.md)

Fill this in after reading the results:

- **Which wording changes moved the result the most?** TODO
- **Did any surprise you, compared with section 4?** TODO
- **Is COLIPRI worth a real experiment? Why?** TODO. Remember: one scan cannot show accuracy.
- **Next step:** TODO (e.g. run the best two wordings on 25 + 25 labeled CT scans from a tuning set)
