from pathlib import Path

path = Path("core/prefect_runner.py")
source = path.read_text(encoding="utf-8")

changes = [
    (
        "from database.repository import save_workflow\n",
        "from database.repository import save_workflow\n\n"
        "_ACTIVE_REGISTRY = None\n",
    ),
    (
        "def execute_registered_tool(\n"
        "    tool_name: str,\n"
        "    inputs: dict,\n"
        "    registry: ToolRegistry,\n"
        "):\n"
        "    print(f\"Executing tool: {tool_name}\")\n\n"
        "    result = registry.execute(tool_name, inputs)\n",
        "def execute_registered_tool(\n"
        "    tool_name: str,\n"
        "    inputs: dict,\n"
        "):\n"
        "    print(f\"Executing tool: {tool_name}\")\n\n"
        "    if _ACTIVE_REGISTRY is None:\n"
        "        raise RuntimeError(\"Tool registry is not initialized.\")\n\n"
        "    result = _ACTIVE_REGISTRY.execute(tool_name, inputs)\n",
    ),
    (
        "def execute_workflow(\n"
        "    plan: WorkflowPlan,\n"
        "    registry: ToolRegistry,\n"
        ") -> WorkflowPlan:\n\n"
        "    validate_plan(plan, registry.get_tool_names())\n",
        "def _execute_workflow_flow(\n"
        "    plan: WorkflowPlan,\n"
        ") -> WorkflowPlan:\n\n"
        "    if _ACTIVE_REGISTRY is None:\n"
        "        raise RuntimeError(\"Tool registry is not initialized.\")\n\n"
        "    validate_plan(plan, _ACTIVE_REGISTRY.get_tool_names())\n",
    ),
    (
        "                result = execute_registered_tool(\n"
        "                    step.tool_name,\n"
        "                    step.inputs,\n"
        "                    registry,\n"
        "                )",
        "                result = execute_registered_tool(\n"
        "                    step.tool_name,\n"
        "                    step.inputs,\n"
        "                )",
    ),
]

for old, new in changes:
    count = source.count(old)
    if count != 1:
        raise SystemExit(
            f"PATCH ABORTED: Expected exactly one match, found {count}.\n"
            f"Snippet: {old[:150]!r}"
        )
    source = source.replace(old, new, 1)

source += (
    "\n\n"
    "def execute_workflow(plan: WorkflowPlan, registry: ToolRegistry) "
    "-> WorkflowPlan:\n"
    "    global _ACTIVE_REGISTRY\n\n"
    "    _ACTIVE_REGISTRY = registry\n"
    "    try:\n"
    "        return _execute_workflow_flow(plan)\n"
    "    finally:\n"
    "        _ACTIVE_REGISTRY = None\n"
)

path.write_text(source, encoding="utf-8")
print("PATCH SUCCESSFUL: Prefect registry parameter issue fixed.")