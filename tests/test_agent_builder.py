from core.agent_builder import AgentBuilder
from core.config import AgentConfig, ReasoningEffort
from core.cost_tracking import SUPPORTED_MODELS


def test_supported_gpt_56_models_build_without_network_calls() -> None:
    AgentBuilder.initialize("placeholder-not-a-real-key")

    for model in SUPPORTED_MODELS:
        agent = AgentBuilder.create(
            AgentConfig(
                name=f"smoke-{model}",
                model=model,
                reasoning_effort=ReasoningEffort.MAX,
            )
        )
        assert agent.model == model
        assert agent.tools == []
