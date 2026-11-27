# ADR 0006: check the answer's text against its sources, with code

**Status:** Accepted

## Context
The citation verifier (ADR 0004) proves that every cited passage was retrieved in the run. It
does not read the prose. In eval run 6, question t04, the answer said the fraud model "flags"
a purchase that the model had not flagged (probability 0.095, threshold 0.563); every citation
check passed and the question scored as passed, because the eval checked the tool's arguments.

## Decision
After the citations are verified, the agent checks the answer text with code
(`sec_mcp_agent/agent/faithfulness.py`), not with a second model:

- **Numbers.** Every number in the answer must appear in a source: the question, the passages the
  answer cites, or the fraud model's output. A source value matches when rounding or truncating
  it to the digits the answer shows gives the answer's number, also as a percentage of a
  fraction (0.095215 supports "9.52%"). Dates, times, identifiers (card_0005, chunk ids), years
  and bare integers up to 10 are not checked as quantities.
- **Verdict.** On a scored transaction, the answer must not state the opposite of the model's
  verdict ("does not flag", "below the threshold", "unlikely" against "flags", "above the
  threshold").

The answer carries `unsupported_numbers`, `verdict_mismatch` and `faithful`; the CLI marks such
answers `[unverified]`. The eval reports the faithful share next to "passed" instead of folding
it in, so pass rates stay comparable with runs 1 to 7.

## Consequences
- Run 6's t04 is caught (a verdict mismatch); run 7's t04 ("does not flag ... below the
  threshold of 0.562504") passes.
- A number the model took from a retrieved passage it did not cite is reported: the reader could
  not check it through the citations, which is the point.
- The checks are lexical. A sentence can attach a correct number to the wrong subject, and a
  verdict phrased without the listed words is not judged (`stated_verdict` is None).
