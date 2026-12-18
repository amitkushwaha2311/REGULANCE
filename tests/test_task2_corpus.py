"""Task 2 tests: versioned regulatory corpus, SHA-256 hashes, and effective-date isolation."""

from datetime import date

from backend.app.corpus.loader import compute_source_hash, filter_sources_by_date, load_corpus


def test_corpus_loads_and_hashes_deterministically() -> None:
    corpus = load_corpus()
    assert corpus["rule_version"]["rule_version_id"] == "rv_2026_12_17"
    assert len(corpus["sources"]) >= 9
    assert len(corpus["required_documents"]) == 14
    for src in corpus["sources"]:
        assert len(src["sha256_hash"]) == 64
        assert src["sha256_hash"] == compute_source_hash(src)


def test_effective_date_isolates_2027_and_retires_12l() -> None:
    corpus = load_corpus()
    active, future, superseded = filter_sources_by_date(corpus["sources"], date(2026, 12, 17))
    active_ids = {s["source_id"] for s in active}
    future_ids = {s["source_id"] for s in future}
    superseded_ids = {s["source_id"] for s in superseded}

    assert "SRC-02" in active_ids
    assert "SRC-06" in future_ids
    assert "SRC-06" not in active_ids
    assert "SRC-01-LEGACY-12L" in superseded_ids
    assert "SRC-01-LEGACY-12L" not in active_ids
