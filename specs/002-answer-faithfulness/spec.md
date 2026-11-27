# Spec 002: check the answer's text against its sources

## Problem
The citation verifier proves cited passages were retrieved; nothing checks the prose. Run 6's
t04 said the fraud model "flags" a purchase it did not flag, and still passed.

## Requirements
- R1. Every number in an answer must appear in the question, a cited passage or the fraud
  model's output (rounded or truncated to the answer's digits; percentages of fractions).
  Dates, times, identifiers, years and integers up to 10 are not checked.
- R2. An answer about a scored transaction must not state the opposite of the model's verdict.
- R3. `AgentAnswer` carries `unsupported_numbers`, `verdict_mismatch`, `faithful`; the CLI
  marks failures `[unverified]`.
- R4. The eval reports the faithful share and verdict mismatches next to "passed", not in it.
- R5. The README's latest-run table shows the faithful count for runs that measured it.

## Clarifications
- Filings numbers are checked against the passages the answer cites, not every retrieved one:
  the reader verifies through citations.
