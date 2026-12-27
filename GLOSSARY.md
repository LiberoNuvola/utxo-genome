# Glossary — UTxO Genome

## Genome Unit (GU)

Atomic unit of logic plus formal specification. A GU may correspond to:
- a validator or minting policy,
- a native asset (or class of assets),
- a reusable module,
- or a composite of other GUs.

Each GU has an associated FormalSpecHash and an Invariant Set.

## FormalSpecHash

Cryptographic hash of the formal specification (or of a canonical serialisation of the Invariant Set + supporting material). This is the primary on-chain identifier of the “DNA”. The full specification usually lives off-chain and is retrieved by hash.

## Invariant Set

The collection of properties that a Genome Unit declares it preserves. Examples:
- conservation of value
- no rehypothecation
- bounded liability
- timelock constraints
- freshness / oracle bounds
- authority / multisig thresholds

Properties are intended to be precise enough that composition rules can reason about them.

## Composition Rule

A rule that, given two (or more) Invariant Sets, produces a resulting Invariant Set for the composite. Rules may:
- intersect properties,
- strengthen properties,
- allow controlled weakening (with explicit markers),
- reject incompatible combinations.

Composition Rules are themselves versioned and documented.

## Provenance Record

The history of how a Genome Unit was created and which other Units participated in its composition. Can be reconstructed from on-chain references (script hashes, reference inputs, transaction graph) plus off-chain metadata.

## Inheritance Marker

An annotation indicating, for each property in a composite Invariant Set, whether it was:
- inherited unchanged,
- strengthened,
- weakened (and under which rule),
- or newly introduced.

## On-chain vs Off-chain

| Layer | Typical content |
|-------|-----------------|
| **On-chain** | FormalSpecHash, coherence checks, reference inputs, minimal metadata |
| **Off-chain** | Full formal specifications, proofs, composition tooling, registries |

The design deliberately keeps the on-chain part cheap and the powerful reasoning off-chain (or in higher-capacity environments such as nested transactions / Hydra heads).

## Related terms (non-normative)

- **Script reference** — Cardano mechanism to reuse script code without including it in every transaction.
- **Reference input** — allows reading an UTxO without consuming it; useful for attaching shared Genome data.
- **CIP-113 / CIP-171** — existing Cardano improvement proposals that Genome aims to align with where useful (programmable tokens, bytecode verification).
