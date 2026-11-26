# Prompt test: TODO model name

Copy this file for each model you explore (for example `exploration/medgemma-prompt-test.md`) and replace
every `TODO`. The notebook reads the YAML block in section 5, so keep its format.
A filled example: [`examples/colipri-prompt-test.md`](examples/colipri-prompt-test.md).

## 1. The model

| | |
|---|---|
| **Name and link** | TODO (model card or paper link) |
| **Kind** | TODO: **matching** (you give captions, it scores them) or **talking** (you ask, it answers in words) |
| **Scan type** | TODO (chest X-ray 2D / chest CT 3D / MRI) |
| **What you give it** | TODO (e.g. one image + a list of captions, or one image + a question) |
| **What it gives back** | TODO (e.g. a score per caption that adds up to 100%, or a sentence) |
| **Limits from its model card** | TODO (e.g. research only, trained on data from certain countries) |

## 2. Sample data

| | |
|---|---|
| **What** | TODO (how many cases, which finding) |
| **Source and access** | TODO (link; open, or needs credentialed access such as CITI) |
| **Do we know the right answer?** | TODO (yes, from labels / only roughly / no) |

With only a few cases you can study how stable the model is, not how accurate it is.

## 3. What stays fixed

Change only the wording between variants. Everything else stays the same:

- Same images and same preprocessing.
- Same settings: `do_sample=False` for talking models, so reruns give the same answer.
- TODO (anything else, e.g. same system prompt)

## 4. What you expect (write this before running)

| Variant | Prediction |
|---|---|
| TODO | TODO (e.g. "changing capitals should not change the score") |

Writing predictions first keeps you honest: a surprise is a finding.

## 5. Prompt variants

Change **one thing at a time** from the baseline. Ideas to test, pick the ones that fit your model:

- [ ] **Baseline:** the wording from the model card or paper
- [ ] **Capitalization:** same words, different capitals
- [ ] **Synonyms:** medical vs. plain words (pulmonary / lung)
- [ ] **Negation:** sentences that differ only by "no"
- [ ] **Order:** the same captions in a different order (matching models)
- [ ] **Extra option:** add a third caption (matching scores are shared, so watch what moves)
- [ ] **Claim in the prompt:** naming the answer you are checking, e.g. the side (talking models)
- [ ] **Report style:** a full sentence as a radiologist would write it
- [ ] **Laterality or location:** left vs. right

For a **matching** model, each variant is a list of captions plus which caption means "finding present"
(`positive`; use `null` if none does). For a **talking** model, each variant is one `prompt`.

```yaml
model: TODO model name
kind: TODO                 # matching or talking
finding: TODO              # e.g. lung nodules

variants:
  - id: V1
    change: baseline (wording from the model card)
    # matching models: list the captions and the one that means "finding present"
    captions: ["TODO no finding caption", "TODO finding caption"]
    positive: "TODO finding caption"
    # talking models: use a prompt instead of captions/positive
    # prompt: "TODO question? Answer with only one word: yes or no."

  - id: V2
    change: TODO (one change from V1)
    captions: ["TODO", "TODO"]
    positive: "TODO"
```

## 6. Results and what you learned

Results file: TODO (the notebook writes `results/exploration/<model>-prompt-results.md`; copy it next to this file to keep it)

- **Which wording changes moved the result the most?** TODO
- **Did any surprise you, compared with section 4?** TODO
- **Is this model worth a real experiment? Why?** TODO
- **Next step:** TODO
