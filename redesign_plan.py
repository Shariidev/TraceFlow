from pathlib import Path

path = Path("app.py")
source = path.read_text(encoding="utf-8")

start = source.index("    for index, step in enumerate(plan.steps):", source.index("# -------------------- PLAN REVIEW"))
end = source.index("    col1, col2 = st.columns(2)", start)

replacement = '''    # Interactive workflow flow diagram
    st.markdown("### ◈ WORKFLOW FLOW")

    plan_selection_key = "selected_plan_step"

    if (
        plan_selection_key not in st.session_state
        or st.session_state[plan_selection_key][0] != plan.workflow_id
    ):
        st.session_state[plan_selection_key] = (
            plan.workflow_id, plan.steps[0].step_id
        )

    plan_names = {
        "load_dataset": "Load Dataset",
        "validate_data": "Validate Data",
        "categorize_feedback": "Categorize Feedback",
        "calculate_statistics": "Calculate Statistics",
    }

    def plan_readable_name(step):
        return plan_names.get(
            step.tool_name,
            step.name.replace("_", " ").title()
        )

    # Selectable flow nodes
    for index, step in enumerate(plan.steps):
        node_cols = st.columns([1, 5])

        with node_cols[0]:
            st.markdown(
                f'<div style="text-align:center; padding-top:12px; '
                f'font-size:22px; color:#00D9FF;">'
                f'{index + 1:02d}</div>',
                unsafe_allow_html=True,
            )

        with node_cols[1]:
            selected = (
                st.session_state[plan_selection_key][1] == step.step_id
            )

            if st.button(
                f"{'◈ ' if selected else '◇ '}"
                f"{plan_readable_name(step)}"
                f"{'  ✓ SELECTED' if selected else ''}",
                key=f"plan_node_{plan.workflow_id}_{step.step_id}",
                use_container_width=True,
            ):
                st.session_state[plan_selection_key] = (
                    plan.workflow_id, step.step_id
                )

            st.caption(step.description)

        if index < len(plan.steps) - 1:
            st.markdown(
                '<div style="text-align:center; color:#00D9FF; '
                'font-size:22px; margin:0;">↓</div>',
                unsafe_allow_html=True,
            )

    # Selected plan-step inspector
    selected_plan_id = st.session_state[plan_selection_key][1]

    selected_plan_step = next(
        (s for s in plan.steps if s.step_id == selected_plan_id),
        plan.steps[0],
    )

    st.markdown("---")
    st.markdown("### ◈ STEP INSPECTOR")

    st.markdown(f"## {plan_readable_name(selected_plan_step)}")
    st.markdown(f"**DESCRIPTION:** {selected_plan_step.description}")

    dependencies = selected_plan_step.depends_on or []

    st.markdown("#### DATA FLOW")
    flow_cols = st.columns(3)

    with flow_cols[0]:
        st.markdown("**INPUT FROM**")
        if dependencies:
            for dep in dependencies:
                dep_step = next(
                    (s for s in plan.steps if s.step_id == dep),
                    None,
                )
                st.write(
                    plan_readable_name(dep_step)
                    if dep_step else dep
                )
        else:
            st.write("Initial input")

    with flow_cols[1]:
        st.markdown("**SELECTED STEP**")
        st.info(plan_readable_name(selected_plan_step))

    with flow_cols[2]:
        st.markdown("**OUTPUT TO**")
        next_steps = [
            s for s in plan.steps
            if selected_plan_step.step_id in (s.depends_on or [])
        ]
        if next_steps:
            for next_step in next_steps:
                st.write(plan_readable_name(next_step))
        else:
            st.write("Final workflow output")

    st.markdown("#### INPUTS")
    if selected_plan_step.inputs:
        st.json(selected_plan_step.inputs)
    else:
        st.info("No explicit inputs. This step starts with initial data.")

    with st.expander("⌘ TECHNICAL PLAN DETAILS"):
        st.markdown("**Tool / Function**")
        st.code(selected_plan_step.tool_name)

        st.markdown("**Step ID**")
        st.code(selected_plan_step.step_id)

        st.markdown("**Dependencies**")
        st.write(dependencies if dependencies else "None")

        st.markdown("**Full Step Configuration**")
        st.json(selected_plan_step.model_dump())

'''

source = source[:start] + replacement + source[end:]

path.write_text(source, encoding="utf-8")

print("PLAN FLOW REDESIGN PATCH APPLIED SUCCESSFULLY")