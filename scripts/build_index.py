"""Run once locally:  python scripts/build_index.py
Fetches pages in data/sources.json (+ any .txt in data/docs/), embeds them, saves data/index.*
For a .txt in data/docs/, put the source URL on the first line and the text after it."""
import json, sys
from pathlib import Path
import requests
from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.rag import build_index  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
docs = []
for url in json.loads((ROOT / "data" / "sources.json").read_text()):
    try:
        html = requests.get(url, timeout=30, headers={"User-Agent": "Mozilla/5.0"}).text
        soup = BeautifulSoup(html, "html.parser")
        for t in soup(["script", "style", "nav", "footer"]):
            t.decompose()
        docs.append({"source": url, "text": soup.get_text(" ")})
        print("fetched", url)
    except Exception as e:
        print("FAILED", url, e)
for f in (ROOT / "data" / "docs").glob("*.txt"):
    first, _, rest = f.read_text().partition("\n")
    docs.append({"source": first.strip(), "text": rest})
print("chunks:", build_index(docs))
