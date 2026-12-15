"""Comprehensive tests for projects/mini-rag-search/rag.py."""

from __future__ import annotations

import importlib.util
import json
import os
import pytest

_RAG_PATH = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "projects", "mini-rag-search", "rag.py")
)
_SPEC = importlib.util.spec_from_file_location("mini_rag_search_rag", _RAG_PATH)
rag = importlib.util.module_from_spec(_SPEC)
assert _SPEC and _SPEC.loader
_SPEC.loader.exec_module(rag)


def test_tokenize_and_alias():
    assert rag.tokenize("Hello, Python 3.12 + AI!") == ["hello", "python", "3", "12", "ai"]
    assert rag.tokens is rag.tokenize


def test_chunk_text_overlap_and_validation():
    text = " ".join(f"w{i}" for i in range(10))
    chunks = rag.chunk_text(text, chunk_size=4, overlap=2)
    assert chunks == [
        "w0 w1 w2 w3",
        "w2 w3 w4 w5",
        "w4 w5 w6 w7",
        "w6 w7 w8 w9",
    ]
    assert rag.chunk_text("   ", chunk_size=4, overlap=1) == []
    with pytest.raises(ValueError):
        rag.chunk_text("hello world", chunk_size=4, overlap=4)


def test_bm25_and_tfidf_ranking():
    docs = [
        "python machine learning and neural networks",
        "italian pasta cooking recipes",
        "machine learning deployment with python",
    ]
    bm25 = rag.bm25_scores(docs, "machine learning")
    tfidf = rag.tfidf_cosine_scores(docs, "machine learning")
    assert len(bm25) == 3 and len(tfidf) == 3
    assert bm25[1] == 0.0 and tfidf[1] == 0.0
    assert bm25[0] > 0.0 and bm25[2] > 0.0
    assert 0.0 <= tfidf[0] <= 1.0


def test_reciprocal_rank_fusion():
    fused = rag.reciprocal_rank_fusion([[0, 1, 2], [2, 0, 1]], k=60)
    top_doc, top_score = fused[0]
    assert top_doc == 0
    assert pytest.approx(top_score, rel=1e-6) == (1.0 / 61 + 1.0 / 62)


def test_search_modes_and_backward_compat():
    docs = ["machine learning models", "cooking pasta"]
    for mode in ("hybrid", "bm25", "tfidf"):
        res = rag.search(docs, "machine learning", top=2, mode=mode)
        assert res[0]["doc"] == 0
        assert res[0]["score"] > res[1]["score"]
    with pytest.raises(ValueError):
        rag.search(docs, "machine", mode="dense")


def test_evaluate_retrieval_metrics():
    perfect = rag.evaluate_retrieval([0, 2, 1], [0, 2], k=3)
    assert perfect["mrr_at_k"] == 1.0
    assert perfect["recall_at_k"] == 1.0
    assert perfect["ndcg_at_k"] == 1.0

    partial = rag.evaluate_retrieval([5, 2, 9, 0], [0, 2], k=3)
    assert partial["mrr_at_k"] == 0.5
    assert partial["recall_at_k"] == 0.5
    assert 0.0 < partial["ndcg_at_k"] < 1.0


def test_cli_eval_json_output(tmp_path, capsys):
    f0 = tmp_path / "doc0.txt"
    f1 = tmp_path / "doc1.txt"
    f2 = tmp_path / "doc2.txt"
    f0.write_text("python rag retrieval pipeline", encoding="utf-8")
    f1.write_text("gardening tips for tomatoes", encoding="utf-8")
    f2.write_text("rag hybrid search evaluation", encoding="utf-8")

    rc = rag.main(["rag retrieval", str(f0), str(f1), str(f2), "--mode", "hybrid", "--top", "2", "--eval", "0,2"])
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["mode"] == "hybrid"
    assert len(payload["results"]) == 2
    assert payload["metrics"]["recall_at_k"] == 1.0
    assert payload["metrics"]["mrr_at_k"] == 1.0
