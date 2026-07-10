"""Cost tracking and estimation utilities for the supported GPT-5.6 family."""

DEFAULT_MODEL = "gpt-5.6-sol"
SUPPORTED_MODELS = ("gpt-5.6-sol", "gpt-5.6-terra", "gpt-5.6-luna")
PRICING_EFFECTIVE_DATE = "2026-07-10"
PRICING_SOURCE = "https://openai.com/index/previewing-gpt-5-6-sol/"

PRICING = {
    "gpt-5.6-sol": {
        "input": 5.00 / 1_000_000,
        "output": 30.00 / 1_000_000,
    },
    "gpt-5.6-terra": {
        "input": 2.50 / 1_000_000,
        "output": 15.00 / 1_000_000,
    },
    "gpt-5.6-luna": {
        "input": 1.00 / 1_000_000,
        "output": 6.00 / 1_000_000,
    },
}


def calculate_cost(
    input_tokens: int,
    output_tokens: int,
    model: str = DEFAULT_MODEL,
) -> float:
    """Calculate standard-processing text-token cost for a supported model."""
    if model not in PRICING:
        supported = ", ".join(SUPPORTED_MODELS)
        raise ValueError(f"Unsupported model {model!r}. Choose one of: {supported}")

    pricing = PRICING[model]

    input_cost = input_tokens * pricing["input"]
    output_cost = output_tokens * pricing["output"]

    return input_cost + output_cost


def estimate_question_cost(
    question: str,
    num_agents: int = 5,
    model: str = DEFAULT_MODEL,
    context_chars: int = 0,
) -> float:
    """
    Estimate cost for a council session based on question complexity

    Conservative estimation:
    - Council building: ~2k tokens
    - Per agent: ~3k input + ~1k output (with web search)
    - Peer review: ~2k per agent
    - Chairman synthesis: ~5k input + ~2k output
    """
    # Base estimates
    council_build_tokens = 2000
    agent_tokens_per = 4000  # input + output combined
    review_tokens_per = 2000
    synthesis_tokens = 7000

    total_tokens = (
        council_build_tokens
        + (agent_tokens_per * num_agents)
        + (review_tokens_per * num_agents)
        + synthesis_tokens
    )

    # Conservative multiplier for question length
    question_multiplier = 1 + (len(question) / 1000)

    estimated_tokens = int(total_tokens * question_multiplier)

    # Context is sent once to the council builder and once to each specialist.
    # Four UTF-8 characters per token is intentionally conservative for prose.
    context_tokens = max(context_chars, 0) // 4
    repeated_context_input_tokens = context_tokens * (num_agents + 1)

    # Rough split: 60% input, 40% output
    input_tokens = int(estimated_tokens * 0.6) + repeated_context_input_tokens
    output_tokens = int(estimated_tokens * 0.4)

    return calculate_cost(input_tokens, output_tokens, model)


def format_cost(cost: float) -> str:
    """Format cost as currency string"""
    return f"${cost:.4f}"
