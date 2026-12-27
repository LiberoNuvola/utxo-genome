# Genome Unit — Minimal Structure (v0.1)

## Purpose

A **Genome Unit (GU)** is the atomic carrier of formal properties in the UTxO Genome model. It binds executable (or referenced) logic to a declared set of invariants and to a hash of the supporting formal material.

This document defines the *minimal* structure. Later versions may extend fields; they must remain backward-compatible for on-chain consumers that only read the core fields.

## Logical structure

```text
GenomeUnit {
  id                : Identifier          // stable logical id (off-chain or policy-derived)
  formalSpecHash    : ByteString          // hash of the formal specification package
  invariantSet      : InvariantSet        // declared properties
  logicRef          : LogicReference      // how the executable logic is pointed to
  version           : Version             // of this GU schema / content
  metadata          : Optional Metadata   // human / tooling hints (off-chain preferred)
}
```

### 1. `formalSpecHash`

- Primary on-chain footprint of the “DNA”.
- Hash of a canonical serialisation of the formal specification package (see `docs/02-formal-spec-hash.md`).
- Typical algorithms: Blake2b-256 (Cardano-native) or SHA-256; the exact choice is fixed in the FormalSpecHash document.

### 2. `invariantSet`

An ordered or set-valued collection of **Invariant** declarations. Each invariant has at least:

```text
Invariant {
  name        : String          // short, stable name (e.g. "conservation_of_value")
  kind        : InvariantKind   // category (see below)
  parameters  : Optional Map    // structured parameters if needed
  strength    : Strength        // e.g. required | preferred | weak
  notes       : Optional Text   // off-chain clarification
}
```

**Initial InvariantKind values (v0.1):**

| Kind | Meaning (informal) |
|------|--------------------|
| `conservation` | Some quantity is preserved across transitions |
| `authority` | Who may act / signature or policy constraints |
| `temporal` | Time / slot / validity-interval constraints |
| `separation` | Assets or claims must not be mixed / rehypothecated |
| `boundedness` | Numeric or cardinality bounds |
| `freshness` | Oracle / data freshness requirements |
| `other` | Extension point; must be documented |

### 3. `logicRef`

How the GU points at the code or policy it describes:

```text
LogicReference =
    ScriptHash ByteString
  | ScriptRef  (transaction / output pointer)
  | PolicyId   ByteString
  | Composite  [GenomeUnitId]     // for pure composites
  | External   URI / CID          // off-chain only, for tooling
```

On-chain representations will typically use script hashes, policy IDs or reference-input pointers.

### 4. `version`

Schema / content version of this Genome Unit. Allows evolution without breaking older consumers that ignore unknown fields.

### 5. `metadata` (optional)

Human-readable title, description, links to full specs, author, etc. Prefer keeping rich metadata off-chain and discoverable via `formalSpecHash`.

## On-chain vs off-chain placement

| Field | Typical placement |
|-------|-------------------|
| `formalSpecHash` | On-chain (datum, metadata, or reference) |
| `invariantSet` (summary) | On-chain (compact) or derived from hash |
| Full formal specification | Off-chain (content-addressed by hash) |
| `logicRef` | On-chain (native Cardano identifiers) |
| Rich metadata | Off-chain |

Exact encoding (CBOR, JSON metadata labels, datum schema) is left to a later CIP / encoding note. v0.1 only fixes the *logical* shape.

## Identity and equality

Two Genome Units are considered the same “DNA carrier” when their `formalSpecHash` (and, where relevant, `logicRef`) match under the rules of the composition and provenance model. Logical `id` is a convenience for tooling.

## Non-goals of this document

- Concrete CBOR / Plutus data types
- Full formal language for invariants
- Proof formats
- Registry or discovery protocols

Those belong in later documents.
