from pathlib import Path

path = Path("app.py")
source = path.read_text(encoding="utf-8")

replacements = [
    (
        "from core.plan_validator import validate_plan\n",
        "from core.plan_validator import validate_plan\n"
        "from core.prefect_runner import execute_workflow\n",
    ),
    (
        'if "approved_plan" not in st.session_state:\n'
        "    st.session_state.approved_plan = False\n",
        'if "approved_plan" not in st.session_state:\n'
        "    st.session_state.approved_plan = False\n\n"
        'if "execution_result" not in st.session_state:\n'
        "    st.session_state.execution_result = None\n",
    ),
    (
        "                    st.session_state.approved_plan = False\n\n"
        "                    st.success(\"Workflow plan generated successfully.\")",
        "                    st.session_state.approved_plan = False\n"
        "                    st.session_state.execution_result = None\n\n"
        "                    st.success(\"Workflow plan generated successfully.\")",
    ),
    (
        '            st.session_state.approved_plan = False\n'
        "            st.rerun()\n",
        '            st.session_state.approved_plan = False\n'
        "            st.session_state.execution_result = None\n"
        "            st.rerun()\n",
    ),
    (
        '    if st.session_state.approved_plan:\n'
        '        st.success(\n'
        '            "PLAN APPROVED. Execution integration is the next milestone."\n'
        "        )",
        '    if st.session_state.approved_plan:\n'
        '        st.success("PLAN APPROVED. READY FOR EXECUTION.")\n\n'
        '        if st.button("▶ EXECUTE APPROVED WORKFLOW", use_container_width=True):\n'
        '            with st.spinner("Prefect is executing the workflow..."):\n'
        "                try:\n"
        "                    execution_plan = execute_workflow(plan, registry)\n"
        "                    st.session_state.execution_result = execution_plan\n"
        '                except Exception as e:\n'
        '                    st.error(f"Execution error: {e}")\n\n'
        "        result = st.session_state.execution_result\n"
        "        if result is not None:\n"
        '            st.markdown("### ◈ EXECUTION RESULT")\n'
        '            st.markdown(f"**STATUS:** `{result.status}`")\n\n'
        "            for index, step in enumerate(result.steps):\n"
        "                with st.expander(\n"
        '                    f"{index + 1} // {step.name} // {step.status}",\n'
        "                    expanded=True,\n"
        "                ):\n"
        '                    st.markdown(f"**TOOL:** `{step.tool_name}`")\n'
        "                    st.markdown(f\"**DESCRIPTION:** {step.description}\")\n"
        "                    st.markdown(\"**INPUTS**\")\n"
        "                    st.json(step.inputs)\n"
        "                    if step.outputs is not None:\n"
        '                        st.markdown("**OUTPUTS**")\n'
        "                        st.json(step.outputs)\n"
        "                    if step.error_message:\n"
        '                        st.error(step.error_message)\n'
        "                    if step.duration_ms is not None:\n"
        '                        st.caption(f"Duration: {step.duration_ms} ms")\n'
        "                        st.caption(f\"Attempt: {step.attempt}\")"
    ),
]

for old, new in replacements:
    count = source.count(old)
    if count != 1:
        raise SystemExit(
            f"PATCH ABORTED: Expected exactly 1 match, found {count}.\n"
            f"Snippet starts with: {old[:120]!r}"
        )
    source = source.replace(old, new, 1)

path.write_text(source, encoding="utf-8")
print("PATCH SUCCESSFUL: Prefect execution integration added to app.py.")