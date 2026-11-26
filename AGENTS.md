# Instructions for AI coding agents

This file tells any AI coding agent (Claude Code, Codex, Cursor, Copilot and others) how to work in this repo.
Read it fully before making changes. Then read the files it points to.

## 1. Who you are working with

Read `docs/persona.md`. In short: you are helping a high school or early college student do real medical-imaging
research. Explain what you are about to do in plain words before you do it, and keep changes small enough
for them to follow.

## 2. What this project is

Read `docs/project.md`. It holds the research question, the model, the dataset and what "success" means.
If that file still has blank `TODO` fields, ask the student to fill them in before writing much code.

## 3. Rules you must never break

These come from `docs/data-rules.md`. They protect real patients and they are not optional.

- **Never commit medical images, scan files or patient data.** `data/` and `results/` are git-ignored for this reason.
  Never change `.gitignore` to let them in, and never use `git add -f` on them.
- **Never send images or patient data to an outside service** (an online API, a web upload, a paste site).
  Models run locally or on the student's own Colab/GPU session.
- **Split by patient, not by image.** One patient's images all go into the same set. Use `split_by_patient`
  in `src/lvlm_project/data.py`; do not write a new split.
- **Never commit secrets.** Access tokens go in a `.env` file or the environment, never in code.
- **Never claim clinical accuracy.** This is research practice. Results describe this test set only.

If a request would break one of these rules, stop and explain why instead of doing it.

## 4. How to score results

Read `docs/evaluation.md` before touching anything that measures results. The key points:

- Choose settings (prompts, cutoffs) on the **tuning set**. Report the final number on the **confirm set**, once.
- Always report sensitivity, specificity and the counts behind them, not accuracy alone.
- Use `src/lvlm_project/evaluate.py` for every metric, so all experiments are scored the same way.
- Log every prompt version you try in `experiments/prompt-log.md`. Wording changes can flip results.

## 5. How to run things

```bash
pip install -r requirements.txt        # the model and its libraries (needs a GPU to be quick)
pip install -r requirements-dev.txt    # tests only, no GPU needed
pytest                                 # run the tests; they must pass before you finish
python -m lvlm_project.run_experiment --config configs/example.yaml   # one experiment
```

To explore models before experimenting, see `exploration/README.md`: the plan file lists which models
to try, and each model's test file lists the wordings or settings. Keep the YAML block format in those files;
`src/lvlm_project/exploration.py` reads it.

Run `pytest` after every change to `src/`. Add a test in `tests/` for any new function that does math,
splitting or parsing.

## 6. Where things go

| Folder | What goes there |
|---|---|
| `src/lvlm_project/` | Reusable code: loading data, asking the model, scoring |
| `tests/` | Tests for that code. Use small made-up data, never real scans |
| `configs/` | One YAML file per experiment setup (model, prompt, data paths) |
| `exploration/` | The exploration plan (which models first), each model's test file and its results file |
| `experiments/` | The prompt log and short write-ups of what you tried |
| `notebooks/` | Exploration only. Move anything you reuse into `src/` |
| `data/` | Images and labels, on your machine only (git-ignored) |
| `results/` | Model answers and scores (git-ignored) |

## 7. How to work

- Before a big step (downloading a model, running on a full dataset, adding a library), say what it costs
  in time and disk space and ask first.
- Prefer editing existing files over creating new ones. Keep functions short with docstrings.
- Run the model with `do_sample=False` so the same input gives the same answer every time.
- When you finish, say what changed, how you checked it, and what the student should look at.
