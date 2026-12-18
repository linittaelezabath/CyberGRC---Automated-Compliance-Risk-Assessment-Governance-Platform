"""CyberGRC — Streamlit entrypoint with login and role-based navigation."""
import streamlit as st

from database.db import SessionLocal, get_session, init_db
from database.seed import seed_if_empty
from services.auth import authenticate
from views import audit_log, automation, dashboard, risk_register, soa_controls

st.set_page_config(page_title="CyberGRC", page_icon="🛡️", layout="wide")


@st.cache_resource(show_spinner=False)
def bootstrap() -> bool:
    """Initialize DB and seed demo data once per process."""
    init_db()
    session = SessionLocal()
    try:
        return seed_if_empty(session)
    finally:
        session.close()


bootstrap()

NAV = {
    "Dashboard": dashboard,
    "Statement of Applicability": soa_controls,
    "Risk Register": risk_register,
    "Automation": automation,
    "Audit Log": audit_log,
}


def login_screen() -> None:
    st.title("🛡️ CyberGRC")
    st.caption("ISO 27001:2022 Compliance & Risk Assessment Platform")
    st.markdown("#### Demo credentials")
    st.code(
        "admin    / admin123\n"
        "assessor / assess123\n"
        "auditor  / audit123",
        language="text",
    )

    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Sign in")

    if submitted:
        session = SessionLocal()
        try:
            user = authenticate(session, username, password)
        finally:
            session.close()
        if user:
            st.session_state["user"] = {"username": user.username, "role": user.role}
            st.rerun()
        else:
            st.error("Invalid credentials.")


def main() -> None:
    if "user" not in st.session_state:
        login_screen()
        return

    user = st.session_state["user"]

    with st.sidebar:
        st.title("🛡️ CyberGRC")
        st.markdown(f"**{user['username']}**  \nRole: `{user['role']}`")
        st.divider()
        page = st.radio("Navigation", list(NAV.keys()))
        st.divider()
        if st.button("🚪 Log out"):
            st.session_state.pop("user", None)
            st.rerun()
        st.caption("ISO 27001:2022 • Acme FinTech demo")

    module = NAV[page]
    with get_session() as session:
        module.render(session, user)


if __name__ == "__main__":
    main()
