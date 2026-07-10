"""Create OpenAI Agents SDK agents from validated local configuration."""

try:
    from agents import (
        Agent,
        ModelSettings,
        Runner,
        WebSearchTool,
        set_default_openai_key,
        set_tracing_disabled,
    )

    AGENTS_AVAILABLE = True
except ImportError:
    AGENTS_AVAILABLE = False
    Agent = None

from .config import AgentConfig, ReasoningEffort, Verbosity


class AgentBuilder:
    """Builder for creating configured agents"""

    _initialized = False

    @classmethod
    def initialize(cls, api_key: str, disable_tracing: bool = True):
        """Initialize the agent builder with API key"""
        if cls._initialized:
            return

        if not AGENTS_AVAILABLE:
            raise ImportError("agents package not found. Install with: pip install openai-agents")

        if not api_key:
            raise ValueError("OpenAI API key is required")

        set_default_openai_key(api_key)
        if disable_tracing:
            set_tracing_disabled(True)

        cls._initialized = True

    @classmethod
    def create(cls, config: AgentConfig) -> Agent:
        """Create an agent from configuration"""
        if not cls._initialized:
            raise RuntimeError("AgentBuilder not initialized. Call initialize() first.")

        # Build tools list
        tools = []
        if config.enable_web_search:
            tools.append(WebSearchTool())
        tools.extend(config.custom_tools)

        # Create model settings
        reasoning_effort = (
            config.reasoning_effort.value
            if isinstance(config.reasoning_effort, ReasoningEffort)
            else str(config.reasoning_effort)
        )
        verbosity_level = (
            config.verbosity.value
            if isinstance(config.verbosity, Verbosity)
            else str(config.verbosity)
        )
        model_settings = ModelSettings(
            reasoning={"effort": reasoning_effort},
            verbosity=verbosity_level,
        )

        # Create agent
        agent = Agent(
            name=config.name,
            model=config.model,
            instructions=config.instructions,
            tools=tools,
            model_settings=model_settings,
        )

        return agent

    @classmethod
    def create_runner(cls) -> Runner:
        """Create a runner for executing agents"""
        if not cls._initialized:
            raise RuntimeError("AgentBuilder not initialized. Call initialize() first.")
        return Runner()
