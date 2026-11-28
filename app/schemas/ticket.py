
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class TicketTriageResult(BaseModel):
    """Structured result produced by the AI agent."""

    model_config = ConfigDict(extra="forbid")

    category: Literal[
        "Network",
        "Hardware",
        "Software",
        "Access",
        "Email",
        "Other",
    ]

    priority: Literal[
        "Low",
        "Medium",
        "High",
        "Critical",
    ]

    affected_service: str | None = None

    assigned_team: str | None = None

    reason: str = Field(
        min_length=10,
        description="Explanation for the classification and priority."
    )

    recommended_action: str = Field(
        min_length=5,
        description="Suggested next step for resolving the issue."
    )

    needs_human_review: bool

    confidence: float = Field(
        ge=0,
        le=1,
        description="Agent's self-reported confidence score."
    )
