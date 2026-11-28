
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class SearchIncidentsArgs(BaseModel):
    """Arguments required to search historical incidents."""

    model_config = ConfigDict(extra="forbid")

    keyword: str = Field(
        min_length=1,
        description="Keywords describing the technical problem."
    )

    service_name: str | None = Field(
        default=None,
        description="Optional affected service name."
    )

    limit: int = Field(
        default=5,
        ge=1,
        le=20,
        description="Maximum number of incidents to return."
    )

    @field_validator("keyword")
    @classmethod
    def validate_keyword(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Keyword cannot be empty.")

        return value

    @field_validator("service_name")
    @classmethod
    def validate_service_name(cls, value: str | None) -> str | None:
        if value is None:
            return None

        value = value.strip()

        if not value:
            return None

        return value


class LookupServiceArgs(BaseModel):
    """Arguments required to look up a service."""

    model_config = ConfigDict(extra="forbid")

    service_name: str = Field(
        min_length=1,
        description="Name of the service to look up."
    )

    @field_validator("service_name")
    @classmethod
    def validate_service_name(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Service name cannot be empty.")

        return value


ToolName = Literal[
    "search_incidents",
    "lookup_service"
]
