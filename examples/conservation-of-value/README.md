# Example: Conservation of Value

## Intent

A Genome Unit that declares that a designated quantity (e.g. a token amount, a liability total, or a conservable resource) is preserved across the transitions it governs.

## Declared Invariant Set (sketch)

```text
Invariant {
  name: "conservation_of_value"
  kind: conservation
  parameters: {
    quantity: "asset_X_amount"   // or a more abstract resource id
    scope: "this_script_outputs"
  }
  strength: required
}
```

Optional companion invariants:

- `no_unexpected_mint` (kind: conservation / authority)
- `bounded_fee_leak` (kind: boundedness) — if fees are allowed to reduce the quantity in a controlled way

## Logic binding (informal)

The referenced validator / minting policy only produces outputs such that the sum of the tracked quantity on outputs equals the sum on inputs (modulo an explicitly declared fee or burn term).

## Composition behaviour

- With another GU that also asserts `conservation_of_value` on the **same** quantity: parameters must agree or composition rejects (R4 / R5).
- With a GU that conserves a **different** quantity: R2 (independent union).
- Weakening to allow untracked drains is **not** permitted under v0.1 rules without a future explicit weakening rule.

## FormalSpecHash

Would hash the package containing the invariant set above, the logic-binding note, and any proof obligations (e.g. “∀ txs satisfying the script, Σ_in = Σ_out + fees”).

## Status

Informal example only. No on-chain encoding or executable script yet.
