
import streamlit as st
import plotly.graph_objects as go
from datetime import datetime

from ui.app_setup import build_registry, get_tool_descriptions
from core.planner import generate_workflow
from core.plan_validator import validate_plan
from core.prefect_runner import execute_workflow
from database.repository import list_workflows, save_diagnosis, get_diagnoses
from recovery.recovery_manager import RecoveryManager

st.set_page_config(
    page_title="TRACEFLOW // COMMAND",
    page_icon=" ",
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

/* Transparent Cyberpunk Buttons */
.stButton button, [data-testid="stFormSubmitButton"] button {
    background: transparent !important;
    color: #EAF2FF !important;
    border: 1px solid rgba(70, 130, 255, 0.55) !important;
    border-radius: 12px !important;
    font-family: 'Orbitron', sans-serif !important;
    font-weight: 800 !important;
    letter-spacing: 1px;
    padding: 0.65rem 1rem;
    transition: all 0.3s ease !important;
    box-shadow: none !important;
}

/* Neon glow on hover */
.stButton button:hover, [data-testid="stFormSubmitButton"] button:hover {
    background: rgba(30, 100, 255, 0.08) !important;
    color: #FFFFFF !important;
    border: 1px solid #4895FF !important;
    transform: translateY(-2px);
    box-shadow:
        0 0 10px rgba(59, 130, 246, 0.7),
        0 0 25px rgba(59, 130, 246, 0.5),
        0 0 45px rgba(59, 130, 246, 0.25) !important;
}

/* Click effect */
.stButton button:active {
    transform: scale(0.97);
    background: rgba(30, 100, 255, 0.12) !important;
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
        '<h2 class="neon-title"> TRACEFLOW</h2>',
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

    # ---------------- NEON SYSTEM METRICS ----------------
    c1, c2, c3, c4 = st.columns(4)

    metric_data = [
        ("TOTAL EXECUTIONS", total_runs, "#38BDF8"),
        ("COMPLETED", completed_runs, "#34D399"),
        ("FAILED", failed_runs, "#F87171"),
        ("SUCCESS RATE", f"{success_rate:.1f}%", "#A78BFA"),
    ]

    for col, (label, value, accent) in zip([c1, c2, c3, c4], metric_data):
        with col:
            st.html(f"""
                <div style="
                    background: rgba(10, 16, 32, 0.45);
                    border: 1px solid {accent}55;
                    border-radius: 14px;
                    padding: 18px 14px;
                    text-align: center;
                    box-shadow: 0 0 12px {accent}30,
                                inset 0 0 12px {accent}12;
                    min-height: 115px;
                ">
                    <div style="
                        color: #94A3B8;
                        font-size: 11px;
                        letter-spacing: 2px;
                        font-weight: 600;
                        margin-bottom: 12px;
                    ">{label}</div>

                    <div style="
                        color: {accent};
                        font-size: 32px;
                        font-weight: 800;
                        font-family: monospace;
                        text-shadow: 0 0 12px {accent}80,
                        0 0 25px {accent}35;
                    ">{value}</div>
                </div>
            """)

    # ---------------- NEON ANALYTICS ----------------
    st.markdown("### EXECUTION ANALYTICS")

    chart_col1, chart_col2 = st.columns(2)

    status_counts = {
        "Completed": completed_runs,
        "Failed": failed_runs,
        "Other": total_runs - completed_runs - failed_runs,
    }

    chart_colors = ["#38BDF8", "#F87171", "#A78BFA"]

    # ---------------- STATUS DONUT ----------------
    with chart_col1:
        fig = go.Figure(
            data=[
                go.Pie(
                    labels=list(status_counts.keys()),
                    values=list(status_counts.values()),
                    hole=0.72,
                    sort=False,
                    marker=dict(
                        colors=chart_colors,
                        line=dict(color="#050610", width=3),
                    ),
                    textinfo="label+value",
                    textfont=dict(
                        color="#EAF2FF",
                        size=12,
                    ),
                    hovertemplate=(
                        "<b>%{label}</b><br>"
                        "Executions: %{value}<br>"
                        "%{percent}<extra></extra>"
                    ),
                )
            ]
        )

        fig.update_layout(
            template="plotly_dark",
            title=dict(
                text="EXECUTION STATUS",
                font=dict(size=15, color="#38BDF8"),
            ),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#EAF2FF", family="monospace"),
            height=370,
            margin=dict(t=60, b=25, l=25, r=25),
            showlegend=True,
            legend=dict(
                font=dict(color="#CBD5E1"),
                bgcolor="rgba(0,0,0,0)",
            ),
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False},
        )

    # ---------------- GLOWING BAR CHART ----------------
    with chart_col2:
        fig2 = go.Figure()

        categories = list(status_counts.keys())
        values = list(status_counts.values())

        # Outer glow layer
        fig2.add_trace(
            go.Bar(
                x=categories,
                y=values,
                marker=dict(
                    color=chart_colors,
                    opacity=0.12,
                    line=dict(width=0),
                ),
                width=0.85,
                hoverinfo="skip",
                showlegend=False,
            )
        )

        # Middle glow layer
        fig2.add_trace(
            go.Bar(
                x=categories,
                y=values,
                marker=dict(
                    color=chart_colors,
                    opacity=0.28,
                    line=dict(width=0),
                ),
                width=0.65,
                hoverinfo="skip",
                showlegend=False,
            )
        )

        # Core bars
        fig2.add_trace(
            go.Bar(
                x=categories,
                y=values,
                text=values,
                textposition="outside",
                textfont=dict(
                    color="#EAF2FF",
                    size=14,
                ),
                marker=dict(
                    color=chart_colors,
                    opacity=0.95,
                    line=dict(
                        color=chart_colors,
                        width=1.5,
                    ),
                ),
                width=0.42,
                hovertemplate=(
                    "<b>%{x}</b><br>"
                    "Executions: %{y}<extra></extra>"
                ),
                showlegend=False,
            )
        )

        fig2.update_layout(
            template="plotly_dark",
            title=dict(
                text="RUN DISTRIBUTION",
                font=dict(size=15, color="#38BDF8"),
            ),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#EAF2FF", family="monospace"),
            height=370,
            margin=dict(t=60, b=50, l=40, r=20),
            bargap=0.45,
            xaxis=dict(
                showgrid=False,
                zeroline=False,
                color="#CBD5E1",
                tickfont=dict(size=12),
            ),
            yaxis=dict(
                showgrid=True,
                gridcolor="rgba(96,165,250,0.10)",
                zeroline=False,
                color="#94A3B8",
            ),
        )

        st.plotly_chart(
            fig2,
            use_container_width=True,
            config={"displayModeBar": False},
        )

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

    if st.button("  GENERATE WORKFLOW PLAN", use_container_width=True):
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

        # ---------------- AI FAILURE DIAGNOSIS ----------------
        if str(result.status).lower() == "failed":

            st.divider()
            st.markdown("### ◈ AI FAILURE DIAGNOSIS")

            try:
                saved_diagnoses = get_diagnoses(result.workflow_id)
            except Exception as e:
                saved_diagnoses = []
                st.error(f"Could not retrieve saved diagnosis: {e}")

            if not saved_diagnoses:
                if st.button(
                    "◈ RUN GEMINI FAILURE DIAGNOSIS",
                    use_container_width=True,
                ):
                    try:
                        with st.spinner(
                            "Gemini is analysing execution traces..."
                        ):
                            diagnosis_result = RecoveryManager().analyze(result)
                            save_diagnosis(
                                result.workflow_id,
                                diagnosis_result,
                            )

                        st.success("AI DIAGNOSIS COMPLETED AND SAVED.")
                        st.rerun()

                    except Exception as e:
                        st.error(f"Diagnosis failed: {e}")

            else:
                diagnosis = saved_diagnoses[0]

                st.success("AI DIAGNOSIS AVAILABLE")

                st.markdown("**ROOT CAUSE**")
                st.write(diagnosis.get("root_cause"))

                st.markdown("**FAILURE EVIDENCE**")
                st.write(diagnosis.get("failure_evidence"))

                st.markdown("**WORKFLOW IMPACT**")
                st.write(diagnosis.get("impact"))

                st.markdown("**STEPS TO REVISIT**")
                st.json(diagnosis.get("steps_to_revisit") or [])

                st.markdown("**RECOMMENDED CORRECTIVE ACTION**")
                st.info(diagnosis.get("corrective_action"))

                st.caption(
                    f"DIAGNOSTIC CONFIDENCE: "
                    f"{diagnosis.get('confidence', 'Not specified')}"
                )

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
