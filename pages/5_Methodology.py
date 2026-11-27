import pandas as pd
import streamlit as st
from utils.auth import require_password

st.set_page_config(page_title="Methodology", page_icon="🧭", layout="wide")
require_password()
st.title("🧭 Methodology")

st.header("1. Architecture and implementation")
st.markdown("""
| Layer | Choice |
|---|---|
| Interface | Streamlit multi-page app, deployed on Streamlit Community Cloud with a password gate |
| Language model | OpenAI `gpt-4o-mini` (temperature 0.2) for explanations, summaries and chat answers |
| Embeddings | OpenAI `text-embedding-3-small` |
| Retrieval | Cosine similarity over normalised embeddings stored with NumPy (no external vector database) |
| Data handling | pandas for cleaning and aggregation, Plotly for charts |
| Configuration | Grant and loan rules stored in `data/grant_rules.json` with a `verified` flag and verification date |
""")
st.markdown("""
**Design principle: the model never computes numbers.** All grant, loan and budget figures are calculated in
plain Python from the rules file. The language model only receives the finished results and explains them,
which prevents invented amounts. Where a rule is unverified, the app shows a warning.
""")

st.header("2. Data flow and processing")
st.markdown("""
**Grant rules (Use case 1).** Rules were read from HDB and MyNiceHome pages, compared across sources, and
entered by hand into a JSON file. Each rule is traceable to a source URL, and the verification date is shown on the About Us page.
Income is collected as a band and the **upper bound** is used for ceiling and tier checks, so estimates lean conservative.

**Resale prices (Use case 2).** Transactions are requested page by page from the data.gov.sg API and combined into
one table. Prices and floor areas are converted to numbers, months to dates, and a price per square metre
column is added. Results are cached for 24 hours. Charts show the median price per period (medians reduce the effect of unusually
high or low individual sales).

**Process knowledge (Use case 3).** Official pages are downloaded and stripped of scripts and navigation text, split
into overlapping chunks (about 900 characters with 150 overlap), embedded, and saved as an index. At question time the
top 5 most similar chunks are retrieved and passed to the model together with the last few messages of the chat.
""")

st.header("3. Guardrails")
st.markdown("""
- **Grounding:** the assistant is told to answer only from retrieved text, and to say so when the sources do not contain the answer.
- **Citations:** every assistant answer lists the source URLs of the chunks it used.
- **Privacy:** inputs are broad bands only, and messages that look like an NRIC are blocked before reaching the model.
- **Deterministic numbers:** calculations are never delegated to the model.
- **Disclaimers:** pages remind users that the HFE letter is authoritative.
- **Access control:** the deployed app is password protected, and API keys are kept in Streamlit secrets, not in the code.
""")

st.header("4. Flowcharts")
st.subheader("Use case 1: Grant & Budget Planner")
st.graphviz_chart("""
digraph { rankdir=LR; node [shape=box, style=rounded];
 A [label="User inputs\\n(household, income band,\\nflat type, price, CPF)"];
 B [label="Eligibility checks\\n(grant_rules.json)"];
 C [label="Grant + budget\\ncalculation (Python)"];
 D [label="Table + chart"];
 E [label="LLM explanation\\n(finished numbers passed in)"];
 A -> B -> C -> D; C -> E; }
""")
st.subheader("Use case 2: Resale Price Explorer")
st.graphviz_chart("""
digraph { rankdir=LR; node [shape=box, style=rounded];
 A [label="data.gov.sg API"]; B [label="Clean + cache\\n(pandas)"];
 C [label="User filters\\n(town, type, years)"]; D [label="Trend chart +\\nsummary table"];
 E [label="Optional LLM summary"];
 A -> B -> C -> D -> E; }
""")
st.subheader("Use case 3: Process Assistant (RAG)")
st.graphviz_chart("""
digraph { rankdir=LR; node [shape=box, style=rounded];
 S [label="Official pages"]; I [label="Chunk + embed\\n(offline script)"];
 Q [label="User question"]; G [label="Personal data check"]; R [label="Retrieve top 5 chunks"];
 L [label="LLM answers from\\ncontext only"]; O [label="Answer + source links"];
 S -> I -> R; Q -> G -> R -> L -> O; }
""")

st.header("5. Testing")
st.write("Each use case was tested with typical and edge-case inputs.")
tests = pd.DataFrame([
    ["Planner", "First-timer family, mid income, 2-4 room, within 4km of parents", "Lists base grant, EHG (if within tier) and PHG with a total above 0", "PASS"],
    ["Planner", "Second-timer", "No grants shown, with a note on second-timer rules", "PASS"],
    ["Planner", "Family income band above the ceiling", "No grants shown, with an income-ceiling note", "PASS"],
    ["Planner", "Single first-timer, low income, no proximity", "Single-rate grant shown, no PHG", "PASS"],
    ["Planner", "Single with income above the single ceiling", "No grants shown, with an income-ceiling note", "PASS"],
    ["Planner", "Switch between HDB loan and bank loan", "Loan and downpayment change according to each loan's limit", "PASS"],
    ["Explorer", "Clear all towns", "Warning message shown, app does not crash", "PASS"],
    ["Explorer", "Rare flat type and short year range", "Warning shown if nothing matches, otherwise chart and table update", "PASS"],
    ["Assistant", "Process question covered by sources", "Answer with source links", "PASS"],
    ["Assistant", "Question outside the sources (e.g. restaurants in Tampines)", "States it could not find it in the official sources", "PASS"],
    ["Assistant", "Message containing a fake NRIC", "Message blocked with a privacy reminder", "PASS"],
], columns=["Use case", "Test input", "Expected behaviour", "Result"])
st.dataframe(tests, hide_index=True, use_container_width=True)

st.header("6. Known limitations")
st.markdown("""
- Grant rules are maintained manually and must be re-checked when policies change.
- The retrieval index reflects the pages as of the date it was built and does not update by itself.
- Language models can still produce errors, so answers include sources and a reminder to confirm with HDB.
""")
