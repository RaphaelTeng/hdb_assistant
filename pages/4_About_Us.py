import streamlit as st
from utils.auth import require_password
from utils.grants import load_rules

st.set_page_config(page_title="About Us", page_icon="ℹ️", layout="wide")
require_password()
rules = load_rules()

st.title("ℹ️ About Us")

st.header("Project scope")
st.write(
    "The HDB Resale Buying Assistant helps first-time and prospective buyers in Singapore understand "
    "the **resale HDB flat** purchase journey. It covers three things: estimating CPF housing grants and "
    "a rough funding budget, exploring real resale transaction prices, and answering questions about the "
    "buying process using official sources."
)
st.markdown(
    "**Out of scope:** BTO and Executive Condominium purchases, selling a flat, legal or financial advice, "
    "and any personal eligibility decision. The app never asks for personal identifiers (such as NRIC) "
    "and only uses broad, non-personal inputs such as income bands and flat type."
)

st.header("Objectives")
st.markdown("""
- Make HDB grant rules and the funding of a purchase easier to understand through a simple, personalised estimate.
- Let buyers see what flats have actually sold for in the towns and flat types they care about.
- Give plain-English, source-backed answers about the resale process, with links to the official pages.
- Keep calculations transparent and reproducible: numbers come from published rules, not from the AI model.
""")

st.header("Features")
c1, c2, c3 = st.columns(3)
with c1:
    st.subheader("Grant & Budget Planner")
    st.markdown("""
- Inputs: household type, first-timer status, income band, flat type, proximity to family, target price, CPF savings, loan type
- Output: estimated grants, loan, downpayment and cash needed
- Table, pie chart and a plain-English explanation
""")
with c2:
    st.subheader("Price Explorer")
    st.markdown("""
- Filter by town, flat type and year range
- Median price trend chart
- Summary table (transactions, median price, median price per sqm)
- Optional AI-written summary
""")
with c3:
    st.subheader("Process Assistant")
    st.markdown("""
- Chat interface for questions on the resale process
- Answers based only on retrieved official text
- Source links shown with every answer
- Blocks personal identifiers
""")

st.header("Data sources")
last = rules["meta"].get("last_verified") or "not yet verified"
st.markdown(f"""
| Source | Used for | Notes |
|---|---|---|
| [HDB](https://www.hdb.gov.sg) | Resale process, eligibility and grant rules | Grant figures last checked by the author on **{last}** |
| [MyNiceHome](https://www.mynicehome.gov.sg/get-started/hdb-grants-guide) | Grants guide | Cross-checked against HDB pages |
| [data.gov.sg](https://data.gov.sg) | HDB resale flat transactions | Loaded through the data.gov.sg API and refreshed daily |
| MND press releases | Policy announcements | Used to confirm recent changes |
""")

st.header("Limitations and disclaimer")
st.markdown("""
- Housing policies and grant amounts change. The figures here were accurate as of the verification date above.
- Income is entered as a **band**, and the upper end of the band is used for checks. Results are therefore conservative estimates, not entitlements.
- Resale prices are historical transactions and are **not** a prediction of future prices or a valuation of any flat.
- The AI assistant can make mistakes. It is instructed to answer only from the retrieved official text.
""")
st.info("This app gives general information only. Your HDB Flat Eligibility (HFE) letter is the authoritative "
        "source for your eligibility and grant amounts.")
