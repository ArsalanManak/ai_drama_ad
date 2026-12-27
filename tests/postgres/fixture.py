"""Optional end-to-end retrieval check using public guides only."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from drama import retrieval

with TemporaryDirectory() as folder:
    docs = list(retrieval.documents(Path(folder) / "empty", "test", "demo"))
engine = retrieval.encoder()
retrieval.embed(docs, engine)
query = "the character suddenly looks much older"
vector = next(iter(engine.query_embed(query))).tolist()
hits = retrieval.local_search(docs, query, vector)
print([row["id"] for row in hits])
assert any(row["id"] == "repair/identity" for row in hits)
with open(sys.argv[1], "x", encoding="utf-8") as output:
    json.dump([docs, vector, query], output)
