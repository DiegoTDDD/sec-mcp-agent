"""Write the README's latest-run table from the eval run's own results.

    python scripts/readme_eval.py RUN_ID --commit SHA [--date YYYY-MM-DD]

Reads eval/results.json and replaces the block between <!-- LATEST:START --> and
<!-- LATEST:END --> in README.md. Nothing outside the markers changes.
"""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
START, END = "<!-- LATEST:START -->", "<!-- LATEST:END -->"
REPO = "https://github.com/DiegoTDDD/sec-mcp-agent"


def count(rows: list[dict], kind: str, rate: float | None) -> str:
    n = sum(r["type"] == kind for r in rows)
    if not n or rate is None:
        return "n/a"
    return f"{round(rate * n)} of {n}"


def faithful_rows(s: dict, rows: list[dict]) -> list[str]:
    """The faithfulness rows, for runs that measured it (from run 8 on)."""
    if s.get("faithful_rate") is None:
        return []
    done = sum("faithful" in r["score"] for r in rows)
    ok = sum(bool(r["score"].get("faithful")) for r in rows)
    return [
        "| Faithful answers (every number in the answer is in a source; no fraud verdict stated "
        f"against the model's) | {ok} of {done} |",
    ]


def render(results: dict, run_id: str, commit: str, date: str) -> str:
    s, rows = results["summary"], results["rows"]
    filings = count(rows, "filings", s["filings_pass_rate"])
    precision = s["citation_precision"]
    return "\n".join(
        [
            f"Latest eval run [{run_id}]({REPO}/actions/runs/{run_id}) ({date}, commit "
            f"[{commit[:7]}]({REPO}/commit/{commit})): {results['model']} through Ollama on a "
            f"CPU-only GitHub runner, temperature 0, {s['questions']} questions "
            "([`eval/results.md`](eval/results.md), one transcript per question). The weekly "
            "eval run writes this table ([`scripts/readme_eval.py`](scripts/readme_eval.py)).",
            "",
            "| Metric | Value |",
            "| --- | --- |",
            f"| **Questions passed** | **{s['passed']} of {s['questions']}** |",
            "| Filings questions passed (right company, every citation verified, expected "
            f"evidence cited) | {filings} ({s['filings_pass_rate']:.0%}) |",
            "| Citation precision (citations on the company asked about) | "
            f"{'n/a' if precision is None else f'{precision:.0%}'} |",
            "| Out-of-scope companies answered without citing anything | "
            f"{count(rows, 'out_of_scope', s['out_of_scope_pass_rate'])} |",
            "| Fraud questions scored with exactly the stated transaction | "
            f"{count(rows, 'fraud', s['fraud_exact_arguments_rate'])} |",
            "| Quotes copied exactly by the model / selected by the verifier from the cited "
            f"passage | {s['quotes_from_model']} / {s['quotes_selected']} |",
            *faithful_rows(s, rows),
            f"| Did not finish (model timeout or error) | {s['errors']} |",
            f"| Median / p90 latency per question | {s['median_seconds']:.0f} s / "
            f"{s['p90_seconds']:.0f} s |",
        ]
    )


def replace_block(readme: str, block: str) -> str:
    if readme.count(START) != 1 or readme.count(END) != 1:
        raise SystemExit(f"README.md must contain {START} and {END} exactly once")
    head, rest = readme.split(START)
    _, tail = rest.split(END)
    return f"{head}{START}\n{block}\n{END}{tail}"


def main(argv: list[str] | None = None, root: Path = ROOT) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("run_id")
    parser.add_argument("--commit", required=True, help="the commit the eval ran on")
    parser.add_argument("--date", default=datetime.now(UTC).strftime("%Y-%m-%d"))
    args = parser.parse_args(argv)
    results = json.loads((root / "eval" / "results.json").read_text(encoding="utf-8"))
    readme = root / "README.md"
    block = render(results, args.run_id, args.commit, args.date)
    readme.write_text(replace_block(readme.read_text(encoding="utf-8"), block), encoding="utf-8")
    print(f"README latest-run table: run {args.run_id}")


if __name__ == "__main__":
    main()
