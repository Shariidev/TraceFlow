
import streamlit as st
import plotly.graph_objects as go
from datetime import datetime

from ui.app_setup import build_registry, get_tool_descriptions
from core.planner import generate_workflow
from core.plan_validator import validate_plan
from core.prefect_runner import execute_workflow
from database.repository import list_workflows

st.set_page_config(
    page_title="TRACEFLOW // COMMAND",
    page_icon="⚡",
    layout="wide",
)

# -------------------- THEME --------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;600;700;800;900&family=Rajdhani:wght@400;500;600;700&family=Share+Tech+Mono&display=swap');

:root {
    --bg: #050610;
    --glass: rgba(15, 20, 38, 0.72);
    --glass2: rgba(18, 26, 46, 0.82);
    --cyan: #00e5ff;
    --lime: #b7ff55;
    --violet: #b45cff;
    --pink: #ff347d;
    --text: #f0f2ff;
    --muted: #8792b0;
}

.stApp {
    background:
        radial-gradient(ellipse at 5% 0%, #14254588 0%, transparent 40%),
        radial-gradient(ellipse at 95% 10%, #34144a55 0%, transparent 38%),
        radial-gradient(ellipse at 50% 100%, #092c3c44 0%, transparent 45%),
        var(--bg);
    color: var(--text);
}

/* Subtle background grid */
.stApp::before {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: 0;
    background-image:
        linear-gradient(rgba(0,229,255,0.025) 1px, transparent 1px),
        linear-gradient(90deg, rgba(0,229,255,0.025) 1px, transparent 1px);
    background-size: 40px 40px;
}

html, body, [class*="css"] {
    font-family: 'Rajdhani', sans-serif;
}

.block-container {
    padding-top: 1.2rem;
    padding-bottom: 3rem;
    max-width: 1550px;
}

h1, h2, h3 {
    font-family: 'Orbitron', sans-serif !important;
    font-weight: 800 !important;
    letter-spacing: 1.5px !important;
    color: #f4f6ff !important;
    text-shadow: 0 0 12px #00e5ff38, 0 0 30px #b45cff20;
}

h1 {
    text-shadow: 0 0 12px #00e5ff80, 0 0 35px #00e5ff30;
}

p, label, li, .stMarkdown {
    color: var(--text);
}

/* Sidebar glass */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #090d1aeF, #0b0c18F0) !important;
    border-right: 1px solid #00e5ff44;
    box-shadow: 8px 0 35px #00e5ff0a;
}

[data-testid="stSidebar"] * {
    font-family: 'Rajdhani', sans-serif;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    text-shadow: 0 0 12px #00e5ff60;
}

/* Glass metric cards */
[data-testid="stMetric"] {
    background: linear-gradient(135deg, rgba(17,28,48,0.82), rgba(10,12,25,0.78));
    border: 1px solid #00d9ff45;
    border-radius: 16px;
    padding: 20px 18px;
    backdrop-filter: blur(16px);
    box-shadow: 0 8px 30px #00000050, inset 0 0 20px #00d9ff06;
    transition: all 0.25s ease;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-5px);
    border-color: #00e5ff;
    box-shadow: 0 0 25px #00d9ff35, 0 12px 35px #00000070;
}

[data-testid="stMetricValue"] {
    font-family: 'Orbitron', sans-serif !important;
    color: var(--cyan) !important;
    font-weight: 800;
    text-shadow: 0 0 15px #00e5ff70;
}

[data-testid="stMetricLabel"] {
    color: #b6c3df !important;
    font-family: 'Share Tech Mono', monospace;
    letter-spacing: 1.5px;
}

/* Input fields */
.stTextArea textarea, .stTextInput input {
    background: rgba(7, 12, 25, 0.88) !important;
    color: #f0f2ff !important;
    border: 1px solid #344b72 !important;
    border-radius: 12px !important;
    transition: all 0.25s ease !important;
}

.stTextArea textarea:focus, .stTextInput input:focus {
    border-color: var(--cyan) !important;
    box-shadow: 0 0 18px #00d9ff40 !important;
}

/* Buttons */
.stButton button, [data-testid="stFormSubmitButton"] button {
    background: linear-gradient(115deg, #00d9ff, #a66aff 65%, #b7ff55) !important;
    color: #05070b !important;
    border: 1px solid #ffffff30 !important;
    border-radius: 12px !important;
    font-family: 'Orbitron', sans-serif !important;
    font-weight: 800 !important;
    letter-spacing: 1px;
    padding: 0.65rem 1rem;
    transition: all 0.25s ease !important;
    box-shadow: 0 0 12px #00d9ff25;
}

.stButton button:hover, [data-testid="stFormSubmitButton"] button:hover {
    transform: translateY(-3px) scale(1.015);
    box-shadow: 0 0 25px #00d9ff70, 0 0 40px #b45cff30 !important;
    border-color: #ffffff80 !important;
}

.stButton button:active {
    transform: scale(0.97);
}

/* Glass expanders */
div[data-testid="stExpander"] {
    background: var(--glass) !important;
    border: 1px solid #394a70 !important;
    border-radius: 14px !important;
    backdrop-filter: blur(15px);
    transition: all 0.25s ease;
}

div[data-testid="stExpander"]:hover {
    border-color: #00d9ff90 !important;
    box-shadow: 0 0 18px #00d9ff15;
}

div[data-testid="stExpander"] summary {
    font-weight: 700 !important;
}

/* Glass containers */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(145deg, rgba(17,25,45,0.68), rgba(8,12,24,0.78));
    border: 1px solid #35496b55;
    border-radius: 16px;
    backdrop-filter: blur(14px);
    transition: all 0.25s ease;
}

[data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: #00d9ff70;
    box-shadow: 0 0 22px #00d9ff15;
}

/* Navigation widgets */
.stRadio > div {
    gap: 8px;
}

.stRadio label {
    background: rgba(13,19,34,0.7);
    border: 1px solid #33415d;
    border-radius: 10px;
    padding: 8px 12px;
    transition: all 0.2s ease;
}

.stRadio label:hover {
    border-color: var(--cyan);
    box-shadow: 0 0 12px #00d9ff25;
}

/* Select boxes */
[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
    background: rgba(9,14,28,0.9);
    border: 1px solid #344b72;
    border-radius: 10px;
}

/* Status messages */
div[data-testid="stAlert"] {
    background: rgba(12,20,35,0.85) !important;
    border-radius: 12px !important;
    border: 1px solid #384c70 !important;
    backdrop-filter: blur(12px);
}

/* Tables */
[data-testid="stDataFrame"] {
    border: 1px solid #00d9ff30;
    border-radius: 12px;
    overflow: hidden;
}

/* Divider */
hr {
    border-color: #283754 !important;
    box-shadow: 0 0 8px #00d9ff15;
}

/* Custom glow text */
.neon-title {
    color: #00e5ff !important;
    font-family: 'Orbitron', sans-serif !important;
    font-weight: 900;
    letter-spacing: 4px;
    text-shadow: 0 0 8px #00e5ff, 0 0 25px #00e5ff70, 0 0 45px #00e5ff25;
}

.sys-label {
    color: #8b9bb9;
    font-family: 'Share Tech Mono', monospace;
    letter-spacing: 2px;
    font-weight: 700;
    font-size: 12px;
    text-shadow: 0 0 8px #00d9ff25;
}

.terminal {
    background: rgba(4,9,18,0.9);
    border: 1px solid #b7ff5545;
    padding: 18px;
    font-family: 'Share Tech Mono', monospace;
    color: #b7ff55;
    border-radius: 12px;
    box-shadow: inset 0 0 20px #b7ff5508, 0 0 15px #b7ff5508;
}

/* Scrollbar */
::-webkit-scrollbar {
    width: 8px;
}
::-webkit-scrollbar-track {
    background: #080b14;
}
::-webkit-scrollbar-thumb {
    background: linear-gradient(#00d9ff, #b45cff);
    border-radius: 10px;
}

/* Tooltip and focus polish */
button:focus, input:focus, textarea:focus {
    outline-color: #00e5ff !important;
}

/* Subtle motion */
@keyframes pulseGlow {
    0%, 100% { box-shadow: 0 0 8px #00d9ff20; }
    50% { box-shadow: 0 0 20px #00d9ff45; }
}

</style>
""", unsafe_allow_html=True)


# -------------------- INITIALIZATION --------------------
@st.cache_resource
def initialize_registry():
    return build_registry()

registry = initialize_registry()

# Session state
if "generated_plan" not in st.session_state:
    st.session_state.generated_plan = None

if "approved_plan" not in st.session_state:
    st.session_state.approved_plan = False

if "execution_result" not in st.session_state:
    st.session_state.execution_result = None

if "task_text" not in st.session_state:
    st.session_state.task_text = ""


# -------------------- SIDEBAR --------------------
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
        ["Command Center", "Workflow Studio", "Trace Archive"],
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


# -------------------- DATA --------------------
try:
    history = list_workflows()
except Exception as e:
    history = []
    st.error(f"Database error: {e}")

total_runs = len(history)
completed_runs = sum(r["status"] == "completed" for r in history)
failed_runs = sum(r["status"] == "failed" for r in history)
success_rate = (completed_runs / total_runs * 100) if total_runs else 0


# -------------------- HEADER --------------------
st.markdown(
    '<div class="sys-label">TRACEFLOW / NEURAL OPERATIONS / OVERVIEW</div>',
    unsafe_allow_html=True,
)

st.title("COMMAND CENTER")

st.markdown(
    "Plan. Execute. Observe. Diagnose. Recover.",
)

st.divider()


# -------------------- METRICS --------------------
c1, c2, c3, c4 = st.columns(4)

c1.metric("TOTAL EXECUTIONS", total_runs)
c2.metric("COMPLETED", completed_runs)
c3.metric("FAILED", failed_runs)
c4.metric("SUCCESS RATE", f"{success_rate:.1f}%")


# -------------------- EXECUTION ANALYTICS --------------------
if history:
    st.markdown("### ◈ EXECUTION ANALYTICS")

    status_counts = {
        "Completed": completed_runs,
        "Failed": failed_runs,
        "Other": total_runs - completed_runs - failed_runs,
    }

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        fig = go.Figure(
            data=[
                go.Pie(
                    labels=list(status_counts.keys()),
                    values=list(status_counts.values()),
                    hole=0.65,
                    textinfo="label+value",
                )
            ]
        )

        fig.update_layout(
            template="plotly_dark",
            title="EXECUTION STATUS",
            paper_bgcolor="#080d14",
            plot_bgcolor="#080d14",
            font=dict(color="#e8eaf5"),
            height=320,
        )

        st.plotly_chart(fig, use_container_width=True)

    with chart_col2:
        fig2 = go.Figure()

        fig2.add_trace(
            go.Bar(
                x=["Completed", "Failed", "Other"],
                y=list(status_counts.values()),
                text=list(status_counts.values()),
                textposition="auto",
            )
        )

        fig2.update_layout(
            template="plotly_dark",
            title="RUN DISTRIBUTION",
            paper_bgcolor="#080d14",
            plot_bgcolor="#080d14",
            font=dict(color="#e8eaf5"),
            height=320,
        )

        st.plotly_chart(fig2, use_container_width=True)

else:
    st.markdown(
        '<div class="terminal">'
        '> NO EXECUTION DATA DETECTED<br>'
        '> INITIALIZE YOUR FIRST WORKFLOW'
        '</div>',
        unsafe_allow_html=True,
    )


# -------------------- COMMAND CENTER --------------------
if page == "Command Center":

    st.divider()

    st.markdown("### ◈ NEW NEURAL WORKFLOW")

    st.caption(
        "Describe your task. Gemini will convert it into an executable plan."
    )

    task = st.text_area(
        "TASK INPUT",
        placeholder="Describe the task you want TraceFlow to orchestrate...",
        height=130,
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

                    plan = generate_workflow(
                        task.strip(),
                        descriptions,
                    )

                    validate_plan(
                        plan,
                        registry.get_tool_names(),
                    )

                    st.session_state.generated_plan = plan
                    st.session_state.approved_plan = False
                    st.session_state.execution_result = None

                    st.success("Workflow plan generated successfully.")

                except Exception as e:
                    st.error(f"Planner error: {e}")


# -------------------- PLAN REVIEW --------------------
plan = st.session_state.generated_plan

if plan:

    st.divider()

    st.markdown("### ◈ WORKFLOW PLAN INTERCEPT")

    st.markdown(
        f'<div class="sys-label">WORKFLOW ID: {plan.workflow_id}</div>',
        unsafe_allow_html=True,
    )

    st.markdown(f"**TASK:** {plan.task_description}")

    st.markdown(
        f"**PLANNED OPERATIONS:** {len(plan.steps)}"
    )

    # Interactive workflow flow diagram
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

    col1, col2 = st.columns(2)

    with col1:
        if st.button("✔ APPROVE PLAN", use_container_width=True):
            st.session_state.approved_plan = True

    with col2:
        if st.button("↻ DISCARD PLAN", use_container_width=True):
            st.session_state.generated_plan = None
            st.session_state.approved_plan = False
            st.session_state.execution_result = None
            st.rerun()

    if st.session_state.approved_plan:
        st.success("PLAN APPROVED. READY FOR EXECUTION.")

        if st.button("▶ EXECUTE APPROVED WORKFLOW", use_container_width=True):
            with st.spinner("Prefect is executing the workflow..."):
                try:
                    execution_plan = execute_workflow(plan, registry)
                    st.session_state.execution_result = execution_plan
                except Exception as e:
                    st.error(f"Execution error: {e}")

        result = st.session_state.execution_result

        if result is not None:
            steps = result.steps
            completed = sum(1 for s in steps if s.status == "completed")
            failed = sum(1 for s in steps if s.status == "failed")
            total_duration = sum(
                s.duration_ms or 0 for s in steps
            )

            # Extract useful summary metrics from nested outputs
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

            all_outputs = [s.outputs for s in steps]

            def extract(key):
                for output in all_outputs:
                    value = find_value(output, key)
                    if value is not None:
                        return value
                return None

            records = extract("total_feedback")
            if records is None:
                records = extract("row_count")

            avg_rating = extract("average_rating")
            negative = extract("negative_count")

            st.markdown("---")
            st.markdown(
                '<div class="neon-title">WORKFLOW EXECUTION</div>',
                unsafe_allow_html=True,
            )
            st.caption(result.task_description)

            if str(result.status).lower() == "completed":
                st.success("WORKFLOW COMPLETED SUCCESSFULLY")
            else:
                st.warning(f"WORKFLOW STATUS: {result.status}")

            # Summary cards
            metric_cols = st.columns(4)

            metric_cols[0].metric(
                "Steps Completed", f"{completed}/{len(steps)}"
            )
            metric_cols[1].metric(
                "Records Processed",
                records if records is not None else "—",
            )
            metric_cols[2].metric(
                "Average Rating",
                f"{avg_rating}/5" if avg_rating is not None else "—",
            )
            metric_cols[3].metric(
                "Negative Feedback",
                negative if negative is not None else "—",
            )

            st.markdown("### EXECUTION OVERVIEW")

            # Readable table-like rows with selectable step buttons
            st.markdown(
                """
                <style>
                .tf-row {
                    padding: 12px 10px;
                    border-bottom: 1px solid rgba(0,217,255,0.18);
                    font-size: 17px;
                }
                .tf-heading {
                    color: #00D9FF;
                    font-weight: 800;
                    font-size: 17px;
                    padding-bottom: 10px;
                }
                </style>
                """,
                unsafe_allow_html=True,
            )

            header = st.columns([3, 1.5, 3])
            header[0].markdown("**WORKFLOW STEP**")
            header[1].markdown("**STATUS**")
            header[2].markdown("**RESULT**")

            readable_names = {
                "load_dataset": "Load Dataset",
                "validate_data": "Validate Data",
                "categorize_feedback": "Categorize Feedback",
                "calculate_statistics": "Calculate Statistics",
            }

            def readable_name(step):
                return readable_names.get(
                    step.tool_name,
                    step.name.replace("_", " ").title()
                )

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

                summaries = {
                    "load_dataset": "Dataset loaded successfully",
                    "validate_data": "Data validation completed",
                    "categorize_feedback": "Feedback categories generated",
                    "calculate_statistics": "Statistics calculated",
                }
                return summaries.get(
                    step.tool_name,
                    step.description
                )

            for index, step in enumerate(steps):
                row = st.columns([3, 1.5, 3])

                row[0].markdown(
                    f"**{index + 1}. {readable_name(step)}**"
                )

                row[1].markdown(
                    f"🟢 **{str(step.status).upper()}**"
                    if step.status == "completed"
                    else f"🔴 **{str(step.status).upper()}**"
                )

                row[2].markdown(result_summary(step))

                if st.button(
                    f"⌄ Inspect Step {index + 1}",
                    key=f"inspect_step_{result.workflow_id}_{step.step_id}",
                    use_container_width=True,
                ):
                    st.session_state.selected_execution_step = (
                        result.workflow_id, step.step_id
                    )

            # Default selected step
            selection_key = "selected_execution_step"
            if (
                selection_key not in st.session_state
                or st.session_state[selection_key][0] != result.workflow_id
            ):
                st.session_state[selection_key] = (
                    result.workflow_id, steps[0].step_id
                )

            selected_id = st.session_state[selection_key][1]
            selected_step = next(
                (s for s in steps if s.step_id == selected_id),
                steps[0],
            )

            st.markdown("---")
            st.markdown("### ◈ STEP INSPECTOR")

            st.markdown(
                f"## {readable_name(selected_step)}"
            )

            st.markdown(
                f"**Status:** {str(selected_step.status).upper()}"
            )

            detail_cols = st.columns(3)
            detail_cols[0].metric(
                "Execution Time",
                f"{selected_step.duration_ms or 0} ms"
            )
            detail_cols[1].metric(
                "Attempt",
                selected_step.attempt or 1
            )
            detail_cols[2].metric(
                "Step Number",
                f"{steps.index(selected_step) + 1}/{len(steps)}"
            )

            st.markdown("#### WHAT THIS STEP DID")
            st.write(selected_step.description)

            st.markdown("#### DATA FLOW")

            step_index = steps.index(selected_step)

            upstream = (
                [s.name for s in steps[:step_index]]
                if step_index > 0 else []
            )
            downstream = (
                [s.name for s in steps[step_index + 1:]]
                if step_index < len(steps) - 1 else []
            )

            flow_cols = st.columns(3)

            with flow_cols[0]:
                st.markdown("**INPUT FROM**")
                st.write(upstream if upstream else "Initial input")

            with flow_cols[1]:
                st.markdown("**CURRENT STEP**")
                st.info(readable_name(selected_step))

            with flow_cols[2]:
                st.markdown("**OUTPUT TO**")
                st.write(downstream if downstream else "Final output")

            st.markdown("#### STEP OUTPUT")

            output = selected_step.outputs

            if isinstance(output, dict):
                # Hide large raw dataset from the primary view
                clean_output = {
                    k: v for k, v in output.items()
                    if k != "data"
                }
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
                st.markdown("**Tool / Function**")
                st.code(selected_step.tool_name)

                st.markdown("**Step ID**")
                st.code(selected_step.step_id)

                st.markdown("**Dependencies**")
                st.write(
                    selected_step.depends_on
                    if selected_step.depends_on else "None"
                )

                st.markdown("**Raw Inputs**")
                st.json(selected_step.inputs or {})

                st.markdown("**Complete Raw Output**")
                st.json(selected_step.outputs)

                st.markdown("**Execution Timing**")
                st.write(selected_step.duration_ms)

                st.markdown("**Attempt Number**")
                st.write(selected_step.attempt)

                if selected_step.error_message:
                    st.markdown("**Error Details**")
                    st.code(selected_step.error_message)

            st.caption(
                f"Total execution time across recorded steps: "
                f"{total_duration} ms"
            )


# -------------------- ARCHIVE --------------------
if page == "Trace Archive":

    st.divider()

    st.markdown("### ◈ TRACE ARCHIVE")

    if not history:
        st.info("No workflows have been recorded.")

    else:
        for run in history:

            with st.expander(
                f"{run['status'].upper()}  //  "
                f"{run['workflow_id']}  //  "
                f"{run['task_description'][:80]}"
            ):

                st.write("**Workflow ID:**", run["workflow_id"])
                st.write("**Status:**", run["status"])
                st.write("**Task:**", run["task_description"])
                st.write("**Created:**", run["created_at"])


# -------------------- WORKFLOW STUDIO --------------------
if page == "Workflow Studio":

    st.divider()

    st.markdown("### ◈ WORKFLOW STUDIO")

    if plan:

        st.info("A generated plan is available in the Command Center.")

        for step in plan.steps:

            with st.expander(step.name):

                st.write(step.description)
                st.write("Tool:", step.tool_name)
                st.json(step.inputs)

    else:
        st.info("Generate a workflow from the Command Center first.")


# -------------------- FOOTER --------------------
st.divider()

st.markdown(
    '<div class="sys-label" style="text-align:center">'
    'TRACEFLOW // AI EXECUTION OBSERVABILITY // BUILD 0.2'
    '</div>',
    unsafe_allow_html=True,
)
