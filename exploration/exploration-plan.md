# Exploration plan

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/vaniinfo/lvlm-project-template/blob/main/notebooks/exploration_template.ipynb)

This file decides **which models you explore first**. It starts with one model from each of the three
categories in the starter kit guide. The Colab notebook `notebooks/exploration_template.ipynb` reads the
YAML block below, so keep its format; edit the text around it freely.

## Why explore first

Before building a pipeline, spend a few days poking at each candidate model with a small sample:
what does it take in, what does it give back, and how much do small changes move its answer?
That tells you which models are worth a real experiment, and how to combine them.

## The three models

| | Classifier | Segmentation | VLM |
|---|---|---|---|
| **Model** | [COLIPRI](https://pypi.org/project/colipri/) (Microsoft) | [TotalSegmentator](https://github.com/wasserth/TotalSegmentator) | [MedGemma](https://huggingface.co/google/medgemma-4b-it) (Google) |
| **Answers the question** | *What* is there? | *Where* is it, and how big? | Describe it in words |
| **How it works** | A matching VLM used as a zero-shot classifier: you write the class names as captions, it scores them | An nnU-Net model that outlines over 100 structures in CT | A talking model (LVLM): you ask, it answers |
| **What you give it** | 1 chest CT + a list of captions | 1 CT scan + settings (task, resolution) | 1 chest X-ray + a question |
| **What it gives back** | A score per caption, adding up to 100% | A mask: every voxel labelled with a structure | A sentence |
| **What we vary** | Caption wording | Settings (it takes no text) | Question wording |
| **Sample data** | Public sample chest CT (3D Slicer), 1 scan | The **same** CT | 5 + 5 NIH ChestX-ray14 images (effusion vs. no finding) |
| **Download** | ~1 GB weights; CT ~70 MB | Weights per task; the same CT | ~8 GB weights; ~2 GB of X-rays once |
| **Sign-in needed** | No | No | Yes: accept MedGemma's terms on Hugging Face |
| **License** | MIT, research use only | Apache-2.0 for the tasks used here | Health AI Developer Foundations terms |
| **Test file** | [`examples/colipri-prompt-test.md`](examples/colipri-prompt-test.md) | [`examples/totalsegmentator-settings-test.md`](examples/totalsegmentator-settings-test.md) | [`examples/medgemma-prompt-test.md`](examples/medgemma-prompt-test.md) |

**Why these sample choices:** COLIPRI and TotalSegmentator look at the same CT, so you can cross-check
them. COLIPRI's model card treats this scan as having lung nodules; TotalSegmentator's `lung_nodules`
task should then find them and measure their volume. If the two disagree, that is worth investigating.

## The plan (read by the notebook)

To add a model: copy `prompt-test-template.md`, fill it in, and add an entry below. Set `enabled: false`
to skip a model, for example while you don't have a GPU or haven't accepted its terms yet.

```yaml
project_name: First look at classifier, segmentation and VLM models
results_dir: results/exploration   # git-ignored; copy a results file into exploration/ to keep it

models:
  - name: COLIPRI
    category: classifier
    enabled: true
    kind: matching                  # scores captions you give it
    runner: colipri                 # which code runs it (src/lvlm_project/exploration.py)
    hf_id: microsoft/colipri
    scan: chest CT (3D)
    sample_data: builtin:sample_chest_ct
    test_file: exploration/examples/colipri-prompt-test.md

  - name: TotalSegmentator
    category: segmentation
    enabled: true
    kind: segmentation              # outlines structures; you vary settings, not words
    runner: totalsegmentator
    hf_id: wasserth/TotalSegmentator    # weights come from the TotalSegmentator package itself
    scan: chest CT (3D)
    sample_data: builtin:sample_chest_ct
    test_file: exploration/examples/totalsegmentator-settings-test.md

  - name: MedGemma
    category: VLM
    enabled: true
    kind: talking                   # answers a question in words
    runner: hf_image_text
    hf_id: google/medgemma-4b-it
    scan: chest X-ray (2D)
    sample_data: builtin:nih_effusion_sample
    sample_per_class: 5             # 5 with effusion + 5 with no finding
    test_file: exploration/examples/medgemma-prompt-test.md
```

## Notes

- `sample_data` can be `builtin:sample_chest_ct`, `builtin:nih_effusion_sample`, or a folder on your
  machine: `.nii.gz` files for CT models, or `images/` + `labels.csv` for X-ray models.
- Samples download into `data/samples/`, which is git-ignored. Never commit them (`docs/data-rules.md`).
- Exploration shows how **stable** a model is on a few cases, not how **accurate** it is. Real
  measurements follow `docs/evaluation.md`, with a tuning set and a confirm set.
- Running all three in one Colab session on a T4 GPU takes roughly 20–40 minutes, mostly downloads.
