
import os
import html
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

# =========================================================
# CONFIGURATION
# =========================================================

API = os.getenv("API_URL", "http://127.0.0.1:8000")

st.set_page_config(
    page_title="ResearchFlow AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# =========================================================
# SESSION STATE
# =========================================================

DEFAULTS = {
    "logged_in": False,
    "username": "",
    "role": "",
    "token": "",
    "page": "Dashboard",
    "last_result": None,
    "last_topic": "",
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# PREMIUM NAVY THEME + LOGIN ANIMATION
# =========================================================

st.markdown("""
<style>

/* ---------- GLOBAL ---------- */

.stApp {
    background:
        radial-gradient(ellipse at 15% 0%, #142b50 0%, transparent 38%),
        radial-gradient(ellipse at 90% 20%, #17294a 0%, transparent 35%),
        #080f1d;
    color: #e8efff;
}

section[data-testid="stSidebar"] {
    display: none !important;
}

#MainMenu, footer, header,
[data-testid="stToolbar"],
[data-testid="stHeader"] {
    visibility: hidden;
    height: 0;
}

.block-container {
    max-width: 1500px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}

h1, h2, h3, h4 {
    color: #f3f7ff !important;
    letter-spacing: -0.5px;
}

p, label {
    color: #b8c8e2;
}

hr {
    border-color: #243858;
}

/* ---------- BRAND ---------- */

.brand {
    font-size: 25px;
    font-weight: 850;
    letter-spacing: -1px;
    color: #ffffff;
}

.brand span {
    color: #77a9ff;
}

.brand-caption {
    color: #8499ba;
    font-size: 11px;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    margin-top: 2px;
}

/* ---------- TOP NAV ---------- */

div[role="radiogroup"] {
    background: #101c30;
    border: 1px solid #263b5d;
    border-radius: 12px;
    padding: 6px;
    gap: 5px;
}

div[role="radiogroup"] label {
    color: #c7d6ef !important;
    border-radius: 8px;
    padding: 7px 13px;
}

div[role="radiogroup"] label:has(input:checked) {
    background: #244a83;
}

/* ---------- BUTTONS ---------- */

.stButton > button,
.stFormSubmitButton > button {
    background: linear-gradient(110deg, #3478ed, #5369d9);
    color: white !important;
    border: 1px solid #527fe2;
    border-radius: 10px;
    min-height: 43px;
    font-weight: 700;
    transition: all .25s ease;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 25px rgba(53, 119, 240, .25);
    border-color: #9dbdff;
}

/* ---------- INPUTS ---------- */

.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"] {
    background: #101d32 !important;
    color: white !important;
    border: 1px solid #31496d !important;
    border-radius: 10px !important;
}

.stTextInput input:focus,
.stTextArea textarea:focus {
    border-color: #5d9aff !important;
    box-shadow: 0 0 0 2px rgba(69, 139, 255, .12);
}

.stTextInput label,
.stTextArea label,
.stSelectbox label {
    color: #d5e2f7 !important;
}

/* ---------- LOGIN ANIMATION ---------- */

@keyframes backgroundFlow {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

@keyframes floatUp {
    0% { transform: translateY(0px); opacity: .3; }
    50% { transform: translateY(-18px); opacity: .9; }
    100% { transform: translateY(0px); opacity: .3; }
}

@keyframes glowPulse {
    0%, 100% { box-shadow: 0 0 18px rgba(66, 137, 255, .15); }
    50% { box-shadow: 0 0 38px rgba(66, 137, 255, .45); }
}

@keyframes enterUp {
    from { opacity: 0; transform: translateY(28px); }
    to { opacity: 1; transform: translateY(0); }
}

.login-background {
    background:
        linear-gradient(-45deg, #09152b, #142e54, #101b39, #10294a);
    background-size: 300% 300%;
    animation: backgroundFlow 12s ease infinite;
    border: 1px solid #2b4c78;
    border-radius: 25px;
    padding: 32px 28px;
    text-align: center;
    position: relative;
    overflow: hidden;
    min-height: 270px;
}

.login-background:before,
.login-background:after {
    content: "";
    position: absolute;
    border-radius: 50%;
    filter: blur(2px);
    pointer-events: none;
}

.login-background:before {
    width: 180px;
    height: 180px;
    background: rgba(61, 135, 255, .17);
    top: -80px;
    left: -50px;
    animation: floatUp 6s ease-in-out infinite;
}

.login-background:after {
    width: 220px;
    height: 220px;
    background: rgba(105, 89, 238, .13);
    right: -90px;
    bottom: -120px;
    animation: floatUp 8s ease-in-out infinite;
}

.login-logo {
    width: 76px;
    height: 76px;
    margin: 0 auto 15px auto;
    display: flex;
    justify-content: center;
    align-items: center;
    font-size: 38px;
    border: 1px solid #6197f5;
    border-radius: 22px;
    background: rgba(50, 108, 202, .25);
    animation: glowPulse 3s ease-in-out infinite;
    position: relative;
    z-index: 1;
}

.login-title {
    font-size: 35px;
    font-weight: 850;
    color: #ffffff;
    position: relative;
    z-index: 1;
}

.login-subtitle {
    color: #b8cbea;
    font-size: 14px;
    position: relative;
    z-index: 1;
}

.login-card {
    background: linear-gradient(145deg, #15243c, #101a2c);
    border: 1px solid #304a70;
    border-radius: 20px;
    padding: 25px;
    animation: enterUp .7s ease both;
    box-shadow: 0 20px 70px rgba(0,0,0,.28);
}

/* ---------- HERO ---------- */

.hero {
    padding: 34px;
    border-radius: 21px;
    background:
        linear-gradient(115deg, #173966 0%, #1b3560 52%, #252d62 100%);
    border: 1px solid #3b5d91;
    position: relative;
    overflow: hidden;
    margin: 18px 0 24px 0;
}

.hero:after {
    content: "✦";
    position: absolute;
    right: 55px;
    top: 15px;
    font-size: 120px;
    color: rgba(255,255,255,.06);
}

.hero-tag {
    display: inline-block;
    color: #b9d6ff;
    background: rgba(89, 150, 255, .16);
    border: 1px solid rgba(145, 187, 255, .25);
    border-radius: 20px;
    padding: 6px 12px;
    font-size: 11px;
    letter-spacing: 1px;
}

.hero h1 {
    font-size: 36px;
    line-height: 1.15;
    margin: 14px 0 10px 0;
}

.hero p {
    color: #c5d7f1;
    font-size: 14px;
    max-width: 650px;
}

/* ---------- METRIC CARDS ---------- */

.metric-card {
    background: linear-gradient(145deg, #162640, #101b2e);
    border: 1px solid #2c4263;
    border-radius: 15px;
    padding: 19px;
    min-height: 135px;
    transition: .2s ease;
}

.metric-card:hover {
    border-color: #6195ed;
    transform: translateY(-3px);
}

.metric-icon {
    font-size: 23px;
}

.metric-label {
    color: #91a6c7;
    font-size: 11px;
    letter-spacing: .8px;
    margin-top: 12px;
}

.metric-value {
    font-size: 27px;
    font-weight: 800;
    color: #f5f8ff;
    margin-top: 4px;
}

/* ---------- AGENT CARDS ---------- */

.agent-card {
    background: linear-gradient(145deg, #172841, #101c30);
    border: 1px solid #2b4263;
    border-radius: 15px;
    padding: 17px;
    min-height: 148px;
    transition: .2s ease;
    margin-bottom: 8px;
}

.agent-card:hover {
    transform: translateY(-3px);
    border-color: #6a9af0;
}

.agent-icon {
    font-size: 26px;
}

.agent-name {
    color: #f4f7ff;
    font-size: 15px;
    font-weight: 750;
    margin-top: 10px;
}

.agent-description {
    color: #93a8c8;
    font-size: 11px;
    margin-top: 6px;
    line-height: 1.5;
}

/* ---------- PANELS ---------- */

.panel {
    background: #111e32;
    border: 1px solid #2a405f;
    border-radius: 16px;
    padding: 20px;
    margin-bottom: 15px;
}

.section-title {
    font-size: 21px;
    font-weight: 800;
    color: #f3f7ff;
    margin: 25px 0 13px 0;
}

.muted {
    color: #8fa4c5;
    font-size: 12px;
}

/* ---------- WORKFLOW ---------- */

.workflow-step {
    background: #15243a;
    border: 1px solid #30496b;
    border-radius: 12px;
    padding: 13px 7px;
    text-align: center;
}

.workflow-icon {
    font-size: 23px;
}

.workflow-name {
    color: #dce8fa;
    font-size: 11px;
    font-weight: 700;
    margin-top: 6px;
}

/* ---------- EXPANDER / DATA ---------- */

[data-testid="stExpander"] {
    background: #111e32;
    border: 1px solid #2a405f;
    border-radius: 12px;
}

[data-testid="stDataFrame"] {
    border: 1px solid #2a405f;
    border-radius: 12px;
}

[data-testid="stTabs"] button {
    color: #c6d7ef;
}

/* ---------- FOOTER ---------- */

.app-footer {
    text-align: center;
    color: #637997;
    font-size: 11px;
    padding: 28px 0 5px 0;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# API HELPERS
# =========================================================

def get_headers():
    return {
        "X-Role": st.session_state.role,
        "X-Username": st.session_state.username
    }


def error_message(response):
    try:
        return str(response.json().get("detail", response.text))
    except Exception:
        return response.text or "Unknown API error"


def safe_text(value):
    if value is None:
        return ""
    if isinstance(value, (dict, list)):
        return str(value)
    return str(value)


def normalize_result(data):
    if not isinstance(data, dict):
        return {}

    for key in ("result", "data", "research"):
        if isinstance(data.get(key), dict):
            return data[key]

    return data


def get_history_records():
    response = requests.get(
        f"{API}/history",
        headers=get_headers(),
        timeout=20
    )
    response.raise_for_status()

    data = response.json()

    if isinstance(data, dict):
        return data.get("history", [])

    return data if isinstance(data, list) else []


def normalize_history(item):
    if isinstance(item, dict):
        return {
            "id": item.get("id", ""),
            "topic": item.get("topic", "Untitled"),
            "report": item.get("report", ""),
            "timestamp": item.get("timestamp", "")
        }

    if isinstance(item, (list, tuple)):
        values = list(item) + [""] * 4
        return {
            "id": values[0],
            "topic": values[1],
            "report": values[2],
            "timestamp": values[3]
        }

    return {
        "id": "",
        "topic": "Unknown",
        "report": "",
        "timestamp": ""
    }


# =========================================================
# LOGIN PAGE
# =========================================================

def login_page():

    st.markdown("""
    <div class="login-background">
        <div class="login-logo">🧠</div>
        <div class="login-title">ResearchFlow AI</div>
        <div class="login-subtitle">
            Intelligent Multi-Agent Research Platform
        </div>
        <br>
        <div style="color:#8dbaff;font-size:11px;letter-spacing:2px">
            PLAN · RESEARCH · VERIFY · ANALYZE · GENERATE
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.write("")

    left, center, right = st.columns([1, 1.1, 1])

    with center:
        st.markdown("""
        <div class="login-card">
            <h2 style="text-align:center;margin:0">
                Welcome Back
            </h2>
            <p style="text-align:center;color:#91a8c9">
                Sign in to access your research command center.
            </p>
        </div>
        """, unsafe_allow_html=True)

        with st.form("login_form"):
            username = st.text_input(
                "Username",
                placeholder="Enter your username"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password"
            )

            submit = st.form_submit_button(
                "Sign In  →",
                use_container_width=True
            )

        if submit:
            if not username.strip() or not password:
                st.warning("Please enter username and password.")
            else:
                try:
                    response = requests.post(
                        f"{API}/login",
                        json={
                            "username": username.strip(),
                            "password": password
                        },
                        timeout=20
                    )

                    if response.status_code == 200:
                        data = response.json()

                        st.session_state.logged_in = True
                        st.session_state.username = data.get(
                            "username", username.strip()
                        )
                        st.session_state.role = data.get("role", "")
                        st.session_state.token = data.get("token", "")
                        st.session_state.page = "Dashboard"

                        st.success("Welcome to ResearchFlow AI!")
                        st.rerun()
                    else:
                        st.error(
                            f"Login failed: {error_message(response)}"
                        )

                except requests.exceptions.ConnectionError:
                    st.error(
                        "Backend is not running. Start FastAPI first."
                    )
                except requests.exceptions.RequestException as e:
                    st.error(f"Login error: {e}")

    st.markdown("""
    <div class="app-footer">
        RESEARCHFLOW AI · SECURE RESEARCH WORKSPACE
    </div>
    """, unsafe_allow_html=True)


# =========================================================
# TOP NAVIGATION
# =========================================================

def top_navigation():

    left, right = st.columns([2.3, 1])

    with left:
        st.markdown("""
        <div class="brand">🧠 ResearchFlow <span>AI</span></div>
        <div class="brand-caption">
            Multi-Agent Research Intelligence
        </div>
        """, unsafe_allow_html=True)

    with right:
        st.markdown(
            f"""
            <div style="text-align:right;padding-top:8px">
                <span style="color:#8fa6c9;font-size:11px">
                SIGNED IN AS
                </span><br>
                <b style="color:#ffffff">
                {html.escape(st.session_state.username)}
                </b>
                <span style="color:#79a9ff;font-size:11px">
                &nbsp; {html.escape(st.session_state.role.upper())}
                </span>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown("---")

    pages = ["Dashboard", "Research Studio", "History"]

    if st.session_state.role == "admin":
        pages.append("Admin")

    pages.append("Logout")

    if st.session_state.page not in pages:
        st.session_state.page = "Dashboard"

    selected = st.radio(
        "Main navigation",
        pages,
        horizontal=True,
        label_visibility="collapsed",
        index=pages.index(st.session_state.page),
        key="main_nav"
    )

    if selected == "Logout":
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.session_state.role = ""
        st.session_state.token = ""
        st.session_state.page = "Dashboard"
        st.session_state.last_result = None
        st.session_state.last_topic = ""
        st.rerun()

    st.session_state.page = selected
    st.markdown("---")


# =========================================================
# DASHBOARD
# =========================================================

AGENTS = [
    ("🧭", "Planner", "Creates a structured research strategy."),
    ("🔎", "Researcher", "Searches for relevant information."),
    ("🛡️", "Source Verifier", "Checks source URL accessibility."),
    ("📊", "Analyst", "Organizes findings and insights."),
    ("✍️", "Writer", "Creates the final research report.")
]


def dashboard_page():

    st.markdown("""
    <div class="hero">
        <div class="hero-tag">✦ INTELLIGENT RESEARCH COMMAND CENTER</div>
        <h1>Research smarter.<br>Discover more.</h1>
        <p>
            Your AI research team transforms complex topics into
            structured reports with sources, analysis and insights.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Dynamic report count
    try:
        records = get_history_records()
        report_count = str(len(records))
    except requests.exceptions.RequestException:
        records = []
        report_count = "—"

    metrics = [
        ("🤖", "AI AGENTS", "05"),
        ("📄", "TOTAL REPORTS", report_count),
        ("👤", "YOUR ROLE", st.session_state.role.upper()),
        ("🟢", "PLATFORM STATUS", "Online")
    ]

    cols = st.columns(4)

    for col, (icon, label, value) in zip(cols, metrics):
        with col:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-icon">{icon}</div>
                <div class="metric-label">{label}</div>
                <div class="metric-value">{html.escape(value)}</div>
            </div>
            """, unsafe_allow_html=True)

    # Agent team
    st.markdown(
        '<div class="section-title">Meet Your AI Research Team</div>',
        unsafe_allow_html=True
    )

    agent_cols = st.columns(5)

    for col, (icon, name, description) in zip(agent_cols, AGENTS):
        with col:
            st.markdown(f"""
            <div class="agent-card">
                <div class="agent-icon">{icon}</div>
                <div class="agent-name">{name}</div>
                <div class="agent-description">{description}</div>
            </div>
            """, unsafe_allow_html=True)

    # Research workflow
    st.markdown(
        '<div class="section-title">How ResearchFlow Works</div>',
        unsafe_allow_html=True
    )

    workflow_cols = st.columns(5)

    for col, (icon, name, _) in zip(workflow_cols, AGENTS):
        with col:
            st.markdown(f"""
            <div class="workflow-step">
                <div class="workflow-icon">{icon}</div>
                <div class="workflow-name">{name}</div>
            </div>
            """, unsafe_allow_html=True)

    # Quick actions and recent reports
    st.markdown(
        '<div class="section-title">Research Overview</div>',
        unsafe_allow_html=True
    )

    left, right = st.columns([1, 1.5])

    with left:
        st.markdown("""
        <div class="panel">
            <h3>🚀 Start New Research</h3>
            <p class="muted">
                Explore any topic using your five-agent AI workflow.
            </p>
        </div>
        """, unsafe_allow_html=True)

        if st.button(
            "Open Research Studio →",
            use_container_width=True
        ):
            st.session_state.page = "Research Studio"
            st.rerun()

        if st.button("View Research History →", use_container_width=True):
            st.session_state.page = "History"
            st.rerun()

    with right:
        st.markdown("""
        <div class="panel">
            <h3>📚 Recent Research</h3>
        </div>
        """, unsafe_allow_html=True)

        if records:
            for item in records[:5]:
                record = normalize_history(item)

                with st.expander(
                    f"📄 {record['topic']}  ·  {record['timestamp']}"
                ):
                    st.write(
                        safe_text(record["report"])[:1500]
                        or "No report content."
                    )
        else:
            st.info("No recent research reports found.")

    st.markdown(
        '<div class="app-footer">ResearchFlow AI · Powered by LangGraph</div>',
        unsafe_allow_html=True
    )


# =========================================================
# RESEARCH STUDIO
# =========================================================

def render_workflow():

    st.markdown("### AI Agent Workflow")

    for icon, name, description in AGENTS:
        st.markdown(f"""
        <div class="panel" style="padding:12px 15px">
            <span style="font-size:22px">{icon}</span>
            <b style="color:#edf4ff;margin-left:10px">{name}</b>
            <div class="muted" style="margin-left:38px">
                {description}
            </div>
        </div>
        """, unsafe_allow_html=True)


def render_sources(sources):

    if not sources:
        st.info("No sources were returned.")
        return

    if not isinstance(sources, list):
        st.write(sources)
        return

    for index, source in enumerate(sources, 1):

        if isinstance(source, dict):
            title = safe_text(
                source.get("title", f"Source {index}")
            )
            url = safe_text(source.get("url", ""))
            description = safe_text(
                source.get("description", source.get("snippet", ""))
            )

            with st.container(border=True):
                st.markdown(f"**{index}. {title}**")

                if url.startswith(("https://", "http://")):
                    st.markdown(f"[Open source ↗]({url})")

                if description:
                    st.caption(description)

        else:
            st.write(f"{index}. {safe_text(source)}")


def research_page():

    st.title("🔬 Research Studio")
    st.caption(
        "Create a research task and inspect the output from each stage."
    )

    left, right = st.columns([1.1, 0.9], gap="large")

    with left:
        st.markdown("""
        <div class="panel">
            <h3>✦ Research Configuration</h3>
            <p class="muted">
                Enter your topic below to begin the five-agent workflow.
            </p>
        </div>
        """, unsafe_allow_html=True)

        with st.form("research_form"):

            topic = st.text_area(
                "Research Topic",
                placeholder=(
                    "Example: Risks and Benefits of Cloud Computing"
                ),
                height=145
            )

            submitted = st.form_submit_button(
                "🚀 Generate Research Report",
                use_container_width=True
            )

    with right:
        render_workflow()

    if submitted:

        if not topic.strip():
            st.warning("Please enter a research topic.")

        else:
            try:
                with st.spinner(
                    "AI agents are working: planning → researching → "
                    "verifying → analyzing → writing..."
                ):

                    response = requests.post(
                        f"{API}/research",
                        json={"topic": topic.strip()},
                        headers=get_headers(),
                        timeout=300
                    )

                if response.status_code == 200:
                    result = normalize_result(response.json())

                    st.session_state.last_result = result
                    st.session_state.last_topic = topic.strip()

                    st.success("Research report generated successfully!")

                else:
                    st.error(
                        f"Research failed ({response.status_code}): "
                        f"{error_message(response)}"
                    )

            except requests.exceptions.Timeout:
                st.error(
                    "Research timed out. Check the FastAPI terminal."
                )

            except requests.exceptions.ConnectionError:
                st.error("Cannot connect to FastAPI backend.")

            except requests.exceptions.RequestException as e:
                st.error(f"Research request error: {e}")

    result = st.session_state.last_result

    if result:

        st.markdown("---")
        st.markdown("## 📑 Research Results")
        st.markdown(
            f"**Topic:** {st.session_state.last_topic}"
        )

        report = safe_text(result.get("report", ""))
        plan = result.get("plan", [])
        sources = result.get("sources", [])
        analysis = safe_text(result.get("analysis", ""))
        findings = safe_text(result.get("findings", ""))
        steps = result.get("steps", [])

        report_tab, plan_tab, sources_tab, analysis_tab = st.tabs([
            "📄 Final Report",
            "🧭 Research Plan",
            "🔗 Sources",
            "📊 Analysis & Agents"
        ])

        with report_tab:

            if report:
                st.markdown(report)

                st.download_button(
                    "⬇️ Download Research Report",
                    data=report,
                    file_name="research_report.md",
                    mime="text/markdown",
                    use_container_width=True
                )
            else:
                st.warning("The API response did not include a report.")

        with plan_tab:

            st.subheader("Research Plan")

            if isinstance(plan, list) and plan:
                for index, item in enumerate(plan, 1):
                    st.markdown(f"**{index}.** {safe_text(item)}")
            elif plan:
                st.write(plan)
            else:
                st.info("No plan returned.")

        with sources_tab:

            st.subheader("Collected Sources")
            render_sources(sources)

        with analysis_tab:

            st.subheader("Analyst Output")

            if analysis:
                st.markdown(analysis)
            else:
                st.info("No separate analysis returned.")

            if findings:
                st.subheader("Research Findings")
                st.markdown(findings)

            if steps:
                st.subheader("Workflow Details")

                if isinstance(steps, list):
                    for step in steps:
                        st.write("•", safe_text(step))
                else:
                    st.write(steps)


# =========================================================
# HISTORY
# =========================================================

def history_page():

    st.title("📚 Research Library")
    st.caption(
        "All previously generated reports in one place."
    )

    if st.button("🔄 Refresh Reports"):
        st.rerun()

    try:
        records = get_history_records()

        if not records:
            st.info("Your research library is empty. Generate your first report.")
            return

        st.markdown(
            f"### {len(records)} Saved Research Report(s)"
        )

        for index, item in enumerate(records):

            record = normalize_history(item)

            with st.expander(
                f"📄 {record['topic']}  |  {record['timestamp']}"
            ):

                report = safe_text(record["report"])

                st.markdown(report or "No report content available.")

                if report:
                    st.download_button(
                        "⬇️ Download Report",
                        data=report,
                        file_name=f"research_report_{index + 1}.md",
                        mime="text/markdown",
                        key=f"history_download_{index}"
                    )

    except requests.exceptions.ConnectionError:
        st.error("Cannot connect to FastAPI backend.")

    except requests.exceptions.RequestException as e:
        st.error(f"History error: {e}")


# =========================================================
# ADMIN CONSOLE
# =========================================================

def admin_page():

    st.title("🛡️ Administration Center")
    st.caption("Manage and inspect registered platform users.")

    if st.session_state.role != "admin":
        st.error("Access denied. Administrator privileges required.")
        return

    st.markdown("""
    <div class="panel">
        <h3>Administrator Workspace</h3>
        <p class="muted">
            You are accessing the admin-only user management endpoint.
        </p>
    </div>
    """, unsafe_allow_html=True)

    try:
        response = requests.get(
            f"{API}/admin/users",
            headers=get_headers(),
            timeout=20
        )

        if response.status_code == 200:

            data = response.json()
            users = (
                data.get("users", data)
                if isinstance(data, dict)
                else data
            )

            st.subheader("Registered Users")

            if isinstance(users, list):
                st.dataframe(
                    users,
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.json(users)

        elif response.status_code == 403:
            st.error("Forbidden: your role cannot access this resource.")

        else:
            st.error(
                f"Admin API error ({response.status_code}): "
                f"{error_message(response)}"
            )

    except requests.exceptions.ConnectionError:
        st.error("Cannot connect to FastAPI backend.")

    except requests.exceptions.RequestException as e:
        st.error(f"Admin request error: {e}")


# =========================================================
# APPLICATION ROUTER
# =========================================================

if not st.session_state.logged_in:

    login_page()

else:

    top_navigation()

    current_page = st.session_state.page

    if current_page == "Dashboard":
        dashboard_page()

    elif current_page == "Research Studio":
        research_page()

    elif current_page == "History":
        history_page()

    elif current_page == "Admin":
        admin_page()

    else:
        st.session_state.page = "Dashboard"
        st.rerun()
