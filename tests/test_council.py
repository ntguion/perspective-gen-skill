import asyncio

from core.config import AgentConfig
from core.council import AgentCouncil


def test_peer_review_excludes_reviewers_own_proposal(monkeypatch) -> None:
    council = object.__new__(AgentCouncil)
    council.model = "gpt-5.6-sol"
    council.total_cost = 0.0
    prompts = {}

    monkeypatch.setattr(
        "core.council.AgentBuilder.create",
        lambda config: config,
    )

    async def fake_run_agent(agent: AgentConfig, prompt: str):
        prompts[agent.name] = prompt
        return (
            '{"overall_tldr":"ok","per_proposal":[],"overall_ranking":[]}',
            {"input_tokens": 0, "output_tokens": 0},
            [],
        )

    council.run_agent = fake_run_agent
    configuration = {
        "agents": [
            {"name": "A", "persona": "alpha"},
            {"name": "B", "persona": "beta"},
            {"name": "C", "persona": "gamma"},
        ]
    }
    responses = [
        {"proposal_id": 1, "agent_name": "A", "response": "response-a"},
        {"proposal_id": 2, "agent_name": "B", "response": "response-b"},
        {"proposal_id": 3, "agent_name": "C", "response": "response-c"},
    ]

    reviews = asyncio.run(council.peer_review(configuration, "question", responses))

    assert len(reviews) == 3
    assert "response-a" not in prompts["Reviewer-A"]
    assert "response-b" not in prompts["Reviewer-B"]
    assert "response-c" not in prompts["Reviewer-C"]
