# Plan 001
- `scripts/readme_eval.py RUN_ID --commit SHA [--date]` renders the block from
  `eval/results.json` and replaces it in README.md.
- `eval.yml`: run it before committing, and stage README.md with `eval/`.
- Tests with a small results.json: counts per question type, markers, the rest untouched.
