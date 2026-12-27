# On-chain vs Off-chain Encoding — v0.1

## Design goals

1. **Minimal on-chain footprint.** Only what is needed for other scripts, explorers, and composition checks to discover and verify Genome data.
2. **Content-addressed truth.** The Formal Specification Package is identified by `FormalSpecHash`; full text lives off-chain.
3. **No mandatory ledger changes.** Prefer existing Cardano primitives: datums, inline datums, reference scripts, transaction metadata, native assets.
4. **Progressive disclosure.** A UTxO may carry only a hash; tooling can fetch the package later.
5. **Composability-friendly.** Encoding should make it easy to see which Genome Units participate in a transaction and what the resulting invariants are claimed to be.

This document is *logical* encoding guidance, not a final CIP. Concrete CBOR schemas and metadata labels will be fixed later.

---

## What must be on-chain vs what can stay off-chain

| Data | On-chain? | Notes |
|------|-----------|--------|
| `formalSpecHash` | **Yes (primary)** | The main DNA fingerprint |
| Compact invariant fingerprint | Optional | e.g. sorted invariant names or a short bitfield for debugging |
| Full Invariant Set (structured) | Prefer off-chain | Can be summarised on-chain if space allows |
| Full formal specification / proofs | **Off-chain** | Retrieved by hash |
| `logicRef` (script hash, policy id) | Often already on-chain | Native Cardano identifiers |
| Inheritance markers / composition trace | Prefer off-chain | Optional compact summary on outputs |
| Human metadata (title, authors, URLs) | Prefer off-chain | Or CIP-25 / CIP-68 style metadata |
| Package format version | Recommended on-chain or in hash package | Avoid ambiguous interpretation |

**Rule of thumb:** if a validator or another Genome Unit must *enforce* or *reject* based on a value at spend time, that value (or a hash of it) needs an on-chain path. Pure documentation stays off-chain.

---

## Attachment points on Cardano

### A. Datum on a UTxO (preferred for “this output carries DNA”)

A Genome-aware output can carry an **inline datum** (or hash-locked datum) with a minimal Genome payload:

```text
GenomeDatumV0 = {
  formalSpecHash : ByteArray,      // 28 or 32 bytes (Blake2b-224/256)
  packageFormat  : Optional Int,   // e.g. 0 for genome-spec-v0
  logicHint      : Optional LogicHint,
  fingerprint    : Optional ByteArray  // optional compact invariant summary
}
```

**Pros**
- Travels with the UTxO → natural provenance.
- Readable by validators via `txInfo` / datum lookup.
- Works with reference inputs (other scripts can read without consuming).

**Cons**
- Datum size limits; keep the payload small.
- Changing DNA means producing a new output (correct for eUTXO).

**Recommendation:** use **inline datums** when the Genome is part of the asset’s ongoing identity; use datum hashes only if the full datum is large and stored elsewhere (rare for the minimal payload).

### B. Transaction metadata (good for “this tx declares composition”)

Transaction metadata (label TBD, e.g. a reserved label under a future CIP) can publish:

- Which Genome Units were inputs / explicit participants
- Claimed composite `formalSpecHash` for outputs
- Links (IPFS CID, URL) to the Formal Specification Package
- Composition rule-set version

```text
Metadata sketch (conceptual JSON):
{
  "genome": {
    "v": 0,
    "inputs": [ { "hash": "...", "role": "source" } ],
    "outputs": [ { "ix": 0, "hash": "..." } ],
    "rules": "composition-v0.1",
    "package": "ipfs://..."   // optional discovery hint
  }
}
```

**Pros**
- Does not consume datum budget on every UTxO.
- Ideal for one-shot declarations and indexing.

**Cons**
- Metadata is not visible to Plutus validators as typed on-chain data in the same way as datums (validators do not get arbitrary metadata as script context in current design).
- Easy to omit; cannot be the *sole* enforcement channel for safety-critical invariants.

**Recommendation:** use metadata for **discovery, indexing, and human/tooling convenience**; do not rely on it alone for enforcement.

### C. Reference scripts + script context

When the Genome describes a **validator or minting policy**:

- The script itself is on-chain via script reference or as the spending script.
- `formalSpecHash` can live in:
  - the datum of UTxOs locked by that script, or
  - a well-known “registry” UTxO that maps `scriptHash → formalSpecHash`, or
  - off-chain registries keyed by script hash.

Genome does **not** require embedding the full formal package inside the script bytes.

### D. Native asset / policy level

For assets whose **policy** is the Genome Unit:

- Policy ID is already the primary `logicRef`.
- `formalSpecHash` can be:
  - published once in a CIP-68 / reference NFT style datum, or
  - attached via a one-time mint metadata + off-chain registry, or
  - stored in a dedicated “genome announcement” UTxO controlled by the policy / admin path.

For fungible tokens, prefer a **shared registry UTxO** or off-chain index rather than repeating the same datum on every token UTxO unless the DNA is meant to vary per fragment.

### E. CIP-68 / reference NFT patterns (optional alignment)

Where projects already use CIP-68 (user token + reference NFT with metadata):

- Put `formalSpecHash` (and optional fingerprint) in the reference NFT’s datum/metadata.
- User tokens remain lightweight; DNA is resolved via the reference.

This is optional compatibility, not a requirement.

---

## Minimal on-chain payload (normative intent for v0.1 tooling)

The smallest useful on-chain object is:

```text
OnChainGenomeHint = {
  formalSpecHash : ByteArray   // required
}
```

Everything else is optional sugar:

```text
OnChainGenomeHintExtended = {
  formalSpecHash : ByteArray,
  format         : Int,              // package format version
  fingerprint    : Optional ByteArray,
  logicRefKind   : Optional Tag      // script | policy | composite | ...
}
```

Validators that only need to *carry* DNA can require the presence of `formalSpecHash`. Validators that need to *enforce* composition will additionally need access to the off-chain package or to a trusted summary proven by other means (future work).

---

## Off-chain Formal Specification Package

Stored anywhere content-addressable (IPFS, HTTP with hash check, Git, local cache):

```text
PackageV0 = {
  format_version: "genome-spec-v0",
  formal_spec_hash_algorithm: "blake2b-256",
  invariants: [ ... ],
  logic_binding: { ... },
  proof_obligations: [ ... ],
  composition_context: { ... },   // optional: parent hashes, markers
  meta: { title, authors, links, ... }
}
```

**Verification steps for a tool or auditor**

1. Read `formalSpecHash` from datum / metadata / registry.
2. Fetch package by hash (or by advertised CID, then verify).
3. Canonical-serialise and re-hash; match.
4. Optionally check composition against Composition Rules v0.1.
5. Optionally check proofs or proof certificates if present.

If the package is unavailable, the hash still identifies *what should be there*; unavailability is a liveness/availability issue, not a silent change of meaning.

---

## Composition and multiple inputs

When a transaction consumes several Genome-carrying UTxOs:

**On-chain (minimal)**
- Each input may expose its `formalSpecHash` via its datum (readable as reference inputs if needed).
- Outputs that should inherit DNA carry a new `formalSpecHash` (of the composite package) in their datums.

**Off-chain / metadata**
- A composition record lists input hashes → output hash, rule-set version, and inheritance markers.
- Indexers reconstruct the provenance graph.

**Enforcement levels (progressive)**

| Level | What is checked | Where |
|-------|-----------------|--------|
| L0 Discovery | Hashes present, packages fetchable | Indexers, explorers |
| L1 Syntax | Packages well-formed, composition rules applied off-chain | Tooling, CI |
| L2 Soft on-chain | Output datum hash matches a claimed composite (honour system + audit) | Datum + metadata |
| L3 Hard on-chain | Validator verifies composition against on-chain summaries or proof objects | Future; expensive |

v0.1 targets **L0–L1** solidly, **L2** as a design option, **L3** as research.

---

## Size and cost considerations

- Prefer **32-byte Blake2b-256** hashes (or 28-byte Blake2b-224 if aligning tightly with some Cardano conventions); never put full specs in datums.
- Avoid duplicating the same hash on every UTxO of a large fungible supply; use policy-level or reference-NFT patterns.
- Reference inputs allow many scripts to *read* a shared Genome registry UTxO without spending it.
- Metadata has its own size limits; keep composition traces compact or move rich traces off-chain.

---

## Privacy and selective disclosure

Genome hashes are public if placed on-chain. The package may contain only abstract invariant names, or richer detail.

Options:

- Publish full packages openly (default for public DeFi / RWA transparency).
- Publish hash on-chain and restrict package distribution (weaker public auditability).
- Split package: public invariant names + private proof details (advanced; out of scope for v0.1).

---

## Non-goals of this document

- Final CBOR / Plutus `Data` type definitions
- Reserved transaction metadata label number
- A deployed on-chain registry contract
- L3 proof verification inside Plutus

Those require prototypes and, eventually, a CIP-style specification.

---

## Summary recommendation (v0.1)

| Concern | Placement |
|---------|-----------|
| Authoritative DNA id | `formalSpecHash` in **inline datum** on relevant UTxOs (or reference NFT / registry UTxO) |
| Script / policy identity | Native `scriptHash` / `policyId` as `logicRef` |
| Full invariants, proofs, markers | **Off-chain** package, content-addressed by the hash |
| Tx-level composition announcement | **Transaction metadata** (optional, for indexers) |
| Enforcement | Off-chain tooling first; optional soft checks that output hashes are present |

This keeps Cardano costs low, matches eUTXO provenance, and leaves a clear path to stronger on-chain checks later.
