"""Explore models before running real experiments.

Reads exploration/exploration-plan.md (which models) and each model's test file (which wordings or settings),
runs every variant on the sample data, and writes a results Markdown file in a fixed format.

Three kinds of model are supported:
    matching      scores captions you give it (e.g. COLIPRI, used as a zero-shot classifier)
    segmentation  outlines structures; you vary its settings, not words (e.g. TotalSegmentator)
    talking       answers a question in words (e.g. MedGemma)

Reading and writing are plain Python so they can be tested without a GPU. Model code is imported only
inside the runner functions.
"""

import csv
import re
import time
from datetime import date
from pathlib import Path

import yaml

from lvlm_project import evaluate

YAML_BLOCK = re.compile(r"```yaml\s*\n(.*?)\n```", re.DOTALL)
KINDS = ("matching", "segmentation", "talking")

SAMPLE_CT = "builtin:sample_chest_ct"          # 3D Slicer's public chest CT (also COLIPRI's sample)
SAMPLE_CXR = "builtin:nih_effusion_sample"     # a few NIH ChestX-ray14 images: effusion vs. no finding


# ---------- Reading the plan and test files ----------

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
        for key in ("name", "category", "enabled", "kind", "runner", "sample_data", "test_file"):
            if key not in model:
                raise ValueError(f"model {model.get('name', '?')} in {path} is missing '{key}'")
        if model["kind"] not in KINDS:
            raise ValueError(f"model {model['name']}: kind must be one of {', '.join(KINDS)}")
    return plan


def enabled_models(plan):
    return [m for m in plan.get("models", []) if m["enabled"]]


def load_test(path):
    """Read a model's test file and check that every variant fits the model's kind."""
    test = read_yaml_block(path)
    kind = test.get("kind")
    if kind not in KINDS:
        raise ValueError(f"{path}: kind must be one of {', '.join(KINDS)}")
    ids = [v.get("id") for v in test.get("variants", [])]
    if not ids or len(ids) != len(set(ids)):
        raise ValueError(f"{path}: variants need unique ids")
    if kind == "segmentation" and not test.get("measures"):
        raise ValueError(f"{path}: a segmentation test needs 'measures' (what to measure in the masks)")
    for v in test["variants"]:
        if kind == "matching":
            captions = v.get("captions") or []
            if len(captions) < 2:
                raise ValueError(f"{path} {v['id']}: a matching variant needs at least 2 captions")
            if v.get("positive") is not None and v["positive"] not in captions:
                raise ValueError(f"{path} {v['id']}: 'positive' must be one of its captions, or null")
        elif kind == "talking":
            if not v.get("prompt"):
                raise ValueError(f"{path} {v['id']}: a talking variant needs a prompt")
            if v.get("yes_means", "finding") not in ("finding", "no_finding"):
                raise ValueError(f"{path} {v['id']}: yes_means must be 'finding' or 'no_finding'")
        elif not v.get("task"):
            raise ValueError(f"{path} {v['id']}: a segmentation variant needs a task")
    return test


# ---------- Sample data (downloaded on first use, kept in data/, never committed) ----------

def sample_chest_ct_path(dest="data/samples"):
    """Save 3D Slicer's public chest CT as NIfTI and return its path. Downloaded once."""
    out = Path(dest) / "sample_chest_ct.nii.gz"
    if not out.exists():
        import torchio as tio

        out.parent.mkdir(parents=True, exist_ok=True)
        tio.datasets.Slicer("CTChest").CT_chest.save(out)
    return out


NIH_LABELS_URL = ("https://nihcc.app.box.com/index.php?rm=box_download_shared_file"
                  "&vanity_name=ChestXray-NIHCC&file_id=f_219760887468")
NIH_IMAGES_URL = "https://nihcc.box.com/shared/static/vfk49d74nhbxq3nqjg0900w5nvkorp5c.gz"  # images_001


def nih_rows(labels_file, downloaded, finding="Effusion"):
    """Rows in this project's labels format: the finding = "yes", "No Finding" = "no", others skipped."""
    rows = []
    with open(labels_file, newline="") as f:
        for r in csv.DictReader(f):
            if r["Image Index"] not in downloaded:
                continue
            labels = r["Finding Labels"].split("|")
            label = "yes" if finding in labels else "no" if labels == ["No Finding"] else None
            if label:
                rows.append({"image": r["Image Index"], "patient_id": r["Patient ID"], "label": label})
    return rows


def nih_sample(dest="data/samples/nih_effusion", per_class=5, finding="Effusion", seed=42):
    """Build a small NIH ChestX-ray14 sample: `per_class` images with the finding and `per_class` with
    "No Finding", one image per patient. Downloads about 2 GB once (the first images_001 batch).

    Returns the folder, which holds images/ and labels.csv in this project's labels format.
    """
    import shutil
    import tarfile
    import urllib.request

    from lvlm_project.data import balanced_sample

    dest = Path(dest)
    if (dest / "labels.csv").exists():
        return dest
    cache = Path("data/nih")
    cache.mkdir(parents=True, exist_ok=True)
    labels_file = cache / "Data_Entry_2017_v2020.csv"
    if not labels_file.exists():
        urllib.request.urlretrieve(NIH_LABELS_URL, labels_file)
    images_dir = cache / "images"
    if not images_dir.exists():
        tar_path = cache / "images_001.tar.gz"
        print("Downloading about 2 GB of NIH chest X-rays (a few minutes) ...")
        urllib.request.urlretrieve(NIH_IMAGES_URL, tar_path)
        with tarfile.open(tar_path) as tar:
            try:
                tar.extractall(cache, filter="data")
            except TypeError:
                tar.extractall(cache)
        tar_path.unlink()

    rows = nih_rows(labels_file, {p.name for p in images_dir.glob("*.png")}, finding)
    picked = balanced_sample(rows, per_class, seed)
    (dest / "images").mkdir(parents=True, exist_ok=True)
    for r in picked:
        shutil.copy(images_dir / r["image"], dest / "images" / r["image"])
    with open(dest / "labels.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["image", "patient_id", "label"])
        writer.writeheader()
        writer.writerows(picked)
    return dest


def ct_inputs(sample_data):
    """[(name, path)] for a CT sample: the builtin sample CT or a folder of .nii/.nii.gz files."""
    if sample_data == SAMPLE_CT:
        return [("sample_chest_ct", sample_chest_ct_path())]
    paths = sorted(Path(sample_data).glob("*.nii*"))
    if not paths:
        raise FileNotFoundError(f"no .nii or .nii.gz CT files in {sample_data}")
    return [(p.name, p) for p in paths]


# ---------- Runners: these load real models (GPU recommended) ----------

def run_colipri(model_cfg, test):
    """Score every caption list on each sample CT. Returns one row per (variant, image)."""
    import torch
    from colipri import ZeroShotImageClassificationPipeline, get_model, get_processor, load_sample_ct

    if model_cfg["sample_data"] == SAMPLE_CT:
        images = [("sample_chest_ct", load_sample_ct())]   # COLIPRI's own loader (clips to -1000..1000 HU)
    else:
        images = [(name, str(path)) for name, path in ct_inputs(model_cfg["sample_data"])]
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


def mask_measures(labels, voxel_ml, names, measures, counted):
    """Volume (ml) and, where asked, number of separate pieces for each measure.

    labels: 3D array of label numbers; names: label number -> structure name;
    measures: measure name -> list of structure names. A measure the task doesn't segment gives None.
    """
    import numpy as np
    from scipy import ndimage

    out = {}
    for measure, structures in measures.items():
        ids = [i for i, n in names.items() if n in structures]
        if not ids:
            out[measure] = None
            continue
        mask = np.isin(labels, ids)
        count = int(ndimage.label(mask)[1]) if measure in counted else None
        out[measure] = {"ml": float(mask.sum()) * voxel_ml, "count": count}
    return out


def run_totalsegmentator(model_cfg, test):
    """Segment each sample CT with every settings variant and measure volumes (ml) and counts."""
    import numpy as np
    import torch
    from totalsegmentator.map_to_binary import class_map
    from totalsegmentator.python_api import totalsegmentator

    device = "gpu" if torch.cuda.is_available() else "cpu"
    rows = []
    for v in test["variants"]:
        for image_name, path in ct_inputs(model_cfg["sample_data"]):
            start = time.time()
            seg = totalsegmentator(str(path), None, ml=True, task=v["task"], fast=v.get("fast", False),
                                   fastest=v.get("fastest", False), roi_subset=v.get("roi_subset"),
                                   device=device, quiet=True)
            seconds = time.time() - start
            voxel_ml = float(np.prod(seg.header.get_zooms()[:3])) / 1000.0
            measures = mask_measures(np.asarray(seg.dataobj), voxel_ml, class_map[v["task"]],
                                     test["measures"], set(test.get("count", [])))
            rows.append({"variant": v["id"], "image": image_name, "seconds": seconds, "measures": measures})
    return rows


def finding_answer(reply, yes_means="finding"):
    """'yes' if the reply says the finding is present, 'no' if absent, else 'unclear'.

    For a negated question ("Is this X-ray free of effusion?") a "yes" means no finding, so it is flipped.
    """
    answer = evaluate.parse_yes_no(reply)
    if yes_means == "no_finding" and answer != "unclear":
        return "no" if answer == "yes" else "yes"
    return answer


def run_hf_image_text(model_cfg, test):
    """Ask a talking model each prompt about each sample image. Returns one row per (variant, image)."""
    from lvlm_project import data
    from lvlm_project.model import VisionLanguageModel

    if model_cfg["sample_data"] == SAMPLE_CXR:
        folder = nih_sample(per_class=model_cfg.get("sample_per_class", 5))
    else:
        folder = Path(model_cfg["sample_data"])
    labels = data.load_labels(folder / "labels.csv")
    model = VisionLanguageModel(model_cfg["hf_id"], test.get("system_prompt"))
    rows = []
    for v in test["variants"]:
        for row in labels:
            reply = model.ask(folder / "images" / row["image"], v["prompt"])
            rows.append({"variant": v["id"], "image": row["image"], "truth": row["label"],
                         "reply": reply, "answer": finding_answer(reply, v.get("yes_means", "finding"))})
    return rows


RUNNERS = {"colipri": run_colipri, "totalsegmentator": run_totalsegmentator, "hf_image_text": run_hf_image_text}


# ---------- Writing the results file ----------

def render_results(model_cfg, test, rows, run_info=None, note=None):
    """Turn result rows into the standard results Markdown file."""
    run_info = run_info or {}
    lines = [f"# Results: {model_cfg['name']}", ""]
    if note:
        lines += [f"> {note}", ""]
    n_images = len({r["image"] for r in rows})
    lines += [
        "| | |",
        "|---|---|",
        f"| **Model** | {model_cfg['name']} (`{model_cfg.get('hf_id', '')}`): {model_cfg.get('category', '')}, "
        f"{test['kind']} model |",
        f"| **Looking for** | {test.get('finding', '')} |",
        f"| **Sample data** | {model_cfg['sample_data']} ({n_images} image{'' if n_images == 1 else 's'}) |",
        f"| **Test file** | `{model_cfg['test_file']}` |",
        f"| **Run date** | {run_info.get('date', date.today().isoformat())} |",
        f"| **Run on** | {run_info.get('device', 'not recorded')} |",
        "",
    ]
    render = {"matching": _render_matching, "segmentation": _render_segmentation, "talking": _render_talking}
    lines += render[test["kind"]](test, rows)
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


def _by_variant(rows):
    grouped = {}
    for r in rows:
        grouped.setdefault(r["variant"], []).append(r)
    return grouped


def _render_matching(test, rows):
    by_variant = _by_variant(rows)
    first = test["variants"][0]["id"]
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
            delta_txt = "baseline" if v["id"] == first else f"{(score - baseline) * 100:+.2f} points"
        tops = [max(r["scores"], key=r["scores"].get) for r in vr]
        top = max(set(tops), key=tops.count)
        out.append(f"| {v['id']} | {v['change']} | {score_txt} | {delta_txt} | {top} |")
    out += ["", "## Every caption's score", ""]
    for v in test["variants"]:
        vr = by_variant.get(v["id"], [])
        if not vr:
            continue
        out += [f"**{v['id']}: {v['change']}**", "", "| Caption | Score |", "|---|---|"]
        for caption in v["captions"]:
            s = sum(r["scores"][caption] for r in vr) / len(vr)
            mark = " (finding)" if caption == v.get("positive") else ""
            out.append(f"| {caption}{mark} | {s:.2%} |")
        out.append("")
    return out


def _render_segmentation(test, rows):
    by_variant = _by_variant(rows)
    measures = list(test["measures"])
    counted = set(test.get("count", []))
    header, rule = "| Variant | What changed | Run time |", "|---|---|---|"
    for m in measures:
        header += f" {m} (ml) |"
        rule += "---|"
        if m in counted:
            header += f" {m} (count) |"
            rule += "---|"
    out = [
        "## Summary",
        "",
        "Volumes in millilitres (ml), averaged over the sample scans. Count = separate pieces found",
        "(for nodules, roughly the number of nodules). \"not in task\" = this setting doesn't segment it.",
        "",
        header,
        rule,
    ]
    for v in test["variants"]:
        vr = by_variant.get(v["id"], [])
        if not vr:
            continue
        line = f"| {v['id']} | {v['change']} | {sum(r['seconds'] for r in vr) / len(vr):.0f} s |"
        for m in measures:
            vals = [r["measures"][m] for r in vr]
            if any(x is None for x in vals):
                line += " not in task |" + (" |" if m in counted else "")
                continue
            line += f" {sum(x['ml'] for x in vals) / len(vals):.1f} |"
            if m in counted:
                line += f" {sum(x['count'] for x in vals) / len(vals):.1f} |"
        out.append(line)
    return out


def _render_talking(test, rows):
    out = [
        "## Summary",
        "",
        "| Variant | What changed | Sensitivity (caught) | Specificity (cleared) | Unclear |",
        "|---|---|---|---|---|",
    ]
    for v in test["variants"]:
        vr = [r for r in rows if r["variant"] == v["id"]]
        if not vr:
            continue
        s = evaluate.summarize([r["truth"] for r in vr], [r["answer"] for r in vr])
        sens = "n/a" if s["sensitivity"] is None else f"{s['sensitivity']:.0%} ({s['caught']}/{s['n_sick']})"
        spec = "n/a" if s["specificity"] is None else f"{s['specificity']:.0%} ({s['all_clear']}/{s['n_healthy']})"
        out.append(f"| {v['id']} | {v['change']} | {sens} | {spec} | {s['unclear']} |")
    out += ["", "## Every answer", "", "| Variant | Image | Truth | Answer | Reply |", "|---|---|---|---|---|"]
    for r in rows:
        reply = r["reply"].replace("|", "/").replace("\n", " ")
        out.append(f"| {r['variant']} | {r['image']} | {r['truth']} | {r['answer']} | {reply} |")
    return out


def run_model(model_cfg, results_dir="results/exploration", run_info=None):
    """Run one model's test file and save its results file. Returns the file path."""
    test = load_test(model_cfg["test_file"])
    rows = RUNNERS[model_cfg["runner"]](model_cfg, test)
    text = render_results(model_cfg, test, rows, run_info)
    out = Path(results_dir) / f"{model_cfg['name'].lower().replace(' ', '-')}-results.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)
    return out
