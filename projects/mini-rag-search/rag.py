"""Mini RAG-style document search using TF-IDF ranking, no external APIs."""
import argparse, json, math, re
from collections import Counter
def tokens(text): return re.findall(r"[a-z0-9]+", text.lower())
def search(docs, query, top=3):
    df = Counter()
    doc_tokens = [tokens(d) for d in docs]
    for t in doc_tokens: df.update(set(t))
    q = tokens(query); results = []
    for i, t in enumerate(doc_tokens):
        tf = Counter(t); score = 0.0
        for term in q:
            idf = math.log((len(docs) + 1) / (df[term] + 1)) + 1
            score += tf[term] * idf
        results.append({"doc": i, "score": round(score, 3), "preview": docs[i][:120]})
    return sorted(results, key=lambda x: -x["score"])[:top]
if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("query"); p.add_argument("files", nargs="+")
    a = p.parse_args(); docs = [open(f).read() for f in a.files]
    print(json.dumps(search(docs, a.query), indent=2))
