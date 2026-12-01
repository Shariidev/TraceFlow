
from datetime import datetime, timezone
from typing import Any, Literal

from pydantic import BaseModel, Field


StepStatus = Literal[
    "pending",
    "running",
    "completed",
    "failed",
    "retrying",
    "skipped",
    "cancelled",
]


class WorkflowStep(BaseModel):
    step_id: str
    name: str
    tool_name: str
    description: str
    inputs: dict[str, Any] = Field(default_factory=dict)
    depends_on: list[str] = Field(default_factory=list)

    status: StepStatus = "pending"
    outputs: dict[str, Any] = Field(default_factory=dict)
    error_message: str | None = None

    started_at: datetime | None = None
    completed_at: datetime | None = None
    duration_ms: float | None = None
    attempt: int = 0


class WorkflowPlan(BaseModel):
    workflow_id: str
    task_description: str
    steps: list[WorkflowStep]
    status: StepStatus = "pending"
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    trace_events: list[dict] = Field(default_factory=list)