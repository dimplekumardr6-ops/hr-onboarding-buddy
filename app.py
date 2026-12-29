
import streamlit as st
import pandas as pd
import plotly.graph_objects as go

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="HR Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# 2. SESSION STATE
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "onboarding" not in st.session_state:
    st.session_state.onboarding = {
        "HR Forms": True,
        "Laptop Setup": False,
        "Team Introduction": False,
        "Read HR Policies": False,
        "Security Training": False
    }

if "active_page" not in st.session_state:
    st.session_state.active_page = "Dashboard"

# ==========================================
# 3. CHATBOT RESPONSE FUNCTION
# ==========================================

def bot_reply(question):

    q = question.lower().strip()

    if any(x in q for x in ["leave", "balance"]):
        return """
Your remaining leave balance:

Casual Leave: 8 days
Sick Leave: 5 days

This is demonstration data for EMP_81.
"""

    elif any(x in q for x in ["working", "hours", "timing"]):
        return """
Company Working Hours

• Monday to Friday
• 9:30 AM to 6:00 PM
• Lunch: 1:00 PM to 2:00 PM
"""

    elif "holiday" in q:
        return """
📅 You can refer to the company holiday calendar
in the employee handbook for official holiday dates.
"""

    elif any(x in q for x in ["onboarding", "checklist"]):
        return """
Your onboarding checklist:

1. Complete HR forms.
2. Set up your laptop.
3. Meet your team.
4. Read company policies.
5. Complete security training.
"""

    elif any(x in q for x in ["laptop", "it setup", "software"]):
        return """
💻 IT Setup Guide:

1. Activate company email.
2. Install approved applications.
3. Configure company VPN.
4. Enable multi-factor authentication.
5. Contact IT support if you face issues.
"""

    elif any(x in q for x in ["salary", "appraisal", "rating"]):
        return """
🔒 Privacy Protection

Sorry! I cannot share another employee's
private salary or confidential appraisal ratings.
"""

    else:
        return """
👋 Hello! I'm HR Buddy.

I can help you with:

• Leave balance
• Working hours
• Company holidays
• Onboarding checklist
• IT setup
• Employee handbook policies
"""

def send_message(question):

    if question.strip():

        st.session_state.messages.append({
            "role": "user",
            "content": question.strip()
        })

        response = bot_reply(question)

        st.session_state.messages.append({
            "role": "assistant",
            "content": response
        })

# ==========================================
# 4. CUSTOM CSS
# CSS ONLY - NO HTML CARDS
# ==========================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

* {
    font-family: 'DM Sans', sans-serif;
}


.stApp {
    background:
        radial-gradient(circle at 5% 5%, #cce5ff, transparent 32%),
        radial-gradient(circle at 95% 90%, #c9e6ff, transparent 35%),
        linear-gradient(135deg, #edf6ff, #ffffff, #e6f2ff);
}

/* Main page */

.block-container {
    padding-top: 1.3rem;
    padding-bottom: 1rem;
    max-width: 1800px;
}

/* Sidebar */

[data-testid="stSidebar"] {
    background: rgba(255,255,255,0.92);
    border-right: 1px solid #d8e9fa;
}

[data-testid="stSidebar"] .stButton button {
    text-align: left;
    justify-content: flex-start;
    background: #edf5ff;
    color: #24558f;
    border: none;
    border-radius: 10px;
    margin-bottom: 5px;
}

/* Hide unnecessary elements */

header {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

/* Metrics */

[data-testid="stMetric"] {
    background: linear-gradient(135deg,#ffffff,#e3f1ff);
    padding: 16px;
    border-radius: 16px;
    box-shadow: 0 5px 18px rgba(40,100,170,0.09);
    border: 1px solid rgba(255,255,255,0.9);
    transition: 0.25s ease;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-3px);
    box-shadow: 0 9px 23px rgba(40,100,170,0.15);
}

[data-testid="stMetricLabel"] {
    color: #536f91 !important;
}

[data-testid="stMetricValue"] {
    color: #173765 !important;
    font-weight: 800;
}

/* Native containers */

div[data-testid="stVerticalBlockBorderWrapper"] {
    border: none !important;
    box-shadow: none !important;
}

/* Buttons */

.stButton button {
    background: linear-gradient(120deg,#edf6ff,#dcecff);
    color: #24558f;
    border: 1px solid #d7e8fa;
    border-radius: 11px;
    font-weight: 600;
    transition: 0.2s ease;
}

.stButton button:hover {
    background: linear-gradient(120deg,#cfe4ff,#b9dcff);
    color: #173765;
    transform: translateY(-2px);
    border-color: #b8d6f8;
}

/* Chat input */

.stTextInput input {
    background: white !important;
    color: #173765 !important;
    border: 1px solid #d1e4fa !important;
    border-radius: 12px !important;
}

/* Send button */

.stFormSubmitButton button {
    background: linear-gradient(110deg,#3478ef,#55b9ed) !important;
    color: white !important;
    border: none !important;
    border-radius: 11px !important;
}

/* Chat messages */

[data-testid="stChatMessage"] {
    background: rgba(255,255,255,0.75);
    border-radius: 13px;
    border: none !important;
    padding: 10px;
}

/* Checkboxes */

.stCheckbox label {
    color: #29466f !important;
    font-size: 12px !important;
}

/* Progress bar */

.stProgress > div > div > div {
    background: linear-gradient(90deg,#3478ef,#65c6ed);
}

/* Dividers */

hr {
    border-color: #dceafa;
}

/* Headings */

h1, h2, h3 {
    color: #173765 !important;
}

/* Plotly background */

.js-plotly-plot .plot-container {
    background: transparent !important;
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# 5. LEFT NAVIGATION
# ==========================================

with st.sidebar:

    st.title("People")
    st.caption("HR MANAGEMENT SYSTEM")

    st.divider()

    st.caption("MAIN MENU")

    navigation = [
        ("⌂", "Dashboard"),
      
    ]

    for icon, name in navigation:

        if st.button(
            f"{icon}  {name}",
            key="nav_" + name,
            use_container_width=True
        ):
            st.session_state.active_page = name

    st.divider()

    st.caption("AI ASSISTANT")

    if st.button(
        "🤖  HR Buddy Chatbot",
        use_container_width=True
    ):
        st.session_state.active_page = "AI Chatbot"

    st.divider()

    st.info("HR Buddy AI\n\nAlways here to help!")

# ==========================================
# 6. PAGE HEADER
# ==========================================

st.title("Good morning, HR!")
st.caption("Welcome to your HR workspace. Here's your overview.")

st.write("")

# ==========================================
# 7. TOP METRIC CARDS
# ==========================================

c1, c2, c3, c4 = st.columns(4, gap="medium")

with c1:
    st.metric("Total Employees", "1,284", "2.5%")

with c2:
    st.metric("New Hires", "38", "12.5%")

with c3:
    st.metric("Attendance Rate", "94.6%", "1.8%")

with c4:
    st.metric("Open Positions", "17", "3.5%")

st.write("")

# ==========================================
# 8. DASHBOARD + CHATBOT LAYOUT
# ==========================================

dashboard, chatbot = st.columns(
    [2.1, 1],
    gap="large"
)

# ==========================================
# 9. DASHBOARD LEFT SIDE
# ==========================================

with dashboard:

    # WORKFORCE GRAPH

    with st.container(border=False):

        st.subheader(" Workforce Growth & Hiring Trends")
        st.caption("Monthly employee growth and recruitment activity")

        data = pd.DataFrame({
            "Month": [
                "Jan", "Feb", "Mar", "Apr",
                "May", "Jun", "Jul", "Aug",
                "Sep", "Oct", "Nov", "Dec"
            ],

            "Employees": [
                1100, 1115, 1130, 1148,
                1167, 1180, 1202, 1220,
                1235, 1250, 1270, 1284
            ],

            "New Hires": [
                18, 25, 22, 30, 28, 35,
                32, 42, 38, 45, 48, 53
            ]
        })

        fig = go.Figure()

        fig.add_trace(go.Bar(
            x=data["Month"],
            y=data["New Hires"],
            name="New Hires",
            marker_color="#9bcdf5",
            yaxis="y2"
        ))

        fig.add_trace(go.Scatter(
            x=data["Month"],
            y=data["Employees"],
            name="Employees",
            mode="lines+markers",
            line=dict(
                color="#0e1218",
                width=3,
                shape="spline"
            ),
            marker=dict(size=7)
        ))

        fig.update_layout(
            height=280,
            margin=dict(l=10, r=10, t=30, b=10),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#1061d3", size=10),
            legend=dict(
                orientation="h",
                y=1.15,
                x=0
            ),
            xaxis=dict(showgrid=False),
            yaxis=dict(
                range=[1050, 1320],
                gridcolor="#e5edf8",
                zeroline=False
            ),
            yaxis2=dict(
                overlaying="y",
                side="right",
                showgrid=False,
                zeroline=False
            )
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )

    st.divider()

    # ATTENDANCE AND ONBOARDING

    attendance, onboarding = st.columns(2, gap="medium")

    with attendance:

        st.subheader("📊 Attendance Overview")
        st.caption("Today's employee presence")

        pie = go.Figure(
            go.Pie(
                labels=[
                    "Office",
                    "Remote",
                    "Leave",
                    "Absent"
                ],
                values=[842, 282, 96, 64],
                hole=0.65,
                marker=dict(
                    colors=[
                        "#3478ef",
                        "#65b8e8",
                        "#f2bd6a",
                        "#ed849b"
                    ]
                ),
                textinfo="none"
            )
        )

        pie.update_layout(
            height=205,
            margin=dict(l=0, r=0, t=5, b=5),
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#536b8c", size=10),
            legend=dict(font=dict(size=9))
        )

        st.plotly_chart(
            pie,
            use_container_width=True,
            config={"displayModeBar": False}
        )

        st.caption("842 Office | 282 Remote | 96 Leave | 64 Absent")

    with onboarding:

        st.subheader("Onboarding Progress")
        st.caption("Alex Rivera · New Employee")

        completed = 0

        for task in st.session_state.onboarding:

            checked = st.checkbox(
                task,
                value=st.session_state.onboarding[task],
                key="check_" + task
            )

            st.session_state.onboarding[task] = checked

            if checked:
                completed += 1

        st.progress(completed / 5)

        st.caption(f"{completed}/5 tasks completed")

    st.divider()

    # LEAVE AND SCHEDULE

    leave, schedule = st.columns(2, gap="medium")

    with leave:

        st.subheader("Leave Snapshot")

        st.metric("Casual Leave", "8 Days")
        st.metric("Sick Leave", "5 Days")

    with schedule:

        st.subheader("📅 Today's Schedule")

        st.write("🕙 10:00 AM — Team Meeting")
        st.write("🕛 12:00 PM — Product Review")
        st.write("🕒 03:00 PM — HR Check-in")

# ==========================================
# 10. CHATBOT RIGHT SIDE
# ==========================================

with chatbot:

    st.subheader("HR Buddy")

    st.caption("Your AI Onboarding Assistant")

    st.success("● Online · Ready to help")

    st.info(
        "👋 Hello, HR! \n\n"
        "I'm your HR Buddy. Ask me about company "
        "policies, leave, holidays or onboarding."
    )

    st.divider()

    st.markdown("### 💬 Your Conversation")

    # Conversation area

    with st.container(height=300, border=False):

        if not st.session_state.messages:

            with st.chat_message("assistant"):

                st.write(
                    "Welcome! How can I help you today? 😊"
                )

        for message in st.session_state.messages:

            with st.chat_message(message["role"]):

                st.write(message["content"])

    st.divider()

    # QUICK QUESTIONS

    st.markdown("### Quick Questions")
    st.caption("Select a question to get an instant answer.")

    questions = [
        "My leave balance",
        "Working hours",
        "Holiday list",
        "Onboarding steps"
    ]

    for question in questions:

        if st.button(
            question,
            key="question_" + question,
            use_container_width=True
        ):

            send_message(question)
            st.rerun()

    st.write("")

    # USER MESSAGE INPUT

    with st.form("chat_form", clear_on_submit=True):

        user_question = st.text_input(
            "Your question",
            placeholder="Ask HR Buddy anything..."
        )

        submitted = st.form_submit_button(
            "➤ Send Message",
            use_container_width=True
        )

        if submitted and user_question.strip():

            send_message(user_question)
            st.rerun()

    # CLEAR CHAT

    if st.button(
        "🗑 Clear Conversation",
        use_container_width=True
    ):

        st.session_state.messages = []
        st.rerun()

    st.caption("HR Buddy · Your onboarding assistant")

# ==========================================
# 11. FOOTER
# ==========================================

st.divider()

st.caption(
    "People HR Dashboard | AI Onboarding Assistant | Demo Interface"
)