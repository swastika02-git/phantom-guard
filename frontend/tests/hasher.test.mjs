import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { normalizeTextForHashing, computeSHA256Fingerprint } from '../src/utils/hasher.ts';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// Path to shared hash vectors
const fixturePath = path.resolve(__dirname, '../../backend/tests/hash_vectors.json');
const vectors = JSON.parse(fs.readFileSync(fixturePath, 'utf-8'));

test('Cross-Language SHA-256 Hashing Parity Test Suite', async (t) => {
  for (const vector of vectors) {
    await t.test(`Vector: ${vector.id} (${vector.description})`, async () => {
      const normalized = normalizeTextForHashing(vector.input);
      assert.strictEqual(
        normalized,
        vector.expected_norm,
        `Normalization failed for vector ${vector.id}`
      );

      const digest = await computeSHA256Fingerprint(vector.input);
      assert.strictEqual(
        digest,
        vector.expected_hash,
        `SHA-256 digest failed for vector ${vector.id}`
      );
    });
  }
});
