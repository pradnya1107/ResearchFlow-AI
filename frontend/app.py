
import streamlit as st
import requests
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

API = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="ResearchFlow AI",
    page_icon="🔬",
    layout="wide"
)

st.title("🔬 ResearchFlow AI")
st.caption("Multi-Agent Research & Analysis Platform")

if "user" not in st.session_state:
    st.session_state.user = None

if "role" not in st.session_state:
    st.session_state.role = None


def headers():
    return {
        "X-Role": st.session_state.role,
        "X-Username": st.session_state.user
    }


if not st.session_state.user:

    st.subheader("Login to ResearchFlow AI")

    with st.form("login_form"):
        username = st.selectbox(
            "Select demo user",
            ["admin", "analyst", "viewer"]
        )

        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login")

    if submitted:
        try:
            response = requests.post(
                f"{API}/login",
                json={"username": username, "password": password},
                timeout=10
            )

            if response.status_code == 200:
                user_data = response.json()
                st.session_state.user = user_data["username"]
                st.session_state.role = user_data["role"]
                st.rerun()
            else:
                st.error(response.text)

        except requests.RequestException:
            st.error("Backend is not running. Start FastAPI first.")

    st.info(
        "Admin: admin123 | Analyst: analyst123 | Viewer: viewer123"
    )

else:

    user = st.session_state.user
    role = st.session_state.role

    col1, col2, col3 = st.columns(3)
    col1.metric("Logged in user", user)
    col2.metric("Current role", role.upper())
    col3.metric("Platform", "Online")

    if st.button("Logout"):
        st.session_state.user = None
        st.session_state.role = None
        st.rerun()

    st.divider()

    st.subheader("🔍 Research Workspace")

    topic = st.text_input(
        "Enter your research topic",
        placeholder="Benefits and risks of Generative AI in Education"
    )

    if st.button("Start AI Research", type="primary"):
        if topic.strip():
            with st.spinner("Agents are working..."):
                try:
                    response = requests.post(
                        f"{API}/research",
                        json={"topic": topic},
                        headers=headers(),
                        timeout=180
                    )

                    if response.status_code == 200:
                        data = response.json()
                        st.session_state.last_result = data
                        st.success("Research completed!")

                    else:
                        st.error(response.text)

                except requests.RequestException as e:
                    st.error(f"Request failed: {e}")
        else:
            st.warning("Please enter a topic.")

    if "last_result" in st.session_state:
        data = st.session_state.last_result

        st.subheader("Agent Execution Trace")

        for i, step in enumerate(data["steps"], 1):
            st.success(f"{i}. {step}")

        with st.expander("Research Plan"):
            for item in data["plan"]:
                st.write("•", item)

        with st.expander("Research Sources"):
            for source in data["sources"]:
                st.write(source)

        with st.expander("Analysis"):
            st.write(data["analysis"])

        st.subheader("📄 Final Research Report")
        st.markdown(data["report"])

    st.divider()

    st.subheader("💾 Persistent Research Memory")

    try:
        response = requests.get(
            f"{API}/history",
            headers=headers(),
            timeout=10
        )

        if response.status_code == 200:
            records = response.json()["history"]

            if records:
                for record in records:
                    with st.expander(f"{record[1]} | {record[3]}"):
                        st.markdown(record[2])
            else:
                st.info("No previous research sessions.")

    except requests.RequestException:
        st.warning("Could not load memory.")

    if role == "admin":
        st.divider()
        st.subheader("🔐 Admin Dashboard")

        if st.button("Load User Management"):
            try:
                response = requests.get(
                    f"{API}/admin/users",
                    headers=headers(),
                    timeout=10
                )

                if response.status_code == 200:
                    st.json(response.json())
                else:
                    st.error(response.text)

            except requests.RequestException as e:
                st.error(str(e))

    else:
        st.info("Admin dashboard is restricted to Admin users.")

    st.divider()
    st.caption("ResearchFlow AI | LangGraph + Gemini + FastAPI")
