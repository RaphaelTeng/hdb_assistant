# HDB Resale Buying Assistant (Streamlit + OpenAI)

## Run locally
    pip install -r requirements.txt
    cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # add your OpenAI key + password
    python scripts/build_index.py                                # builds the RAG index (needs the key)
    streamlit run Home.py

## Before submitting
1. Verify every value in data/grant_rules.json against the HDB pages listed in its "sources";
   replace the illustrative EHG tiers; set "verified": true and "last_verified".
2. Confirm the data.gov.sg resource id in utils/data.py.
3. Fill the TODOs in pages/4_About_Us.py and pages/5_Methodology.py.
4. Deploy on Streamlit Community Cloud; add OPENAI_API_KEY and APP_PASSWORD under Secrets.
   Commit data/index.npz and data/index_meta.json (remove them from .gitignore) so the assistant works online.
