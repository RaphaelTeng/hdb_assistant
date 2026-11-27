import plotly.express as px
import streamlit as st
from utils.auth import require_password
from utils.data import load_resale
from utils.llm import chat

st.set_page_config(page_title="Price Explorer", page_icon="📈", layout="wide")
require_password()
st.title("📈 Resale Price Explorer")
st.caption("Source: HDB resale transactions via data.gov.sg")

try:
    df = load_resale()
except Exception as e:
    st.error(f"Could not load data from data.gov.sg: {e}")
    st.stop()

c1, c2, c3 = st.columns(3)
town = c1.multiselect("Town", sorted(df["town"].unique()), default=["TAMPINES"])
ftype = c2.multiselect("Flat type", sorted(df["flat_type"].unique()), default=["4 ROOM"])
yrs = c3.slider("Year range", int(df["month"].dt.year.min()), int(df["month"].dt.year.max()),
                (2022, int(df["month"].dt.year.max())))

f = df[df["town"].isin(town) & df["flat_type"].isin(ftype) &
       df["month"].dt.year.between(*yrs)]
if f.empty:
    st.warning("No transactions match these filters.")
    st.stop()

trend = f.groupby(["month", "town"], as_index=False)["resale_price"].median()
st.plotly_chart(px.line(trend, x="month", y="resale_price", color="town",
                        title="Median resale price over time"), use_container_width=True)

summary = f.groupby("town").agg(transactions=("resale_price", "size"),
                                median_price=("resale_price", "median"),
                                median_psm=("price_psm", "median")).round(0).reset_index()
st.dataframe(summary, hide_index=True)

if st.button("Summarise what I'm seeing"):
    st.write(chat([
        {"role": "system", "content": "Summarise the table for a home buyer in under 120 words. "
         "Use only the figures provided; do not predict future prices."},
        {"role": "user", "content": summary.to_string()}]))
