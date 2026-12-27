import { blake2b } from "@noble/hashes/blake2b";
import { bytesToHex, utf8ToBytes } from "@noble/hashes/utils";
import { canonicalJson } from "./canonicalize.js";
import type { FormalSpecPackage } from "./types.js";

export interface HashResult {
  /** Full 32-byte Blake2b-256 digest, hex-encoded (64 chars) */
  formalSpecHash: string;
  /** Canonical JSON string that was hashed */
  canonical: string;
  algorithm: "blake2b-256";
  format_version: string;
}

/**
 * Compute FormalSpecHash for a genome-spec-v0 package.
 */
export function hashFormalSpecPackage(pkg: FormalSpecPackage): HashResult {
  if (pkg.format_version !== "genome-spec-v0") {
    throw new Error(
      `Unsupported format_version: ${String((pkg as { format_version?: string }).format_version)}`
    );
  }

  // Ensure algorithm field is present and consistent before hashing
  const normalized: FormalSpecPackage = {
    ...pkg,
    formal_spec_hash_algorithm: "blake2b-256",
  };

  const canonical = canonicalJson(normalized);
  const digest = blake2b(utf8ToBytes(canonical), { dkLen: 32 });
  const formalSpecHash = bytesToHex(digest);

  return {
    formalSpecHash,
    canonical,
    algorithm: "blake2b-256",
    format_version: pkg.format_version,
  };
}

/** Verify that a package matches an expected hash. */
export function verifyFormalSpecHash(
  pkg: FormalSpecPackage,
  expectedHex: string
): boolean {
  const { formalSpecHash } = hashFormalSpecPackage(pkg);
  return formalSpecHash.toLowerCase() === expectedHex.toLowerCase().replace(/^0x/, "");
}
