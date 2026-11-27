import hmac
import streamlit as st


def require_password() -> None:
    """Simple password gate. Call at the top of every page.
    If APP_PASSWORD is not set (local dev), the gate is skipped."""
    try:
        expected = st.secrets.get("APP_PASSWORD", None)
    except Exception:
        expected = None
    if not expected:
        return
    if st.session_state.get("authed"):
        return
    pw = st.text_input("Password", type="password")
    if pw:
        if hmac.compare_digest(pw, expected):
            st.session_state["authed"] = True
            st.rerun()
        else:
            st.error("Incorrect password.")
    st.stop()
