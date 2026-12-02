import json
import subprocess
from pathlib import Path
import pytest
from app.engine.hasher import normalize_text_for_hashing, compute_sha256_fingerprint

FIXTURE_PATH = Path(__file__).parent / "hash_vectors.json"
REPO_ROOT = Path(__file__).resolve().parent.parent.parent
TS_HASHER_PATH = REPO_ROOT / "frontend" / "src" / "utils" / "hasher.ts"

with open(FIXTURE_PATH, encoding="utf-8") as f:
    TEST_VECTORS = json.load(f)

def run_typescript_hasher(input_text: str) -> dict:
    """
    Executes the TypeScript hasher implementation directly via Node.js
    using built-in type stripping.
    """
    ts_uri = TS_HASHER_PATH.resolve().as_uri()
    ts_script = f"""
import {{ normalizeTextForHashing, computeSHA256Fingerprint }} from {json.dumps(ts_uri)};
const input = {json.dumps(input_text)};
(async () => {{
    const norm = normalizeTextForHashing(input);
    const hash = await computeSHA256Fingerprint(input);
    console.log(JSON.stringify({{ norm, hash }}));
}})();
"""
    result = subprocess.run(
        ["node", "--experimental-strip-types", "-e", ts_script],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    return json.loads(result.stdout.strip())

@pytest.mark.parametrize("vector", TEST_VECTORS, ids=[v["id"] for v in TEST_VECTORS])
def test_cross_language_hash_parity(vector):
    """
    Verify exact bit-for-bit parity between Python backend hasher and
    TypeScript frontend hasher across all test vectors (English, Devanagari Hindi,
    Hinglish, Unicode compatibility normalization, and mixed/empty whitespace).
    """
    raw_input = vector["input"]
    expected_norm = vector["expected_norm"]
    expected_hash = vector["expected_hash"]

    # 1. Compute in Python
    py_norm = normalize_text_for_hashing(raw_input)
    py_hash = compute_sha256_fingerprint(raw_input)

    # 2. Compute in TypeScript via Node
    ts_res = run_typescript_hasher(raw_input)
    ts_norm = ts_res["norm"]
    ts_hash = ts_res["hash"]

    # 3. Assert Python matches expected
    assert py_norm == expected_norm, f"Python normalization mismatch for {vector['id']}"
    assert py_hash == expected_hash, f"Python hash mismatch for {vector['id']}"

    # 4. Assert TypeScript matches expected
    assert ts_norm == expected_norm, f"TypeScript normalization mismatch for {vector['id']}"
    assert ts_hash == expected_hash, f"TypeScript hash mismatch for {vector['id']}"

    # 5. Assert strict cross-language identity
    assert py_norm == ts_norm, f"Cross-language normalization mismatch for {vector['id']}"
    assert py_hash == ts_hash, f"Cross-language hash mismatch for {vector['id']}"
