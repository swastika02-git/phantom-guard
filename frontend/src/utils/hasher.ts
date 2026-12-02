/**
 * Standard canonicalization for SHA-256 threat fingerprinting:
 * 1. Handle empty / null inputs safely.
 * 2. Normalize Unicode using NFKC compatibility decomposition & composition.
 * 3. Lowercase text.
 * 4. Collapse all consecutive whitespace characters (\s+) into a single space.
 * 5. Strip leading and trailing whitespace.
 *
 * Guaranteed exact parity with Python backend hasher (app.engine.hasher).
 */
export function normalizeTextForHashing(text: string): string {
  if (!text) return '';
  return text
    .normalize('NFKC')
    .toLowerCase()
    .replace(/\s+/g, ' ')
    .trim();
}

/**
 * Computes the SHA-256 fingerprint hex digest using Web Crypto API.
 */
export async function computeSHA256Fingerprint(text: string): Promise<string> {
  const normalized = normalizeTextForHashing(text);
  const msgUint8 = new TextEncoder().encode(normalized);
  const hashBuffer = await crypto.subtle.digest('SHA-256', msgUint8);
  const hashArray = Array.from(new Uint8Array(hashBuffer));
  return hashArray.map((b) => b.toString(16).padStart(2, '0')).join('');
}
