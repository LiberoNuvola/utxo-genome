# Example: Timelock + Multisig

## Intent

Compose a temporal constraint (timelock / validity window) with an authority constraint (m-of-n signatures or native script multisig) into a single Genome Unit whose invariants both hold.

## Declared Invariant Sets (components)

**Temporal GU**

```text
Invariant {
  name: "valid_after_slot"
  kind: temporal
  parameters: { lower_bound_slot: S0 }
  strength: required
}
```

**Authority GU**

```text
Invariant {
  name: "m_of_n_signers"
  kind: authority
  parameters: { m: 2, n: 3, key_set_id: "committee_A" }
  strength: required
}
```

## Composite Invariant Set (after R2 + R5)

Union of the two invariants. Inheritance markers: both `inherited` from their source GUs. No conflict.

## Composition notes

- Temporal windows from multiple temporal GUs **intersect** (R5-temporal). Empty intersection → reject.
- Authority thresholds combine by taking the stricter interpretation (e.g. higher m or smaller authorised set) unless a later rule defines a different algebra.
- This example is the simplest “happy path” composition: disjoint names, both required, no weakening.

## FormalSpecHash

Hash of the composite package (both invariants + binding to the native script / Plutus that implements “after S0 and 2-of-3”).

## Status

Informal example only. Aligns naturally with Cardano native scripts (timelock + multisig) as a first executable target later.
