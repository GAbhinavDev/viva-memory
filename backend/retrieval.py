"""Small lexical, extractive baseline over the synthetic handbook."""
import re
from backend.handbook import SOURCES

STOP = set("a an the what why how does do is are can for on in after to of when another many use happens".split())

def tokens(text):
    return set(re.findall(r"\w+", text.casefold())) - STOP

def retrieve(question):
    if not isinstance(question, str) or not question.strip() or len(question) > 1000:
        raise ValueError("invalid question")
    query = tokens(question)
    candidates = []
    for source in SOURCES:
        matched = query & tokens(source["terms"])
        if len(matched) >= 2 and len(matched) / len(query) >= 0.6:
            candidates.append((len(matched) / len(query), len(matched), source["id"], source))
    if not candidates:
        return None
    return sorted(candidates, key=lambda x: (-x[0], -x[1], x[2]))[0][3]

def answer(question, store, account, mode="retrieval"):
    if mode not in ("retrieval", "memory"):
        raise ValueError("invalid mode")
    source = retrieve(question)
    if source is None:
        return {"abstained":True, "source":None, "excerpt":"I do not know from this handbook.", "memory":None}
    style = None
    if mode == "memory":
        style = next((m for m in store.records(account) if m["kind"] == "style" and m["value"] in ("concise","detailed")), None)
    excerpt = source["short"]
    if style is None or style["value"] == "detailed":
        excerpt += " " + source["detail"]
    return {"abstained":False, "source":source["id"], "excerpt":excerpt, "memory":style["id"] if style else None}
