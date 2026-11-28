
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Literal


@dataclass
class ToolCall:
    """Represents a tool call requested by the LLM."""

    name: str
    arguments: dict[str, Any]
    call_id: str


@dataclass
class LLMResponse:
    """Standardized response returned by an LLM."""
    type: Literal["text", "tool_call"]
    content: str | None = None
    tool_calls: list[ToolCall] | None = None
    provider_data: Any = None


class BaseLLM(ABC):
    """Contract that every LLM provider must implement."""

    @abstractmethod
    def generate(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
    ) -> LLMResponse:
        """Generate a response based on conversation messages."""
        pass
