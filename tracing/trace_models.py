from datetime import datetime, timezone
from typing import Any, Literal
from pydantic import BaseModel, Field
import uuid


class TraceEvent(BaseModel):
    event_id: str = Field(default_factory=lambda: str(uuid.uuid4()))

    workflow_id: str
    step_id: str

    event_type: Literal[
        "step_started",
        "step_completed",
        "step_failed",
        "step_skipped",
        "log",
    ]

    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    message: str = ""

    attempt: int = 1

    inputs: dict[str, Any] = Field(default_factory=dict)
    outputs: dict[str, Any] = Field(default_factory=dict)

    error: str | None = None

    duration_ms: float | None = None

    log_level: Literal[
        "INFO", "WARNING", "ERROR", "DEBUG"
    ] = "INFO"