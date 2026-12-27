/**
 * Formal Specification Package — genome-spec-v0
 * Aligns with docs/02-formal-spec-hash.md
 */

export type InvariantKind =
  | "conservation"
  | "authority"
  | "temporal"
  | "separation"
  | "boundedness"
  | "freshness"
  | "other";

export type Strength = "required" | "preferred" | "weak";

export interface Invariant {
  name: string;
  kind: InvariantKind;
  parameters?: Record<string, unknown>;
  strength: Strength;
  notes?: string;
}

export interface LogicBinding {
  /** How the package relates to on-chain logic */
  kind: "scriptHash" | "policyId" | "composite" | "external" | "informal";
  value?: string;
  description?: string;
}

export interface FormalSpecPackageV0 {
  format_version: "genome-spec-v0";
  formal_spec_hash_algorithm?: "blake2b-256";
  invariants: Invariant[];
  logic_binding: LogicBinding;
  proof_obligations?: string[];
  composition_context?: Record<string, unknown>;
  meta?: Record<string, unknown>;
}

export type FormalSpecPackage = FormalSpecPackageV0;
