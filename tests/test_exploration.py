from pathlib import Path

import numpy as np
import pytest
import yaml

from lvlm_project import exploration as ex

ROOT = Path(__file__).resolve().parent.parent
PLAN = ROOT / "exploration" / "exploration-plan.md"


def test_plan_has_one_model_per_category():
    plan = ex.load_plan(PLAN)
    assert {m["category"]: m["name"] for m in ex.enabled_models(plan)} == {
        "classifier": "COLIPRI", "segmentation": "TotalSegmentator", "VLM": "MedGemma"}


def test_every_enabled_model_has_a_valid_test_file():
    for m in ex.enabled_models(ex.load_plan(PLAN)):
        assert m["runner"] in ex.RUNNERS
        test = ex.load_test(ROOT / m["test_file"])
        assert test["kind"] == m["kind"]


def test_template_starter_block_is_runnable():
    test = ex.load_test(ROOT / "exploration" / "prompt-test-template.md")
    assert test["kind"] == "talking" and test["variants"][2]["yes_means"] == "no_finding"


def test_colipri_example_v3_is_v1_reordered():
    test = ex.load_test(ROOT / "exploration" / "examples" / "colipri-prompt-test.md")
    assert [v["id"] for v in test["variants"]] == [f"V{i}" for i in range(1, 9)]
    assert sorted(test["variants"][2]["captions"]) == sorted(test["variants"][0]["captions"])


def test_totalsegmentator_example_never_combines_lung_nodules_with_fast():
    test = ex.load_test(ROOT / "exploration" / "examples" / "totalsegmentator-settings-test.md")
    for v in test["variants"]:
        if v["task"] == "lung_nodules":
            assert not v.get("fast") and not v.get("fastest")  # TotalSegmentator refuses this


def write_test(tmp_path, body):
    path = tmp_path / "test.md"
    path.write_text("# test\n\n```yaml\n" + yaml.safe_dump(body) + "```\n")
    return path


@pytest.mark.parametrize("body, message", [
    ({"kind": "matching", "variants": [{"id": "V1", "captions": ["one"], "positive": None}]}, "at least 2 captions"),
    ({"kind": "matching", "variants": [{"id": "V1", "captions": ["a", "b"], "positive": "c"}]}, "one of its captions"),
    ({"kind": "talking", "variants": [{"id": "V1"}]}, "needs a prompt"),
    ({"kind": "talking", "variants": [{"id": "V1", "prompt": "q", "yes_means": "maybe"}]}, "yes_means"),
    ({"kind": "talking", "variants": [{"id": "V1", "prompt": "a"}, {"id": "V1", "prompt": "b"}]}, "unique ids"),
    ({"kind": "segmentation", "variants": [{"id": "S1", "task": "total"}]}, "needs 'measures'"),
    ({"kind": "segmentation", "measures": {"x": ["y"]}, "variants": [{"id": "S1"}]}, "needs a task"),
    ({"kind": "guessing", "variants": [{"id": "V1"}]}, "kind must be"),
])
def test_bad_test_files_are_rejected(tmp_path, body, message):
    with pytest.raises(ValueError, match=message):
        ex.load_test(write_test(tmp_path, body))


@pytest.mark.parametrize("reply, yes_means, expected", [
    ("Yes.", "finding", "yes"),
    ("No", "finding", "no"),
    ("Yes.", "no_finding", "no"),     # "Is it free of effusion?" "Yes" = no effusion
    ("No", "no_finding", "yes"),
    ("Effusion present", "no_finding", "unclear"),
])
def test_finding_answer_flips_negated_questions(reply, yes_means, expected):
    assert ex.finding_answer(reply, yes_means) == expected


def test_mask_measures_volumes_counts_and_missing_structures():
    labels = np.zeros((10, 10, 10), np.uint8)
    labels[0:5, :, :] = 1          # lung: 500 voxels
    labels[7, 7, 7] = 2            # two separate nodules, 1 + 8 voxels
    labels[8:10, 0:2, 0:2] = 2
    names = {1: "lung", 2: "lung_nodules"}
    measures = {"lungs": ["lung", "lung_upper_lobe_left"], "nodules": ["lung_nodules"], "heart": ["heart"]}
    out = ex.mask_measures(labels, voxel_ml=0.008, names=names, measures=measures, counted={"nodules"})
    assert out["lungs"] == {"ml": pytest.approx(4.0), "count": None}
    assert out["nodules"] == {"ml": pytest.approx(0.072), "count": 2}
    assert out["heart"] is None


def test_nih_rows_keeps_finding_and_no_finding_only(tmp_path):
    labels = tmp_path / "labels.csv"
    labels.write_text("Image Index,Finding Labels,Patient ID\n"
                      "a.png,Effusion|Mass,1\nb.png,No Finding,2\nc.png,Mass,3\nd.png,Effusion,4\n")
    rows = ex.nih_rows(labels, downloaded={"a.png", "b.png", "c.png"})
    assert rows == [{"image": "a.png", "patient_id": "1", "label": "yes"},
                    {"image": "b.png", "patient_id": "2", "label": "no"}]


MODEL = {"name": "Demo", "category": "test", "hf_id": "demo/model", "sample_data": "data/sample", "test_file": "x.md"}


def test_render_matching_scores_and_baseline_change():
    test = {"kind": "matching", "finding": "nodules", "variants": [
        {"id": "V1", "change": "baseline", "captions": ["no", "yes"], "positive": "yes"},
        {"id": "V2", "change": "extra caption", "captions": ["no", "yes", "other"], "positive": "yes"},
        {"id": "V3", "change": "side", "captions": ["left", "right"], "positive": None}]}
    rows = [
        {"variant": "V1", "image": "a", "scores": {"no": 0.2, "yes": 0.8}},
        {"variant": "V2", "image": "a", "scores": {"no": 0.2, "yes": 0.6, "other": 0.2}},
        {"variant": "V3", "image": "a", "scores": {"left": 0.3, "right": 0.7}},
    ]
    text = ex.render_results(MODEL, test, rows, {"date": "2026-01-01", "device": "test"})
    assert "| V1 | baseline | 80.00% | baseline | yes |" in text
    assert "| V2 | extra caption | 60.00% | -20.00 points | yes |" in text
    assert "| V3 | side | n/a (no finding caption) |  | right |" in text
    assert "(1 image)" in text


def test_render_segmentation_table():
    test = {"kind": "segmentation", "measures": {"lungs": ["lung"], "nodules": ["lung_nodules"]},
            "count": ["nodules"], "variants": [{"id": "S1", "change": "fast", "task": "total"},
                                               {"id": "S2", "change": "nodules", "task": "lung_nodules"}]}
    rows = [
        {"variant": "S1", "image": "ct", "seconds": 12.4, "measures": {"lungs": {"ml": 4500.0, "count": None}, "nodules": None}},
        {"variant": "S2", "image": "ct", "seconds": 40.0,
         "measures": {"lungs": {"ml": 4420.5, "count": None}, "nodules": {"ml": 1.25, "count": 3}}},
    ]
    text = ex.render_results(MODEL, test, rows)
    assert "| Variant | What changed | Run time | lungs (ml) | nodules (ml) | nodules (count) |" in text
    assert "| S1 | fast | 12 s | 4500.0 | not in task | |" in text
    assert "| S2 | nodules | 40 s | 4420.5 | 1.2 | 3.0 |" in text


def test_render_talking_uses_shared_scoring():
    test = {"kind": "talking", "variants": [{"id": "V1", "change": "baseline", "prompt": "Q?"}]}
    rows = [
        {"variant": "V1", "image": "a.png", "truth": "yes", "reply": "Yes.", "answer": "yes"},
        {"variant": "V1", "image": "b.png", "truth": "no", "reply": "Yes | maybe", "answer": "yes"},
    ]
    text = ex.render_results(MODEL, test, rows)
    assert "| V1 | baseline | 100% (1/1) | 0% (0/1) | 0 |" in text
    assert "Yes / maybe" in text  # a pipe in a reply must not break the table
