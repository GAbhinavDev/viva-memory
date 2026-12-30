"""Fixed, author-labeled synthetic questions; not an independent QA benchmark."""
import json
from backend.retrieval import answer
from backend.store import Store
from backend.handbook import SOURCES
from backend.rubric import coverage

CASES = [
    ("How does lease expiry allow acquire?", "lease"),
    ("How does lease TTL bound reservation?", "lease"),
    ("Why compare token on release?", "release"),
    ("How does late cancellation check owner?", "release"),
    ("Why use a fencing counter for stale writes?", "fence"),
    ("How does downstream reject stale fence?", "fence"),
    ("How does journal checksum identify corruption?", "journal"),
    ("What happens to truncated journal tail after restart?", "journal"),
    ("How many bytes in a page?", "page"),
    ("What does page checksum protect?", "page"),
    ("How does index traverse range tree?", "tree"),
    ("Why scan linked leaves for range?", "tree"),
    ("What does WAL replay after committed transaction?", "wal"),
    ("Why use a write ahead log?", "wal"),
    ("How does BM25 rank term frequency?", "rank"),
    ("What does phrase bonus change in ranking?", "rank"),
    ("What time is support open?", None),
    ("What is the lease TTL in seconds?", None),
    ("When is the exam date?", None),
    ("How much is the tuition fee?", None),
]

def evaluate():
    store = Store(":memory:")
    try:
        store.save("A", "a-style", "style", "concise", approved=True)
        store.save("B", "b-style", "style", "detailed", approved=True)
        rows = []
        for question, expected in CASES:
            rows.append({"question":question, "expected":expected,
                         "retrieval":answer(question,store,"A"),
                         "memory":answer(question,store,"A","memory"),
                         "controlB":answer(question,store,"B","memory")})
        store.delete("A", "a-style")
        for row in rows:
            row["afterDeletion"] = answer(row["question"],store,"A","memory")
        metrics = {}
        for mode in ("retrieval","memory","afterDeletion"):
            metrics[mode] = {
                "source_hits":sum(r[mode]["source"] == r["expected"] for r in rows if r["expected"] is not None),
                "answerable":sum(r["expected"] is not None for r in rows),
                "abstentions":sum(r[mode]["abstained"] for r in rows if r["expected"] is None),
                "unanswerable":sum(r["expected"] is None for r in rows),
                "memory_uses":sum(r[mode]["memory"] is not None for r in rows)}
        metrics["evidence_fragment_coverage"] = {m: coverage(rows, m) for m in ("retrieval", "memory", "controlB", "afterDeletion")}
        byid = {s["id"]: s for s in SOURCES}
        returned = [r for r in rows if not r["retrieval"]["abstained"]]
        metrics["preference_form"] = {
            "returned": len(returned),
            "A_short": sum(r["memory"]["memory"] == "a-style" and r["memory"]["excerpt"] == byid[r["memory"]["source"]]["short"] for r in returned),
            "B_full": sum(r["controlB"]["memory"] == "b-style" and r["controlB"]["excerpt"] == byid[r["controlB"]["source"]]["short"] + " " + byid[r["controlB"]["source"]]["detail"] for r in returned),
        }
        metrics["deleted_references"] = sum(r["afterDeletion"]["memory"] is not None for r in rows)
        metrics["cross_account_references"] = sum(r["memory"]["memory"] == "b-style" or r["controlB"]["memory"] == "a-style" for r in rows)
        return {"metrics":metrics, "rows":rows}
    finally:
        store.close()

if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
