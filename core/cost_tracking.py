"""Cost tracking and estimation utilities"""

# OpenAI Model Pricing (as of Jan 2025)
# GPT-5 series pricing tiers

PRICING = {
    "gpt-5": {
        "input": 5.00 / 1_000_000,   # per token (lower cost tier)
        "output": 15.00 / 1_000_000,  # per token
    },
    "gpt-5.1": {
        "input": 10.00 / 1_000_000,  # per token (balanced, default)
        "output": 40.00 / 1_000_000,  # per token
    },
    "gpt-5.2": {
        "input": 15.00 / 1_000_000,  # per token (premium tier)
        "output": 60.00 / 1_000_000,  # per token
    },
}


def calculate_cost(input_tokens: int, output_tokens: int, model: str = "gpt-5.1") -> float:
    """Calculate cost for token usage"""
    pricing = PRICING.get(model, PRICING["gpt-5.1"])

    input_cost = input_tokens * pricing["input"]
    output_cost = output_tokens * pricing["output"]

    return input_cost + output_cost


def estimate_question_cost(question: str, num_agents: int = 4, model: str = "gpt-5.1") -> float:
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
        council_build_tokens +
        (agent_tokens_per * num_agents) +
        (review_tokens_per * num_agents) +
        synthesis_tokens
    )

    # Conservative multiplier for question length
    question_multiplier = 1 + (len(question) / 1000)

    estimated_tokens = int(total_tokens * question_multiplier)

    # Rough split: 60% input, 40% output
    input_tokens = int(estimated_tokens * 0.6)
    output_tokens = int(estimated_tokens * 0.4)

    return calculate_cost(input_tokens, output_tokens, model)


def format_cost(cost: float) -> str:
    """Format cost as currency string"""
    return f"${cost:.4f}"
