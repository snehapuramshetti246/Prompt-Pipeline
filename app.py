import json
import streamlit as st
from datetime import datetime
from pipeline import run as run_pipeline

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Prompt Pipeline",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS (dark theme + pipeline styles) ────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;700&family=Inter:wght@400;500&family=JetBrains+Mono&display=swap');

html, body, [class*="css"] { background-color: #0D1117; color: #E6EDF3; font-family: 'Inter', sans-serif; }
h1, h2, h3 { font-family: 'Space Grotesk', sans-serif; }

.stage-node {
    background: #161B22; border: 1px solid #30363D; border-radius: 10px;
    padding: 12px 16px; text-align: center; position: relative;
}
.stage-node.running  { border-color: #58A6FF; box-shadow: 0 0 10px #58A6FF44; }
.stage-node.done     { border-color: #3FB950; }
.stage-node.error    { border-color: #F85149; }
.stage-node.warning  { border-color: #D29922; }

.badge {
    display: inline-block; font-size: 10px; font-weight: 600; padding: 2px 8px;
    border-radius: 20px; margin-top: 4px; font-family: 'JetBrains Mono', monospace;
}
.badge-role      { background: #1F3A5F; color: #58A6FF; }
.badge-cot       { background: #2D2A1E; color: #D29922; }
.badge-goal      { background: #1A3A2A; color: #3FB950; }
.badge-critic    { background: #3A1A1A; color: #F85149; }

.json-card {
    background: #161B22; border: 1px solid #30363D; border-radius: 8px;
    padding: 12px; font-family: 'JetBrains Mono', monospace; font-size: 12px;
    white-space: pre-wrap; overflow-x: auto; color: #E6EDF3;
}
.weakest-banner {
    background: #2D2A1E; border: 1px solid #D29922; border-radius: 8px;
    padding: 12px 16px; color: #D29922; margin-top: 12px;
}
.final-reply {
    background: #161B22; border: 1px solid #3FB950; border-radius: 8px;
    padding: 16px; white-space: pre-wrap;
}
.connector { color: #58A6FF; font-size: 20px; display: flex; align-items: center; }
</style>
""", unsafe_allow_html=True)

# ── Session state ─────────────────────────────────────────────────────────────
if "run_history" not in st.session_state:
    st.session_state.run_history = []
if "active_run" not in st.session_state:
    st.session_state.active_run = None
if "selected_run_idx" not in st.session_state:
    st.session_state.selected_run_idx = None

# ── Sidebar: Run History ──────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🕒 Run History")
    if not st.session_state.run_history:
        st.caption("No runs yet.")
    for i, past in enumerate(reversed(st.session_state.run_history)):
        label = f"{past['timestamp']}  ·  {past['ticket_type']}"
        if st.button(label, key=f"hist_{i}", use_container_width=True):
            st.session_state.active_run = past["result"]
            st.session_state.selected_run_idx = i

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("# 🔬 Prompt Pipeline")
st.caption("Support Ticket Triage · Multi-Stage LLM Chain")

# ── Pipeline visualiser ───────────────────────────────────────────────────────
STAGES = [
    ("S1", "UNDERSTAND", "Role + Structured Output", "badge-role"),
    ("S2", "REASON",     "Chain-of-Thought",          "badge-cot"),
    ("S3", "PRODUCE",    "Goal-Oriented",             "badge-goal"),
    ("S4", "CRITIQUE",   "Self-Check / Critic",       "badge-critic"),
]

def render_pipeline_viz(active_result=None):
    cols = st.columns([3, 0.5, 3, 0.5, 3, 0.5, 3])
    slot_cols = [cols[0], cols[2], cols[4], cols[6]]
    arrows    = [cols[1], cols[3], cols[5]]

    for arrow in arrows:
        arrow.markdown('<div class="connector">→</div>', unsafe_allow_html=True)

    statuses = ["idle", "idle", "idle", "idle"]
    if active_result:
        for idx, key in enumerate(["stage1", "stage2", "stage3", "stage4"]):
            val = active_result.get(key)
            if val is None:
                statuses[idx] = "idle"
            elif "error" in val:
                statuses[idx] = "error"
            else:
                statuses[idx] = "done"

    for idx, (short, name, technique, badge_cls) in enumerate(STAGES):
        status = statuses[idx]
        with slot_cols[idx]:
            st.markdown(f"""
            <div class="stage-node {status}">
                <strong>{short} · {name}</strong><br>
                <span class="badge {badge_cls}">{technique}</span><br>
                <small style="color:#8B949E">{status.upper()}</small>
            </div>""", unsafe_allow_html=True)

render_pipeline_viz(st.session_state.active_run)
st.divider()

# ── Input & controls ──────────────────────────────────────────────────────────
col_in, col_out = st.columns([1, 1.6])

BAD_INPUT_SAMPLE = "asdfjkl; qwerty 123 !!! undefined null ???"

with col_in:
    st.markdown("### 📥 Input")
    inject_bad = st.toggle("⚡ Inject bad input", value=False,
                           help="Replaces input with gibberish to test graceful handling")

    default_text = (
        BAD_INPUT_SAMPLE if inject_bad else
        "Hi, I've been charged twice for my subscription this month. "
        "My account is john.doe@example.com. Please fix this ASAP, "
        "I'm really frustrated!"
    )
    ticket_input = st.text_area("Customer message", value=default_text, height=160)

    run_btn = st.button("▶ Run Pipeline", type="primary", use_container_width=True)

# ── Run pipeline ──────────────────────────────────────────────────────────────
if run_btn:
    with col_out:
        st.markdown("### 🚀 Execution")

        result = {}
        stage_keys  = ["stage1", "stage2", "stage3", "stage4"]
        stage_labels = [
            "Stage 1 · UNDERSTAND",
            "Stage 2 · REASON",
            "Stage 3 · PRODUCE",
            "Stage 4 · CRITIQUE",
        ]

        with st.status("Running pipeline…", expanded=True) as status_box:
            try:
                result = run_pipeline(ticket_input, save_run=True)
                for label, key in zip(stage_labels, stage_keys):
                    data = result.get(key)
                    if data:
                        st.write(f"✅ {label}")
                    else:
                        st.write(f"⏭ {label} — skipped")
                status_box.update(label="Pipeline complete ✓", state="complete")
            except Exception as e:
                status_box.update(label=f"Error: {e}", state="error")
                st.error(str(e))

        # Save to history
        if result:
            st.session_state.active_run = result
            st.session_state.run_history.append({
                "timestamp": datetime.now().strftime("%H:%M:%S"),
                "ticket_type": result.get("stage1", {}).get("ticket_type", "unknown"),
                "result": result,
            })

        render_pipeline_viz(result)

# ── Display active run results ─────────────────────────────────────────────────
if st.session_state.active_run:
    result = st.session_state.active_run
    st.divider()
    st.markdown("### 📊 Stage Outputs")

    tab1, tab2, tab3, tab4 = st.tabs(
        ["S1 · UNDERSTAND", "S2 · REASON", "S3 · PRODUCE", "S4 · CRITIQUE"]
    )

    def json_card(data):
        if data is None:
            st.caption("Stage was skipped.")
            return
        formatted = json.dumps(data, indent=2)
        st.markdown(f'<div class="json-card">{formatted}</div>', unsafe_allow_html=True)
        st.button("📋 Copy", key=f"copy_{id(data)}",
                  on_click=lambda: st.write("Copied!"))

    with tab1: json_card(result.get("stage1"))
    with tab2: json_card(result.get("stage2"))
    with tab3: json_card(result.get("stage3"))
    with tab4: json_card(result.get("stage4"))

    # Final reply
    st.divider()
    st.markdown("### ✉ Final Reply")
    fr = result.get("final_reply", {})
    st.markdown(f"**Subject:** {fr.get('subject','')}")
    st.markdown(f'<div class="final-reply">{fr.get("body","")}</div>', unsafe_allow_html=True)

    # Weakest-link indicator
    s4 = result.get("stage4") or {}
    score = s4.get("score", None)
    if score is not None and score < 8:
        st.markdown(f"""
        <div class="weakest-banner">
        ⚠ <strong>Weakest Link · Stage 3 · PRODUCE</strong> — QA score: {score}/10<br>
        <small>Suggestion: A retrieval step over past resolved tickets would ground the reply with proven templates.</small>
        </div>""", unsafe_allow_html=True)

    # Broken-input callout
    s1 = result.get("stage1") or {}
    if not s1.get("is_intelligible", True):
        st.info("ℹ **Broken input detected** — Stages 2 & 3 were skipped. A clarification reply was returned automatically.")
