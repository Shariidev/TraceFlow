
from datetime import datetime, timezone
from time import perf_counter

from prefect import flow, task

from core.plan_validator import validate_plan
from core.tool_registry import ToolRegistry
from models.workflow import WorkflowPlan
from tracing.trace_recorder import TraceRecorder
from database.repository import save_workflow

_ACTIVE_REGISTRY = None

def resolve_step_inputs(inputs, step_outputs):
    """Resolve references to outputs from previously completed steps."""

    import re

    def resolve(value, argument_name=None):

        if isinstance(value, dict):
            return {
                key: resolve(item, key)
                for key, item in value.items()
            }

        if isinstance(value, list):
            return [resolve(item, argument_name) for item in value]

        if not isinstance(value, str):
            return value
        value = value.strip()

        match = re.fullmatch(
            r"\{\{steps\.(step_\d+)\.output(?:\.(.+))?\}\}",
            value,
        )

        if match:
            step_id, output_path = match.groups()
        else:
            match = re.fullmatch(
                r"\$?(step_\d+)\.output(?:\.(.+))?",
                value,
            )

            if not match:
                return value

            step_id, output_path = match.groups()
        if step_id not in step_outputs:
            raise ValueError(
                f"Referenced step output unavailable: {step_id}"
            )

        result = step_outputs[step_id]

        if output_path:
            for key in output_path.split("."):
                if isinstance(result, dict) and key in result:
                    result = result[key]
                else:
                    raise ValueError(
                        f"Output path not found: {value}"
                    )

            return result

        if isinstance(result, dict) and argument_name in result:
            return result[argument_name]

        if argument_name == "data" and isinstance(result, dict):
            if "data" in result:
                return result["data"]

        return result

    return {
        key: resolve(value, key)
        for key, value in inputs.items()
    }




@task(name="TraceFlow Tool Execution", log_prints=True)
def execute_registered_tool(
    tool_name: str,
    inputs: dict,
):
    print(f"Executing tool: {tool_name}")

    if _ACTIVE_REGISTRY is None:
        raise RuntimeError("Tool registry is not initialized.")

    result = _ACTIVE_REGISTRY.execute(tool_name, inputs)

    print(f"Tool completed: {tool_name}")

    return result


@flow(
    name="TraceFlow AI Workflow",
    log_prints=True,
    persist_result=False,
)
def _execute_workflow_flow(
    plan: WorkflowPlan,
) -> WorkflowPlan:

    if _ACTIVE_REGISTRY is None:
        raise RuntimeError("Tool registry is not initialized.")

    validate_plan(plan, _ACTIVE_REGISTRY.get_tool_names())

    recorder = TraceRecorder(plan.workflow_id)

    plan.status = "running"

    completed_ids = set()
    failed_ids = set()
    step_outputs = {}

    remaining = {step.step_id: step for step in plan.steps}

    while remaining:

        progress = False

        for step_id, step in list(remaining.items()):

            if not all(
                dep in completed_ids or dep in failed_ids
                for dep in step.depends_on
            ):
                continue

            # Skip steps whose dependencies failed.
            if any(dep in failed_ids for dep in step.depends_on):

                step.status = "skipped"
                failed_ids.add(step_id)

                recorder.record(
                    step_id=step_id,
                    event_type="step_skipped",
                    message="Skipped because a dependency failed.",
                    attempt=step.attempt,
                    inputs=step.inputs,
                    log_level="WARNING",
                )

                del remaining[step_id]
                progress = True
                continue

            step.status = "running"
            step.started_at = datetime.now(timezone.utc)
            step.attempt += 1

            start_time = perf_counter()

            recorder.record(
                step_id=step_id,
                event_type="step_started",
                message=f"Started step: {step.name}",
                attempt=step.attempt,
                inputs=step.inputs,
            )

            try:

                resolved_inputs = resolve_step_inputs(
                    step.inputs, step_outputs
                )

                result = execute_registered_tool(
                    step.tool_name,
                    resolved_inputs,
                )

                if isinstance(result, dict):
                    step.outputs = result
                else:
                    step.outputs = {"result": result}

                step.status = "completed"
                step_outputs[step_id] = result
                completed_ids.add(step_id)

                print(f"Step completed: {step.name}")

            except Exception as error:

                step.status = "failed"
                step.error_message = str(error)
                failed_ids.add(step_id)

                print(f"Step failed: {step.name}: {error}")

            finally:

                step.completed_at = datetime.now(timezone.utc)

                step.duration_ms = (
                    perf_counter() - start_time
                ) * 1000

            # Record the actual result of the step.
            if step.status == "completed":

                recorder.record(
                    step_id=step_id,
                    event_type="step_completed",
                    message=f"Completed step: {step.name}",
                    attempt=step.attempt,
                    inputs=step.inputs,
                    outputs=step.outputs,
                    duration_ms=step.duration_ms,
                )

            elif step.status == "failed":

                recorder.record(
                    step_id=step_id,
                    event_type="step_failed",
                    message=f"Failed step: {step.name}",
                    attempt=step.attempt,
                    inputs=step.inputs,
                    error=step.error_message,
                    duration_ms=step.duration_ms,
                    log_level="ERROR",
                )

            del remaining[step_id]
            progress = True

        if not progress:
            raise RuntimeError(
                "Workflow could not progress. Check step dependencies."
            )

    plan.status = "failed" if failed_ids else "completed"

    # Attach recorded execution events to the workflow plan.
    plan.trace_events = [
        event.model_dump(mode="json")
        for event in recorder.get_events()
    ]

    # Automatically save workflow, steps and traces to SQLite.
    save_workflow(plan)

    print(f"Workflow finished with status: {plan.status}")
    print(f"Trace events recorded: {recorder.get_event_count()}")
    print("Workflow persisted to SQLite.")

    return plan


def execute_workflow(plan: WorkflowPlan, registry: ToolRegistry) -> WorkflowPlan:
    global _ACTIVE_REGISTRY

    _ACTIVE_REGISTRY = registry
    try:
        return _execute_workflow_flow(plan)
    finally:
        _ACTIVE_REGISTRY = None
