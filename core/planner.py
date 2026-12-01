
import json
import os
import uuid

from dotenv import load_dotenv
from google import genai

from models.workflow import WorkflowPlan, WorkflowStep

load_dotenv()

def generate_workflow(task_description: str, available_tools: list[dict]) -> WorkflowPlan:
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing from .env")

    client = genai.Client(
    api_key=api_key,
    http_options={"timeout": 60000}
)

    tools_description = json.dumps(available_tools, indent=2)

    prompt = f"""
    You are an AI workflow planner for TraceFlow.

    Convert the user's task into a logical sequence of executable steps.

    ONLY use the tools listed below.
    Do not invent tools.
    Return ONLY valid JSON.

    Available tools:
    {tools_description}

    User task:
    {task_description}

    Return JSON in this exact structure:
    {{
        "steps": [
            {{
                "step_id": "step_1",
                "name": "Step name",
                "tool_name": "registered_tool_name",
                "description": "What this step does",
                "inputs": {{}},
                "depends_on": []
            }}
        ]
    }}

    Use unique step IDs.
    Include dependencies where necessary.
    Make the workflow practical and sequential when appropriate.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config={
            "response_mime_type": "application/json",
        },
    )

    result = json.loads(response.text)

    steps = [
        WorkflowStep(**step)
        for step in result["steps"]
    ]

    return WorkflowPlan(
        workflow_id=str(uuid.uuid4()),
        task_description=task_description,
        steps=steps,
    )
