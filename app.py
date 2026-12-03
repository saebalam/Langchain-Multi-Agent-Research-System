"""Streamlit interface for the multi-agent research pipeline."""

import os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv


# Load keys from the project-root .env file (or the process environment).
load_dotenv()


@st.cache_resource
def _research_executor():
    return ThreadPoolExecutor(max_workers=2, thread_name_prefix="research-agent")


def _run_research(topic, stage_states):
    # Import in the worker after environment variables are available.
    from src.pipeline.pipeline import run_research_pipeline

    def update_stage(stage, status):
        stage_states[stage] = "In progress…" if status == "running" else "Complete"

    return run_research_pipeline(topic, progress_callback=update_stage)


st.set_page_config(
    page_title="Research Studio",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
    :root { --ink:#14231f; --muted:#65756e; --green:#176b55; --line:#e4ebe7; }
    html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
    .stApp { background:linear-gradient(135deg,#f5f8f5 0%,#f8faf9 60%,#eff6f1 100%); color:var(--ink); }
    [data-testid="stSidebar"] { background:#12241f; }
    [data-testid="stSidebar"] * { color:#edf5f0; }
    [data-testid="stSidebar"] [data-baseweb="input"] input { color:#14231f; }
    .hero { padding:2.1rem 2.25rem 1.8rem; border:1px solid #dfe9e2; border-radius:24px;
      background:radial-gradient(ellipse at 90% 5%,#d9eee2 0%,transparent 40%),linear-gradient(120deg,#fff 0%,#f6fbf7 100%);
      box-shadow:0 14px 40px rgba(27,65,49,.06); margin-bottom:1.5rem; }
    .eyebrow { text-transform:uppercase; letter-spacing:.16em; font-size:.72rem; font-weight:700; color:#28765d; }
    .hero h1 { font-family:'Manrope',sans-serif; font-size:2.45rem; line-height:1.15; margin:.55rem 0 .65rem; color:#14231f; }
    .hero p { color:#5e7067; font-size:1.04rem; max-width:720px; margin:0; }
    .step-card { border:1px solid var(--line); background:#fff; border-radius:16px; padding:1rem 1.1rem; min-height:104px; }
    .step-num { color:#318368; font-size:.72rem; letter-spacing:.12em; font-weight:700; }
    .step-title { color:#1b2e27; font-weight:700; margin:.35rem 0 .2rem; }
    .step-copy { color:#77867f; font-size:.87rem; }
    div.stButton > button[kind="primary"] { background:#176b55; border:0; border-radius:10px; padding:.65rem 1.1rem; font-weight:700; }
    div.stButton > button[kind="primary"]:hover { background:#10523f; }
    div[data-testid="stMetric"] { border:1px solid var(--line); background:white; border-radius:14px; padding:1rem; }
    </style>
    """,
    unsafe_allow_html=True,
)


st.sidebar.markdown("## 🔎 Research Studio")
st.sidebar.caption("A four-stage multi-agent research workflow")
st.sidebar.markdown("---")
st.sidebar.markdown("**Workflow**")
st.sidebar.caption("01  Search the web\n\n02  Read a source\n\n03  Write the report\n\n04  Critique the report")

st.markdown(
    """
    <section class="hero">
      <div class="eyebrow">Multi-agent research system</div>
      <h1>Turn a question into a researched report.</h1>
      <p>Choose a topic and let the search, reader, writer, and critic agents work together to produce a sourced research brief.</p>
    </section>
    """,
    unsafe_allow_html=True,
)

st.markdown("#### Your research brief")
is_running = st.session_state.get("research_running", False)
topic = st.text_area(
    "Research topic", placeholder="For example: How is AI changing healthcare in 2026?",
    height=100, label_visibility="collapsed", disabled=is_running,
)
col_button, col_hint = st.columns([1, 3], vertical_alignment="center")
with col_button:
    button_slot = st.empty()
    run_clicked = button_slot.button(
        "⏳  Researching…" if is_running else "▶  Start research",
        type="primary", use_container_width=True, disabled=is_running,
    )
with col_hint:
    st.caption("A typical run can take a few minutes while the agents search and read sources.")

st.markdown("<br>", unsafe_allow_html=True)
st.markdown("#### How the agents work")
steps = st.columns(4)
for column, number, title, copy in zip(
    steps,
    ("01", "02", "03", "04"),
    ("Search", "Read", "Write", "Critique"),
    ("Find recent web sources", "Extract deeper source content", "Build a structured report", "Review quality and gaps"),
):
    with column:
        st.markdown(
            f'<div class="step-card"><div class="step-num">STAGE {number}</div>'
            f'<div class="step-title">{title}</div><div class="step-copy">{copy}</div></div>',
            unsafe_allow_html=True,
        )

if run_clicked:
    if not topic.strip():
        st.warning("Enter a research topic to get started.")
    elif not os.getenv("GOOGLE_API_KEY") or not os.getenv("TAVILY_API_KEY"):
        st.error("Set GOOGLE_API_KEY and TAVILY_API_KEY in your project-root .env file, then restart Streamlit.")
    else:
        stages = {
            "Search agent": "Waiting",
            "Reader agent": "Waiting",
            "Writing agent": "Waiting",
            "Critic agent": "Waiting",
        }
        st.session_state["research_stages"] = stages
        st.session_state["research_error"] = None
        st.session_state["research_topic"] = topic.strip()
        st.session_state["research_running"] = True
        st.session_state["research_future"] = _research_executor().submit(
            _run_research, topic.strip(), stages
        )
        st.rerun()


@st.fragment(run_every="1s")
def _render_research_progress():
    if not st.session_state.get("research_running"):
        return

    future = st.session_state.get("research_future")
    st.markdown("### Research in progress")
    st.caption("The agents are working. This panel updates automatically.")
    stages = st.session_state.get("research_stages", {})
    for name, value in stages.items():
        icon = "⏳" if value == "In progress…" else "✓" if value == "Complete" else "○"
        st.write(f"{icon} **{name}:** {value}")

    if future and future.done():
        try:
            st.session_state["research_result"] = future.result()
            st.session_state["research_time"] = datetime.now().strftime("%b %d, %Y · %I:%M %p")
        except Exception as exc:
            st.session_state["research_error"] = str(exc)
        st.session_state["research_running"] = False
        st.rerun()


_render_research_progress()

if st.session_state.get("research_error"):
    st.error(f"The pipeline stopped with an error: {st.session_state['research_error']}")
    st.info("Check that your API keys are valid and that the keys have access to their services.")

if "research_result" in st.session_state:
    result = st.session_state["research_result"]
    report = result.get("report", "")
    feedback = result.get("feedback", "")
    st.markdown("---")
    st.markdown(f"### Research results: {st.session_state['research_topic']}")
    st.caption(f"Completed {st.session_state.get('research_time', '')}")
    report_tab, review_tab, sources_tab = st.tabs(["📄 Report", "✦ Critic review", "⌕ Research notes"])
    with report_tab:
        st.markdown(report or "No report was returned by the pipeline.")
        if report:
            st.download_button(
                "Download report", data=f"# {st.session_state['research_topic']}\n\n{report}",
                file_name="research_report.md", mime="text/markdown",
            )
    with review_tab:
        st.markdown(feedback or "No critic feedback was returned.")
    with sources_tab:
        with st.expander("Search results", expanded=True):
            st.text(result.get("search_results", "No search results returned."))
        with st.expander("Scraped source content"):
            st.text(result.get("scraped_content", "No source content returned."))
