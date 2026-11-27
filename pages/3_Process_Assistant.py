import streamlit as st
from utils.auth import require_password
from utils.llm import DISCLAIMER, chat, contains_personal_data
from utils.rag import index_ready, retrieve

st.set_page_config(page_title="Process Assistant", page_icon="💬", layout="wide")
require_password()
st.title("💬 Resale Process Assistant")
st.caption(DISCLAIMER)

if not index_ready():
    st.error("Knowledge index not built yet. Run `python scripts/build_index.py` locally "
             "and commit data/index.npz and data/index_meta.json.")
    st.stop()

SYSTEM = ("You help people understand the HDB resale flat buying process in Singapore. "
          "Answer ONLY from the CONTEXT. If the context does not contain the answer, say you could not "
          "find it in the official sources and suggest checking hdb.gov.sg or the HFE letter. "
          "Be concise. Mention which source URL(s) you relied on. Never ask for personal identifiers.")

if "msgs" not in st.session_state:
    st.session_state.msgs = []
for m in st.session_state.msgs:
    st.chat_message(m["role"]).write(m["content"])

if q := st.chat_input("e.g. What is the Option to Purchase?"):
    st.chat_message("user").write(q)
    st.session_state.msgs.append({"role": "user", "content": q})
    if contains_personal_data(q):
        a = "Please don't share NRIC or other personal identifiers. Rephrase without them."
    else:
        ctx = retrieve(q, k=5)
        ctx_text = "\n\n".join(f"[{c['source']}]\n{c['text']}" for c in ctx)
        history = st.session_state.msgs[-7:-1]
        a = chat([{"role": "system", "content": SYSTEM},
                  *history,
                  {"role": "user", "content": f"CONTEXT:\n{ctx_text}\n\nQUESTION: {q}"}])
        a += "\n\n**Sources:** " + ", ".join(sorted({c["source"] for c in ctx}))
    st.chat_message("assistant").write(a)
    st.session_state.msgs.append({"role": "assistant", "content": a})
