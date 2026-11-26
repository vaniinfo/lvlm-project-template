"""Score yes/no answers the same way in every experiment.

Every function works on plain lists, so it can be tested without a GPU or real images.
"""


def parse_yes_no(text):
    """Turn a model's reply into "yes", "no" or "unclear", using only its first word."""
    words = text.strip().lower().split()
    if not words:
        return "unclear"
    first = words[0].strip(".,!?:;*\"'()")
    return first if first in ("yes", "no") else "unclear"


def confusion_counts(truths, answers):
    """Count caught, missed, false alarms, correct all-clears and unclear answers.

    truths and answers are lists of "yes"/"no" ("unclear" is allowed in answers).
    """
    if len(truths) != len(answers):
        raise ValueError("truths and answers must be the same length")
    counts = {"caught": 0, "missed": 0, "false_alarm": 0, "all_clear": 0, "unclear": 0}
    for truth, answer in zip(truths, answers):
        if answer == "unclear":
            counts["unclear"] += 1
        elif truth == "yes":
            counts["caught" if answer == "yes" else "missed"] += 1
        else:
            counts["false_alarm" if answer == "yes" else "all_clear"] += 1
    return counts


def summarize(truths, answers):
    """Sensitivity, specificity, balanced score and the counts behind them.

    Unclear answers count as wrong: a model that won't answer has not caught anything.
    """
    c = confusion_counts(truths, answers)
    n_sick = sum(1 for t in truths if t == "yes")
    n_healthy = len(truths) - n_sick
    sensitivity = c["caught"] / n_sick if n_sick else None
    specificity = c["all_clear"] / n_healthy if n_healthy else None
    balanced = None
    if sensitivity is not None and specificity is not None:
        balanced = (sensitivity + specificity) / 2
    return {
        "n_images": len(truths),
        "n_sick": n_sick,
        "n_healthy": n_healthy,
        **c,
        "sensitivity": sensitivity,
        "specificity": specificity,
        "balanced_score": balanced,
    }


def auc(truths, scores):
    """Area under the ROC curve: the chance a random sick case scores above a random healthy one.

    0.5 is a coin flip, 1.0 is perfect. Ties count as half. Needs at least one sick and one healthy case.
    """
    sick = [s for t, s in zip(truths, scores) if t == "yes"]
    healthy = [s for t, s in zip(truths, scores) if t == "no"]
    if not sick or not healthy:
        raise ValueError("AUC needs at least one sick and one healthy case")
    wins = 0.0
    for s in sick:
        for h in healthy:
            wins += 1.0 if s > h else 0.5 if s == h else 0.0
    return wins / (len(sick) * len(healthy))


def format_summary(summary):
    """A short, readable report of a summary dict."""
    def pct(x):
        return "n/a" if x is None else f"{x:.0%}"
    return (
        f"{summary['n_images']} images ({summary['n_sick']} sick, {summary['n_healthy']} healthy)\n"
        f"  sensitivity {pct(summary['sensitivity'])}  "
        f"(caught {summary['caught']}, missed {summary['missed']})\n"
        f"  specificity {pct(summary['specificity'])}  "
        f"(all-clear {summary['all_clear']}, false alarms {summary['false_alarm']})\n"
        f"  unclear answers: {summary['unclear']}"
    )
