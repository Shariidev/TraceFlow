
from models.workflow import WorkflowPlan


def validate_plan(
    plan: WorkflowPlan,
    registered_tools: set[str],
) -> None:

    steps = plan.steps

    if not steps:
        raise ValueError("Workflow plan contains no steps.")

    # 1. Check for duplicate step IDs
    step_ids = [step.step_id for step in steps]

    if len(step_ids) != len(set(step_ids)):
        raise ValueError("Workflow contains duplicate step IDs.")

    step_id_set = set(step_ids)

    # 2. Check whether all tools are registered
    for step in steps:
        if step.tool_name not in registered_tools:
            raise ValueError(
                f"Unregistered tool: {step.tool_name}"
            )

    # 3. Check dependency validity
    for step in steps:
        for dependency in step.depends_on:

            if dependency not in step_id_set:
                raise ValueError(
                    f"Step '{step.step_id}' depends on "
                    f"unknown step '{dependency}'."
                )

            if dependency == step.step_id:
                raise ValueError(
                    f"Step '{step.step_id}' cannot depend on itself."
                )

    # 4. Detect circular dependencies
    graph = {
        step.step_id: step.depends_on
        for step in steps
    }

    visited = set()
    active_path = set()

    def visit(step_id: str):

        if step_id in active_path:
            raise ValueError(
                "Workflow contains circular dependencies."
            )

        if step_id in visited:
            return

        active_path.add(step_id)

        for dependency in graph[step_id]:
            visit(dependency)

        active_path.remove(step_id)
        visited.add(step_id)

    for step_id in graph:
        visit(step_id)

    # 5. Validation successful
    return None
