# FormalSpecHash — Definition (v0.1)

## Role

`FormalSpecHash` is the compact, content-addressed identifier of the formal material that backs a Genome Unit. It is the main value expected to appear on-chain.

## What is hashed

A **Formal Specification Package** is a canonical bundle containing at least:

1. **Invariant Set** — the structured list of invariants (names, kinds, parameters, strength).
2. **Logic binding** — how those invariants relate to the referenced script / policy / composite (informal or formal).
3. **Optional proof obligations** — statements that a full formal proof would discharge.
4. **Optional metadata** — version of the package format, authors, links (must be included in a stable way if present).

The package is serialised in a **canonical form** before hashing so that independent parties produce the same hash for the same logical content.

## Hash algorithm (v0.1 recommendation)

- **Blake2b-256** (32-byte digest), consistent with Cardano ledger usage.
- Alternative allowed for pure off-chain tooling: SHA-256, provided the algorithm is recorded alongside the hash.

On-chain encodings should prefer a single agreed algorithm (Blake2b-256) to avoid ambiguity.

## Canonical serialisation (sketch)

Exact rules will be refined. Design goals:

- Deterministic field order
- No insignificant whitespace / key reordering issues
- Explicit version tag of the package format
- Clear separation between “must-hash” and “optional annotation” data

A simple starting point for tooling:

```text
PackageV0 = {
  format_version: "genome-spec-v0",
  invariants: [ ... ordered list ... ],
  logic_binding: { ... },
  proof_obligations: [ ... ],   // may be empty
  meta: { ... }                 // may be empty; if present, included in hash
}
```

Serialise to a stable binary or JSON canonical form, then hash.

## On-chain representation

Minimal on-chain form:

```text
formalSpecHash : ByteString   // 32 bytes for Blake2b-256
```

Optional companion fields (when space allows):

- algorithm tag (if not fixed by context)
- package format version
- short invariant fingerprint (e.g. sorted names) for human debugging

## Verification flow (conceptual)

1. Obtain `formalSpecHash` from an on-chain Genome Unit / UTxO / script reference.
2. Retrieve the Formal Specification Package by hash (registry, IPFS, HTTP, local cache, …).
3. Re-serialise canonically and re-hash; check equality.
4. (Optional) Run or check formal proofs / composition against the package.

## What FormalSpecHash does *not* guarantee by itself

- That the referenced on-chain logic actually implements the invariants.
- That proofs exist or are correct.
- That the package is still available off-chain.

It only guarantees: “this is the identifier of this exact package content.” Trust and verification are layered on top.

## Relation to CIP-171 and similar

Where CIP-171 (or successors) provide on-chain bytecode / script verification hooks, FormalSpecHash is complementary: it addresses *properties and composition*, not only “does this bytecode match this source.” Alignment notes belong in a later document.
