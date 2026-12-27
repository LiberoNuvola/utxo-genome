# genome_compose — Composition Rules v0.1

Off-chain engine that combines Formal Specification Packages according to
[`docs/03-composition-rules.md`](../../docs/03-composition-rules.md).

Zero third-party dependencies. FormalSpecHash matches `tools/formal-spec-hash`.

## Usage

```bash
# Happy path: temporal + authority (disjoint names → R2 union)
python3 genome_compose.py \
  ../formal-spec-hash/examples/timelock-multisig.json \
  --ids timelock_ms -v

# Compose two example packages
python3 genome_compose.py \
  ../formal-spec-hash/examples/conservation-of-value.json \
  ../formal-spec-hash/examples/timelock-multisig.json \
  --ids cons,tlms -v

# Write composite package
python3 genome_compose.py \
  ../formal-spec-hash/examples/conservation-of-value.json \
  ../formal-spec-hash/examples/timelock-multisig.json \
  --ids cons,tlms --write /tmp/composite.json

# Expected rejection: conservation vs separation still compose (disjoint names);
# same-name conflicts reject (R4).
```

## Output

**Success (default):** prints composite `formalSpecHash` (hex).

**Success (`-v`):** JSON with `status`, `inheritance` markers, full `package`, hash.

**Rejected:** exit code 1, reasons on stderr.

## Rules implemented

| Rule | Behaviour |
|------|-----------|
| R1 | Single package → identity |
| R2 | Disjoint invariant names → union + `inherited` markers |
| R3 | Same name, equal params → keep stronger strength |
| R4 | Same name, incompatible params → **Rejected** (unless R5 merge applies) |
| R5 | Kind merges: temporal ∩, authority stricter, boundedness tighter, freshness tighter, conservation/separation structured |
| R6 | Composite packages record `logic_binding.kind = composite` + source hashes |

No automatic weakenings in v0.1.

## Inheritance markers

```json
{
  "invariantName": "valid_after_slot",
  "from": "tlms",
  "change": "inherited",
  "rule": "R2"
}
```

Stored in `package.composition_context.inheritance`.
