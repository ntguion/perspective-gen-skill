import argparse
import asyncio
import json
from pathlib import Path

import pytest

from scripts.run_session import AgentCouncilSession, load_question


class FakeCouncil:
    total_cost = 0.25

    def __init__(self):
        self.builder_context = None
        self.agent_context = None

    async def build_council(self, question, context):
        self.builder_context = context
        return {
            "strategy_summary": "test strategy",
            "agents": [
                {"name": "A", "persona": "alpha"},
                {"name": "B", "persona": "beta"},
                {"name": "C", "persona": "gamma"},
            ],
        }

    async def execute_council(self, council, question, context):
        self.agent_context = context
        return [
            {
                "proposal_id": index,
                "agent_name": agent["name"],
                "response": f"response-{index}",
                "tools_used": [],
            }
            for index, agent in enumerate(council["agents"], 1)
        ]

    async def peer_review(self, council, question, responses):
        return [
            {"reviewer_name": agent["name"], "parsed": None, "raw_response": "review"}
            for agent in council["agents"]
        ]

    async def synthesize(self, question, responses, reviews):
        return {"verdict": "synthesis"}


def test_session_propagates_context_and_sanitizes_paths(tmp_path: Path) -> None:
    context_file = tmp_path / "context.md"
    context_file.write_text("reference material", encoding="utf-8")
    output_root = tmp_path / "outputs"
    fake_council = FakeCouncil()
    session = AgentCouncilSession(
        "question",
        [str(context_file)],
        output_root=output_root,
        council=fake_council,
    )

    result_path = asyncio.run(session.run())
    transcript = json.loads((result_path.parent / "full_transcript.json").read_text())

    assert "reference material" in fake_council.builder_context
    assert "reference material" in fake_council.agent_context
    assert transcript["context_files"] == ["context.md"]
    assert str(tmp_path) not in json.dumps(transcript)


def test_question_file_keeps_text_out_of_cli_argument(tmp_path: Path) -> None:
    question_file = tmp_path / "question.txt"
    question_file.write_text("  private question  ", encoding="utf-8")
    args = argparse.Namespace(question=None, question_file=question_file)

    assert load_question(args) == "private question"


def test_empty_question_is_rejected() -> None:
    args = argparse.Namespace(question="   ", question_file=None)
    with pytest.raises(ValueError, match="cannot be empty"):
        load_question(args)
