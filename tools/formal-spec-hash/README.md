# @utxo-genome/formal-spec-hash

CLI and library to compute **FormalSpecHash** for UTxO Genome packages (`genome-spec-v0`).

- Canonical JSON (sorted object keys)
- **Blake2b-256** (32-byte digest, hex)
- Aligns with [`docs/02-formal-spec-hash.md`](../../docs/02-formal-spec-hash.md)

## Setup

```bash
cd tools/formal-spec-hash
npm install
```

## CLI

```bash
# Hash a package (prints 64-char hex)
npm run hash -- examples/conservation-of-value.json

# Verbose JSON result
npm run hash -- examples/conservation-of-value.json --verbose

# Canonical JSON only
npm run hash -- --canonical examples/conservation-of-value.json

# Verify
npm run hash -- --verify examples/conservation-of-value.json <expectedHex>

# Stdin
cat examples/conservation-of-value.json | npm run hash -- -
```

## Library

```ts
import { hashFormalSpecPackage, verifyFormalSpecHash } from "./src/index.js";

const result = hashFormalSpecPackage(pkg);
// result.formalSpecHash — hex string
// result.canonical — string that was hashed
```

## Self-test

```bash
npm run test
```

Checks: key reordering is stable; mutations change the hash.

## Package shape (v0)

See `src/types.ts` and the JSON files under `examples/`.

Required:
- `format_version`: `"genome-spec-v0"`
- `invariants`: array
- `logic_binding`: object

Optional: `proof_obligations`, `composition_context`, `meta`.

The field `formal_spec_hash_algorithm` is set to `blake2b-256` automatically before hashing.

## Non-goals (v0.1)

- CBOR canonicalization (JSON only for now)
- On-chain datum builders
- Composition engine (separate tool later)
