# sec-mcp-agent

[![tests](https://github.com/DiegoTDDD/sec-mcp-agent/actions/workflows/tests.yml/badge.svg)](https://github.com/DiegoTDDD/sec-mcp-agent/actions/workflows/tests.yml)
[![eval](https://github.com/DiegoTDDD/sec-mcp-agent/actions/workflows/eval.yml/badge.svg)](https://github.com/DiegoTDDD/sec-mcp-agent/actions/workflows/eval.yml)

Two MCP servers, one over SEC 10-K filings and one over a fraud model, and a tool-calling
agent that answers from them with **verified citations**. Everything runs locally and free: a
3B model served by Ollama, BM25 search, and the XGBoost model from
[realtime-fraud-detection-ml](https://github.com/DiegoTDDD/realtime-fraud-detection-ml). The
same servers plug into Claude Desktop.

## Problem

LLM answers about filings are only useful if every claim can be traced to the source, and
small models invent sources that look real. Tools are also usually wired into one agent, so
nothing else can use them.

## Solution

```
                 ┌──────────────────────────── MCP (stdio or in-memory) ───────────────────────────┐
question ──► Agent ──► tool calls ──► sec-filings server     search_filings · get_chunk · list_companies
   │            │                     (BM25 over 10-K chunks)  filing://{ticker}/{section} · risk_review prompt
   │            │
   │            └────► tool calls ──► fraud-scoring server   score_transaction (+ TreeSHAP reasons)
   │                                  (XGBoost, same features   fraud://model-card
   │                                   as training, by test)
   ▼
JSON answer (schema-constrained) ──► citation verifier ──► AgentAnswer
                                     chunk_id retrieved?      answer, verified citations,
                                     quote word for word?     rejected citations, grounded,
                                     one repair round         fraud scores, tool trace, tokens
```

- **MCP servers** built on the official Python SDK 2.x, with tools, resources and a prompt;
  every tool is read-only and returns structured output.
- **Agent** discovers tools from every server, loops on tool calls (step limit), then produces
  the final answer under a JSON schema (Pydantic).
- **Citation verifier**: a citation counts only if its passage was actually retrieved in this
  run and the quote is in it word for word; otherwise the model gets one repair round, and what
  still fails is reported, never passed through.
- **Faithfulness check**: the answer's text is checked too, with code: every number must appear
  in the question, a cited passage or the fraud model's output, and an answer about a scored
  purchase must not state the opposite of the model's verdict. Answers that fail are marked
  `[unverified]` (ADR 0006).
- **Fraud tool parity**: the model is trained by the fraud project's own code at a pinned
  commit, and a check rebuilds 2,000 training rows as tool calls: features match to 2e-13 and
  probabilities to 5e-7. It caught a sub-second mismatch in the tool's first version (ADR 0003).

## Results

<!-- EVAL:START -->
![Demo: the agent answers from 10-K filings with verified citations](docs/demo.gif)

The demo is drawn from two answers recorded in eval run 6
([44542469896](https://github.com/DiegoTDDD/sec-mcp-agent/actions/runs/44542469896)), not staged
([`scripts/render_demo.py`](scripts/render_demo.py); [MP4](docs/demo.mp4)).

<!-- LATEST:START -->
Latest eval run [49440772072](https://github.com/DiegoTDDD/sec-mcp-agent/actions/runs/49440772072) (2026-12-15, commit [ad68b1e](https://github.com/DiegoTDDD/sec-mcp-agent/commit/ad68b1e6e7c0544c1ac5bfb64ce519a7afa8b925)): qwen2.5:3b through Ollama on a CPU-only GitHub runner, temperature 0, 22 questions ([`eval/results.md`](eval/results.md), one transcript per question). The weekly eval run writes this table ([`scripts/readme_eval.py`](scripts/readme_eval.py)).

| Metric | Value |
| --- | --- |
| **Questions passed** | **20 of 22** |
| Filings questions passed (right company, every citation verified, expected evidence cited) | 15 of 16 (94%) |
| Citation precision (citations on the company asked about) | 100% |
| Out-of-scope companies answered without citing anything | 2 of 2 |
| Fraud questions scored with exactly the stated transaction | 3 of 4 |
| Quotes copied exactly by the model / selected by the verifier from the cited passage | 29 / 21 |
| Faithful answers (every number in the answer is in a source; no fraud verdict stated against the model's) | 21 of 22 |
| Did not finish (model timeout or error) | 0 |
| Median / p90 latency per question | 105 s / 241 s |
<!-- LATEST:END -->

### Every run: what each one exposed

Every run's results and transcripts are kept in [`eval/history/`](eval/history/). Each fix
came from reading the transcripts or traces, not from changing the questions.

| Run | Passed | What the transcripts showed | Fix |
| --- | --- | --- | --- |
| [1](eval/history/run1/results.md) | 7 / 22 | Most tool calls failed validation: the model wrote "RISK FACTORS" or "MD&A" for an enum, copied a nested JSON schema into the fraud tool, answered 3 questions from memory; TSLA missing (its latest 10-K was an amendment) | Lenient section and company names, flat tool parameters, one reminder to use tools, skip 10-K/A ([cacf91e](https://github.com/DiegoTDDD/sec-mcp-agent/commit/cacf91e)) |
| 2 | 8 of 14 before the job limit | One JSON-constrained reply never ended and held the runner for 2.5 hours | Token cap, HTTP timeout, a failed question no longer stops the run |
| [3](eval/history/run3/results.md) | 11 / 22 | Right passages, but the model could not copy a sentence exactly and dropped citations when asked to fix them; searches without a ticker drifted to other companies | Citations anchored on the passage id, quote selected from the passage when inexact; company detected in the query ([7b7cbc4](https://github.com/DiegoTDDD/sec-mcp-agent/commit/7b7cbc4)) |
| [4](eval/history/run4/results.md) | 11 / 22 | The whole answer object written as a string inside `answer` (8 failures); searching other companies after "not in the index" | Unwrap nested JSON; stop on unknown companies ([4067bf7](https://github.com/DiegoTDDD/sec-mcp-agent/commit/4067bf7)) |
| [5](eval/history/run5/results.md) | 15 / 22 | Nested JSON that does not even parse (mixed quotes, cut-off strings) | Salvage chunk ids and answer text ([80086e0](https://github.com/DiegoTDDD/sec-mcp-agent/commit/80086e0)) |
| [6](eval/history/run6/results.md) | 17 / 22 | A wrong ticker for a company the query named, found in [llm-evals-observability](https://github.com/DiegoTDDD/llm-evals-observability)'s traces (R7) | Correct the ticker from the company the query names ([e0bd06e](https://github.com/DiegoTDDD/sec-mcp-agent/commit/e0bd06e)) |
| [7](eval/history/run7/results.md) ([45235309396](https://github.com/DiegoTDDD/sec-mcp-agent/actions/runs/45235309396)) | 18 / 22 | Passing questions are not checked for what the answer's text says: run 6's t04 said the model "flags" a purchase it had not flagged | A faithfulness check on every answer's numbers and fraud verdict ([ADR 0006](docs/adr/0006-check-the-answer-text-against-its-sources.md)); from run 8 on, the table above reports it |
| [8](eval/history/run8/results.md) ([46080507705](https://github.com/DiegoTDDD/sec-mcp-agent/actions/runs/46080507705)) | 17 / 22 | First run with the faithfulness check: 21 of 22 answers faithful, no contradicted verdict; t04 now says the model "does not flag" the purchase. The one flag, f15, is right about the number ($341 million of exchange-rate impact on AWS operating income is in Amazon's 10-K MD&A) but cites a different passage, so a reader cannot check it from the citation: the rule doing its job. Three filings answers lost their citations and two gained them with no code change on that path: run-to-run variance, which [llm-evals-observability measured](https://github.com/DiegoTDDD/llm-evals-observability/blob/main/docs/regressions.md#note--run-to-run-variance-is-real-so-the-live-gate-has-tolerances) on this project | None: f15 is a citation the model chose, not a check error |
| [9](eval/history/run9/results.md) ([46492909562](https://github.com/DiegoTDDD/sec-mcp-agent/actions/runs/46492909562)) | 17 / 22 | Weekly, no change. 20 of 22 answers faithful: f15 again (a true number cited to the wrong passage) and f10, whose answer was the model's raw JSON, cut off at the 768-token reply limit, shown with no citations | Salvage cut-off JSON on the last attempt too (see run 10) |
| [10](eval/history/run10/results.md) ([48093379514](https://github.com/DiegoTDDD/sec-mcp-agent/actions/runs/48093379514)) | 14 / 22 | Weekly, no change. f10 cut off again. o01 (Toyota) said correctly that the filings do not cover it, but tried to cite the tool's "not in the index" message as a chunk, so it fails the out-of-scope rule. Five filings answers flipped between runs 8, 9 and 10 with no code change on their path: the run-to-run variance already measured | The final answer, when its JSON is still cut off after the retry, now goes through the same salvage as nested JSON: the answer text is kept and every chunk_id it names is verified ([spec 005](specs/005-salvage-cut-off-final-answer/spec.md)) |
| [11](eval/history/run11/results.md) ([49440772072](https://github.com/DiegoTDDD/sec-mcp-agent/actions/runs/49440772072)) | 20 / 22 | First weekly run with the salvage: f10 now passes with 5 verified citations instead of raw cut-off JSON. 21 of 22 answers faithful (f15 again: a true number cited to another passage). f02 answered without citations and t03's fraud tool call was rejected by its schema; neither path changed, so both are the run-to-run variance already measured | None needed: the spec 005 fix did what it was for |
<!-- EVAL:END -->

## Use it

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt

export SEC_IDENTITY="Your Name you@example.com"   # SEC requires it of automated clients
python scripts/build_index.py                     # data/chunks.jsonl: 20 companies, latest 10-K
bash scripts/build_fraud_model.sh                 # models/fraud/ + feature parity check

ollama pull qwen2.5:3b
python -m sec_mcp_agent "What does NVIDIA report about US export controls?"
python -m sec_mcp_agent "Card card_0001 spent R$ 4,850 on electronics in Manaus at 2026-03-01T03:12:00. Fraud?"
python scripts/run_eval.py                        # eval/results.md
```

**Claude Desktop**: copy `claude_desktop_config.example.json` into Claude Desktop's config,
replacing the paths. Both servers then appear as tools, the `filing://` resources can be
attached to a chat, and `risk_review` shows up as a prompt.

## Tests

`pytest -q -p anyio`: 71 tests. Every tool goes through a real MCP client (listing, schemas,
structured results, validation errors); fraud features follow the training definitions
(window edges, second truncation, unknown inputs); the agent loop runs with a scripted model
through tool errors, unknown tools, the step limit, invalid JSON and fabricated or repaired
citations; the faithfulness check runs on run 6's and run 7's real t04 answers. CI also starts both servers over stdio.

## Design decisions

- [ADR 0001](docs/adr/0001-mcp-servers-as-the-tool-boundary.md): tools as MCP servers, not functions inside the agent.
- [ADR 0002](docs/adr/0002-bm25-search.md): BM25 inside the server instead of the hybrid retriever.
- [ADR 0003](docs/adr/0003-fraud-tool-reuses-the-training-features.md): the fraud tool reproduces the training features, proven by a parity check.
- [ADR 0004](docs/adr/0004-verify-citations.md): verify every citation against retrieved passages.
- [ADR 0005](docs/adr/0005-local-model-with-ollama.md): a local model through Ollama behind a one-method interface.
- [ADR 0006](docs/adr/0006-check-the-answer-text-against-its-sources.md): check the answer's numbers and fraud verdict against its sources, with code.

## Limits

- The verifier proves a quote exists in a retrieved passage, not that it supports the claim.
- BM25 misses paraphrases; the agent retries with other words, and the eval shows where that
  is not enough.
- A 3B model on a CPU is slow (tens of seconds per question) and makes tool-use mistakes; the
  eval reports them.
- The fraud model is only as good as its training: it under-flags impossible travel when a
  card has no recent history, and the tool reports that honestly with its reasons.
- The faithfulness check is lexical: it proves each number exists in a source and catches a
  contradicted fraud verdict, but a sentence can still attach a right number to the wrong
  subject, and on fraud questions the model sometimes lists feature names as citations, which
  the verifier rejects (`grounded: false`).

## Stack

Python 3.11, MCP Python SDK 2.x, Pydantic, Ollama (qwen2.5:3b), rank-bm25, XGBoost,
edgartools, pytest, ruff, GitHub Actions.

## License

MIT
