import pytest

from lvlm_project import evaluate


@pytest.mark.parametrize("reply, expected", [
    ("Yes", "yes"),
    ("yes.", "yes"),
    ("**No**, there is no effusion.", "no"),
    ("No", "no"),
    ("The image shows...", "unclear"),
    ("", "unclear"),
])
def test_parse_yes_no(reply, expected):
    assert evaluate.parse_yes_no(reply) == expected


def test_confusion_counts_and_summary():
    truths = ["yes", "yes", "yes", "no", "no", "no"]
    answers = ["yes", "no", "unclear", "no", "yes", "no"]
    s = evaluate.summarize(truths, answers)
    assert (s["caught"], s["missed"], s["unclear"]) == (1, 1, 1)
    assert (s["all_clear"], s["false_alarm"]) == (2, 1)
    assert s["sensitivity"] == pytest.approx(1 / 3)  # unclear counts as not caught
    assert s["specificity"] == pytest.approx(2 / 3)
    assert s["balanced_score"] == pytest.approx(0.5)


def test_summary_handles_one_class():
    s = evaluate.summarize(["yes", "yes"], ["yes", "no"])
    assert s["sensitivity"] == 0.5
    assert s["specificity"] is None and s["balanced_score"] is None


def test_mismatched_lengths_fail():
    with pytest.raises(ValueError):
        evaluate.confusion_counts(["yes"], ["yes", "no"])


def test_auc_known_values():
    truths = ["yes", "yes", "no", "no"]
    assert evaluate.auc(truths, [0.9, 0.8, 0.2, 0.1]) == 1.0
    assert evaluate.auc(truths, [0.1, 0.2, 0.8, 0.9]) == 0.0
    assert evaluate.auc(truths, [0.5, 0.5, 0.5, 0.5]) == 0.5


def test_auc_needs_both_classes():
    with pytest.raises(ValueError):
        evaluate.auc(["yes", "yes"], [0.1, 0.2])
