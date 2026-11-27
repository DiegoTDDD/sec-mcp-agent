# Spec 001: the README's latest-run table is written by the eval run

## Problem
The weekly eval run commits `eval/results.*`, but the README's results table was written by
hand after run 6 (17/22, 44542469896). Run 45235309396, the first on e0bd06e (the R7 fix),
passed 18/22, and the README still showed run 6: the page a reader sees first was out of date.

## Requirements
- R1. The eval workflow rewrites the block between `<!-- LATEST:START -->` and
  `<!-- LATEST:END -->` from `eval/results.json`: run id, date, commit, model, and the metrics
  table (questions passed; filings, out-of-scope and fraud counts; citation precision; quotes;
  latency).
- R2. Text outside the markers is never changed; missing markers fail loudly.
- R3. The run history (what each run exposed and the fix) stays written by hand, since it
  explains causes; run 6 gets its folder in `eval/history/` and run 7 a row.
