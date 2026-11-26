import pytest

from lvlm_project import data


def make_rows():
    """20 made-up patients, each with 1-3 images; even-numbered patients are sick."""
    rows = []
    for p in range(20):
        for k in range(1 + p % 3):
            rows.append({"image": f"p{p}_{k}.png", "patient_id": f"P{p}", "label": "yes" if p % 2 == 0 else "no"})
    return rows


def test_split_keeps_each_patient_in_one_set():
    tuning, confirm = data.split_by_patient(make_rows(), confirm_fraction=0.5, seed=1)
    tuning_patients = {r["patient_id"] for r in tuning}
    confirm_patients = {r["patient_id"] for r in confirm}
    assert not tuning_patients & confirm_patients
    assert len(tuning) + len(confirm) == len(make_rows())
    assert len(confirm_patients) == 10


def test_split_is_repeatable():
    assert data.split_by_patient(make_rows(), seed=7) == data.split_by_patient(make_rows(), seed=7)


def test_balanced_sample_one_image_per_patient():
    picked = data.balanced_sample(make_rows(), per_class=5, seed=3)
    assert sum(r["label"] == "yes" for r in picked) == 5
    assert sum(r["label"] == "no" for r in picked) == 5
    assert len({r["patient_id"] for r in picked}) == 10


def test_load_labels_checks_columns_and_values(tmp_path):
    good = tmp_path / "good.csv"
    good.write_text("image,patient_id,label\na.png,P1,Yes\nb.png,P2,no\n")
    rows = data.load_labels(good)
    assert [r["label"] for r in rows] == ["yes", "no"]

    missing = tmp_path / "missing.csv"
    missing.write_text("image,label\na.png,yes\n")
    with pytest.raises(ValueError, match="patient_id"):
        data.load_labels(missing)

    bad = tmp_path / "bad.csv"
    bad.write_text("image,patient_id,label\na.png,P1,maybe\n")
    with pytest.raises(ValueError, match="line 2"):
        data.load_labels(bad)
