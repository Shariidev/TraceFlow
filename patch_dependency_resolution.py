from pathlib import Path

path = Path("core/prefect_runner.py")
source = path.read_text(encoding="utf-8")

helper = r'''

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

        match = re.fullmatch(
            r"\$?(step_\d+)\.output(?:\.(.+))?",
            value.strip(),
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

'''

if "def resolve_step_inputs(" not in source:
    source = source.replace(
        "_ACTIVE_REGISTRY = None",
        "_ACTIVE_REGISTRY = None" + helper,
        1,
    )

old_tracking = '''    completed_ids = set()
    failed_ids = set()
'''

new_tracking = '''    completed_ids = set()
    failed_ids = set()
    step_outputs = {}
'''

if "    step_outputs = {}" not in source:
    if old_tracking not in source:
        raise SystemExit("Could not find execution tracking section.")

    source = source.replace(old_tracking, new_tracking, 1)

old_execution = '''                result = execute_registered_tool(
                    step.tool_name,
                    step.inputs,
                )
'''

new_execution = '''                resolved_inputs = resolve_step_inputs(
                    step.inputs, step_outputs
                )

                result = execute_registered_tool(
                    step.tool_name,
                    resolved_inputs,
                )
'''

if new_execution not in source:
    if old_execution not in source:
        raise SystemExit("Could not find tool execution section.")

    source = source.replace(old_execution, new_execution, 1)

old_completed = '''                step.status = "completed"
                completed_ids.add(step_id)
'''

new_completed = '''                step.status = "completed"
                step_outputs[step_id] = result
                completed_ids.add(step_id)
'''

if "step_outputs[step_id] = result" not in source:
    if old_completed not in source:
        raise SystemExit("Could not find completion tracking section.")

    source = source.replace(old_completed, new_completed, 1)

path.write_text(source, encoding="utf-8")

print("PATCH SUCCESSFUL: Step output resolution added.")