"""The README's latest-run table is rendered from eval/results.json, and only that block changes."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import readme_eval


def results() -> dict:
    rows = [{"type": "filings"}] * 16 + [{"type": "fraud"}] * 4 + [{"type": "out_of_scope"}] * 2
    summary = {
        "questions": 22, "errors": 0, "passed": 18, "filings_pass_rate": 0.812,
        "citation_precision": 1.0, "out_of_scope_pass_rate": 1.0,
        "fraud_exact_arguments_rate": 0.75, "quotes_from_model": 37, "quotes_selected": 10,
        "median_seconds": 102.1, "p90_seconds": 233.4,
    }  # fmt: skip
    return {"model": "qwen2.5:3b", "summary": summary, "rows": rows}


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    (tmp_path / "eval").mkdir()
    (tmp_path / "eval" / "results.json").write_text(json.dumps(results()), encoding="utf-8")
    (tmp_path / "README.md").write_text(
        "# Title\n\n<!-- LATEST:START -->\n17 of 22\n<!-- LATEST:END -->\n\n### History\n",
        encoding="utf-8",
    )
    return tmp_path


def test_renders_counts_per_question_type_and_keeps_the_rest(repo):
    readme_eval.main(["45235309396", "--commit", "e0bd06eb504", "--date", "2026-11-23"], root=repo)
    text = (repo / "README.md").read_text(encoding="utf-8")
    assert text.startswith("# Title\n\n<!-- LATEST:START -->\nLatest eval run [45235309396]")
    assert text.endswith("<!-- LATEST:END -->\n\n### History\n")
    assert "| **Questions passed** | **18 of 22** |" in text
    assert "expected evidence cited) | 13 of 16 (81%) |" in text
    assert "anything | 2 of 2 |" in text
    assert "stated transaction | 3 of 4 |" in text
    assert "| 37 / 10 |" in text and "| 102 s / 233 s |" in text
    assert "(2026-11-23, commit [e0bd06e]" in text


def test_missing_markers_fail(repo):
    (repo / "README.md").write_text("# Title\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        readme_eval.main(["1", "--commit", "abc"], root=repo)


def test_runs_that_measured_faithfulness_show_it(repo):
    data = results()
    data["summary"]["faithful_rate"] = 0.909
    for i, r in enumerate(data["rows"]):
        data["rows"][i] = {**r, "score": {"faithful": i not in (3, 17)}}
    (repo / "eval" / "results.json").write_text(json.dumps(data), encoding="utf-8")
    readme_eval.main(["1", "--commit", "abc"], root=repo)
    assert "against the model's) | 20 of 22 |" in (repo / "README.md").read_text(encoding="utf-8")
