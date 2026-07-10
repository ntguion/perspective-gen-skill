#!/usr/bin/env python3
"""Run a bounded Agent Council session from the command line."""

import argparse
import asyncio
import json
import sys
from datetime import datetime
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.progress import BarColumn, Progress, SpinnerColumn, TextColumn
from rich.table import Table

skill_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(skill_dir))

from core.context import ContextDocument, format_context, load_context_files  # noqa: E402
from core.cost_tracking import DEFAULT_MODEL, SUPPORTED_MODELS, format_cost  # noqa: E402
from core.council import AgentCouncil  # noqa: E402
from core.credentials import load_credentials  # noqa: E402
from scripts.check_spend import (  # noqa: E402
    SpendConfigurationError,
    check_limits,
    update_spend,
)

console = Console()


class AgentCouncilSession:
    """Manage one Agent Council run and its local output."""

    def __init__(
        self,
        question: str,
        files: list[str] | None = None,
        model: str = DEFAULT_MODEL,
        *,
        context_documents: list[ContextDocument] | None = None,
        output_root: Path | None = None,
        council: AgentCouncil | None = None,
    ):
        self.question = question
        self.model = model
        self.context_documents = context_documents or load_context_files(files)
        self.context = format_context(self.context_documents)
        self.files = [document.name for document in self.context_documents]
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        if council is None:
            credentials = load_credentials()
            council = AgentCouncil(credentials["openai_api_key"], model=model)
        self.council = council

        root = output_root or skill_dir / "sessions"
        self.session_dir = root / self.session_id
        self.session_dir.mkdir(parents=True, exist_ok=False)

        self.council_config = None
        self.responses = None
        self.reviews = None
        self.synthesis = None

    async def run(self) -> Path:
        """Execute the full council workflow and return the Markdown result path."""
        console.print(
            Panel.fit(
                f"[bold cyan]Agent Council Session[/bold cyan]\n"
                f"Session ID: {self.session_id}\n"
                f"Model: {self.model}\n\n"
                f"Question: [italic]{self.question}[/italic]",
                border_style="cyan",
            )
        )

        console.print("\n[bold yellow]Step 1/5:[/bold yellow] Building council of experts...")
        with console.status(f"[bold green]{self.model} designing council..."):
            self.council_config = await self.council.build_council(
                self.question,
                self.context,
            )
        self._display_council()

        console.print("\n[bold yellow]Step 2/5:[/bold yellow] Executing agents in parallel...")
        self.responses = await self._execute_with_progress()

        console.print("\n[bold yellow]Step 3/5:[/bold yellow] Running peer reviews...")
        with console.status("[bold green]Agents critiquing each other..."):
            self.reviews = await self.council.peer_review(
                self.council_config,
                self.question,
                self.responses,
            )
        console.print(f"[green]✓[/green] Generated {len(self.reviews)} peer reviews")

        console.print("\n[bold yellow]Step 4/5:[/bold yellow] Synthesizing final response...")
        with console.status("[bold green]Synthesizing..."):
            self.synthesis = await self.council.synthesize(
                self.question,
                self.responses,
                self.reviews,
            )
        console.print("[green]✓[/green] Final synthesis complete")

        console.print("\n[bold yellow]Step 5/5:[/bold yellow] Saving results...")
        output_file = self._save_results()
        console.print("\n" + "=" * 70)
        console.print("[bold green]Session Complete[/bold green]")
        total_cost = format_cost(self.council.total_cost)
        console.print(f"Total estimated token cost: [bold]{total_cost}[/bold]")
        console.print(f"Results: [bold]{output_file}[/bold]")
        console.print("=" * 70 + "\n")
        return output_file

    def _display_council(self) -> None:
        """Display proposed council members without exposing credentials or paths."""
        agents = self.council_config.get("agents", [])
        table = Table(title="Proposed Council", show_header=True, header_style="bold magenta")
        table.add_column("#", style="cyan", width=3)
        table.add_column("Agent", style="green", width=20)
        table.add_column("Persona", style="yellow")
        table.add_column("Tools", style="blue", width=10)

        for index, agent in enumerate(agents, 1):
            tools = "Web" if agent.get("enable_web_search") else "-"
            persona = agent.get("persona", "")
            persona_short = f"{persona[:80]}..." if len(persona) > 80 else persona
            table.add_row(str(index), agent.get("name", "Unknown"), persona_short, tools)

        console.print(table)
        strategy = self.council_config.get("strategy_summary", "")
        if strategy:
            console.print(f"\n[italic]Strategy:[/italic] {strategy}")

    async def _execute_with_progress(self) -> list[dict]:
        """Execute specialist agents while presenting aggregate progress."""
        agents = self.council_config.get("agents", [])
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            console=console,
        ) as progress:
            task_ids = [
                progress.add_task(f"[cyan]{agent.get('name', 'Unknown')}", total=100)
                for agent in agents
            ]
            responses = await self.council.execute_council(
                self.council_config,
                self.question,
                self.context,
            )
            for task_id in task_ids:
                progress.update(task_id, completed=100, description="[green]Complete")
        return responses

    def _save_results(self) -> Path:
        """Save local Markdown and JSON results with sanitized source filenames."""
        markdown_file = self.session_dir / "results.md"
        with markdown_file.open("w", encoding="utf-8") as output:
            output.write(f"# Agent Council Session: {self.session_id}\n\n")
            output.write(f"**Question:** {self.question}\n\n")
            output.write(f"**Date:** {datetime.now().isoformat()}\n\n")
            output.write(f"**Model:** {self.model}\n\n")
            output.write(f"**Estimated token cost:** {format_cost(self.council.total_cost)}\n\n")
            if self.files:
                output.write(f"**Context files:** {', '.join(self.files)}\n\n")
            output.write("---\n\n## Council Members\n\n")

            agents = self.council_config.get("agents", [])
            for agent in agents:
                output.write(f"### {agent.get('name', 'Unknown')}\n")
                output.write(f"**Persona:** {agent.get('persona', '')}\n")
                tools = "Web Search" if agent.get("enable_web_search") else "None"
                output.write(f"**Tools:** {tools}\n")
                output.write(f"**Reasoning:** {agent.get('reasoning_effort', 'medium')}\n\n")

            strategy = self.council_config.get("strategy_summary", "")
            if strategy:
                output.write(f"**Council Strategy:** {strategy}\n\n")

            output.write("---\n\n## Agent Responses\n\n")
            for response in self.responses:
                output.write(f"### {response['agent_name']}\n\n{response['response']}\n\n")
                if response.get("tools_used"):
                    output.write(f"*Tools used: {', '.join(response['tools_used'])}*\n\n")
                output.write("---\n\n")

            output.write("## Peer Reviews\n\n")
            for review in self.reviews:
                output.write(f"### Review by {review['reviewer_name']}\n\n")
                parsed = review.get("parsed")
                if parsed:
                    output.write(f"**Overall TLDR:** {parsed.get('overall_tldr', 'N/A')}\n\n")
                    for critique in parsed.get("per_proposal", []):
                        output.write(f"#### Proposal #{critique.get('proposal_id')}\n")
                        output.write(f"- **Score:** {critique.get('score')}/5\n")
                        output.write(f"- **Strengths:** {critique.get('strengths', 'N/A')}\n")
                        output.write(f"- **Weaknesses:** {critique.get('weaknesses', 'N/A')}\n")
                        output.write(f"- **Gaps/Risks:** {critique.get('gaps_risks', 'N/A')}\n\n")
                    if parsed.get("overall_ranking"):
                        ranking = ", ".join(map(str, parsed["overall_ranking"]))
                        output.write(f"**Ranking (best to worst):** {ranking}\n\n")
                else:
                    output.write(f"{review.get('raw_response', 'N/A')}\n\n")
                output.write("---\n\n")

            output.write("## Final Synthesis\n\n")
            output.write(f"{self.synthesis['verdict']}\n\n")
            output.write("---\n\n## Session Metadata\n\n")
            output.write(f"- **Session ID:** {self.session_id}\n")
            output.write(f"- **Model:** {self.model}\n")
            output.write(f"- **Estimated token cost:** {format_cost(self.council.total_cost)}\n")
            output.write(f"- **Council Size:** {len(agents)} agents\n")
            output.write(f"- **Peer Reviews:** {len(self.reviews)}\n")
            output.write(f"- **Timestamp:** {datetime.now().isoformat()}\n")

        json_file = self.session_dir / "full_transcript.json"
        json_file.write_text(
            json.dumps(
                {
                    "session_id": self.session_id,
                    "question": self.question,
                    "context_files": self.files,
                    "model": self.model,
                    "council": self.council_config,
                    "responses": self.responses,
                    "reviews": self.reviews,
                    "synthesis": self.synthesis,
                    "estimated_token_cost": self.council.total_cost,
                    "timestamp": datetime.now().isoformat(),
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        return markdown_file


def build_parser() -> argparse.ArgumentParser:
    """Build the session CLI parser."""
    parser = argparse.ArgumentParser(description="Agent Council Session Runner")
    question_group = parser.add_mutually_exclusive_group(required=True)
    question_group.add_argument("--question", help="Question for the council")
    question_group.add_argument(
        "--question-file",
        type=Path,
        help="UTF-8 text file containing the question (keeps question text out of shell history)",
    )
    parser.add_argument(
        "--files",
        nargs="*",
        help="UTF-8 context files: .txt, .md, .json, .yaml, .yml, or .csv",
    )
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        choices=SUPPORTED_MODELS,
        help=f"GPT-5.6 family model (default: {DEFAULT_MODEL})",
    )
    return parser


def load_question(args: argparse.Namespace) -> str:
    """Load and validate question text from the selected input surface."""
    if args.question_file:
        question = args.question_file.read_text(encoding="utf-8")
    else:
        question = args.question
    question = question.strip()
    if not question:
        raise ValueError("Question cannot be empty")
    return question


async def async_main() -> int:
    """Run a checked session and return a process exit code."""
    args = build_parser().parse_args()
    try:
        question = load_question(args)
        context_documents = load_context_files(args.files)
        context_chars = sum(len(document.content) for document in context_documents)
        if not check_limits(question, model=args.model, context_chars=context_chars):
            return 1
        session = AgentCouncilSession(
            question,
            args.files,
            args.model,
            context_documents=context_documents,
        )
        await session.run()
        update_spend(session.council.total_cost)
    except (OSError, ValueError, SpendConfigurationError) as exc:
        console.print(f"[bold red]Configuration error:[/bold red] {exc}")
        return 1
    except Exception as exc:
        console.print(f"[bold red]Session failed:[/bold red] {exc}")
        return 1
    return 0


def main() -> int:
    """Synchronous CLI entrypoint."""
    return asyncio.run(async_main())


if __name__ == "__main__":
    raise SystemExit(main())
