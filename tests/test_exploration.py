from pathlib import Path

import pytest
import yaml

from lvlm_project import exploration as ex

ROOT = Path(__file__).resolve().parent.parent


def test_plan_parses_and_colipri_is_enabled():
    plan = ex.load_plan(ROOT / "exploration" / "exploration-plan.md")
    names = [m["name"] for m in ex.enabled_models(plan)]
    assert names == ["COLIPRI"]


def test_every_enabled_model_has_a_valid_prompt_test():
    plan = ex.load_plan(ROOT / "exploration" / "exploration-plan.md")
    for m in ex.enabled_models(plan):
        assert m["runner"] in ex.RUNNERS
        test = ex.load_prompt_test(ROOT / m["prompt_test"])
        assert test["kind"] == m["kind"]


def test_colipri_example_has_the_expected_variants():
    test = ex.load_prompt_test(ROOT / "exploration" / "examples" / "colipri-prompt-test.md")
    ids = [v["id"] for v in test["variants"]]
    assert ids == [f"V{i}" for i in range(1, 9)]
    v3 = test["variants"][2]
    assert sorted(v3["captions"]) == sorted(test["variants"][0]["captions"])  # V3 = V1 reordered


def test_template_yaml_block_is_valid_yaml():
    block = ex.read_yaml_block(ROOT / "exploration" / "prompt-test-template.md")
    assert block["variants"][0]["id"] == "V1"


def write_test(tmp_path, body):
    path = tmp_path / "test.md"
    path.write_text("# test\n\n```yaml\n" + yaml.safe_dump(body) + "```\n")
    return path


def test_prompt_test_rejects_bad_variants(tmp_path):
    with pytest.raises(ValueError, match="at least 2 captions"):
        ex.load_prompt_test(write_test(tmp_path, {"kind": "matching", "variants": [
            {"id": "V1", "change": "x", "captions": ["only one"], "positive": None}]}))
    with pytest.raises(ValueError, match="one of its captions"):
        ex.load_prompt_test(write_test(tmp_path, {"kind": "matching", "variants": [
            {"id": "V1", "change": "x", "captions": ["a", "b"], "positive": "c"}]}))
    with pytest.raises(ValueError, match="needs a prompt"):
        ex.load_prompt_test(write_test(tmp_path, {"kind": "talking", "variants": [{"id": "V1", "change": "x"}]}))
    with pytest.raises(ValueError, match="unique ids"):
        ex.load_prompt_test(write_test(tmp_path, {"kind": "talking", "variants": [
            {"id": "V1", "prompt": "a"}, {"id": "V1", "prompt": "b"}]}))


MODEL = {"name": "Demo", "hf_id": "demo/model", "sample_data": "data/sample", "prompt_test": "x.md"}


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


def test_render_talking_uses_shared_scoring():
    test = {"kind": "talking", "variants": [{"id": "V1", "change": "baseline", "prompt": "Q?"}]}
    rows = [
        {"variant": "V1", "image": "a.png", "truth": "yes", "reply": "Yes.", "answer": "yes"},
        {"variant": "V1", "image": "b.png", "truth": "no", "reply": "Yes | maybe", "answer": "yes"},
    ]
    text = ex.render_results(MODEL, test, rows)
    assert "| V1 | baseline | 100% | 0% | 0 |" in text
    assert "Yes / maybe" in text  # a pipe in a reply must not break the table
