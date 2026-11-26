"""Run one experiment from a config file and save the answers and scores.

Example:
    python -m lvlm_project.run_experiment --config configs/example.yaml
    python -m lvlm_project.run_experiment --config configs/example.yaml --set confirm

Answers go to results/<run name>/answers.csv and scores to results/<run name>/summary.json,
together with a copy of the config, so every number can be traced back to its exact prompt.
"""

import argparse
import csv
import json
import shutil
from datetime import datetime
from pathlib import Path

import yaml

from lvlm_project import data, evaluate


def load_config(path):
    with open(path) as f:
        return yaml.safe_load(f)


def build_question(config):
    """The exact prompt text. Changing it is a new prompt version: log it in experiments/prompt-log.md."""
    return config["prompt"].format(finding=config["finding"]).strip()


def main():
    parser = argparse.ArgumentParser(description="Run one experiment.")
    parser.add_argument("--config", required=True)
    parser.add_argument("--set", choices=["tuning", "confirm"], default="tuning",
                        help="tune on 'tuning'; use 'confirm' once, at the very end")
    parser.add_argument("--dry-run", action="store_true",
                        help="check the data and print the plan without loading the model")
    args = parser.parse_args()

    config = load_config(args.config)
    rows = data.load_labels(config["labels_csv"])
    tuning, confirm = data.split_by_patient(rows, config["confirm_fraction"], config["seed"])
    pool = tuning if args.set == "tuning" else confirm
    chosen = data.balanced_sample(pool, config["per_class"], config["seed"])
    question = build_question(config)

    for label in ("yes", "no"):
        n = sum(1 for r in chosen if r["label"] == label)
        if n < config["per_class"]:
            print(f"Warning: only {n} '{label}' patients available in the {args.set} set "
                  f"(asked for {config['per_class']}). Scores will be less reliable.")
    print(f"Set: {args.set}  |  images: {len(chosen)}  |  model: {config['model_id']}")
    print(f"Prompt: {question!r}")
    if args.dry_run:
        return

    from lvlm_project.model import VisionLanguageModel

    model = VisionLanguageModel(config["model_id"], config.get("system_prompt"), config.get("max_new_tokens", 20))
    truths, answers, records = [], [], []
    for i, row in enumerate(chosen, start=1):
        reply = model.ask(data.image_path(config["images_dir"], row), question)
        answer = evaluate.parse_yes_no(reply)
        truths.append(row["label"])
        answers.append(answer)
        records.append([row["image"], row["patient_id"], row["label"], answer, reply])
        print(f"[{i}/{len(chosen)}] {row['image']}: truth={row['label']} model={answer}")

    summary = evaluate.summarize(truths, answers)
    summary.update({"set": args.set, "prompt": question, "model_id": config["model_id"]})

    run_name = f"{datetime.now():%Y%m%d-%H%M%S}-{config.get('name', 'run')}-{args.set}"
    out = Path(config.get("results_dir", "results")) / run_name
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "answers.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["image", "patient_id", "truth", "answer", "raw_reply"])
        writer.writerows(records)
    (out / "summary.json").write_text(json.dumps(summary, indent=2))
    shutil.copy(args.config, out / "config.yaml")

    print()
    print(evaluate.format_summary(summary))
    print(f"\nSaved to {out}. Add this prompt version to experiments/prompt-log.md.")


if __name__ == "__main__":
    main()
