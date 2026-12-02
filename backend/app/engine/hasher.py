import hashlib
import unicodedata
import re

def normalize_text_for_hashing(text: str) -> str:
    r"""
    Standard canonicalization for SHA-256 threat fingerprinting:
    1. Handle empty / null inputs safely.
    2. Normalize Unicode using NFKC compatibility decomposition & composition.
    3. Lowercase text.
    4. Collapse all consecutive whitespace characters (\s+) into a single space.
    5. Strip leading and trailing whitespace.
    """
    if not text:
        return ""
    normalized = unicodedata.normalize("NFKC", text)
    lowercased = normalized.lower()
    collapsed = re.sub(r"\s+", " ", lowercased).strip()
    return collapsed

def compute_sha256_fingerprint(text: str) -> str:
    """
    Returns the hex-encoded SHA-256 digest of normalized text.
    Identical across Python backend and TypeScript frontend.
    """
    normalized = normalize_text_for_hashing(text)
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()
