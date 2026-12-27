# Example: No-Rehypothecation

## Intent

An asset (or a class of assets) that declares it must not be used as collateral or locked in another obligation in an untracked way. Typical for RWA fragments, reserved collateral, or “single-use” claims.

## Declared Invariant Set (sketch)

```text
Invariant {
  name: "no_rehypothecation"
  kind: separation
  parameters: {
    asset_class: "policy_P.asset_name_or_class"
    forbidden_contexts: ["collateral", "nested_obligation_lock"]
  }
  strength: required
}
```

Possible related invariants:

- `single_live_lock` — at most one active lock UTxO per asset unit
- `lineage_must_record_lock` — any lock must appear in provenance

## Logic binding (informal)

Spending or re-locking the asset is only allowed through scripts that preserve the separation invariant (e.g. redemption path, or transfer that does not place the asset into a collateral-bearing script).

## Composition behaviour

- Composing with a lending/vault GU that *requires* the asset as collateral: **conflict** → reject under v0.1 (R4 / R5-separation), unless a future explicit “temporary waiver” rule is defined and marked as `weakened`.
- Composing with pure transfer / identity GUs: independent union (R2).
- The point of the example is that Genome makes the incompatibility **visible** instead of leaving it implicit.

## FormalSpecHash

Hash of the package stating the separation invariant, the asset class, and the proof obligation “no accepting script may treat this asset as collateral without discharging or transferring the invariant.”

## Status

Informal example only. Useful stress case for composition rejection and for later RWA / obligation-machine designs.
