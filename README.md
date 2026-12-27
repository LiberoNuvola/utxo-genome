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

## Core concepts (preview)

| Term | Meaning |
|------|--------|
| **Genome Unit (GU)** | Atomic unit of logic + formal specification |
| **FormalSpecHash** | Hash of the formal specification (what usually lives on-chain) |
| **Invariant Set** | Declared properties the GU preserves |
| **Composition Rule** | How two or more Invariant Sets combine |
| **Provenance** | History of creation and composition |
| **Inheritance** | Whether a property is inherited, strengthened or weakened |

See [GLOSSARY.md](GLOSSARY.md) and [VISION.md](VISION.md).

## Project status

Phase 0 – Foundations (in progress)

- [x] Repository
- [x] Vision document (`VISION.md`)
- [x] Glossary (`GLOSSARY.md`)
- [x] License (Apache-2.0)
- [ ] Minimal Genome Unit format
- [ ] First Composition Rules (v0.1)
- [ ] Three concrete examples (folders stubbed)

## License

Apache-2.0. See [LICENSE](LICENSE).

## Independence

This project is intentionally independent. Future integrations with other Cardano projects (including Immortal / Cormia) are possible but optional and will be decided later.

---

**Repo:** https://github.com/LiberoNuvola/utxo-genome  
**Default branch note:** currently `Immortal-Protocol` (account default). Consider renaming to `main` later.
