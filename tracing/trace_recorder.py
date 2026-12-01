from datetime import datetime, timezone

from tracing.trace_models import TraceEvent


class TraceRecorder:

    def __init__(self, workflow_id: str):
        self.workflow_id = workflow_id
        self.events: list[TraceEvent] = []

    def record(
        self,
        step_id: str,
        event_type: str,
        message: str = "",
        attempt: int = 1,
        inputs: dict | None = None,
        outputs: dict | None = None,
        error: str | None = None,
        duration_ms: float | None = None,
        log_level: str = "INFO",
    ):

        event = TraceEvent(
            workflow_id=self.workflow_id,
            step_id=step_id,
            event_type=event_type,
            timestamp=datetime.now(timezone.utc),
            message=message,
            attempt=attempt,
            inputs=inputs or {},
            outputs=outputs or {},
            error=error,
            duration_ms=duration_ms,
            log_level=log_level,
        )

        self.events.append(event)

        return event

    def get_events(self):
        return self.events

    def get_step_events(self, step_id: str):
        return [
            event
            for event in self.events
            if event.step_id == step_id
        ]

    def get_failed_events(self):
        return [
            event
            for event in self.events
            if event.event_type == "step_failed"
        ]

    def get_event_count(self):
        return len(self.events)