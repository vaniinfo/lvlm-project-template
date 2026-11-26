# Exploration plan

This file decides **which models you explore first** and where each model's prompt test lives.
The Colab notebook `notebooks/exploration_template.ipynb` reads the YAML block below, so keep its format.
Edit the text around it freely.

## Why explore first

Before building a pipeline, spend a few days poking at each candidate model with a small sample:
what does it take in, what does it give back, and how much do small wording changes move its answer?
That tells you which model is worth a real experiment.

## Models to explore first

| Model | Kind | Scan | Status |
|---|---|---|---|
| COLIPRI | matching: scores captions you give it | chest CT (3D) | enabled, worked example |
| MedGemma | talking: answers your question in words | chest X-ray (2D) | disabled until you fill in its prompt test |

To add a model: copy `prompt-test-template.md`, fill it in, add an entry below and set `enabled: true`.

```yaml
project_name: First look at chest imaging models
results_dir: results/exploration   # git-ignored; copy a results file into exploration/ to keep it

models:
  - name: COLIPRI
    enabled: true
    kind: matching                  # matching = scores captions; talking = answers in words
    runner: colipri                 # which code runs it (see src/lvlm_project/exploration.py)
    hf_id: microsoft/colipri
    scan: chest CT (3D volume)
    sample_data: builtin:colipri_sample_ct   # the public sample CT that ships with COLIPRI
    prompt_test: exploration/examples/colipri-prompt-test.md

  - name: MedGemma
    enabled: false                  # turn on after filling in its prompt test
    kind: talking
    runner: hf_image_text
    hf_id: google/medgemma-4b-it
    scan: chest X-ray (2D)
    sample_data: data/sample        # a folder with images/ and labels.csv (see data/README.md)
    prompt_test: exploration/medgemma-prompt-test.md
```

## Notes

- `sample_data` is either `builtin:colipri_sample_ct` or a folder on your machine (or Colab) with
  `images/` and `labels.csv`. Sample data never goes into git (see `docs/data-rules.md`).
- Exploration results are not experiment results. They show how a model behaves on a few cases.
  Real measurements follow `docs/evaluation.md`, with a tuning set and a confirm set.
