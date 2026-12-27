# Composition Rules — v0.1

## Purpose

When two or more Genome Units participate in the same transition (transaction, nested transaction, head, …), their Invariant Sets must be combined into a resulting Invariant Set for the outputs / composite.

**Composition Rules** define that combination. They are deliberately conservative in v0.1.

## Inputs and output

```text
compose(GU₁, GU₂, …, GUₙ, context) → Result

Result = {
  invariantSet     : InvariantSet,
  inheritance      : [InheritanceMarker],
  formalSpecHash   : Optional ByteString,   // of the composite package, if materialised
  status           : Ok | Rejected,
  reasons          : [String]               // if Rejected
}
```

`context` may include transaction shape, which Units are inputs vs outputs, and any explicit “weaken” permissions.

## Core principles (v0.1)

1. **No silent loss.** A property present in an input GU appears in the result unless a rule explicitly drops or weakens it and records an Inheritance Marker.
2. **Intersection over incompatible claims.** If two Units assert conflicting parameters for the same named invariant, composition fails unless a documented weakening rule applies.
3. **Strength is monotonic by default.** `required` cannot become `weak` without an explicit marker and rule.
4. **Rejection is preferred to ambiguity.** When in doubt, `status = Rejected`.

## Rule set v0.1

### R1 — Identity

Composing a single GU with nothing yields that GU’s Invariant Set unchanged.

### R2 — Independent union

If two Invariant Sets have disjoint invariant *names*, the result is the union. Each property is marked `inherited` from its source GU.

### R3 — Same name, compatible parameters

If both sets contain an invariant with the same `name` and the parameters are equal (or one is a refinement of the other under a declared refinement order), the result keeps the stronger (or refined) version. Marker: `strengthened` or `inherited` as appropriate.

### R4 — Same name, incompatible parameters

Composition **rejects** unless an explicit weakening rule for that invariant kind is defined and the context allows it. v0.1 defines no automatic weakenings.

### R5 — Kind-level defaults (conservative)

| Kind | Default composition behaviour |
|------|-------------------------------|
| `conservation` | Both must hold; quantities must be reconcilable or reject |
| `authority` | Thresholds / sets combine by intersection (stricter) unless documented otherwise |
| `temporal` | Validity windows intersect; empty intersection → reject |
| `separation` / `no-rehypothecation` | Both must hold |
| `boundedness` | Numeric bounds combine by taking the tighter bound |
| `freshness` | Tighter freshness requirement wins |
| `other` | Reject on conflict; no implicit merge |

### R6 — Explicit composite Units

A GU whose `logicRef` is `Composite [id₁, …]` must publish an Invariant Set that is a valid composition (under these rules) of the referenced Units. Tools should check this; on-chain may only see the resulting hash.

## Inheritance Markers

```text
InheritanceMarker {
  invariantName : String
  from          : GenomeUnitId | "composite"
  change        : inherited | strengthened | weakened | introduced | dropped
  rule          : RuleId          // e.g. "R3", "R5-temporal"
  note          : Optional Text
}
```

Markers are part of the off-chain composite package and may be summarised on-chain later.

## What v0.1 does not do

- Automatic proof composition
- Quantitative resource algebras beyond simple bound tightening
- Cross-chain or cross-head semantics
- Governance of who may publish weakening rules

## Extending the rules

New rules get new identifiers (R7, …). Old rules are not redefined in place. Packages should record which rule-set version they assume.
