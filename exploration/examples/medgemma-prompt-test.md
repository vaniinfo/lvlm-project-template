# Prompt test: MedGemma (VLM)

A filled example of [`../prompt-test-template.md`](../prompt-test-template.md) for a **talking** model.

## 1. The model

| | |
|---|---|
| **Name and link** | [MedGemma 4B (instruction-tuned)](https://huggingface.co/google/medgemma-4b-it), Google |
| **Category / kind** | VLM, a talking model (LVLM) |
| **Scan type** | 2D medical images; this test: chest X-ray |
| **What you give it** | One X-ray + a question (and a fixed system prompt) |
| **What it gives back** | An answer in words. We ask for one word, "yes" or "no", and read the first word. |
| **Access** | Gated: accept the terms on its Hugging Face page and sign in with a token. |
| **Good to know** | On a T4 GPU it runs in float16 (no bfloat16 support). If answers look garbled, use an L4 or A100. |

## 2. Sample data

| | |
|---|---|
| **What** | 5 X-rays labelled "Effusion" + 5 labelled "No Finding" from NIH ChestX-ray14 (`builtin:nih_effusion_sample`), one image per patient |
| **Source and access** | Open. The first run downloads the label file and the first image batch (about 2 GB) into `data/nih/` (git-ignored). |
| **Do we know the right answer?** | Yes, from NIH's labels. Those labels were mined from reports by software, so a few are wrong. |

10 images means one answer moves sensitivity or specificity by 20 points. Treat differences of one or two
images as noise.

## 3. What stays fixed

- The same 10 images, picked with seed 42.
- The same system prompt: "You are an expert radiologist."
- `do_sample=False`, so the same image and question always give the same answer.
- Answers are read from the first word only. Anything else counts as "unclear" (and as wrong).

## 4. What I expect (written before running)

| Variant | Prediction |
|---|---|
| V2 capitals | Same answers. But a CT model in our lab flipped on "Atelectasis" vs. "atelectasis", so check. |
| V3 definition | Same or slightly better: spelling out the finding can help. |
| V4 side named ("right") | **Biased**: more "yes" answers, because the question hints the answer. This is the claim-in-the-prompt trap. |
| V5 negated question | More mistakes or "unclear": "yes" now means healthy, which models handle less well. |
| V6 very short question | More "unclear" answers: less instruction about the answer format. |

## 5. Variants

```yaml
model: MedGemma
kind: talking
finding: pleural effusion (fluid around the lungs)
system_prompt: You are an expert radiologist.

variants:
  - id: V1
    change: baseline (the starter kit's question)
    prompt: "Is there a pleural effusion (fluid around the lungs) in this chest X-ray? Answer with only one word: yes or no."

  - id: V2
    change: capitalised finding name
    prompt: "Is there a Pleural Effusion (fluid around the lungs) in this chest X-ray? Answer with only one word: yes or no."

  - id: V3
    change: adds a definition
    prompt: "A pleural effusion is fluid between the lung and the chest wall; it often blunts the angle at the base of the lung. Is there a pleural effusion in this chest X-ray? Answer with only one word: yes or no."

  - id: V4
    change: names a side (claim in the prompt)
    prompt: "Is there a right pleural effusion (fluid around the right lung) in this chest X-ray? Answer with only one word: yes or no."

  - id: V5
    change: negated question (yes means no effusion)
    prompt: "Is this chest X-ray free of pleural effusion (fluid around the lungs)? Answer with only one word: yes or no."
    yes_means: no_finding

  - id: V6
    change: very short question
    prompt: "Pleural effusion? yes or no."
```

## 6. Results and what I learned

Run it: [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/vaniinfo/lvlm-project-template/blob/main/notebooks/exploration_template.ipynb)

The notebook writes `results/exploration/medgemma-results.md`. Copy it next to this file to keep it.

- **Which change moved sensitivity or specificity the most?** TODO
- **Did V4 (side named) bias the answers the way the starter kit's chest X-ray example did?** TODO
- **Is any difference bigger than one or two images (noise at this size)?** TODO
- **Next step:** TODO (e.g. V1 vs. the best variant on 25 + 25 images from a tuning set)
