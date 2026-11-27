import os
import re
import streamlit as st
from openai import OpenAI

CHAT_MODEL = "gpt-4o-mini"
EMBED_MODEL = "text-embedding-3-small"

NRIC = re.compile(r"\b[STFGM]\d{7}[A-Z]\b", re.I)
DISCLAIMER = ("This tool gives general information only. Your HDB Flat Eligibility (HFE) letter "
              "is the authoritative source for your eligibility and grant amounts.")


def _key():
    try:
        k = st.secrets.get("OPENAI_API_KEY", None)
    except Exception:
        k = None
    return k or os.getenv("OPENAI_API_KEY")


def client() -> OpenAI:
    key = _key()
    if not key:
        st.error("OPENAI_API_KEY is not configured (see .streamlit/secrets.toml.example).")
        st.stop()
    return OpenAI(api_key=key)


def contains_personal_data(text: str) -> bool:
    return bool(NRIC.search(text))


def chat(messages: list[dict], temperature: float = 0.2) -> str:
    r = client().chat.completions.create(model=CHAT_MODEL, messages=messages, temperature=temperature)
    return r.choices[0].message.content


def embed(texts: list[str]):
    r = client().embeddings.create(model=EMBED_MODEL, input=texts)
    return [d.embedding for d in r.data]
