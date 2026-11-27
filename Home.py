import streamlit as st
from utils.auth import require_password
from utils.llm import DISCLAIMER

st.set_page_config(page_title="HDB Resale Buying Assistant", page_icon="🏠", layout="wide")
require_password()

st.title("🏠 HDB Resale Buying Assistant")
st.write("Plan your resale flat purchase in Singapore: estimate grants and budget, explore "
         "real transaction prices, and ask questions about the process.")

c1, c2, c3 = st.columns(3)
with c1:
    st.subheader("1. Grant & Budget Planner")
    st.write("Estimate the CPF housing grants you may get and the cash you may need.")
    st.page_link("pages/1_Grant_Budget_Planner.py", label="Open planner", icon="🧮")
with c2:
    st.subheader("2. Price Explorer")
    st.write("Browse recent resale prices by town, flat type and more.")
    st.page_link("pages/2_Price_Explorer.py", label="Open explorer", icon="📈")
with c3:
    st.subheader("3. Process Assistant")
    st.write("Ask questions; answers are grounded in official sources, with citations.")
    st.page_link("pages/3_Process_Assistant.py", label="Open assistant", icon="💬")

st.info(DISCLAIMER)
st.caption("Please do not enter personal identifiers (e.g. NRIC) anywhere in this app.")

with st.expander("⚠️ Disclaimer", expanded=True):
    st.markdown(
        "**IMPORTANT NOTICE:** This web application is a prototype developed for educational purposes only. "
        "The information provided here is NOT intended for real-world usage and should not be relied upon for "
        "making any decisions, especially those related to financial, legal, or healthcare matters.\n\n"
        "Furthermore, please be aware that the LLM may generate inaccurate or incorrect information. "
        "You assume full responsibility for how you use any generated output.\n\n"
        "Always consult with qualified professionals for accurate and personalised advice."
    )