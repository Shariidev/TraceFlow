from pathlib import Path
import re

path = Path("app.py")
source = path.read_text(encoding="utf-8")

css = r"""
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
"""

replacement = 'st.markdown("""' + css + '""", unsafe_allow_html=True)'

pattern = r'st\.markdown\("""\s*<style>.*?</style>\s*""",\s*unsafe_allow_html=True\)'

updated, count = re.subn(pattern, replacement, source, count=1, flags=re.S)

if count != 1:
    raise RuntimeError("Could not locate the original theme block. app.py was not changed.")

path.write_text(updated, encoding="utf-8")
print("TRACEFLOW THEME UPGRADE APPLIED.")