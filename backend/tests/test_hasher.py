import json
from pathlib import Path
import pytest
from app.engine.hasher import normalize_text_for_hashing, compute_sha256_fingerprint

FIXTURE_PATH = Path(__file__).parent / "hash_vectors.json"

with open(FIXTURE_PATH, encoding="utf-8") as f:
    TEST_VECTORS = json.load(f)

@pytest.mark.parametrize("vector", TEST_VECTORS, ids=[v["id"] for v in TEST_VECTORS])
def test_sha256_canonicalization_and_fingerprint(vector):
    """Verify that Python implementation matches expected canonical form and SHA-256 digest."""
    norm = normalize_text_for_hashing(vector["input"])
    assert norm == vector["expected_norm"], f"Failed normalization for {vector['id']}"
    digest = compute_sha256_fingerprint(vector["input"])
    assert digest == vector["expected_hash"], f"Failed hash matching for {vector['id']}"
