/**
 * Deterministic JSON canonicalization for FormalSpecHash.
 *
 * Rules (v0.1):
 * - Objects: keys sorted lexicographically (UTF-16 code units / JS string order)
 * - Arrays: order preserved (invariant order is significant if authors choose it;
 *   callers should sort invariants by name before packaging if they want set semantics)
 * - No insignificant whitespace in the final string used for hashing
 * - undefined values are omitted; null is kept
 * - Numbers must be finite; no NaN / Infinity
 */

function isPlainObject(value: unknown): value is Record<string, unknown> {
  return (
    typeof value === "object" &&
    value !== null &&
    !Array.isArray(value) &&
    Object.prototype.toString.call(value) === "[object Object]"
  );
}

export function canonicalize(value: unknown): unknown {
  if (value === null) return null;

  const t = typeof value;
  if (t === "string" || t === "boolean") return value;

  if (t === "number") {
    if (!Number.isFinite(value as number)) {
      throw new Error("Canonicalization rejects NaN and Infinity");
    }
    // Normalize -0 to 0
    return Object.is(value, -0) ? 0 : value;
  }

  if (t === "bigint") {
    throw new Error("bigint is not supported in genome-spec-v0 canonical form");
  }

  if (Array.isArray(value)) {
    return value.map((item) => canonicalize(item));
  }

  if (isPlainObject(value)) {
    const keys = Object.keys(value).sort();
    const out: Record<string, unknown> = {};
    for (const key of keys) {
      const v = value[key];
      if (v === undefined) continue;
      out[key] = canonicalize(v);
    }
    return out;
  }

  throw new Error(`Unsupported type in FormalSpecPackage: ${t}`);
}

/** Compact JSON with sorted keys; stable string for hashing. */
export function canonicalJson(value: unknown): string {
  return JSON.stringify(canonicalize(value));
}
