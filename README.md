# LVLM Project Template

A starting point for your own research project with large vision-language models (LVLMs) on medical scans,
for students in the [Duong Lab](https://sites.einsteinmed.edu/duong-lab). It comes with working starter code
and the context files an AI coding agent (Claude Code, Codex, Cursor and others) needs to help you well.

**Before you start:**
1. Finish the [Duong Lab research onboarding VLM path](https://sites.google.com/view/research-onboarding-duong-lab/aillmvlm-path/vlm).
2. Read the [LVLM starter kit guide](https://github.com/vaniinfo/lvlm-starter-kit) and run its MedGemma practice notebook.

## Start your project

1. Click **Use this template → Create a new repository** at the top of this page. Give it your project's name.
2. Clone your new repo and open it in your coding tool.
3. Fill in [`docs/project.md`](docs/project.md): your question, model, dataset and what success means.
4. Read [`docs/data-rules.md`](docs/data-rules.md). It is short and it matters.
5. Put your images and labels in `data/` (see [`data/README.md`](data/README.md)). They stay on your machine.
6. Run the tests, then your first experiment:

```bash
pip install -r requirements-dev.txt && pytest          # quick check, no GPU needed
pip install -r requirements.txt                         # the model's libraries
python -m lvlm_project.run_experiment --config configs/example.yaml --dry-run   # check data, no model
python -m lvlm_project.run_experiment --config configs/example.yaml             # run it
```

## What's inside

```
.
├── AGENTS.md              ← rules and context for any AI coding agent
├── CLAUDE.md              ← the same, loaded automatically by Claude Code
├── docs/
│   ├── persona.md         ← how the agent should work with you
│   ├── project.md         ← YOUR project: fill this in first
│   ├── data-rules.md      ← patient data rules (not optional)
│   └── evaluation.md      ← how every result is scored
├── configs/example.yaml   ← one experiment: model, exact prompt, data paths, seed
├── src/lvlm_project/
│   ├── data.py            ← load labels, split by patient, pick balanced samples
│   ├── model.py           ← ask the model about one image
│   ├── evaluate.py        ← sensitivity, specificity, counts, AUC
│   └── run_experiment.py  ← runs a config and saves answers + scores
├── tests/                 ← tests on made-up data; run with pytest
├── experiments/prompt-log.md   ← every prompt version you try, with its scores
├── notebooks/             ← exploration
└── data/  results/        ← on your machine only (git-ignored)
```

## Working with an AI coding agent

The agent reads `AGENTS.md` (or `CLAUDE.md` in Claude Code) when it starts. Those files point it to your
project, the data rules and the scoring rules, so you don't have to repeat them every time.

Good first requests:
- "Read docs/project.md and tell me what you understand my project to be."
- "Run a dry run of configs/example.yaml and explain what it will do."
- "Make a copy of the config with a new prompt that defines the finding first, and log it in the prompt log."

You are still the researcher. Read what the agent changes, run the tests, and ask it to explain anything unclear.

## Ground rules

- No patient images, labels or results in git. Ever.
- Tune on the tuning set; report the confirm set once.
- Log every prompt you try. Small wording changes can flip results.
- These are research experiments, not diagnoses.
