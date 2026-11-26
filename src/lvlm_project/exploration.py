"""Explore models before running real experiments.

Reads exploration/exploration-plan.md (which models) and each model's prompt test file (which wordings),
runs every wording on the sample data, and writes a results Markdown file in a fixed format.

Reading and writing are plain Python so they can be tested without a GPU. Model code is imported only
inside the runner functions.
"""

import re
from datetime import date
from pathlib import Path

import yaml

from lvlm_project import evaluate

YAML_BLOCK = re.compile(r"```yaml\s*\n(.*?)\n```", re.DOTALL)
KINDS = ("matching", "talking")


def read_yaml_block(path):
    """Return the first ```yaml block in a Markdown file as a dict."""
    text = Path(path).read_text()
    match = YAML_BLOCK.search(text)
    if not match:
        raise ValueError(f"{path} has no ```yaml block")
    return yaml.safe_load(match.group(1))


def load_plan(path="exploration/exploration-plan.md"):
    """Read the exploration plan and check each model entry."""
    plan = read_yaml_block(path)
    for model in plan.get("models", []):
        for key in ("name", "enabled", "kind", "runner", "sample_data", "prompt_test"):
            if key not in model:
                raise ValueError(f"model {model.get('name', '?')} in {path} is missing '{key}'")
        if model["kind"] not in KINDS:
            raise ValueError(f"model {model['name']}: kind must be 'matching' or 'talking'")
    return plan


def enabled_models(plan):
    return [m for m in plan.get("models", []) if m["enabled"]]


def load_prompt_test(path):
    """Read a prompt test file and check that every variant fits the model's kind."""
    test = read_yaml_block(path)
    kind = test.get("kind")
    if kind not in KINDS:
        raise ValueError(f"{path}: kind must be 'matching' or 'talking'")
    ids = [v.get("id") for v in test.get("variants", [])]
    if not ids or len(ids) != len(set(ids)):
        raise ValueError(f"{path}: variants need unique ids")
    for v in test["variants"]:
        if kind == "matching":
            captions = v.get("captions") or []
            if len(captions) < 2:
                raise ValueError(f"{path} {v['id']}: a matching variant needs at least 2 captions")
            if v.get("positive") is not None and v["positive"] not in captions:
                raise ValueError(f"{path} {v['id']}: 'positive' must be one of its captions, or null")
        elif not v.get("prompt"):
            raise ValueError(f"{path} {v['id']}: a talking variant needs a prompt")
    return test


# ---------- Runners: these load real models (GPU recommended) ----------

def run_colipri(model_cfg, test):
    """Score every caption list on each sample CT. Returns one row per (variant, image)."""
    import torch
    from colipri import ZeroShotImageClassificationPipeline, get_model, get_processor, load_sample_ct

    images = _colipri_images(model_cfg["sample_data"], load_sample_ct)
    model = get_model()
    if torch.cuda.is_available():
        model = model.cuda()
    pipeline = ZeroShotImageClassificationPipeline(model, get_processor())

    rows = []
    for v in test["variants"]:
        for image_name, image in images:
            scores = {r["label"]: r["score"] for r in pipeline(image, v["captions"])}
            rows.append({"variant": v["id"], "image": image_name, "scores": scores})
    return rows


def _colipri_images(sample_data, load_sample_ct):
    """[(name, image)] from 'builtin:colipri_sample_ct' or a folder of .nii/.nii.gz files."""
    if sample_data == "builtin:colipri_sample_ct":
        return [("colipri_sample_ct", load_sample_ct())]
    paths = sorted(Path(sample_data).glob("*.nii*"))
    if not paths:
        raise FileNotFoundError(f"no .nii or .nii.gz CT files in {sample_data}")
    return [(p.name, str(p)) for p in paths]


def run_hf_image_text(model_cfg, test):
    """Ask a talking model each prompt about each sample image. Returns one row per (variant, image)."""
    from lvlm_project import data
    from lvlm_project.model import VisionLanguageModel

    folder = Path(model_cfg["sample_data"])
    labels = data.load_labels(folder / "labels.csv")
    model = VisionLanguageModel(model_cfg["hf_id"], test.get("system_prompt"))
    rows = []
    for v in test["variants"]:
        for row in labels:
            reply = model.ask(folder / "images" / row["image"], v["prompt"])
            rows.append({"variant": v["id"], "image": row["image"], "truth": row["label"],
                         "reply": reply, "answer": evaluate.parse_yes_no(reply)})
    return rows


RUNNERS = {"colipri": run_colipri, "hf_image_text": run_hf_image_text}


# ---------- Writing the results file ----------

def render_results(model_cfg, test, rows, run_info=None, note=None):
    """Turn result rows into the standard results Markdown file."""
    run_info = run_info or {}
    lines = [
        f"# Prompt results: {model_cfg['name']}",
        "",
    ]
    if note:
        lines += [f"> {note}", ""]
    lines += [
        "| | |",
        "|---|---|",
        f"| **Model** | {model_cfg['name']} (`{model_cfg.get('hf_id', '')}`), {test['kind']} model |",
        f"| **Finding** | {test.get('finding', '')} |",
        f"| **Sample data** | {model_cfg['sample_data']} ({_count(len({r['image'] for r in rows}), 'image')}) |",
        f"| **Prompt test** | `{model_cfg['prompt_test']}` |",
        f"| **Run date** | {run_info.get('date', date.today().isoformat())} |",
        f"| **Run on** | {run_info.get('device', 'not recorded')} |",
        "",
    ]
    if test["kind"] == "matching":
        lines += _render_matching(test, rows)
    else:
        lines += _render_talking(test, rows)
    lines += [
        "",
        "## What I noticed",
        "",
        "- Biggest change from the baseline: TODO",
        "- Surprises compared with my predictions: TODO",
        "- Worth a real experiment? TODO",
        "",
    ]
    return "\n".join(lines)


def _count(n, word):
    return f"{n} {word}" if n == 1 else f"{n} {word}s"


def _render_matching(test, rows):
    by_variant = {}
    for r in rows:
        by_variant.setdefault(r["variant"], []).append(r)
    baseline = None
    out = [
        "## Summary",
        "",
        "Score = how much the model favors the \"finding present\" caption, from 0% to 100%.",
        "Scores within one variant add up to 100%, so adding a caption changes the others.",
        "",
        "| Variant | What changed | Finding score | Change vs. V1 | Top caption |",
        "|---|---|---|---|---|",
    ]
    for v in test["variants"]:
        vr = by_variant.get(v["id"], [])
        if not vr:
            continue
        pos = v.get("positive")
        if pos is None:
            score_txt, delta_txt = "n/a (no finding caption)", ""
        else:
            score = sum(r["scores"][pos] for r in vr) / len(vr)
            if baseline is None:
                baseline = score
            score_txt = f"{score:.2%}"
            delta_txt = "baseline" if v["id"] == test["variants"][0]["id"] else f"{(score - baseline) * 100:+.2f} points"
        tops = [max(r["scores"], key=r["scores"].get) for r in vr]
        top = max(set(tops), key=tops.count)
        out.append(f"| {v['id']} | {v['change']} | {score_txt} | {delta_txt} | {top} |")
    out += ["", "## Every caption's score", ""]
    for v in test["variants"]:
        vr = by_variant.get(v["id"], [])
        if not vr:
            continue
        out.append(f"**{v['id']}: {v['change']}**")
        out.append("")
        out.append("| Caption | Score |")
        out.append("|---|---|")
        for caption in v["captions"]:
            s = sum(r["scores"][caption] for r in vr) / len(vr)
            mark = " (finding)" if caption == v.get("positive") else ""
            out.append(f"| {caption}{mark} | {s:.2%} |")
        out.append("")
    return out


def _render_talking(test, rows):
    out = [
        "## Summary",
        "",
        "| Variant | What changed | Sensitivity | Specificity | Unclear |",
        "|---|---|---|---|---|",
    ]
    for v in test["variants"]:
        vr = [r for r in rows if r["variant"] == v["id"]]
        if not vr:
            continue
        s = evaluate.summarize([r["truth"] for r in vr], [r["answer"] for r in vr])
        sens = "n/a" if s["sensitivity"] is None else f"{s['sensitivity']:.0%}"
        spec = "n/a" if s["specificity"] is None else f"{s['specificity']:.0%}"
        out.append(f"| {v['id']} | {v['change']} | {sens} | {spec} | {s['unclear']} |")
    out += ["", "## Every answer", "", "| Variant | Image | Truth | Answer | Reply |", "|---|---|---|---|---|"]
    for r in rows:
        reply = r["reply"].replace("|", "/").replace("\n", " ")
        out.append(f"| {r['variant']} | {r['image']} | {r['truth']} | {r['answer']} | {reply} |")
    return out


def run_model(model_cfg, results_dir="results/exploration", run_info=None):
    """Run one model's prompt test and save its results file. Returns the file path."""
    test = load_prompt_test(model_cfg["prompt_test"])
    runner = RUNNERS[model_cfg["runner"]]
    rows = runner(model_cfg, test)
    text = render_results(model_cfg, test, rows, run_info)
    out = Path(results_dir) / f"{model_cfg['name'].lower().replace(' ', '-')}-prompt-results.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)
    return out
