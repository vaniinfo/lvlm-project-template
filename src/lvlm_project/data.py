"""Load labels and split images into tuning and confirm sets, keeping each patient in one set.

The labels file is a CSV with one row per image and these columns:
    image       file name inside the images folder, e.g. 00000013_005.png
    patient_id  the same for every image of one patient
    label       "yes" if the finding is present, "no" if not
"""

import csv
import random
from collections import defaultdict
from pathlib import Path

REQUIRED_COLUMNS = ("image", "patient_id", "label")


def load_labels(path):
    """Read the labels CSV and check that every row is usable."""
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise ValueError(f"{path} has no rows")
    missing = [c for c in REQUIRED_COLUMNS if c not in rows[0]]
    if missing:
        raise ValueError(f"{path} is missing columns: {', '.join(missing)}")
    for i, row in enumerate(rows, start=2):  # line 1 is the header
        row["label"] = row["label"].strip().lower()
        if row["label"] not in ("yes", "no"):
            raise ValueError(f"{path} line {i}: label must be 'yes' or 'no', got {row['label']!r}")
    return rows


def split_by_patient(rows, confirm_fraction=0.5, seed=42):
    """Split rows into (tuning, confirm) so that no patient appears in both.

    Patients are shuffled with a fixed seed, so the same input always gives the same split.
    """
    by_patient = defaultdict(list)
    for row in rows:
        by_patient[row["patient_id"]].append(row)
    patients = sorted(by_patient)
    random.Random(seed).shuffle(patients)

    n_confirm = round(len(patients) * confirm_fraction)
    confirm_ids = set(patients[:n_confirm])
    tuning = [r for p in patients if p not in confirm_ids for r in by_patient[p]]
    confirm = [r for p in patients if p in confirm_ids for r in by_patient[p]]
    return tuning, confirm


def balanced_sample(rows, per_class, seed=42):
    """Pick up to `per_class` "yes" rows and `per_class` "no" rows, one image per patient."""
    rng = random.Random(seed)
    picked = []
    for label in ("yes", "no"):
        seen_patients = set()
        candidates = [r for r in rows if r["label"] == label]
        rng.shuffle(candidates)
        for row in candidates:
            if row["patient_id"] in seen_patients:
                continue
            seen_patients.add(row["patient_id"])
            picked.append(row)
            if len(seen_patients) == per_class:
                break
    return picked


def image_path(images_dir, row):
    """Full path to a row's image file."""
    return Path(images_dir) / row["image"]
