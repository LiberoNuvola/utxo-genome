import { hashFormalSpecPackage, verifyFormalSpecHash } from "./hash.js";
import type { FormalSpecPackage } from "./types.js";

const base: FormalSpecPackage = {
  format_version: "genome-spec-v0",
  invariants: [
    {
      name: "conservation_of_value",
      kind: "conservation",
      parameters: { quantity: "asset_X_amount", scope: "this_script_outputs" },
      strength: "required",
    },
  ],
  logic_binding: {
    kind: "informal",
    description: "Σ inputs = Σ outputs (+ explicit fees)",
  },
  proof_obligations: ["For all txs accepted by the script, conserved quantity holds."],
  meta: { title: "Conservation of Value example" },
};

// Key order different, same content → same hash
const shuffled: FormalSpecPackage = {
  meta: { title: "Conservation of Value example" },
  proof_obligations: ["For all txs accepted by the script, conserved quantity holds."],
  logic_binding: {
    description: "Σ inputs = Σ outputs (+ explicit fees)",
    kind: "informal",
  },
  invariants: [
    {
      strength: "required",
      kind: "conservation",
      name: "conservation_of_value",
      parameters: { scope: "this_script_outputs", quantity: "asset_X_amount" },
    },
  ],
  format_version: "genome-spec-v0",
};

const a = hashFormalSpecPackage(base);
const b = hashFormalSpecPackage(shuffled);

if (a.formalSpecHash !== b.formalSpecHash) {
  console.error("FAIL: key reordering changed hash");
  console.error(a.formalSpecHash, b.formalSpecHash);
  process.exit(1);
}

if (!verifyFormalSpecHash(base, a.formalSpecHash)) {
  console.error("FAIL: verify");
  process.exit(1);
}

// Mutation must change hash
const mutated: FormalSpecPackage = {
  ...base,
  invariants: [
    {
      ...base.invariants[0]!,
      strength: "preferred",
    },
  ],
};
const c = hashFormalSpecPackage(mutated);
if (c.formalSpecHash === a.formalSpecHash) {
  console.error("FAIL: mutation did not change hash");
  process.exit(1);
}

console.log("selftest OK");
console.log("sample formalSpecHash:", a.formalSpecHash);
