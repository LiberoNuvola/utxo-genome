# UTxO Genome

**Formal properties that travel with UTxOs.**

Infrastructure for attaching, transporting and **composing formal invariants** on Cardano’s eUTXO model and native assets.

> Status: early design / research. Not production-ready.

## What it is

A Genome Unit is a piece of on-chain logic (script, policy, asset, or composite module) that carries a lightweight formal “DNA” — a set of declared invariants and a hash of their specification.

When multiple Genome Units interact in a transaction, their properties can be composed according to explicit Composition Rules. The result is a new, auditable Invariant Set that travels with the resulting UTxOs.

## Why Cardano

- **eUTXO** makes dependencies and outputs explicit → natural fit for provenance and composition graphs.
- **Script references + reference inputs** allow attaching metadata and formal hashes without code duplication.
- Strong existing culture around formal methods (Plutus, Aiken, theorem proving experiments).
- Native assets already carry policy scripts and metadata; Genome extends this with composable guarantees.

## What it is not

- Not a new smart-contract language
- Not an L2 or sidechain
- Not a replacement for theorem provers (it uses them)
- Not dependent on Immortal Protocol, Cormia, or any other specific application

## Core concepts

| Term | Meaning |
|------|--------|
| **Genome Unit (GU)** | Atomic unit of logic + formal specification |
| **FormalSpecHash** | Hash of the formal specification (what usually lives on-chain) |
| **Invariant Set** | Declared properties the GU preserves |
| **Composition Rule** | How two or more Invariant Sets combine |
| **Provenance** | History of creation and composition |
| **Inheritance** | Whether a property is inherited, strengthened or weakened |

**Docs**

- [VISION.md](VISION.md)
- [GLOSSARY.md](GLOSSARY.md)
- [Genome Unit (v0.1)](docs/01-genome-unit.md)
- [FormalSpecHash (v0.1)](docs/02-formal-spec-hash.md)
- [Composition Rules (v0.1)](docs/03-composition-rules.md)
- [On-chain encoding (v0.1)](docs/04-on-chain-encoding.md)
- [Examples](examples/)
- [FormalSpecHash tool](tools/formal-spec-hash/)
- [Composition engine](tools/compose/)

## Project status

Phase 0 / Phase 1 / Phase 2 (tooling)

- [x] Repository
- [x] Vision document
- [x] Glossary
- [x] License (Apache-2.0)
- [x] Minimal Genome Unit format (`docs/01-genome-unit.md`)
- [x] FormalSpecHash definition (`docs/02-formal-spec-hash.md`)
- [x] Composition Rules v0.1 (`docs/03-composition-rules.md`)
- [x] Three informal examples (`examples/`)
- [x] On-chain vs off-chain encoding (`docs/04-on-chain-encoding.md`)
- [x] FormalSpecHash generator (`tools/formal-spec-hash/`)
- [x] Composition engine (`tools/compose/`)

## License

Apache-2.0. See [LICENSE](LICENSE).

## Independence

This project is intentionally independent. Future integrations with other Cardano projects (including Immortal / Cormia) are possible but optional and will be decided later.

---

**Repo:** https://github.com/LiberoNuvola/utxo-genome  
**Default branch:** `Immortal-Protocol` (account default). Consider renaming to `main` later.
