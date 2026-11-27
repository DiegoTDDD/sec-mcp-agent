# Plan 002
- `sec_mcp_agent/agent/faithfulness.py`: `numbers_in`, `supported`, `stated_verdict`, `check`.
- `Agent.ask`: run the check on the final draft and the cited passages.
- `scripts/run_eval.py`: `faithful`, `unsupported_numbers`, `verdict_mismatch` per row;
  `faithful_rate`, `verdict_mismatches` in the summary and results.md.
- `scripts/readme_eval.py`: a faithful row when measured.
- Tests on run 6's and run 7's real t04 answers. Archive run 7 in eval/history/run7.
- ADR 0006; README.
