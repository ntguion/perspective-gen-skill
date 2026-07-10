"""Agent configuration module"""

from dataclasses import dataclass, field
from enum import StrEnum


class ReasoningEffort(StrEnum):
    """Reasoning effort levels supported by GPT-5.6."""

    NONE = "none"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    XHIGH = "xhigh"
    MAX = "max"


class Verbosity(StrEnum):
    """Response verbosity levels"""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass
class AgentConfig:
    """Configuration for creating an agent"""

    name: str
    model: str = "gpt-5.6-sol"
    instructions: str = "You are a helpful AI assistant."

    # Tools
    enable_web_search: bool = False
    custom_tools: list = field(default_factory=list)

    # Model settings
    reasoning_effort: ReasoningEffort = ReasoningEffort.MEDIUM
    verbosity: Verbosity = Verbosity.LOW

    # Advanced
    max_turns: int = 10
    disable_tracing: bool = True

    def __post_init__(self):
        """Validate configuration"""
        if not self.name:
            raise ValueError("Agent name is required")
