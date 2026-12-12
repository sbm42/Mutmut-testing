import json

from ci.check_mutation_score import main
from ci.check_mutation_score import mutation_score


def test_mutation_score_uses_badge_formula() -> None:
    stats = {"killed": 80, "timeout": 5, "total": 100, "skipped": 0}
    assert mutation_score(stats) == 85.0


def test_main_passes_at_threshold(tmp_path) -> None:
    path = tmp_path / "stats.json"
    path.write_text(
        json.dumps({"killed": 80, "timeout": 5, "total": 100, "skipped": 5}),
        encoding="utf-8",
    )
    assert main(["--stats", str(path), "--min-score", "85"]) == 0


def test_main_fails_below_threshold(tmp_path) -> None:
    path = tmp_path / "stats.json"
    path.write_text(
        json.dumps({"killed": 70, "timeout": 5, "total": 100, "skipped": 5}),
        encoding="utf-8",
    )
    assert main(["--stats", str(path), "--min-score", "85"]) == 1
