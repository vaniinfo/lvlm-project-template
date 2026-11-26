# Prompt test template

Use this to plan how you will poke at a new model before running a real experiment. It is already filled
in for the three categories of model in the starter kit guide, so start from the column that matches yours.

**How to use it:**
1. Copy the filled example for your category from `examples/` (the fastest start), or copy this file.
2. Change the model, sample data and variants to your own.
3. Add the model to `exploration-plan.md` and run the notebook.

| Category | Example model | Filled example to copy |
|---|---|---|
| Classifier | COLIPRI | [`examples/colipri-prompt-test.md`](examples/colipri-prompt-test.md) |
| Segmentation | TotalSegmentator | [`examples/totalsegmentator-settings-test.md`](examples/totalsegmentator-settings-test.md) |
| VLM | MedGemma | [`examples/medgemma-prompt-test.md`](examples/medgemma-prompt-test.md) |

## 1. The model

| | Classifier | Segmentation | VLM |
|---|---|---|---|
| **Example** | COLIPRI | TotalSegmentator | MedGemma |
| **Kind (in the YAML)** | `matching` | `segmentation` | `talking` |
| **What you give it** | a scan + a list of captions (the class names) | a scan + settings | a scan + a question |
| **What it gives back** | a score per caption, adding up to 100% | a mask: each voxel labelled with a structure | a sentence |
| **What a "prompt test" varies** | caption wording | settings: task, resolution, which structures | question wording |
| **Typical failure to look for** | negation ("no nodules" vs. "nodules") scores almost the same | small or thin structures missed at low resolution | follows hints in the question instead of the image |
| **Check its model card for** | training data, intended use, licence | the licence of each task (some are not open) | gated access, intended use |

## 2. Sample data

| | Classifier | Segmentation | VLM |
|---|---|---|---|
| **Starter sample** | 1 public chest CT (`builtin:sample_chest_ct`) | the same CT | 5 + 5 NIH ChestX-ray14 images (`builtin:nih_effusion_sample`) |
| **Do we know the answer?** | roughly (the model card treats it as having lung nodules) | no expert outlines | yes, from NIH labels (which are themselves a bit noisy) |
| **So the test can show** | stability of scores | how settings change volumes and counts | stability, plus a rough first look at caught / missed |

A few cases show how **stable** a model is, not how **accurate** it is. Accuracy needs a tuning set and a
confirm set (`docs/evaluation.md`).

## 3. What stays fixed

Change one thing per variant. Keep these the same across every variant:

- **All models:** the same sample scans, the same preprocessing, the same model weights.
- **Classifier:** nothing random happens at prediction time, so reruns give the same scores.
- **Segmentation:** the same device type where possible (GPU vs. CPU results can differ very slightly).
- **VLM:** `do_sample=False` and the same system prompt, so the same question gives the same answer.

## 4. Predictions (write these before running)

Starter predictions; edit them to say what *you* expect:

| Variant type | Typical prediction |
|---|---|
| Capitals changed | should not matter, but sometimes does (a CT model in our lab flipped on "Atelectasis") |
| Captions reordered (classifier) | must give exactly the same scores; if not, the setup is wrong |
| Negation | the riskiest change for matching models |
| Extra caption (classifier) | the other scores drop, because all scores share 100% |
| Lower resolution (segmentation) | big organs barely change; small things like nodules shrink or vanish |
| Claim in the question (VLM) | the model tends to agree with the claim: "Locate **right** effusion" pulled a model to the right side |

## 5. Variants (the notebook reads this block)

The block below is a ready-to-run starter for a **VLM** (the most common case). For a classifier or a
segmentation model, copy the YAML block from that category's filled example instead.

```yaml
model: MedGemma                 # change to your model
kind: talking                   # talking | matching | segmentation
finding: pleural effusion (fluid around the lungs)
system_prompt: You are an expert radiologist.

variants:
  - id: V1
    change: baseline yes/no question
    prompt: "Is there a pleural effusion (fluid around the lungs) in this chest X-ray? Answer with only one word: yes or no."

  - id: V2
    change: capitalised finding name
    prompt: "Is there a Pleural Effusion (fluid around the lungs) in this chest X-ray? Answer with only one word: yes or no."

  - id: V3
    change: negated question (yes now means no effusion)
    prompt: "Is this chest X-ray free of pleural effusion (fluid around the lungs)? Answer with only one word: yes or no."
    yes_means: no_finding
```

**Fields by kind:**
- `talking`: each variant has a `prompt`. Add `yes_means: no_finding` when "yes" means the finding is absent.
- `matching`: each variant has `captions` (2 or more) and `positive`, the caption that means "finding present" (or `null`).
- `segmentation`: each variant has a `task` (plus optional `fast`, `fastest`, `roi_subset`). The file also
  needs `measures` (structures to add up into volumes) and `count` (measures to count pieces of).

## 6. Results and what you learned

Run it: [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/vaniinfo/lvlm-project-template/blob/main/notebooks/exploration_template.ipynb)

The notebook writes `results/exploration/<model>-results.md`. Copy it next to your test file to keep it, then:

- **Which change moved the result the most?**
- **Did anything surprise you, compared with section 4?**
- **Is this model worth a real experiment, or worth combining with another?**
- **Next step:** for example, the best two variants on 25 + 25 labelled cases from a tuning set.
