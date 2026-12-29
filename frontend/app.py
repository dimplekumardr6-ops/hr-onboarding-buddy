import os
from datetime import datetime

import plotly.graph_objects as go
import requests
import streamlit as st

# =========================================================
# PAGE CONFIGURATION
# =========================================================
st.set_page_config(
    page_title="HR Buddy | PeopleFlow",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

API_BASE_URL = os.getenv("HR_API_URL", "http://127.0.0.1:8000").rstrip("/")
EMPLOYEE_ID = os.getenv("HR_EMPLOYEE_ID", "EMP_81")
API_TIMEOUT = 90

# =========================================================
# SESSION STATE
# =========================================================
if "messages" not in st.session_state:
    st.session_state.messages = []

if "active_page" not in st.session_state:
    st.session_state.active_page = "Dashboard"

if "onboarding" not in st.session_state:
    st.session_state.onboarding = {
        "Complete HR forms": True,
        "Set up laptop and email": False,
        "Meet your team": False,
        "Read HR policies": False,
        "Complete security training": False,
    }

# =========================================================
# BACKEND CONNECTION
# Streamlit -> FastAPI -> LangGraph -> RAG / MCP
# =========================================================
def check_backend():
    """Check whether the FastAPI backend is reachable."""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=3)
        response.raise_for_status()
        return True
    except requests.RequestException:
        return False


def ask_hr_backend(question: str) -> dict:
    """Send the question to FastAPI and return its answer and category."""
    try:
        response = requests.post(
            f"{API_BASE_URL}/ask",
            json={
                "question": question,
                "employee_id": EMPLOYEE_ID,
            },
            timeout=API_TIMEOUT,
        )
        response.raise_for_status()
        payload = response.json()

        return {
            "answer": payload.get(
                "answer",
                "I couldn't find an answer. Please try rephrasing your question.",
            ),
            "category": payload.get("category", "assistant"),
            "error": False,
        }

    except requests.exceptions.Timeout:
        return {
            "answer": "The request took too long. Please try again.",
            "category": "timeout",
            "error": True,
        }
    except requests.exceptions.ConnectionError:
        return {
            "answer": (
                "I can't connect to the HR Buddy backend. "
                "Please start FastAPI in another terminal using "
                "`uvicorn app.main:app --reload`."
            ),
            "category": "connection error",
            "error": True,
        }
    except requests.exceptions.HTTPError:
        try:
            detail = response.json().get("detail", "The backend could not process the request.")
        except (ValueError, AttributeError):
            detail = "The backend returned an HTTP error."
        return {
            "answer": f"Backend error ({response.status_code}): {detail}",
            "category": "backend error",
            "error": True,
        }
    except (requests.RequestException, ValueError):
        return {
            "answer": "Something went wrong while contacting the backend. Please try again.",
            "category": "request error",
            "error": True,
        }


def send_message(question: str):
    """Save the question and the real backend response in chat history."""
    question = question.strip()
    if not question:
        return

    st.session_state.messages.append(
        {"role": "user", "content": question}
    )

    with st.spinner("HR Buddy is thinking..."):
        result = ask_hr_backend(question)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": result["answer"],
            "category": result["category"],
            "error": result["error"],
        }
    )


def category_label(category: str) -> str:
    labels = {
        "handbook": "HR handbook · RAG",
        "leave_balance": "Leave balance · MCP",
        "unknown": "General response",
        "timeout": "Request timeout",
        "connection error": "Backend connection",
        "backend error": "Backend error",
        "request error": "Request error",
    }
    return labels.get(category, category.replace("_", " ").title())


# =========================================================
# DESIGN SYSTEM
# =========================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@400;500;600;700;800&display=swap');

    :root {
        --ink: #17213d;
        --muted: #77839d;
        --blue: #5368ed;
        --purple: #8a5de8;
        --teal: #27b8a5;
        --line: #e8ebf4;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp {
        background:
            radial-gradient(circle at 5% 0%, rgba(102, 133, 255, .15), transparent 28%),
            radial-gradient(circle at 96% 72%, rgba(169, 117, 239, .13), transparent 26%),
            #f6f7fc;
        color: var(--ink);
    }

    .block-container {
        max-width: 1580px;
        padding-top: 1.45rem;
        padding-bottom: 2.8rem;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(165deg, #17213f 0%, #222d55 55%, #342b68 100%);
        border-right: 0;
    }

    [data-testid="stSidebar"] * {
        color: #eef1ff !important;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #aeb9dd !important;
    }

    [data-testid="stSidebar"] .stButton button {
        min-height: 2.8rem;
        text-align: left;
        color: #e6eaff !important;
        background: rgba(255,255,255,.055) !important;
        border: 1px solid rgba(255,255,255,.07) !important;
        border-radius: 12px !important;
    }

    [data-testid="stSidebar"] .stButton button:hover {
        background: rgba(255,255,255,.15) !important;
        border-color: rgba(255,255,255,.16) !important;
    }

    h1, h2, h3, h4 {
        color: var(--ink) !important;
        font-family: 'Manrope', sans-serif !important;
        letter-spacing: -.035em;
    }

    h1 { font-weight: 800 !important; }
    h2, h3, h4 { font-weight: 750 !important; }
    p, label { color: var(--muted); }

    [data-testid="stMetric"] {
        background: rgba(255,255,255,.94);
        border: 1px solid var(--line);
        border-radius: 18px;
        padding: 17px 18px;
        box-shadow: 0 9px 28px rgba(35,48,89,.045);
        transition: transform .2s ease, box-shadow .2s ease;
    }

    [data-testid="stMetric"]:hover {
        transform: translateY(-3px);
        box-shadow: 0 14px 32px rgba(35,48,89,.10);
    }

    [data-testid="stMetricLabel"] {
        color: #7c88a2 !important;
        font-weight: 650;
    }

    [data-testid="stMetricValue"] {
        color: #202d55 !important;
        font-family: 'Manrope', sans-serif;
        font-weight: 800;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: rgba(255,255,255,.91);
        border: 1px solid var(--line) !important;
        border-radius: 19px;
        box-shadow: 0 8px 26px rgba(35,48,89,.035);
    }

    .stButton button {
        border-radius: 12px !important;
        font-weight: 650 !important;
        border: 1px solid #e0e5f2 !important;
        transition: all .18s ease;
    }

    .stButton button:hover {
        transform: translateY(-1px);
        border-color: #aebcf7 !important;
    }

    .stButton button[kind="primary"] {
        color: white !important;
        background: linear-gradient(110deg, #5268ed, #895de2) !important;
        border: 0 !important;
        box-shadow: 0 7px 18px rgba(91, 99, 220, .20);
    }

    .stTextInput input, .stTextArea textarea {
        background: #fff !important;
        color: var(--ink) !important;
        border: 1px solid #dfe5f2 !important;
        border-radius: 12px !important;
    }

    [data-testid="stChatMessage"] {
        border: 1px solid #edf0f7;
        border-radius: 16px;
        background: #fff;
        padding: 12px 15px;
        margin-bottom: 10px;
    }

    [data-testid="stChatMessage"] p {
        color: #34415f;
    }

    [data-testid="stProgressBar"] > div > div > div {
        background: linear-gradient(90deg, #5268ed, #a16ce8);
    }

    .hero {
        position: relative;
        overflow: hidden;
        padding: 27px 30px;
        border-radius: 23px;
        margin-bottom: 22px;
        background: linear-gradient(112deg, #202b55 0%, #4e5fc0 58%, #855ed0 100%);
        color: white;
        box-shadow: 0 15px 38px rgba(65, 76, 158, .19);
    }

    .hero:after {
        content: "✦";
        position: absolute;
        right: 42px;
        top: -27px;
        font-size: 145px;
        color: rgba(255,255,255,.10);
        transform: rotate(12deg);
    }

    .hero h2 {
        color: white !important;
        margin: 0 0 7px 0;
        font-size: 1.8rem !important;
    }

    .hero p {
        color: #e0e6ff !important;
        margin: 0;
        max-width: 720px;
    }

    .eyebrow {
        color: #c7d0ff;
        font-size: .70rem;
        font-weight: 800;
        letter-spacing: .15em;
        text-transform: uppercase;
        margin-bottom: 9px;
    }

    .section-note {
        color: #8792aa;
        font-size: .85rem;
        margin-top: -7px;
        margin-bottom: 14px;
    }

    .online-pill {
        display: inline-block;
        padding: 6px 11px;
        border-radius: 30px;
        background: #e7f8f1;
        color: #16845b;
        font-size: .76rem;
        font-weight: 750;
    }

    .offline-pill {
        display: inline-block;
        padding: 6px 11px;
        border-radius: 30px;
        background: #fff0ed;
        color: #b84c3d;
        font-size: .76rem;
        font-weight: 750;
    }

    .chat-intro {
        padding: 17px 18px;
        border-radius: 15px;
        background: linear-gradient(120deg, #f0f3ff, #f7f1ff);
        border: 1px solid #e7e8fb;
        margin-bottom: 14px;
    }

    .chat-intro strong {
        color: #26345d;
        font-family: 'Manrope', sans-serif;
        font-size: 1.03rem;
    }

    .chat-intro p {
        margin: 5px 0 0 0;
        color: #71809b;
        font-size: .88rem;
    }

    .flow-step {
        padding: 11px 13px;
        margin: 7px 0;
        border-radius: 12px;
        background: #f7f8fd;
        border: 1px solid #edf0f7;
        color: #4b5876;
        font-size: .84rem;
    }

    .flow-step b { color: #303e68; }

    .footer-note {
        color: #929bb0;
        font-size: .75rem;
        text-align: center;
        padding-top: 16px;
    }

    hr { border-color: #e8ebf5 !important; }
    </style>
    """,
    unsafe_allow_html=True,
)

# =========================================================
# BACKEND STATUS + SIDEBAR
# =========================================================
backend_online = check_backend()

with st.sidebar:
    st.markdown(
        "<div style='font-family:Manrope,sans-serif;font-size:1.55rem;"
        "font-weight:800;color:white'>✦ PeopleFlow</div>",
        unsafe_allow_html=True,
    )
    st.caption("HR ONBOARDING WORKSPACE")
    st.divider()

    st.markdown("**NAVIGATION**")
    if st.button("▦   Overview dashboard", key="nav_dashboard", use_container_width=True):
        st.session_state.active_page = "Dashboard"
        st.rerun()

    if st.button("✧   HR Buddy assistant", key="nav_assistant", use_container_width=True):
        st.session_state.active_page = "AI Chatbot"
        st.rerun()

    st.divider()
    st.markdown("**EMPLOYEE SESSION**")
    st.markdown(
        f"<div style='padding:12px;border-radius:13px;"
        f"background:rgba(255,255,255,.09);font-size:.85rem'>"
        f"<span style='color:#b8c4e8'>Employee ID</span><br>"
        f"<b style='font-size:1rem;color:white'>{EMPLOYEE_ID}</b></div>",
        unsafe_allow_html=True,
    )
    st.write("")

    if backend_online:
        st.success("FastAPI backend online")
    else:
        st.warning("FastAPI backend offline")

    st.caption("Prototype · Local employee session")

# =========================================================
# PAGE HEADER
# =========================================================
now = datetime.now()
greeting = (
    "Good morning" if now.hour < 12
    else "Good afternoon" if now.hour < 17
    else "Good evening"
)

st.markdown(
    f"""
    <div class="hero">
        <div class="eyebrow">PEOPLE OPERATIONS · HR WORKSPACE</div>
        <h2>{greeting} ✨</h2>
        <p>Your employee support space. Follow your onboarding journey
        and get quick, AI-powered answers from HR Buddy.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# =========================================================
# AI ASSISTANT PAGE
# =========================================================
if st.session_state.active_page == "AI Chatbot":
    st.markdown("## ✧ HR Buddy")
    st.markdown(
        "Ask questions about your HR handbook, company policies, onboarding and leave balance."
    )

    if backend_online:
        st.markdown(
            '<span class="online-pill">● Connected to FastAPI</span>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<span class="offline-pill">● Backend unavailable</span>',
            unsafe_allow_html=True,
        )
        st.caption("Start the backend with `uvicorn app.main:app --reload`.")

    chat_col, support_col = st.columns([1.75, 1], gap="large")

    with chat_col:
        with st.container(border=True):
            st.markdown("### Your conversation")

            if not st.session_state.messages:
                st.markdown(
                    """
                    <div class="chat-intro">
                        <strong>Hello! I'm HR Buddy 👋</strong>
                        <p>I can help you find HR handbook information and check
                        your demo leave balance. What would you like to know?</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            for message in st.session_state.messages:
                avatar = "🧑" if message["role"] == "user" else "✦"
                with st.chat_message(message["role"], avatar=avatar):
                    st.markdown(message["content"])
                    if message["role"] == "assistant" and message.get("category"):
                        st.caption(f"Source: {category_label(message['category'])}")

            question = st.chat_input("Message HR Buddy...")

            if question:
                send_message(question)
                st.rerun()

            clear_col, status_col = st.columns([1, 2])
            with clear_col:
                if st.button("Clear chat", key="clear_chat", use_container_width=True):
                    st.session_state.messages = []
                    st.rerun()
            with status_col:
                st.caption("Responses are generated by your connected FastAPI backend.")

    with support_col:
        with st.container(border=True):
            st.markdown("### Suggested questions")
            st.caption("Select a question to send it to the backend.")

            suggested_questions = [
                "What is my leave balance?",
                "What are the working hours?",
                "Explain the leave policy.",
                "What are the onboarding steps?",
                "How do I complete IT setup?",
                "What holidays are available this year?",
            ]

            for index, prompt in enumerate(suggested_questions):
                if st.button(
                    prompt,
                    key=f"suggested_{index}",
                    use_container_width=True,
                ):
                    send_message(prompt)
                    st.rerun()

        with st.container(border=True):
            st.markdown("### Behind the assistant")
            st.markdown(
                '<div class="flow-step">① <b>FastAPI</b> receives your question</div>'
                '<div class="flow-step">② <b>LangGraph</b> identifies the question type</div>'
                '<div class="flow-step">③ <b>RAG / MCP</b> retrieves the relevant information</div>'
                '<div class="flow-step">④ <b>HR Buddy</b> returns the answer</div>',
                unsafe_allow_html=True,
            )
            st.caption(
                "Handbook questions use the RAG pipeline. Leave-balance questions "
                "use the MCP tool."
            )

    st.stop()

# =========================================================
# DASHBOARD PAGE
# =========================================================
st.markdown("## Workspace overview")
st.markdown(
    '<div class="section-note">Demo dashboard figures are illustrative and are not live HR records.</div>',
    unsafe_allow_html=True,
)

metric_1, metric_2, metric_3, metric_4 = st.columns(4, gap="medium")

with metric_1:
    st.metric("Employees", "1,284", "+2.5%")
with metric_2:
    st.metric("New hires", "38", "+12.5%")
with metric_3:
    st.metric("Attendance", "94.6%", "+1.8%")
with metric_4:
    st.metric("Open positions", "17", "−3.5%")

left_col, right_col = st.columns([1.5, 1], gap="large")

with left_col:
    with st.container(border=True):
        st.markdown("### Workforce overview")
        st.caption("Illustrative monthly employee and hiring trend")

        months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                  "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        employees = [1100, 1115, 1130, 1148, 1167, 1180,
                     1202, 1220, 1235, 1250, 1270, 1284]
        hires = [18, 25, 22, 30, 28, 35, 32, 42, 38, 45, 48, 53]

        chart = go.Figure()
        chart.add_trace(
            go.Bar(
                x=months,
                y=hires,
                name="New hires",
                marker_color="#c8d0ff",
                yaxis="y2",
                opacity=0.9,
            )
        )
        chart.add_trace(
            go.Scatter(
                x=months,
                y=employees,
                name="Employees",
                mode="lines+markers",
                line=dict(color="#586be8", width=3, shape="spline"),
                marker=dict(size=7, color="#586be8"),
            )
        )
        chart.update_layout(
            height=290,
            margin=dict(l=8, r=8, t=25, b=5),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="DM Sans", color="#77839d", size=11),
            legend=dict(orientation="h", y=1.13, x=0),
            xaxis=dict(showgrid=False, zeroline=False),
            yaxis=dict(
                showgrid=True,
                gridcolor="#edf0f7",
                zeroline=False,
                range=[1050, 1320],
            ),
            yaxis2=dict(
                overlaying="y",
                side="right",
                showgrid=False,
                zeroline=False,
            ),
        )
        st.plotly_chart(
            chart,
            use_container_width=True,
            config={"displayModeBar": False},
        )

    with st.container(border=True):
        st.markdown("### Attendance snapshot")
        st.caption("Illustrative demo distribution")

        attendance = go.Figure(
            go.Pie(
                labels=["Office", "Remote", "Leave", "Absent"],
                values=[842, 282, 96, 64],
                hole=0.68,
                marker=dict(
                    colors=["#586be8", "#91a0f2", "#e9bd75", "#e58da5"]
                ),
                textinfo="none",
                hovertemplate="%{label}: %{value}<extra></extra>",
            )
        )
        attendance.update_layout(
            height=235,
            margin=dict(l=0, r=0, t=0, b=0),
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(family="DM Sans", color="#77839d", size=11),
            legend=dict(orientation="h", y=-0.08, x=0.05),
        )
        st.plotly_chart(
            attendance,
            use_container_width=True,
            config={"displayModeBar": False},
        )

with right_col:
    with st.container(border=True):
        st.markdown("### Your onboarding journey")
        st.caption("A local demo checklist. Changes are kept in this Streamlit session.")

        completed = 0
        for task, previous_value in list(st.session_state.onboarding.items()):
            checked = st.checkbox(
                task,
                value=previous_value,
                key=f"onboarding_{task}",
            )
            st.session_state.onboarding[task] = checked
            completed += int(checked)

        total = len(st.session_state.onboarding)
        progress = completed / total if total else 0
        st.progress(progress)
        st.markdown(f"**{completed} of {total} completed** · {progress:.0%}")

    with st.container(border=True):
        st.markdown("### Ask HR Buddy")
        st.caption(
            "Get handbook answers through RAG or retrieve your demo leave balance through MCP."
        )
        st.markdown(
            "<div style='font-size:2.2rem;margin:4px 0;color:#6c68e8'>✦</div>",
            unsafe_allow_html=True,
        )
        st.markdown("**Your AI-powered HR companion**")
        st.caption("Leave · Policies · Holidays · Onboarding · IT setup")

        if st.button(
            "Start a conversation  →",
            key="open_buddy",
            type="primary",
            use_container_width=True,
        ):
            st.session_state.active_page = "AI Chatbot"
            st.rerun()

st.markdown(
    """
    <div class="footer-note">
        PeopleFlow · HR Onboarding Buddy prototype · Dashboard statistics are sample data.
        HR Buddy answers are retrieved from the connected backend.
    </div>
    """,
    unsafe_allow_html=True,
)
