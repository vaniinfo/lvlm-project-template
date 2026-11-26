# exploration/

Try models out on a few sample cases **before** you run a real experiment. You'll learn what each model
takes in, what it gives back, and how much small wording changes move its answers.

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/vaniinfo/lvlm-project-template/blob/main/notebooks/exploration_template.ipynb)

```
exploration-plan.md            which models to explore first (set enabled: true)
        │
        ▼
<model>-prompt-test.md          which wordings to try, and what you expect
        │
        ▼
notebooks/exploration_template.ipynb   runs every wording on the sample data
        │
        ▼
<model>-prompt-results.md       scores in a fixed format + what you noticed
```

| File | What it is |
|---|---|
| [`exploration-plan.md`](exploration-plan.md) | The models to explore first. The notebook reads its YAML block. |
| [`prompt-test-template.md`](prompt-test-template.md) | A blank prompt test. Copy it for each new model. Works for matching and talking models. |
| [`examples/colipri-prompt-test.md`](examples/colipri-prompt-test.md) | A filled example for COLIPRI, a 3D chest CT matching model: 8 wording variants and predictions. |
| [`examples/colipri-prompt-results.md`](examples/colipri-prompt-results.md) | An example results file. **Only V1's scores are real** (from COLIPRI's model card); the rest are placeholders until you run the notebook. |

## Matching vs. talking models

| | Matching model (e.g. COLIPRI) | Talking model (e.g. MedGemma) |
|---|---|---|
| **You give it** | a scan + a list of captions you write | a scan + a question |
| **It gives back** | a score per caption, adding up to 100% | an answer in words |
| **A "prompt" is** | the caption list | the question |
| **Results show** | the score for the "finding present" caption | yes/no answers, sensitivity and specificity |

## How to explore a new model

1. Copy `prompt-test-template.md` to `exploration/<model>-prompt-test.md` and fill it in.
   Write your predictions **before** running.
2. Add the model to `exploration-plan.md` with `enabled: true`.
3. Run the notebook in Colab (with `REPO_URL` pointing at your repo).
4. Copy the results file next to the prompt test, fill in "What I noticed", and commit the Markdown only.

Exploration shows how **stable** a model is on a few cases, not how **accurate** it is. For accuracy,
follow `docs/evaluation.md`: a tuning set, then a confirm set.
