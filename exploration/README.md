# exploration/

Try models out on a few sample cases **before** you run a real experiment. You'll learn what each model
takes in, what it gives back, and how much small changes move its answers. It starts with one model from
each category in the starter kit guide.

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/vaniinfo/lvlm-project-template/blob/main/notebooks/exploration_template.ipynb)

```
exploration-plan.md            which models to explore (enabled: true)
        │
        ▼
<model> test file               which wordings or settings to try, and what you expect
        │
        ▼
notebooks/exploration_template.ipynb   runs every variant on the sample data
        │
        ▼
results/exploration/<model>-results.md   scores in a fixed format + what you noticed
```

## The three starter models

| Category | Model | You give it | It gives back | What we vary | Test file |
|---|---|---|---|---|---|
| Classifier | COLIPRI | a CT + captions | a score per caption | caption wording | [`examples/colipri-prompt-test.md`](examples/colipri-prompt-test.md) |
| Segmentation | TotalSegmentator | a CT + settings | a mask of 100+ structures | settings (task, resolution) | [`examples/totalsegmentator-settings-test.md`](examples/totalsegmentator-settings-test.md) |
| VLM | MedGemma | an X-ray + a question | an answer in words | question wording | [`examples/medgemma-prompt-test.md`](examples/medgemma-prompt-test.md) |

COLIPRI and TotalSegmentator look at the **same** public chest CT, so you can cross-check them:
does the segmentation model find nodules where the classifier says "nodules present"?

## Files

| File | What it is |
|---|---|
| [`exploration-plan.md`](exploration-plan.md) | The models to explore, with details for each. The notebook reads its YAML block. |
| [`prompt-test-template.md`](prompt-test-template.md) | The template, prefilled side by side for all three categories, with a ready-to-run VLM starter. |
| [`examples/`](examples/) | A filled test file for each starter model. |
| [`examples/colipri-prompt-results.md`](examples/colipri-prompt-results.md) | An example results file. **Only V1's scores are real** (from COLIPRI's model card); the rest are placeholders until you run the notebook. |

## How to explore a new model

1. Copy the filled example for its category from `examples/` and change it to your model.
   Write your predictions **before** running.
2. Add the model to `exploration-plan.md` with `enabled: true`.
3. Run the notebook in Colab, with `REPO_URL` pointing at your copy of this repo.
4. Copy the results file next to the test file, fill in "What I noticed", and commit the Markdown only.

Exploration shows how **stable** a model is on a few cases, not how **accurate** it is. For accuracy,
follow `docs/evaluation.md`: a tuning set, then a confirm set.
