"""Mini RAG-style hybrid document search (BM25 + TF-IDF Cosine + RRF) and IR evaluation."""

from __future__ import annotations

import argparse
import json
import math
import os
import re
from collections import Counter
from typing import Iterable, Sequence

_TOKEN_RE = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> list[str]:
    """Tokenize text into lowercase alphanumeric terms."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    return _TOKEN_RE.findall(text.lower())


tokens = tokenize


def chunk_text(text: str, chunk_size: int = 200, overlap: int = 40) -> list[str]:
    """Split text into overlapping word-based chunks."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    if isinstance(chunk_size, bool) or not isinstance(chunk_size, int) or chunk_size < 1:
        raise ValueError("chunk_size must be an integer >= 1")
    if isinstance(overlap, bool) or not isinstance(overlap, int) or overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be an integer with 0 <= overlap < chunk_size")

    words = text.split()
    if not words:
        return []

    step = chunk_size - overlap
    chunks: list[str] = []
    for start in range(0, len(words), step):
        window = words[start : start + chunk_size]
        chunks.append(" ".join(window))
        if start + chunk_size >= len(words):
            break
    return chunks


def _validate_docs_and_query(docs: Sequence[str], query: str) -> tuple[list[list[str]], list[str]]:
    if not isinstance(query, str):
        raise TypeError("query must be a string")
    doc_tokens = [tokenize(d) for d in docs]
    q_tokens = tokenize(query)
    return doc_tokens, q_tokens


def bm25_scores(
    docs: Sequence[str],
    query: str,
    k1: float = 1.5,
    b: float = 0.75,
) -> list[float]:
    """Compute Okapi BM25 relevance scores for each document against query."""
    if k1 < 0:
        raise ValueError("k1 must be >= 0")
    if not (0.0 <= b <= 1.0):
        raise ValueError("b must be between 0.0 and 1.0")

    doc_tokens, q_tokens = _validate_docs_and_query(docs, query)
    n_docs = len(doc_tokens)
    if n_docs == 0:
        return []
    if not q_tokens:
        return [0.0] * n_docs

    avgdl = sum(len(t) for t in doc_tokens) / n_docs
    if avgdl == 0:
        return [0.0] * n_docs

    df: Counter[str] = Counter()
    for t in doc_tokens:
        df.update(set(t))

    scores: list[float] = []
    for t in doc_tokens:
        dl = len(t)
        tf = Counter(t)
        score = 0.0
        for term in q_tokens:
            freq = tf[term]
            if freq == 0:
                continue
            doc_freq = df[term]
            idf = math.log((n_docs - doc_freq + 0.5) / (doc_freq + 0.5) + 1.0)
            denom = freq + k1 * (1.0 - b + b * (dl / avgdl))
            score += idf * (freq * (k1 + 1.0)) / denom
        scores.append(score)
    return scores


def tfidf_cosine_scores(docs: Sequence[str], query: str) -> list[float]:
    """Compute TF-IDF cosine similarity scores in [0.0, 1.0] for each document."""
    doc_tokens, q_tokens = _validate_docs_and_query(docs, query)
    n_docs = len(doc_tokens)
    if n_docs == 0:
        return []
    if not q_tokens:
        return [0.0] * n_docs

    df: Counter[str] = Counter()
    for t in doc_tokens:
        df.update(set(t))

    def _idf(term: str) -> float:
        return math.log((n_docs + 1.0) / (df[term] + 1.0)) + 1.0

    q_tf = Counter(q_tokens)
    q_weights = {term: freq * _idf(term) for term, freq in q_tf.items()}
    q_norm = math.sqrt(sum(w * w for w in q_weights.values()))
    if q_norm == 0.0:
        return [0.0] * n_docs

    scores: list[float] = []
    for t in doc_tokens:
        if not t:
            scores.append(0.0)
            continue
        d_tf = Counter(t)
        d_norm = math.sqrt(sum((freq * _idf(term)) ** 2 for term, freq in d_tf.items()))
        if d_norm == 0.0:
            scores.append(0.0)
            continue
        dot = sum((d_tf[term] * _idf(term)) * qw for term, qw in q_weights.items() if term in d_tf)
        scores.append(dot / (d_norm * q_norm))
    return scores


def reciprocal_rank_fusion(
    ranked_lists: Sequence[Sequence[int]],
    k: int = 60,
) -> list[tuple[int, float]]:
    """Fuse multiple ranked document-ID lists using Reciprocal Rank Fusion."""
    if isinstance(k, bool) or not isinstance(k, int) or k < 1:
        raise ValueError("k must be an integer >= 1")

    fused: Counter[int] = Counter()
    for ranked in ranked_lists:
        seen: set[int] = set()
        rank = 0
        for doc_id in ranked:
            if doc_id in seen:
                continue
            seen.add(doc_id)
            rank += 1
            fused[doc_id] += 1.0 / (k + rank)

    return sorted(fused.items(), key=lambda item: (-item[1], item[0]))


def _ranked_positive_ids(scores: Sequence[float]) -> list[int]:
    positive = [(i, s) for i, s in enumerate(scores) if s > 0.0]
    positive.sort(key=lambda item: (-item[1], item[0]))
    return [i for i, _ in positive]


def search(
    docs: Sequence[str],
    query: str,
    top: int = 3,
    mode: str = "hybrid",
    rrf_k: int = 60,
) -> list[dict]:
    """Rank documents for query using 'bm25', 'tfidf', or 'hybrid' (RRF) mode."""
    if isinstance(top, bool) or not isinstance(top, int) or top < 0:
        raise ValueError("top must be an integer >= 0")
    if mode not in {"bm25", "tfidf", "hybrid"}:
        raise ValueError("mode must be one of 'bm25', 'tfidf', 'hybrid'")
    if not docs or top == 0:
        return []

    if mode == "bm25":
        raw_scores = bm25_scores(docs, query)
        score_map = {i: s for i, s in enumerate(raw_scores)}
    elif mode == "tfidf":
        raw_scores = tfidf_cosine_scores(docs, query)
        score_map = {i: s for i, s in enumerate(raw_scores)}
    else:
        bm25 = bm25_scores(docs, query)
        tfidf = tfidf_cosine_scores(docs, query)
        fused = reciprocal_rank_fusion(
            [_ranked_positive_ids(bm25), _ranked_positive_ids(tfidf)],
            k=rrf_k,
        )
        score_map = {i: 0.0 for i in range(len(docs))}
        for doc_id, rrf_score in fused:
            score_map[doc_id] = rrf_score

    results = [
        {"doc": i, "score": round(score_map[i], 6), "preview": docs[i][:120]}
        for i in range(len(docs))
    ]
    results.sort(key=lambda item: (-item["score"], item["doc"]))
    return results[:top]


def evaluate_retrieval(
    ranked_ids: Sequence[int],
    relevant_ids: Iterable[int],
    k: int = 5,
) -> dict[str, float | int]:
    """Compute MRR@k, Recall@k, and NDCG@k for a ranked list of document IDs."""
    if isinstance(k, bool) or not isinstance(k, int) or k < 1:
        raise ValueError("k must be an integer >= 1")

    rel_set = set(relevant_ids)
    top_k = list(ranked_ids)[:k]

    mrr = 0.0
    seen: set[int] = set()
    dcg = 0.0
    for idx, doc_id in enumerate(top_k):
        if doc_id in seen:
            continue
        seen.add(doc_id)
        if doc_id in rel_set:
            if mrr == 0.0:
                mrr = 1.0 / (idx + 1)
            dcg += 1.0 / math.log2(idx + 2)

    hits = len(seen & rel_set)
    recall = (hits / len(rel_set)) if rel_set else 0.0
    ideal_count = min(len(rel_set), k)
    idcg = sum(1.0 / math.log2(i + 2) for i in range(ideal_count))
    ndcg = (dcg / idcg) if idcg > 0.0 else 0.0

    return {
        "k": k,
        "mrr_at_k": round(mrr, 4),
        "recall_at_k": round(recall, 4),
        "ndcg_at_k": round(ndcg, 4),
    }


def _parse_relevant_spec(spec: str) -> list[int]:
    if os.path.isfile(spec):
        with open(spec, encoding="utf-8") as fh:
            payload = json.load(fh)
        if isinstance(payload, dict) and "relevant" in payload:
            return [int(x) for x in payload["relevant"]]
        if isinstance(payload, list):
            return [int(x) for x in payload]
        raise ValueError("Evaluation JSON must be a list of IDs or {'relevant': [...]}")
    return [int(part.strip()) for part in spec.split(",") if part.strip()]


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Hybrid BM25 + TF-IDF RAG search")
    parser.add_argument("query", help="Search query")
    parser.add_argument("files", nargs="+", help="Document file paths")
    parser.add_argument("--top", type=int, default=3, help="Number of results to return")
    parser.add_argument("--mode", choices=["hybrid", "bm25", "tfidf"], default="hybrid")
    parser.add_argument("--rrf-k", type=int, default=60, help="RRF constant k")
    parser.add_argument(
        "--eval",
        dest="eval_spec",
        default=None,
        help="Comma-separated relevant doc indices or JSON file for MRR/Recall/NDCG",
    )
    args = parser.parse_args(argv)

    docs: list[str] = []
    for path in args.files:
        with open(path, encoding="utf-8") as fh:
            docs.append(fh.read())

    results = search(docs, args.query, top=args.top, mode=args.mode, rrf_k=args.rrf_k)
    if args.eval_spec is not None:
        relevant_ids = _parse_relevant_spec(args.eval_spec)
        ranked_ids = [item["doc"] for item in search(docs, args.query, top=len(docs), mode=args.mode, rrf_k=args.rrf_k)]
        output = {
            "mode": args.mode,
            "results": results,
            "metrics": evaluate_retrieval(ranked_ids, relevant_ids, k=args.top),
        }
        print(json.dumps(output, indent=2))
    else:
        print(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
