
import json
import os

from dotenv import load_dotenv
from google import genai


load_dotenv()


def diagnose_failure(plan):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing.")

    client = genai.Client(
        api_key=api_key,
        http_options={"timeout": 60000}
    )

    failed_steps = [
        step.model_dump(mode="json")
        for step in plan.steps
        if step.status == "failed"
    ]

    skipped_steps = [
        step.model_dump(mode="json")
        for step in plan.steps
        if step.status == "skipped"
    ]

    if not failed_steps:
        raise ValueError("No failed steps found to diagnose.")

    trace_events = plan.trace_events

    diagnostic_input = {
        "task_description": plan.task_description,
        "workflow_status": plan.status,
        "failed_steps": failed_steps,
        "skipped_steps": skipped_steps,
        "execution_trace": trace_events,
    }

    prompt = f"""
You are TraceFlow, an AI workflow execution diagnostics engine.

Analyze the actual execution evidence provided below.

Your task is to identify the root cause of failure,
explain the impact on downstream steps, and recommend
what should be revisited.

Do not invent facts that are not present in the evidence.
Clearly distinguish observed facts from possible causes.

Return ONLY valid JSON with these exact keys:

{{
    "root_cause": "Explanation of the failure",
    "failure_evidence": "Specific evidence from the trace",
    "impact": "Impact on the workflow and downstream steps",
    "steps_to_revisit": [
        {{
            "step_id": "Step ID",
            "reason": "Why this step needs revisiting"
        }}
    ],
    "corrective_action": "Recommended corrective action",
    "confidence": "High, Medium, or Low"
}}

Execution evidence:

{json.dumps(diagnostic_input, indent=2, default=str)}
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config={
            "response_mime_type": "application/json"
        }
    )

    if not response.text:
        raise ValueError("Gemini returned an empty diagnosis.")

    diagnosis = json.loads(response.text)

    return diagnosis
