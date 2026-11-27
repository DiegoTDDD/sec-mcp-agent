"""The answer's text must say what the tools returned: numbers from a source, the verdict."""

from sec_mcp_agent.agent.faithfulness import check, numbers_in, stated_verdict

SCORE = {
    "probability": 0.095215, "flagged": False, "threshold": 0.562504, "home_city": "Belo Horizonte",
    "features": {"amount": 1200.0, "distance_km_from_home": 1640.970581005887},
}  # fmt: skip
QUESTION = (
    "Card card_0005 bought a R$ 1,200.00 travel ticket in Recife at 2026-03-02T15:00:00. "
    "What does the fraud model say?"
)


def test_run_6_t04_says_flags_against_the_model():
    answer = (
        "The fraud model flags this transaction with a probability of 9.52%. The top reasons for "
        "flagging this transaction are the distance from the home city."
    )
    result = check(answer, QUESTION, [], [SCORE])
    assert result.verdict_mismatch and not result.faithful
    assert result.unsupported_numbers == []  # 9.52% is 0.095215 as a percentage


def test_run_7_t04_is_faithful():
    answer = (
        "The fraud model does not flag this transaction as potentially fraudulent. The probability "
        "is 0.095215, which is below the threshold of 0.562504; the purchase is 1,641 km from home."
    )
    result = check(answer, QUESTION, [], [SCORE])
    assert result.faithful and result.stated_verdict is False


def test_a_number_in_no_source_is_reported():
    result = check("The probability is 0.31 and the threshold 0.5625.", QUESTION, [], [SCORE])
    assert result.unsupported_numbers == ["0.31"]


def test_filings_numbers_must_be_in_the_cited_passages():
    passage = "Net sales increased $20.6 billion or 4.4% in fiscal 2026."
    ok = check(
        "Net sales grew $20.6 billion (4.4%) in fiscal 2026.", "Walmart sales?", [passage], []
    )
    bad = check("Net sales grew $21.4 billion in fiscal 2026.", "Walmart sales?", [passage], [])
    assert ok.faithful and ok.model_verdict is None
    assert bad.unsupported_numbers == ["21.4"]


def test_identifiers_dates_years_and_small_counts_are_not_quantities():
    text = (
        "Card card_0005 at 2026-03-02T15:00:00, cited AAPL-2026-11-03-mda-011, "
        "10-K for fiscal 2025, 3 reasons, 4,800 units."
    )
    assert [n.text for n in numbers_in(text)] == ["10", "2025", "3", "4,800"]
    result = check(text, "", ["4,800 units"], [])
    assert result.faithful


def test_stated_verdict():
    assert stated_verdict("Should not raise an alert") is False
    assert stated_verdict("The transaction is not likely to be fraudulent.") is False
    assert stated_verdict("The model flags it: the probability is above the threshold.") is True
    assert stated_verdict("0.180166") is None
