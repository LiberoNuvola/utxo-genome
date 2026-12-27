# UTxO Genome — Vision

## The problem

Cardano’s eUTXO model makes local reasoning and parallel validation possible. Scripts and native assets already carry policy logic and metadata. What is still missing is a **standard, composable way to declare and transport formal properties** across transactions and modules.

Today formal guarantees tend to live inside a single contract or an offline proof. When two or more verified pieces interact, the combined guarantees are usually re-checked from scratch or left implicit. This limits safe reuse and makes audit trails harder.

## The idea

Treat formal properties as **first-class, attachable data** that travel with UTxOs and scripts.

A **Genome Unit** packages:
- executable logic (or a reference to it),
- a lightweight formal specification (or a hash of it),
- an explicit set of invariants it claims to preserve.

When Genome Units are combined in a transaction, **Composition Rules** define how their invariant sets are merged, strengthened, or (in controlled cases) weakened. The resulting composite can itself become a new Genome Unit whose FormalSpecHash and provenance are recorded.

The on-chain footprint stays small: mainly hashes, references and coherence checks. The heavy formal work remains off-chain (or in future nested-transaction / Hydra contexts).

## Why this is native to Cardano

- eUTXO already exposes inputs, outputs and dependencies → natural graph for provenance and composition.
- Script references and reference inputs let metadata and hashes ride along without duplicating code.
- Native assets + minting policies already encode rules; Genome generalises this to arbitrary composable invariants.
- The ecosystem already invests in formal methods; Genome aims to make the *results* of that work reusable across projects.

## Design principles

1. **On-chain is cheap and light.** Only what is necessary for coherence and discovery lives on the ledger.
2. **Composition is explicit.** No silent loss of guarantees; inheritance and weakening are marked.
3. **Independent of any single application.** Genome is infrastructure, not a feature of Immortal, Cormia, or any other dApp.
4. **Incremental.** Start with a minimal useful core (hash + simple composition rules + examples). Grow later.
5. **Honest about limits.** Genome does not magically prove everything; it organises and transports claims and evidence.

## What success looks like

- Developers can publish a Genome Unit with a clear Invariant Set and FormalSpecHash.
- Tools can compose two Units and produce a new, documented composite.
- Auditors and agents can filter or require specific invariants before interacting with an asset or script.
- The same mechanism works for DeFi modules, RWA tokens, obligation machines, and AI-task settlement alike.

## Non-goals (for now)

- Full on-chain theorem proving
- A new programming language
- Mandatory adoption by the ledger itself
- Tight coupling to any existing protocol’s economic model

## Next steps

See the project checklist (Notion) and the Phase 0 / Phase 1 tasks in this repository.
