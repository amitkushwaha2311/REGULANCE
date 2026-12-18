"""Regulatory source corpus loader with trusted manifest SHA-256 verification."""

import hashlib
import json
from datetime import date
from pathlib import Path
from typing import Any

CORPUS_PATH = Path(__file__).parent / "sources_2026.json"
MANIFEST_PATH = Path(__file__).parent / "manifest.json"


def compute_sha256_bytes(data: bytes) -> str:
    """Return hex SHA-256 digest for canonical bytes."""
    return hashlib.sha256(data).hexdigest()


def compute_source_hash(source_dict: dict[str, Any]) -> str:
    """Compute deterministic SHA-256 hash for a regulatory source record."""
    canonical = json.dumps(
        {
            "source_id": source_dict["source_id"],
            "source_version_id": source_dict["source_version_id"],
            "title": source_dict["title"],
            "effective_date": source_dict["effective_date"],
            "provisions": source_dict.get("provisions", []),
        },
        sort_keys=True,
        ensure_ascii=False,
    ).encode("utf-8")
    return compute_sha256_bytes(canonical)


def verify_corpus_against_manifest(
    corpus_path: Path | None = None,
    manifest_path: Path | None = None,
) -> tuple[str, dict[str, Any] | None]:
    """Verify corpus file and individual sources against the trusted version-controlled manifest.

    Returns (status, parsed_corpus_or_None) where status is one of:
    CORPUS_OK | CORPUS_MISSING | CORPUS_HASH_MISMATCH | CORPUS_MANIFEST_INVALID.
    Never overwrites the manifest automatically.
    """
    c_path = corpus_path or CORPUS_PATH
    m_path = manifest_path or MANIFEST_PATH

    if not c_path.exists():
        return "CORPUS_MISSING", None

    if not m_path.exists():
        return "CORPUS_MANIFEST_INVALID", None

    try:
        manifest = json.loads(m_path.read_text(encoding="utf-8"))
        expected_file_sha = manifest["file_sha256"]
        expected_sources = manifest["source_hashes"]
        if not isinstance(expected_file_sha, str) or not isinstance(expected_sources, dict):
            return "CORPUS_MANIFEST_INVALID", None
    except Exception:
        return "CORPUS_MANIFEST_INVALID", None

    raw_bytes = c_path.read_bytes()
    actual_file_sha = compute_sha256_bytes(raw_bytes)
    if actual_file_sha != expected_file_sha:
        return "CORPUS_HASH_MISMATCH", None

    try:
        data = json.loads(raw_bytes.decode("utf-8"))
        actual_ids = {s["source_id"] for s in data["sources"]}
        if actual_ids != set(expected_sources.keys()):
            return "CORPUS_HASH_MISMATCH", None
        for src in data["sources"]:
            h = compute_source_hash(src)
            if h != expected_sources.get(src["source_id"]):
                return "CORPUS_HASH_MISMATCH", None
            src["sha256_hash"] = h
        return "CORPUS_OK", data
    except Exception:
        return "CORPUS_HASH_MISMATCH", None


def load_corpus(path: Path | None = None) -> dict[str, Any]:
    """Load the regulatory corpus JSON; verifies against manifest when using default CORPUS_PATH."""
    if path is None:
        status, data = verify_corpus_against_manifest()
        if status != "CORPUS_OK" or data is None:
            raise RuntimeError(f"Corpus verification failed: {status}")
        return data
    data = json.loads(path.read_text(encoding="utf-8"))
    for src in data["sources"]:
        src["sha256_hash"] = compute_source_hash(src)
    return data


def filter_sources_by_date(
    sources: list[dict[str, Any]],
    eval_date: date,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    """Partition sources into (active, future, superseded) as of eval_date."""
    active, future, superseded = [], [], []
    for src in sources:
        eff = date.fromisoformat(src["effective_date"])
        status = src["superseded_status"]
        if status == "SUPERSEDED":
            superseded.append(src)
        elif status == "FUTURE" or eff > eval_date:
            future.append(src)
        else:
            active.append(src)
    return active, future, superseded
