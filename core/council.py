"""
Main Agent Council execution module - handles the full 5-step pipeline
"""

import asyncio
import json

from .agent_builder import AgentBuilder
from .config import AgentConfig, ReasoningEffort, Verbosity
from .cost_tracking import DEFAULT_MODEL, calculate_cost


class AgentCouncil:
    """Orchestrates the full Agent Council workflow"""

    def __init__(self, api_key: str, model: str = DEFAULT_MODEL):
        """Initialize with API key and model selection"""
        AgentBuilder.initialize(api_key)
        self.runner = AgentBuilder.create_runner()
        self.model = model
        self.total_cost = 0.0

    async def run_agent(self, agent, prompt: str) -> tuple[str, dict, list]:
        """
        Run a single agent and return response, usage, tools

        Returns:
            (response_text, usage_dict, tools_used_list)
        """
        try:
            result = await self.runner.run(agent, prompt, max_turns=10)

            # Extract response
            if hasattr(result, "output") and result.output:
                response = result.output
            elif hasattr(result, "final_output"):
                response = result.final_output
            else:
                response = str(result)

            # Extract token usage
            usage = {}
            if hasattr(result, "context_wrapper") and hasattr(result.context_wrapper, "usage"):
                u = result.context_wrapper.usage
                usage = {
                    "input_tokens": getattr(u, "input_tokens", 0) or 0,
                    "output_tokens": getattr(u, "output_tokens", 0) or 0,
                }
            elif hasattr(result, "usage"):
                u = result.usage
                usage = {
                    "input_tokens": (
                        getattr(u, "input_tokens", 0) or getattr(u, "prompt_tokens", 0) or 0
                    ),
                    "output_tokens": (
                        getattr(u, "output_tokens", 0) or getattr(u, "completion_tokens", 0) or 0
                    ),
                }

            # Extract tools used
            tools = []
            if hasattr(result, "items") and result.items:
                for it in result.items:
                    tool_name = getattr(it, "tool_name", None) or getattr(it, "tool", None)
                    if tool_name:
                        tools.append(tool_name)

            return response, usage, tools

        except Exception as exc:
            raise RuntimeError(f"Agent execution failed: {exc}") from exc

    async def build_council(self, question: str, context: str = "") -> dict:
        """
        Step 1: Build council of agents

        Returns council configuration dict
        """
        system_instructions = """
You are the Council Builder. Analyze the user's problem and design a council of
specialized AI agents.

OUTPUT: Return ONLY valid JSON (no markdown):
{
    "council_name": "...",
    "strategy_summary": "Why these agents were chosen",
    "agents": [
        {
            "name": "AgentName",
            "persona": "Detailed persona (WHO they are, their expertise, perspective)",
            "reasoning_effort": "medium",
            "enable_web_search": true/false
        }
    ]
}

GUIDELINES:
- 3-5 agents with diverse, complementary perspectives
- Define PERSONA, not task (task assigned later)
- Set enable_web_search=true if agent needs current data
- Set reasoning_effort to 'high' for complex analytical roles
"""

        full_prompt = f"""
USER QUESTION: {question}

{context}

Design the perfect Agent Council. Return strictly JSON.
"""

        # Create builder agent
        config = AgentConfig(
            name="CouncilBuilder",
            model=self.model,
            instructions=system_instructions,
            reasoning_effort=ReasoningEffort.HIGH,
            verbosity=Verbosity.LOW,
        )

        agent = AgentBuilder.create(config)

        # Run with retry
        for attempt in range(2):
            try:
                response, usage, _ = await self.run_agent(agent, full_prompt)

                # Track cost
                cost = calculate_cost(
                    usage.get("input_tokens", 0),
                    usage.get("output_tokens", 0),
                    self.model,
                )
                self.total_cost += cost

                # Clean markdown if present
                cleaned = response.strip()
                if cleaned.startswith("```json"):
                    cleaned = cleaned[7:]
                if cleaned.startswith("```"):
                    cleaned = cleaned[3:]
                if cleaned.endswith("```"):
                    cleaned = cleaned[:-3]

                council = json.loads(cleaned.strip())
                agents = council.get("agents")
                if not isinstance(agents, list) or not 3 <= len(agents) <= 5:
                    raise ValueError("Council must contain between 3 and 5 agents")
                return council

            except (json.JSONDecodeError, ValueError) as exc:
                if attempt == 0:
                    full_prompt += "\n\nPREVIOUS ATTEMPT FAILED. RETURN ONLY RAW VALID JSON."
                else:
                    raise RuntimeError(f"Failed to validate council JSON: {exc}") from exc

        raise RuntimeError("Failed to build council after retries")

    async def execute_council(
        self,
        council: dict,
        question: str,
        context: str = "",
    ) -> list[dict]:
        """
        Step 2: Execute all agents in parallel

        Returns list of agent responses with metadata
        """
        agents_config = council.get("agents", [])

        async def run_single_agent(agent_config: dict, proposal_id: int) -> dict:
            """Run one agent"""
            name = agent_config.get("name", "Unknown")
            persona = agent_config.get("persona", "")

            # Build instructions
            instructions = f"""YOUR JOB: Fully answer the user's query using all tools available.

FORMAT: Start with a 'TLDR:' section (2-3 sentences), then your full response.

YOUR NAME: {name}
YOUR PERSONA: {persona}
"""

            if agent_config.get("enable_web_search"):
                instructions += "\n\nTOOL: You have Web Search. Use it for current data.\n"

            # Determine reasoning effort
            effort_str = agent_config.get("reasoning_effort", "medium")
            effort_map = {
                "none": ReasoningEffort.NONE,
                "low": ReasoningEffort.LOW,
                "medium": ReasoningEffort.MEDIUM,
                "high": ReasoningEffort.HIGH,
                "xhigh": ReasoningEffort.XHIGH,
                "max": ReasoningEffort.MAX,
            }
            effort = effort_map.get(effort_str.lower(), ReasoningEffort.MEDIUM)

            # Create agent
            config = AgentConfig(
                name=name,
                model=self.model,
                instructions=instructions,
                reasoning_effort=effort,
                enable_web_search=agent_config.get("enable_web_search", False),
            )

            agent = AgentBuilder.create(config)

            # Run
            prompt = question if not context else f"{question}\n\n{context}"
            response, usage, tools = await self.run_agent(agent, prompt)

            # Track cost
            cost = calculate_cost(
                usage.get("input_tokens", 0),
                usage.get("output_tokens", 0),
                self.model,
            )
            self.total_cost += cost

            return {
                "proposal_id": proposal_id,
                "agent_name": name,
                "persona": persona,
                "response": response,
                "tools_used": tools,
                "usage": usage,
                "cost": cost,
            }

        # Execute all agents in parallel
        tasks = [
            run_single_agent(agent_cfg, idx) for idx, agent_cfg in enumerate(agents_config, start=1)
        ]

        results = await asyncio.gather(*tasks)
        return results

    async def peer_review(self, council: dict, question: str, responses: list[dict]) -> list[dict]:
        """
        Step 3: Each agent reviews others' responses

        Returns list of review results
        """
        agents_config = council.get("agents", [])

        async def review_others(reviewer_config: dict, other_responses: list[dict]) -> dict:
            """One agent reviews all others"""
            reviewer_name = reviewer_config.get("name", "Unknown")
            persona = reviewer_config.get("persona", "")

            # Prepare anonymous proposals
            proposals_text = ""
            for res in other_responses:
                pid = res["proposal_id"]
                proposals_text += f"\n\n--- PROPOSAL #{pid} ---\n{res['response']}\n"

            prompt = f"""
ORIGINAL QUESTION: {question}

YOUR PERSONA: {persona}

TASK: Review {len(other_responses)} proposals from anonymous council members.

{proposals_text}

OUTPUT: Return ONLY valid JSON:
{{
  "overall_tldr": "1-2 sentences",
  "per_proposal": [
    {{
      "proposal_id": <int>,
      "score": <int 1-5>,
      "strengths": "...",
      "weaknesses": "...",
      "gaps_risks": "...",
      "tldr": "..."
    }}
  ],
  "overall_ranking": [<proposal_ids best to worst>]
}}
"""

            # Create reviewer agent
            effort_str = reviewer_config.get("reasoning_effort", "medium")
            effort_map = {
                "none": ReasoningEffort.NONE,
                "low": ReasoningEffort.LOW,
                "medium": ReasoningEffort.MEDIUM,
                "high": ReasoningEffort.HIGH,
                "xhigh": ReasoningEffort.XHIGH,
                "max": ReasoningEffort.MAX,
            }
            effort = effort_map.get(effort_str.lower(), ReasoningEffort.MEDIUM)

            config = AgentConfig(
                name=f"Reviewer-{reviewer_name}",
                model=self.model,
                instructions=f"You are {reviewer_name}. {persona}",
                reasoning_effort=effort,
                verbosity=Verbosity.LOW,
            )

            agent = AgentBuilder.create(config)

            # Run
            response, usage, _ = await self.run_agent(agent, prompt)

            # Track cost
            cost = calculate_cost(
                usage.get("input_tokens", 0),
                usage.get("output_tokens", 0),
                self.model,
            )
            self.total_cost += cost

            # Parse JSON
            try:
                cleaned = response.strip()
                if cleaned.startswith("```json"):
                    cleaned = cleaned[7:]
                if cleaned.startswith("```"):
                    cleaned = cleaned[3:]
                if cleaned.endswith("```"):
                    cleaned = cleaned[:-3]

                parsed_review = json.loads(cleaned.strip())
            except json.JSONDecodeError:
                parsed_review = None

            return {
                "reviewer_name": reviewer_name,
                "raw_response": response,
                "parsed": parsed_review,
                "usage": usage,
                "cost": cost,
            }

        # Each agent reviews all others
        review_tasks = []
        for proposal_id, agent_config in enumerate(agents_config, start=1):
            other_responses = [
                response for response in responses if response.get("proposal_id") != proposal_id
            ]
            review_tasks.append(review_others(agent_config, other_responses))

        reviews = await asyncio.gather(*review_tasks)
        return reviews

    async def synthesize(self, question: str, responses: list[dict], reviews: list[dict]) -> dict:
        """
        Step 4: Chairman synthesizes final verdict

        Returns final synthesis with metadata
        """
        # Aggregate proposals
        proposals_text = "\n=== COUNCIL PROPOSALS (Anonymized) ===\n"
        for res in responses:
            pid = res["proposal_id"]
            content = res["response"][:8000]  # Truncate if very long
            proposals_text += f"\n--- Proposal #{pid} ---\n{content}\n"

        # Aggregate reviews
        reviews_text = "\n=== PEER REVIEWS (Anonymized) ===\n"
        for idx, review in enumerate(reviews, 1):
            parsed = review.get("parsed")
            if parsed:
                reviews_text += f"\n[Review {idx}]\n{json.dumps(parsed, indent=2)}\n"
            else:
                reviews_text += f"\n[Review {idx}]\n{review.get('raw_response', '')[:2000]}\n"

        chairman_instructions = """
You are the Council Chairman. Synthesize the "Ultimate Best Response" by:
1. Analyzing all proposals
2. Considering peer critiques
3. Filtering weak arguments
4. Elevating strongest ideas
5. Creating a cohesive, authoritative answer

TONE: Professional, decisive, comprehensive. Create a unified narrative, not agent-by-agent summary.
"""

        full_prompt = f"""
USER QUESTION: {question}

{proposals_text}

{reviews_text}

Formulate the final answer based on proposals and peer critiques.
"""

        # Create chairman agent
        config = AgentConfig(
            name="CouncilChairman",
            model=self.model,
            instructions=chairman_instructions,
            reasoning_effort=ReasoningEffort.HIGH,
            verbosity=Verbosity.HIGH,
            enable_web_search=False,
        )

        agent = AgentBuilder.create(config)

        # Run
        response, usage, _ = await self.run_agent(agent, full_prompt)

        # Track cost
        cost = calculate_cost(
            usage.get("input_tokens", 0),
            usage.get("output_tokens", 0),
            self.model,
        )
        self.total_cost += cost

        return {
            "verdict": response,
            "usage": usage,
            "cost": cost,
        }
