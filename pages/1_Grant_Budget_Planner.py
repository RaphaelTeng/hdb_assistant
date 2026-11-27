import pandas as pd
import plotly.express as px
import streamlit as st
from utils.auth import require_password
from utils.grants import INCOME_BANDS, compute_budget, compute_grants, load_rules
from utils.llm import DISCLAIMER, chat

st.set_page_config(page_title="Grant & Budget Planner", page_icon="🧮", layout="wide")
require_password()
st.title("🧮 Grant & Budget Planner")

rules = load_rules()
if not rules["meta"]["verified"]:
    st.warning("Grant figures in this build are NOT yet verified against HDB's pages, and the EHG "
               "tiers are illustrative. Treat results as a demo until data/grant_rules.json is verified.")

with st.form("inputs"):
    c1, c2 = st.columns(2)
    with c1:
        household = st.radio("Household type", ["family", "single"],
                             format_func=lambda x: "Couple / family" if x == "family" else "Single")
        first_timer = st.checkbox("First-timer (no prior housing subsidy)", value=True)
        band = st.selectbox("Average monthly household income band", [b[0] for b in INCOME_BANDS], index=2)
        flat_size = st.selectbox("Flat type", ["2-4 room", "5-room or larger"])
    with c2:
        proximity = st.selectbox("Buying near parents/child?", ["none", "within_4km", "living_with"],
                                 format_func=lambda x: {"none": "No", "within_4km": "Within 4km",
                                                        "living_with": "Living with them"}[x])
        price = st.number_input("Target flat price ($)", 200_000, 2_000_000, 600_000, step=10_000)
        cpf = st.number_input("CPF Ordinary Account savings you can use ($)", 0, 1_000_000, 100_000, step=5_000)
        loan_type = st.selectbox("Loan type", list(rules["loans"].keys()))
    go = st.form_submit_button("Calculate")

if go:
    income_upper = next(b[2] for b in INCOME_BANDS if b[0] == band)
    g = compute_grants(household=household, first_timer=first_timer, income_upper=income_upper,
                       flat_size=flat_size, proximity=proximity, r=rules)
    b = compute_budget(price=price, grants_total=g["total"], cpf_available=cpf, loan_type=loan_type, r=rules)

    st.subheader("Estimated grants")
    if g["items"]:
        st.dataframe(pd.DataFrame(g["items"], columns=["Grant", "Amount ($)"]), hide_index=True)
    for n in g["notes"]:
        st.info(n)
    st.metric("Total estimated grants", f"${g['total']:,}")

    st.subheader("Budget breakdown")
    m1, m2, m3 = st.columns(3)
    m1.metric("Loan (max LTV %d%%)" % round(b["ltv"] * 100), f"${b['loan']:,}")
    m2.metric("Downpayment", f"${b['downpayment']:,}")
    m3.metric("Cash needed after grants + CPF", f"${b['cash_needed']:,}")
    df = pd.DataFrame({"Source": ["Loan", "Grants", "CPF savings", "Cash"],
                       "Amount": [b["loan"], b["grants"], b["cpf"], b["cash_needed"]]})
    st.plotly_chart(px.pie(df, names="Source", values="Amount", hole=0.4,
                           title="How the purchase price is funded (approx.)"), use_container_width=True)

    st.subheader("Plain-English explanation")
    facts = {"inputs": {"household": household, "first_timer": first_timer, "income_band": band,
                        "flat_type": flat_size, "proximity": proximity, "price": price},
             "grants": g, "budget": b}
    with st.spinner("Explaining..."):
        st.write(chat([
            {"role": "system", "content": "You explain HDB grant/budget results to a first-time buyer in "
             "simple English. Use ONLY the numbers in the JSON given. Do not invent rules or amounts. "
             "If a grant is absent, explain using the notes only. Keep it under 150 words."},
            {"role": "user", "content": str(facts)}]))
    st.caption(DISCLAIMER)
