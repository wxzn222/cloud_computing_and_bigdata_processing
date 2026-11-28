from copy import deepcopy
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from coursekit.intelligence import load_index, search


index = load_index()
print(
    "positive_public=",
    [hit["doc_id"] for hit in search("缓存键", role="public", k=5, method="tfidf", index=index)],
)
print(
    "positive_internal=",
    [
        hit["doc_id"]
        for hit in search("内部维护窗口", role="internal", k=20, method="tfidf", index=index)
    ],
)
bad = deepcopy(index)
for chunk in bad["chunks"]:
    if chunk["doc_id"] == "maintenance":
        chunk["visibility"] = "partner"
print(
    "unknown_visibility_internal=",
    [
        hit["doc_id"]
        for hit in search("内部维护窗口", role="internal", k=20, method="tfidf", index=bad)
    ],
)
print(
    "unknown_visibility_public=",
    [
        hit["doc_id"]
        for hit in search("内部维护窗口", role="public", k=20, method="tfidf", index=bad)
    ],
)
