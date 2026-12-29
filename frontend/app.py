import os

import requests
import streamlit as st


# -------------------- Configuration --------------------

st.set_page_config(
    page_title="HR Onboarding Buddy",
    page_icon="🤖",
    layout="wide",
)

API_BASE_URL = os.getenv("HR_API_URL", "http://127.0.0.1:8000").rstrip("/")
EMPLOYEE_ID = os.getenv("HR_EMPLOYEE_ID", "EMP_81")
API_TIMEOUT = 90


# -------------------- Backend --------------------

def check_backend():
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=3)
        response.raise_for_status()
        return True
    except requests.RequestException:
        return False


def ask_backend(question: str):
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
        data = response.json()

        return {
            "answer": data.get("answer", "I couldn't find an answer."),
            "category": data.get("category") or "assistant",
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
            "answer": "Cannot connect to the backend. Please start FastAPI and try again.",
            "category": "connection error",
            "error": True,
        }
    except requests.exceptions.HTTPError:
        return {
            "answer": f"Backend error: {response.status_code}. Please try again.",
            "category": "backend error",
            "error": True,
        }
    except requests.RequestException:
        return {
            "answer": "Something went wrong while contacting the backend.",
            "category": "request error",
            "error": True,
        }


def send_message(question: str):
    question = question.strip()
    if not question:
        return

    st.session_state.messages.append(
        {"role": "user", "content": question}
    )

    with st.spinner("HR Buddy is preparing your answer..."):
        result = ask_backend(question)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": result["answer"],
            "category": result["category"],
            "error": result["error"],
        }
    )


def get_source_label(category: str):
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


# -------------------- Session state --------------------

if "messages" not in st.session_state:
    st.session_state.messages = []


# -------------------- Simple styling --------------------

st.markdown(
    """
    <style>
        .stApp {
            background-color: #f7f8fc;
        }
        .main-title {
            color: #26345d;
            font-size: 2.1rem;
            font-weight: 750;
            margin-bottom: 0.2rem;
        }
        .sub-title {
            color: #687590;
            margin-bottom: 1.2rem;
        }
        .info-card {
            background: white;
            border: 1px solid #e5e9f2;
            border-radius: 12px;
            padding: 16px;
            margin-bottom: 12px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# -------------------- Sidebar --------------------

backend_online = check_backend()

with st.sidebar:
    st.title("🤖 HR Onboarding Buddy")
    st.caption("AI-powered employee support assistant")
    st.divider()

    if backend_online:
        st.success("Backend connected")
    else:
        st.error("Backend not connected")

    st.caption(f"Employee ID: {EMPLOYEE_ID}")
    st.divider()

    st.divider()
    st.caption("HR Onboarding Buddy")


# -------------------- Main page --------------------

st.markdown(
    '<div class="main-title">Welcome to HR Onboarding Buddy 👋</div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="sub-title">Ask questions about HR policies, onboarding, IT setup and your leave balance.</div>',
    unsafe_allow_html=True,
)

if backend_online:
    st.success("Connected to FastAPI backend")
else:
    st.warning(
        "FastAPI backend is not available. Start it with "
        "`uvicorn app.main:app --reload` in another terminal."
    )

st.subheader("Chat with HR Buddy")

if not st.session_state.messages:
    st.info(
        "Hello! I can answer questions from the HR handbook "
        "and retrieve your demo leave balance."
    )

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if message["role"] == "assistant" and message.get("category"):
            st.caption(f"Source: {get_source_label(message['category'])}")

st.subheader("Try asking")

suggested_questions = [
    "What are the company working hours?",
    "Explain the leave policy.",
    "What is my leave balance?",
    "What are the onboarding steps?",
    "How do I complete my IT setup?",
    "Where can I find the holiday calendar?",
]

suggestion_columns = st.columns(2)
for index, suggested_question in enumerate(suggested_questions):
    with suggestion_columns[index % 2]:
        if st.button(
            suggested_question,
            key=f"suggestion_{index}",
            use_container_width=True,
        ):
            send_message(suggested_question)
            st.rerun()

question = st.chat_input("Ask HR Buddy a question...")

if question:
    send_message(question)
    st.rerun()

if st.button("Clear conversation"):
    st.session_state.messages = []
    st.rerun()
