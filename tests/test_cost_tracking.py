import pytest

from core.cost_tracking import DEFAULT_MODEL, calculate_cost, estimate_question_cost


def test_gpt_56_family_pricing() -> None:
    assert calculate_cost(1_000_000, 1_000_000, "gpt-5.6-sol") == pytest.approx(35.0)
    assert calculate_cost(1_000_000, 1_000_000, "gpt-5.6-terra") == pytest.approx(17.5)
    assert calculate_cost(1_000_000, 1_000_000, "gpt-5.6-luna") == pytest.approx(7.0)


def test_default_estimate_uses_gpt_56_sol() -> None:
    assert DEFAULT_MODEL == "gpt-5.6-sol"
    assert estimate_question_cost("test") > 0


def test_context_increases_preflight_estimate() -> None:
    without_context = estimate_question_cost("test", context_chars=0)
    with_context = estimate_question_cost("test", context_chars=20_000)

    assert with_context > without_context


def test_unknown_model_fails_closed() -> None:
    with pytest.raises(ValueError, match="Unsupported model"):
        calculate_cost(1, 1, "unknown")
