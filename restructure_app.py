
from pathlib import Path

app_path = Path("app.py")
source = app_path.read_text(encoding="utf-8").splitlines()

# Preserve the complete existing theme (through the CSS block).
prefix = "\n".join(source[:298]) + "\n"

new_app = r'''

# -------------------- INITIALIZATION --------------------
@st.cache_resource
def initialize_registry():
    return build_registry()

registry = initialize_registry()

for key, default in {
    "generated_plan": None,
    "approved_plan": False,
    "execution_result": None,
    "task_text": "",
    "selected_plan_step": None,
    "selected_execution_step": None,
    "page_nav": "Command Center",
    "pending_navigation": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

# Apply navigation requests before the navigation widget is rendered.
if st.session_state.pending_navigation:
    st.session_state.page_nav = st.session_state.pending_navigation
    st.session_state.pending_navigation = None


# -------------------- DATA --------------------
try:
    history = list_workflows()
except Exception as e:
    history = []
    st.error(f"Database error: {e}")
    history = []

total_runs = len(history)
completed_runs = sum(r["status"] == "completed" for r in history)
failed_runs = sum(r["status"] == "failed" for r in history)
success_rate = completed_runs / total_runs * 100 if total_runs else 0


# -------------------- NAVIGATION --------------------
with st.sidebar:
    st.markdown(
        '<h2 class="neon-title">⚡ TRACEFLOW</h2>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="sys-label">NEURAL EXECUTION OBSERVABILITY</div>',
        unsafe_allow_html=True,
    )
    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Command Center",
            "Workflow Studio",
            "Execution Details",
            "Trace Archive",
        ],
        key="page_nav",
        label_visibility="collapsed",
    )

    st.divider()
    st.markdown("### SYSTEM STATUS")
    st.markdown("🟢 **APPLICATION** ONLINE")
    st.markdown("🟢 **TOOL REGISTRY** ONLINE")
    st.markdown("🟢 **DATABASE** CONNECTED")
    st.markdown("🟣 **GEMINI PLANNER** READY")

    st.divider()
    st.markdown('<div class="sys-label">REGISTERED TOOLS</div>',
                unsafe_allow_html=True)
    for tool in registry.list_tools():
        st.caption(f"◈ {tool.name}")


# -------------------- SHARED HELPERS --------------------
readable_names = {
    "load_dataset": "Load Dataset",
    "validate_data": "Validate Data",
    "categorize_feedback": "Categorize Feedback",
    "calculate_statistics": "Calculate Statistics",
}

def readable_name(step):
    return readable_names.get(
        step.tool_name, step.name.replace("_", " ").title()
    )

def plan_readable_name(step):
    return readable_name(step)

def result_summary(step):
    output = step.outputs
    if isinstance(output, dict):
        message = output.get("message")
        if message:
            return str(message)
        if output.get("row_count") is not None:
            return f'{output["row_count"]} records processed'
        if output.get("total_feedback") is not None:
            return f'{output["total_feedback"]} feedback records analyzed'
        if output.get("category_counts") is not None:
            return "Feedback categories generated"

    return {
        "load_dataset": "Dataset loaded successfully",
        "validate_data": "Data validation completed",
        "categorize_feedback": "Feedback categories generated",
        "calculate_statistics": "Statistics calculated",
    }.get(step.tool_name, step.description)

def find_value(obj, key):
    if isinstance(obj, dict):
        if key in obj:
            return obj[key]
        for value in obj.values():
            found = find_value(value, key)
            if found is not None:
                return found
    elif isinstance(obj, list):
        for value in obj:
            found = find_value(value, key)
            if found is not None:
                return found
    return None

def extract_from_steps(steps, key):
    for step in steps:
        found = find_value(step.outputs, key)
        if found is not None:
            return found
    return None

def navigate_to(target):
    st.session_state.pending_navigation = target
    st.rerun()


# -------------------- COMMAND CENTER --------------------
if page == "Command Center":
    st.markdown(
        '<div class="sys-label">TRACEFLOW / NEURAL OPERATIONS / OVERVIEW</div>',
        unsafe_allow_html=True,
    )
    st.title("COMMAND CENTER")
    st.markdown("Plan. Execute. Observe. Diagnose. Recover.")
    st.divider()

    # System metrics
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("TOTAL EXECUTIONS", total_runs)
    c2.metric("COMPLETED", completed_runs)
    c3.metric("FAILED", failed_runs)
    c4.metric("SUCCESS RATE", f"{success_rate:.1f}%")

    # Analytics stay on the Command Center.
    st.markdown("### ◈ EXECUTION ANALYTICS")

    chart_col1, chart_col2 = st.columns(2)

    status_counts = {
        "Completed": completed_runs,
        "Failed": failed_runs,
        "Other": total_runs - completed_runs - failed_runs,
    }

    with chart_col1:
        fig = go.Figure(
            data=[go.Pie(
                labels=list(status_counts.keys()),
                values=list(status_counts.values()),
                hole=0.65,
                textinfo="label+value",
            )]
        )
        fig.update_layout(
            template="plotly_dark",
            title="EXECUTION STATUS",
            paper_bgcolor="#080d14",
            plot_bgcolor="#080d14",
            font=dict(color="#e8eaf5"),
            height=350,
        )
        st.plotly_chart(fig, use_container_width=True)

    with chart_col2:
        fig2 = go.Figure()
        fig2.add_trace(go.Bar(
            x=list(status_counts.keys()),
            y=list(status_counts.values()),
            text=list(status_counts.values()),
            textposition="auto",
        ))
        fig2.update_layout(
            template="plotly_dark",
            title="RUN DISTRIBUTION",
            paper_bgcolor="#080d14",
            plot_bgcolor="#080d14",
            font=dict(color="#e8eaf5"),
            height=350,
        )
        st.plotly_chart(fig2, use_container_width=True)

    st.divider()
    st.markdown("### ◈ LAUNCH WORKFLOW")
    st.caption("Describe your task. Gemini will construct an executable plan.")

    task = st.text_area(
        "TASK INPUT",
        placeholder="Describe the task you want TraceFlow to orchestrate...",
        height=120,
        key="task_text",
        label_visibility="collapsed",
    )

    if st.button("⚡ GENERATE WORKFLOW PLAN", use_container_width=True):
        if not task.strip():
            st.warning("Enter a task description first.")
        else:
            with st.spinner("Gemini is constructing your workflow..."):
                try:
                    descriptions = get_tool_descriptions(registry)
                    plan = generate_workflow(task.strip(), descriptions)
                    validate_plan(plan, registry.get_tool_names())

                    st.session_state.generated_plan = plan
                    st.session_state.approved_plan = False
                    st.session_state.execution_result = None
                    st.session_state.selected_plan_step = plan.steps[0].step_id
                    st.session_state.pending_navigation = "Workflow Studio"
                    st.rerun()
                except Exception as e:
                    st.error(f"Planner error: {e}")

    st.divider()
    st.markdown("### ◈ WORKSPACE ACCESS")

    nav_cols = st.columns(3)
    with nav_cols[0]:
        if st.button("◈ WORKFLOW STUDIO", use_container_width=True):
            navigate_to("Workflow Studio")
    with nav_cols[1]:
        if st.button("▣ EXECUTION DETAILS", use_container_width=True):
            navigate_to("Execution Details")
    with nav_cols[2]:
        if st.button("⌘ TRACE ARCHIVE", use_container_width=True):
            navigate_to("Trace Archive")


# -------------------- WORKFLOW STUDIO --------------------
if page == "Workflow Studio":
    st.markdown(
        '<div class="sys-label">TRACEFLOW / WORKSPACE / PLAN INTERCEPT</div>',
        unsafe_allow_html=True,
    )
    st.title("WORKFLOW STUDIO")

    plan = st.session_state.generated_plan

    if not plan:
        st.info("Generate a workflow plan from the Command Center first.")
        if st.button("← RETURN TO COMMAND CENTER"):
            navigate_to("Command Center")
    else:
        st.markdown(f"**TASK:** {plan.task_description}")
        st.caption(
            f"WORKFLOW ID: {plan.workflow_id}  //  "
            f"{len(plan.steps)} PLANNED OPERATIONS"
        )

        if not st.session_state.selected_plan_step or (
            st.session_state.selected_plan_step not in
            [s.step_id for s in plan.steps]
        ):
            st.session_state.selected_plan_step = plan.steps[0].step_id

        # Compact selectable flow + inspector side by side
        graph_col, inspector_col = st.columns([1.1, 1.5])

        with graph_col:
            st.markdown("### ◈ WORKFLOW FLOW")
            for i, step in enumerate(plan.steps):
                is_selected = (
                    st.session_state.selected_plan_step == step.step_id
                )
                label = (
                    f"{'◈' if is_selected else '◇'} "
                    f"{i+1:02d}  {plan_readable_name(step)}"
                )
                if st.button(
                    label,
                    key=f"studio_node_{plan.workflow_id}_{step.step_id}",
                    use_container_width=True,
                ):
                    st.session_state.selected_plan_step = step.step_id
                    st.rerun()

                if i < len(plan.steps) - 1:
                    st.markdown(
                        '<div style="text-align:center;color:#00D9FF;'
                        'font-size:18px;">↓</div>',
                        unsafe_allow_html=True,
                    )

        selected_step = next(
            (s for s in plan.steps
             if s.step_id == st.session_state.selected_plan_step),
            plan.steps[0],
        )

        with inspector_col:
            st.markdown("### ◈ STEP INSPECTOR")
            st.markdown(f"## {plan_readable_name(selected_step)}")
            st.write(selected_step.description)

            st.markdown("**INPUT FROM**")
            if selected_step.depends_on:
                for dep in selected_step.depends_on:
                    dep_step = next(
                        (s for s in plan.steps if s.step_id == dep), None
                    )
                    st.write(plan_readable_name(dep_step) if dep_step else dep)
            else:
                st.caption("Initial input")

            st.markdown("**INPUTS**")
            st.json(selected_step.inputs or {})

            with st.expander("⌘ TECHNICAL STEP DETAILS"):
                st.write("Tool:", selected_step.tool_name)
                st.write("Step ID:", selected_step.step_id)
                st.write("Dependencies:", selected_step.depends_on or [])
                st.json(selected_step.model_dump())

        st.divider()

        approve_col, discard_col = st.columns(2)
        with approve_col:
            if st.button("✔ APPROVE PLAN", use_container_width=True):
                st.session_state.approved_plan = True
                st.rerun()

        with discard_col:
            if st.button("↻ DISCARD PLAN", use_container_width=True):
                st.session_state.generated_plan = None
                st.session_state.approved_plan = False
                st.session_state.execution_result = None
                navigate_to("Command Center")

        if st.session_state.approved_plan:
            st.success("PLAN APPROVED. READY FOR EXECUTION.")
            if st.button("▶ EXECUTE APPROVED WORKFLOW",
                         use_container_width=True):
                with st.spinner("Prefect is executing the workflow..."):
                    try:
                        execution_plan = execute_workflow(plan, registry)
                        st.session_state.execution_result = execution_plan
                        st.session_state.selected_execution_step = (
                            execution_plan.workflow_id,
                            execution_plan.steps[0].step_id,
                        )
                        st.session_state.pending_navigation = "Execution Details"
                        st.rerun()
                    except Exception as e:
                        st.error(f"Execution error: {e}")


# -------------------- EXECUTION DETAILS --------------------
if page == "Execution Details":
    st.markdown(
        '<div class="sys-label">TRACEFLOW / EXECUTION / OBSERVABILITY</div>',
        unsafe_allow_html=True,
    )
    st.title("EXECUTION DETAILS")

    result = st.session_state.execution_result

    if result is None:
        st.info("No execution result is available in this session yet.")
        st.caption("Previously saved workflows can be viewed in Trace Archive.")
        if st.button("← COMMAND CENTER"):
            navigate_to("Command Center")
    else:
        steps = result.steps
        completed = sum(s.status == "completed" for s in steps)
        failed = sum(s.status == "failed" for s in steps)
        total_duration = sum(s.duration_ms or 0 for s in steps)

        records = extract_from_steps(steps, "total_feedback")
        if records is None:
            records = extract_from_steps(steps, "row_count")
        avg_rating = extract_from_steps(steps, "average_rating")
        negative = extract_from_steps(steps, "negative_count")

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("STEPS COMPLETED", f"{completed}/{len(steps)}")
        m2.metric("RECORDS PROCESSED", records if records is not None else "—")
        m3.metric("AVERAGE RATING",
                  f"{avg_rating}/5" if avg_rating is not None else "—")
        m4.metric("NEGATIVE FEEDBACK", negative if negative is not None else "—")

        st.caption(f"WORKFLOW ID: {result.workflow_id}")
        st.write(result.task_description)

        if str(result.status).lower() == "completed":
            st.success("WORKFLOW COMPLETED SUCCESSFULLY")
        else:
            st.warning(f"WORKFLOW STATUS: {result.status}")

        st.markdown("### EXECUTION OVERVIEW")

        # Row-level inspect buttons are placed directly beside the row.
        for index, step in enumerate(steps):
            row = st.columns([3, 1.5, 3, 1.5])
            row[0].markdown(f"**{index+1}. {readable_name(step)}**")
            row[1].markdown(
                f"🟢 **{str(step.status).upper()}**"
                if step.status == "completed"
                else f"🔴 **{str(step.status).upper()}**"
            )
            row[2].write(result_summary(step))

            if row[3].button(
                "⌄ INSPECT",
                key=f"inspect_{result.workflow_id}_{step.step_id}",
                use_container_width=True,
            ):
                st.session_state.selected_execution_step = (
                    result.workflow_id, step.step_id
                )

        selection_key = "selected_execution_step"
        if (
            selection_key not in st.session_state
            or not isinstance(st.session_state[selection_key], tuple)
            or st.session_state[selection_key][0] != result.workflow_id
        ):
            st.session_state[selection_key] = (
                result.workflow_id, steps[0].step_id
            )

        selected_id = st.session_state[selection_key][1]
        selected_step = next(
            (s for s in steps if s.step_id == selected_id), steps[0]
        )

        st.divider()
        st.markdown("### ◈ SELECTED STEP INSPECTOR")
        st.markdown(f"## {readable_name(selected_step)}")
        st.markdown(f"**Status:** {str(selected_step.status).upper()}")

        detail_cols = st.columns(3)
        detail_cols[0].metric("EXECUTION TIME",
                              f"{selected_step.duration_ms or 0} ms")
        detail_cols[1].metric("ATTEMPT", selected_step.attempt or 1)
        detail_cols[2].metric(
            "STEP NUMBER", f"{steps.index(selected_step)+1}/{len(steps)}"
        )

        st.markdown("#### WHAT THIS STEP DID")
        st.write(selected_step.description)

        flow_cols = st.columns(3)
        with flow_cols[0]:
            st.markdown("**INPUT FROM**")
            st.write(selected_step.depends_on or "Initial input")
        with flow_cols[1]:
            st.markdown("**CURRENT STEP**")
            st.info(readable_name(selected_step))
        with flow_cols[2]:
            st.markdown("**OUTPUT TO**")
            downstream = [
                s.name for s in steps
                if selected_step.step_id in (s.depends_on or [])
            ]
            st.write(downstream if downstream else "Final workflow output")

        st.markdown("#### STEP OUTPUT")
        output = selected_step.outputs
        if isinstance(output, dict):
            clean_output = {k: v for k, v in output.items() if k != "data"}
            if clean_output:
                st.json(clean_output)
            elif output:
                st.success("Output successfully produced.")
            else:
                st.info("No output returned.")
        elif output is not None:
            st.write(output)
        else:
            st.info("No output returned.")

        if selected_step.error_message:
            st.error(selected_step.error_message)

        with st.expander("⌘ TECHNICAL EXECUTION DETAILS"):
            st.code(selected_step.tool_name)
            st.write("Step ID:", selected_step.step_id)
            st.write("Dependencies:", selected_step.depends_on or [])
            st.markdown("**Raw Inputs**")
            st.json(selected_step.inputs or {})
            st.markdown("**Complete Raw Output**")
            st.json(selected_step.outputs)
            st.write("Duration (ms):", selected_step.duration_ms)
            st.write("Attempt:", selected_step.attempt)
            if selected_step.error_message:
                st.code(selected_step.error_message)

        st.caption(f"Total execution time across steps: {total_duration} ms")

        if st.button("← BACK TO WORKFLOW STUDIO"):
            navigate_to("Workflow Studio")


# -------------------- TRACE ARCHIVE --------------------
if page == "Trace Archive":
    st.markdown(
        '<div class="sys-label">TRACEFLOW / PERSISTENCE / HISTORY</div>',
        unsafe_allow_html=True,
    )
    st.title("TRACE ARCHIVE")

    if not history:
        st.info("No workflows have been recorded.")
    else:
        st.caption(f"{len(history)} RECORDED WORKFLOW(S)")
        for run in history:
            with st.expander(
                f"{str(run['status']).upper()} // "
                f"{run['workflow_id']} // "
                f"{run['task_description'][:80]}"
            ):
                st.write("**Workflow ID:**", run["workflow_id"])
                st.write("**Status:**", run["status"])
                st.write("**Task:**", run["task_description"])
                st.write("**Created:**", run["created_at"])


# -------------------- FOOTER --------------------
st.divider()
st.markdown(
    '<div class="sys-label" style="text-align:center">'
    'TRACEFLOW // AI EXECUTION OBSERVABILITY // BUILD 0.3'
    '</div>',
    unsafe_allow_html=True,
)
'''

app_path.write_text(prefix + new_app, encoding="utf-8")
print("TRACEFLOW APP RESTRUCTURED.")
