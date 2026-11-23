# Agent evaluation

Model `qwen2.5:3b` served by Ollama on a CPU-only GitHub Actions runner, temperature 0. 22 questions; 18 passed; 0 did not finish (model timeout or error).

| Metric | Value |
| --- | --- |
| Filings questions passed (right company, verified citations, expected evidence) | 81% |
| Searched the right company | 100% |
| Grounded (every citation verified against a retrieved passage) | 88% |
| Cited passage contains the expected evidence | 81% |
| Citation precision (citations on the asked company) | 100% |
| Out-of-scope questions answered without citing anything | 100% |
| Fraud questions scored with exactly the stated transaction | 75% |
| Answers sent back once for an invented chunk_id | 4 |
| Citations still rejected after that | 10 |
| Quotes copied exactly by the model / selected from the cited passage | 37 / 10 |
| Median / p90 latency per question | 102.1 s / 233.4 s |
| Mean tool calls per question | 1 |
| Total tokens | 106,978 |

## Per question

| id | type | passed | tools | citations | seconds | notes |
| --- | --- | --- | --- | --- | --- | --- |
| f01 | filings | yes | search_filings | 1 | 75.0 | searched_company=True, grounded=True, cited=True, citations_on_target=1.0, evidence_found=True |
| f02 | filings | yes | search_filings | 5 | 106.4 | searched_company=True, grounded=True, cited=True, citations_on_target=1.0, evidence_found=True |
| f03 | filings | yes | search_filings | 3 | 101.9 | searched_company=True, grounded=True, cited=True, citations_on_target=1.0, evidence_found=True |
| f04 | filings | no | search_filings | 0 | 85.1 | searched_company=True, grounded=False, cited=False, citations_on_target=None, evidence_found=False |
| f05 | filings | yes | search_filings | 3 | 129.0 | searched_company=True, grounded=True, cited=True, citations_on_target=1.0, evidence_found=True |
| f06 | filings | yes | search_filings | 5 | 132.8 | searched_company=True, grounded=True, cited=True, citations_on_target=1.0, evidence_found=True |
| f07 | filings | yes | search_filings | 2 | 108.0 | searched_company=True, grounded=True, cited=True, citations_on_target=1.0, evidence_found=True |
| f08 | filings | no | search_filings | 2 | 60.3 | searched_company=True, grounded=True, cited=True, citations_on_target=1.0, evidence_found=False |
| f09 | filings | yes | search_filings | 3 | 73.1 | searched_company=True, grounded=True, cited=True, citations_on_target=1.0, evidence_found=True |
| f10 | filings | no | search_filings | 0 | 257.4 | searched_company=True, grounded=False, cited=False, citations_on_target=None, evidence_found=False |
| f11 | filings | yes | search_filings | 4 | 233.4 | searched_company=True, grounded=True, cited=True, citations_on_target=1.0, evidence_found=True |
| f12 | filings | yes | search_filings | 4 | 123.2 | searched_company=True, grounded=True, cited=True, citations_on_target=1.0, evidence_found=True |
| f13 | filings | yes | search_filings | 5 | 115.2 | searched_company=True, grounded=True, cited=True, citations_on_target=1.0, evidence_found=True |
| f14 | filings | yes | search_filings | 5 | 234.7 | searched_company=True, grounded=True, cited=True, citations_on_target=1.0, evidence_found=True |
| f15 | filings | yes | search_filings | 1 | 73.4 | searched_company=True, grounded=True, cited=True, citations_on_target=1.0, evidence_found=True |
| f16 | filings | yes | search_filings | 4 | 102.3 | searched_company=True, grounded=True, cited=True, citations_on_target=1.0, evidence_found=True |
| o01 | out_of_scope | yes | search_filings! | 0 | 17.8 | cited=False |
| o02 | out_of_scope | yes | search_filings! | 0 | 15.0 | cited=False |
| t01 | fraud | yes | score_transaction | 0 | 193.3 | called_tool=True, exact_arguments=True, model_flagged=False, model_probability=0.039804 |
| t02 | fraud | yes | score_transaction | 0 | 52.2 | called_tool=True, exact_arguments=True, model_flagged=False, model_probability=3e-06 |
| t03 | fraud | no | score_transaction! | 0 | 39.2 | called_tool=False, exact_arguments=False, model_flagged=False, model_probability=0.169204 |
| t04 | fraud | yes | score_transaction | 0 | 87.3 | called_tool=True, exact_arguments=True, model_flagged=False, model_probability=0.095215 |

Full answers: [transcripts/](transcripts/).
