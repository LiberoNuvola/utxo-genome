# @utxo-genome/formal-spec-hash

CLI and library to compute **FormalSpecHash** for UTxO Genome packages (`genome-spec-v0`).

- Canonical JSON (sorted object keys, compact)
- **Blake2b-256** (32-byte digest, hex)
- Aligns with [`docs/02-formal-spec-hash.md`](../../docs/02-formal-spec-hash.md)

## Quick start (Python, zero deps)

```bash
python3 genome_hash.py examples/conservation-of-value.json
# 6ebbaefa8f67cd86f537ad78b0f2c47a4f942e057e00db6c2c092138336531d4

python3 genome_hash.py --verify examples/conservation-of-value.json 6ebbaefa8f67cd86f537ad78b0f2c47a4f942e057e00db6c2c092138336531d4
python3 genome_hash.py --canonical examples/conservation-of-value.json
```

## TypeScript / Node

```bash
cd tools/formal-spec-hash
npm install
npm run test          # stability selftest
npm run hash -- examples/conservation-of-value.json
npm run hash -- --verify examples/conservation-of-value.json <hex>
npm run hash -- --canonical examples/conservation-of-value.json
npm run hash -- examples/conservation-of-value.json --verbose
```

Library:

```ts
import { hashFormalSpecPackage, verifyFormalSpecHash } from "./src/index.js";

const result = hashFormalSpecPackage(pkg);
// result.formalSpecHash, result.canonical
```

## Sample hashes (v0 examples)

| Package | FormalSpecHash |
|---------|----------------|
| `examples/conservation-of-value.json` | `6ebbaefa8f67cd86f537ad78b0f2c47a4f942e057e00db6c2c092138336531d4` |
| `examples/timelock-multisig.json` | `0f07ba7da7b8260a446149c1e4482234b09f8e4c409a67c2fd08183290c53987` |
| `examples/no-rehypothecation.json` | `6a2f279c02ea4e66506d0c810806481ea2964c4a72e4320519d9edd2cc34e316` |

Re-computed with the Python tool; TS and Python must match on the same canonical string.

## Package shape (v0)

See `src/types.ts` and the JSON files under `examples/`.

Required:
- `format_version`: `"genome-spec-v0"`
- `invariants`: array
- `logic_binding`: object

Optional: `proof_obligations`, `composition_context`, `meta`.

`formal_spec_hash_algorithm` is set to `blake2b-256` automatically before hashing.

## Canonicalization rules (v0.1)

- Object keys sorted lexicographically
- Arrays preserve order
- Compact JSON (no insignificant whitespace)
- Finite numbers only; `-0` → `0`

## Non-goals (v0.1)

- CBOR canonicalization
- On-chain datum builders
- Composition engine (next tool)
