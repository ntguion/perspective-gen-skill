#!/usr/bin/env python3
"""
Agent Council Session Runner (CLI-only)
Claude calls this to execute a full council deliberation
"""

import sys
import json
import asyncio
from pathlib import Path
from datetime import datetime

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from rich.live import Live

# Add core to path
skill_dir = Path(__file__).parent.parent
sys.path.insert(0, str(skill_dir))

from core.credentials import load_credentials
from core.council import AgentCouncil
from core.cost_tracking import format_cost
from scripts.check_spend import update_spend

console = Console()


class AgentCouncilSession:
    """Manages a single Agent Council session"""

    def __init__(self, question: str, files: list = None, model: str = "gpt-5.1"):
        self.question = question
        self.files = files or []
        self.model = model
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.session_dir = Path("sessions") / self.session_id
        self.session_dir.mkdir(parents=True, exist_ok=True)

        # Load credentials and initialize council
        creds = load_credentials()
        self.council = AgentCouncil(creds['openai_api_key'], model=model)

        self.council_config = None
        self.responses = None
        self.reviews = None
        self.synthesis = None

    async def run(self):
        """Execute full Agent Council workflow"""

        console.print(Panel.fit(
            f"[bold cyan]Agent Council Session[/bold cyan]\n"
            f"Session ID: {self.session_id}\n"
            f"Model: {self.model}\n\n"
            f"Question: [italic]{self.question}[/italic]",
            border_style="cyan"
        ))

        try:
            # Step 1: Build Council
            console.print("\n[bold yellow]Step 1/5:[/bold yellow] Building council of experts...")
            with console.status(f"[bold green]{self.model} designing council..."):
                self.council_config = await self.council.build_council(self.question, self.files)

            self._display_council()

            # Step 2: Execute Agents
            console.print("\n[bold yellow]Step 2/5:[/bold yellow] Executing agents in parallel...")
            self.responses = await self._execute_with_progress()

            # Step 3: Peer Review
            console.print("\n[bold yellow]Step 3/5:[/bold yellow] Running peer reviews...")
            with console.status("[bold green]Agents critiquing each other..."):
                self.reviews = await self.council.peer_review(
                    self.council_config,
                    self.question,
                    self.responses
                )
            console.print(f"[green]✓[/green] Generated {len(self.reviews)} peer reviews")

            # Step 4: Chairman Synthesis
            console.print("\n[bold yellow]Step 4/5:[/bold yellow] Chairman synthesizing final verdict...")
            with console.status("[bold green]Synthesizing..."):
                self.synthesis = await self.council.synthesize(
                    self.question,
                    self.responses,
                    self.reviews
                )
            console.print("[green]✓[/green] Final synthesis complete")

            # Step 5: Save Results
            console.print("\n[bold yellow]Step 5/5:[/bold yellow] Saving results...")
            output_file = self._save_results()

            # Summary
            console.print("\n" + "=" * 70)
            console.print(f"[bold green]✅ Session Complete![/bold green]")
            console.print(f"💰 Total Cost: [bold]{format_cost(self.council.total_cost)}[/bold]")
            console.print(f"📄 Results: [bold]{output_file}[/bold]")
            console.print("=" * 70 + "\n")

            return output_file

        except Exception as e:
            console.print(f"\n[bold red]❌ Error:[/bold red] {e}")
            raise

    def _display_council(self):
        """Display proposed council in a table"""
        agents = self.council_config.get("agents", [])

        table = Table(title="Proposed Council", show_header=True, header_style="bold magenta")
        table.add_column("#", style="cyan", width=3)
        table.add_column("Agent", style="green", width=20)
        table.add_column("Persona", style="yellow")
        table.add_column("Tools", style="blue", width=10)

        for idx, agent in enumerate(agents, 1):
            tools = "🌐 Web" if agent.get("enable_web_search") else "-"
            persona_short = agent.get("persona", "")[:80] + "..." if len(agent.get("persona", "")) > 80 else agent.get("persona", "")

            table.add_row(
                str(idx),
                agent.get("name", "Unknown"),
                persona_short,
                tools
            )

        console.print(table)

        strategy = self.council_config.get("strategy_summary", "")
        if strategy:
            console.print(f"\n[italic]Strategy:[/italic] {strategy}")

    async def _execute_with_progress(self):
        """Execute agents with progress bars"""
        agents = self.council_config.get("agents", [])

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            console=console
        ) as progress:

            # Create tasks for each agent
            agent_tasks = {}
            for agent in agents:
                name = agent.get("name", "Unknown")
                task_id = progress.add_task(f"[cyan]{name}", total=100)
                agent_tasks[name] = task_id

            # Execute (this happens in parallel internally)
            responses = await self.council.execute_council(self.council_config, self.question)

            # Update all to complete
            for task_id in agent_tasks.values():
                progress.update(task_id, completed=100, description="[green]✓ Complete")

        return responses

    def _save_results(self):
        """Save all results to markdown and JSON"""

        # Save markdown (for Claude to read)
        md_file = self.session_dir / "results.md"
        with open(md_file, 'w') as f:
            f.write(f"# Agent Council Session: {self.session_id}\n\n")
            f.write(f"**Question:** {self.question}\n\n")
            f.write(f"**Date:** {datetime.now().isoformat()}\n\n")
            f.write(f"**Total Cost:** {format_cost(self.council.total_cost)}\n\n")
            f.write(f"---\n\n")

            # Council
            f.write(f"## Council Members\n\n")
            agents = self.council_config.get("agents", [])
            for agent in agents:
                f.write(f"### {agent.get('name', 'Unknown')}\n")
                f.write(f"**Persona:** {agent.get('persona', '')}\n")
                f.write(f"**Tools:** {'Web Search' if agent.get('enable_web_search') else 'None'}\n")
                f.write(f"**Reasoning:** {agent.get('reasoning_effort', 'medium')}\n\n")

            # Strategy
            strategy = self.council_config.get("strategy_summary", "")
            if strategy:
                f.write(f"**Council Strategy:** {strategy}\n\n")

            f.write(f"---\n\n")

            # Responses
            f.write(f"## Agent Responses\n\n")
            for resp in self.responses:
                f.write(f"### {resp['agent_name']}\n\n")
                f.write(f"{resp['response']}\n\n")
                if resp.get('tools_used'):
                    f.write(f"*Tools used: {', '.join(resp['tools_used'])}*\n\n")
                f.write(f"---\n\n")

            # Reviews
            f.write(f"## Peer Reviews\n\n")
            for review in self.reviews:
                f.write(f"### Review by {review['reviewer_name']}\n\n")
                parsed = review.get("parsed")
                if parsed:
                    f.write(f"**Overall TLDR:** {parsed.get('overall_tldr', 'N/A')}\n\n")
                    for critique in parsed.get("per_proposal", []):
                        f.write(f"#### Proposal #{critique.get('proposal_id')}\n")
                        f.write(f"- **Score:** {critique.get('score')}/5\n")
                        f.write(f"- **Strengths:** {critique.get('strengths', 'N/A')}\n")
                        f.write(f"- **Weaknesses:** {critique.get('weaknesses', 'N/A')}\n")
                        f.write(f"- **Gaps/Risks:** {critique.get('gaps_risks', 'N/A')}\n\n")
                    if parsed.get("overall_ranking"):
                        f.write(f"**Ranking (best to worst):** {', '.join(map(str, parsed['overall_ranking']))}\n\n")
                else:
                    f.write(f"{review.get('raw_response', 'N/A')}\n\n")
                f.write(f"---\n\n")

            # Synthesis
            f.write(f"## Final Synthesis (Chairman)\n\n")
            f.write(f"{self.synthesis['verdict']}\n\n")

            f.write(f"---\n\n")

            # Metadata
            f.write(f"## Session Metadata\n\n")
            f.write(f"- **Session ID:** {self.session_id}\n")
            f.write(f"- **Total Cost:** {format_cost(self.council.total_cost)}\n")
            f.write(f"- **Council Size:** {len(agents)} agents\n")
            f.write(f"- **Peer Reviews:** {len(self.reviews)}\n")
            f.write(f"- **Timestamp:** {datetime.now().isoformat()}\n")

        # Save JSON (structured data)
        json_file = self.session_dir / "full_transcript.json"
        with open(json_file, 'w') as f:
            json.dump({
                "session_id": self.session_id,
                "question": self.question,
                "files": self.files,
                "council": self.council_config,
                "responses": self.responses,
                "reviews": self.reviews,
                "synthesis": self.synthesis,
                "total_cost": self.council.total_cost,
                "timestamp": datetime.now().isoformat()
            }, f, indent=2)

        # Save cost breakdown
        cost_file = self.session_dir / "cost_breakdown.txt"
        with open(cost_file, 'w') as f:
            f.write(f"Agent Council Session Cost Breakdown\n")
            f.write(f"=====================================\n\n")
            f.write(f"Session ID: {self.session_id}\n")
            f.write(f"Total Cost: {format_cost(self.council.total_cost)}\n\n")
            f.write(f"Breakdown:\n")
            f.write(f"  - Council Building: ~${self.council.total_cost * 0.1:.4f}\n")
            f.write(f"  - Agent Execution: ~${self.council.total_cost * 0.5:.4f}\n")
            f.write(f"  - Peer Reviews: ~${self.council.total_cost * 0.25:.4f}\n")
            f.write(f"  - Chairman Synthesis: ~${self.council.total_cost * 0.15:.4f}\n")

        return md_file


async def main():
    import argparse
    parser = argparse.ArgumentParser(description="Agent Council Session Runner")
    parser.add_argument("--question", required=True, help="Question for the council")
    parser.add_argument("--files", nargs="*", help="Context files (PDF, MD, TXT, etc.)")
    parser.add_argument("--model", default="gpt-5.1", choices=["gpt-5", "gpt-5.1", "gpt-5.2"],
                        help="GPT model to use (default: gpt-5.1)")
    args = parser.parse_args()

    # Create and run session
    session = AgentCouncilSession(args.question, args.files, args.model)
    output_file = await session.run()

    # Update spend tracking
    update_spend(session.council.total_cost)

    console.print(f"\n📄 Results saved to: [bold]{output_file}[/bold]")
    console.print(f"💰 Session cost: [bold]{format_cost(session.council.total_cost)}[/bold]\n")


if __name__ == "__main__":
    asyncio.run(main())
