# Spec 005: Salvage a final answer whose JSON is cut off twice

## Problem
Eval runs 9 and 10, question f10 (Boeing 737): the final answer, with long quotes, hit the
768-token reply limit on both attempts. The cut-off JSON failed schema validation and was shown
raw as the answer, with no citations, although it named real retrieved chunks.

## Requirements
- R1 When the retry still fails validation, run the raw reply through `salvage`: keep the
  "answer" text and the chunk_ids it names. `check()` verifies every id as for any citation.
- R2 If salvage finds no answer text, keep the old behaviour (raw text, no citations).
- R3 The reply limit stays: it bounds runtime on the CPU runner.

## Acceptance
- A test where both final replies are cut off gives the answer text and one verified citation.
- 72 tests pass; the next weekly run shows f10 cited.
