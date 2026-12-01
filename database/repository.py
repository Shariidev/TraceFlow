
import json

from database.db import get_connection


def _serialize(value):
    if value is None:
        return None
    return json.dumps(value, default=str)


def save_workflow(plan, diagnosis=None):
    connection = get_connection()

    try:
        steps = plan.steps

        start_times = [s.started_at for s in steps if s.started_at]
        end_times = [s.completed_at for s in steps if s.completed_at]

        started_at = min(start_times) if start_times else None
        completed_at = max(end_times) if end_times else None

        duration_ms = None
        if started_at and completed_at:
            duration_ms = (
                completed_at - started_at
            ).total_seconds() * 1000

        # Save workflow run
        connection.execute(
            """
            INSERT OR REPLACE INTO workflow_runs
            (workflow_id, task_description, status, created_at,
             completed_at, duration_ms)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                plan.workflow_id,
                plan.task_description,
                plan.status,
                str(plan.created_at),
                str(completed_at) if completed_at else None,
                duration_ms,
            ),
        )

        # Save workflow steps
        for step in steps:
            connection.execute(
                """
                INSERT OR REPLACE INTO workflow_steps
                (step_id, workflow_id, name, tool_name, description,
                 status, inputs, outputs, error_message, started_at,
                 completed_at, duration_ms, attempt, depends_on)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    step.step_id,
                    plan.workflow_id,
                    step.name,
                    step.tool_name,
                    step.description,
                    step.status,
                    _serialize(step.inputs),
                    _serialize(step.outputs),
                    step.error_message,
                    str(step.started_at) if step.started_at else None,
                    str(step.completed_at) if step.completed_at else None,
                    step.duration_ms,
                    step.attempt,
                    _serialize(step.depends_on),
                ),
            )

        # Save trace events
        for event in plan.trace_events:
            connection.execute(
                """
                INSERT OR REPLACE INTO trace_events
                (event_id, workflow_id, step_id, event_type,
                 timestamp, message, attempt, inputs, outputs,
                 error, duration_ms, log_level)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event.get("event_id"),
                    plan.workflow_id,
                    event.get("step_id"),
                    event.get("event_type"),
                    event.get("timestamp"),
                    event.get("message"),
                    event.get("attempt"),
                    _serialize(event.get("inputs")),
                    _serialize(event.get("outputs")),
                    event.get("error"),
                    event.get("duration_ms"),
                    event.get("log_level", "INFO"),
                ),
            )

        # Save AI diagnosis
        if diagnosis:
            actual_diagnosis = diagnosis.get("diagnosis", diagnosis)

            connection.execute(
                """
                INSERT INTO diagnoses
                (workflow_id, root_cause, failure_evidence, impact,
                 steps_to_revisit, corrective_action, confidence)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    plan.workflow_id,
                    actual_diagnosis.get("root_cause"),
                    _serialize(actual_diagnosis.get("failure_evidence")),
                    _serialize(actual_diagnosis.get("impact")),
                    _serialize(
                        actual_diagnosis.get("steps_to_revisit")
                    ),
                    actual_diagnosis.get("corrective_action"),
                    actual_diagnosis.get("confidence"),
                ),
            )

        connection.commit()
        print(f"Workflow {plan.workflow_id} saved successfully.")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

def list_workflows(limit=50):
    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT *
            FROM workflow_runs
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


def get_workflow(workflow_id):
    connection = get_connection()

    try:
        row = connection.execute(
            """
            SELECT *
            FROM workflow_runs
            WHERE workflow_id = ?
            """,
            (workflow_id,),
        ).fetchone()

        return dict(row) if row else None

    finally:
        connection.close()


def get_workflow_steps(workflow_id):
    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT *
            FROM workflow_steps
            WHERE workflow_id = ?
            """,
            (workflow_id,),
        ).fetchall()

        steps = [dict(row) for row in rows]

        for step in steps:
            for field in ("inputs", "outputs", "depends_on"):
                if step.get(field):
                    step[field] = json.loads(step[field])

        return steps

    finally:
        connection.close()


def get_trace_events(workflow_id):
    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT *
            FROM trace_events
            WHERE workflow_id = ?
            ORDER BY timestamp ASC
            """,
            (workflow_id,),
        ).fetchall()

        events = [dict(row) for row in rows]

        for event in events:
            for field in ("inputs", "outputs"):
                if event.get(field):
                    event[field] = json.loads(event[field])

        return events

    finally:
        connection.close()


def get_diagnoses(workflow_id):
    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT *
            FROM diagnoses
            WHERE workflow_id = ?
            ORDER BY created_at DESC
            """,
            (workflow_id,),
        ).fetchall()

        diagnoses = [dict(row) for row in rows]

        for diagnosis in diagnoses:
            for field in ("failure_evidence", "impact", "steps_to_revisit"):
                if diagnosis.get(field):
                    diagnosis[field] = json.loads(diagnosis[field])

        return diagnoses

    finally:
        connection.close()


def get_workflow_details(workflow_id):
    workflow = get_workflow(workflow_id)

    if workflow is None:
        return None

    return {
        "workflow": workflow,
        "steps": get_workflow_steps(workflow_id),
        "trace_events": get_trace_events(workflow_id),
        "diagnoses": get_diagnoses(workflow_id),
    }

def save_diagnosis(workflow_id, diagnosis):
    connection = get_connection()

    try:
        actual_diagnosis = diagnosis.get("diagnosis", diagnosis)

        # Keep only the latest diagnosis for this workflow.
        connection.execute(
            "DELETE FROM diagnoses WHERE workflow_id = ?",
            (workflow_id,),
        )

        connection.execute(
            """
            INSERT INTO diagnoses
            (workflow_id, root_cause, failure_evidence, impact,
             steps_to_revisit, corrective_action, confidence)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                workflow_id,
                actual_diagnosis.get("root_cause"),
                _serialize(actual_diagnosis.get("failure_evidence")),
                _serialize(actual_diagnosis.get("impact")),
                _serialize(actual_diagnosis.get("steps_to_revisit")),
                actual_diagnosis.get("corrective_action"),
                actual_diagnosis.get("confidence"),
            ),
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
