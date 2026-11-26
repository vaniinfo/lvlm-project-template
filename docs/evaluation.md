# How to score results

Every experiment in this repo is scored the same way, so results can be compared.
The starter kit guide (section 4, "How results are scored") explains these ideas with pictures.

## Two sets of images

| Set | What it is for | How often you use it |
|---|---|---|
| **Tuning set** | Trying prompts, cutoffs and settings, and picking the best | As often as you like |
| **Confirm set** | Checking the winner on images it has never seen | Once, at the end |

If you pick the winner and grade it on the same images, the score is too optimistic. That is the most
common mistake in student projects.

Use at least 25 sick + 25 healthy images per set where you can. With 10 images, one lucky answer moves
the score by 10 points.

## What to report

For a yes/no finding, always report all of these, from `src/lvlm_project/evaluate.py`:

| Measure | Plain meaning |
|---|---|
| **Sensitivity** | Of the sick cases, how many did it catch? |
| **Specificity** | Of the healthy cases, how many did it correctly clear? |
| **Counts** | Caught, missed, false alarms, correct all-clears, and unclear answers |
| **AUC** (if you have confidence scores) | How well the scores rank sick above healthy, from 0.5 (coin flip) to 1.0 |

Accuracy alone hides problems: a model that always says "no" can look accurate when most cases are healthy.

## Prompt testing is part of the experiment

Small wording changes can flip a model's answer. Two real examples from our projects:

- Naming the side ("Locate **right** pleural effusion") made a chest X-ray model box the wrong side.
  When you use a model to check a claim, don't put the claim in the prompt.
- Changing "atelectasis" to "Atelectasis" flipped a CT model's answer from Yes to No.

So: fix the exact prompt text in your config, change one thing at a time, run each version on the tuning set,
and log every version in `experiments/prompt-log.md`.

## Make runs repeatable

- Use `do_sample=False` so the same input gives the same answer.
- Use a fixed random seed for sampling and splitting (the configs do this).
- Keep the config file for every result you report.
