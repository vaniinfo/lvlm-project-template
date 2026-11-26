from pathlib import Path

from lvlm_project import run_experiment

ROOT = Path(__file__).resolve().parent.parent


def test_example_config_builds_the_expected_prompt():
    config = run_experiment.load_config(ROOT / "configs" / "example.yaml")
    question = run_experiment.build_question(config)
    assert question == ("Is there a pleural effusion (fluid around the lungs) in this chest X-ray? "
                        "Answer with only one word: yes or no.")
    for key in ("model_id", "labels_csv", "images_dir", "per_class", "confirm_fraction", "seed"):
        assert key in config
