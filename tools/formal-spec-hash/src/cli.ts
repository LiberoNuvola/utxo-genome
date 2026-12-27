#!/usr/bin/env node
/**
 * Usage:
 *   npx tsx src/cli.ts <package.json>
 *   npx tsx src/cli.ts --verify <package.json> <expectedHash>
 *   cat package.json | npx tsx src/cli.ts -
 */

import { readFileSync } from "node:fs";
import { hashFormalSpecPackage, verifyFormalSpecHash } from "./hash.js";
import type { FormalSpecPackage } from "./types.js";

function readJson(path: string): unknown {
  const raw =
    path === "-"
      ? readFileSync(0, "utf8")
      : readFileSync(path, "utf8");
  return JSON.parse(raw);
}

function main(): void {
  const args = process.argv.slice(2);

  if (args.length === 0 || args[0] === "--help" || args[0] === "-h") {
    console.log(`genome-hash — FormalSpecHash generator (UTxO Genome)

Usage:
  genome-hash <package.json>              Hash a package file
  genome-hash -                           Hash JSON from stdin
  genome-hash --verify <file> <hash>      Verify package matches hash
  genome-hash --canonical <file>          Print canonical JSON only
`);
    process.exit(0);
  }

  if (args[0] === "--verify") {
    const file = args[1];
    const expected = args[2];
    if (!file || !expected) {
      console.error("Usage: genome-hash --verify <file> <expectedHash>");
      process.exit(2);
    }
    const pkg = readJson(file) as FormalSpecPackage;
    const ok = verifyFormalSpecHash(pkg, expected);
    const result = hashFormalSpecPackage(pkg);
    if (ok) {
      console.log("OK");
      console.log(result.formalSpecHash);
      process.exit(0);
    } else {
      console.error("MISMATCH");
      console.error(`expected: ${expected.replace(/^0x/, "").toLowerCase()}`);
      console.error(`actual:   ${result.formalSpecHash}`);
      process.exit(1);
    }
  }

  if (args[0] === "--canonical") {
    const file = args[1];
    if (!file) {
      console.error("Usage: genome-hash --canonical <file>");
      process.exit(2);
    }
    const pkg = readJson(file) as FormalSpecPackage;
    const result = hashFormalSpecPackage(pkg);
    console.log(result.canonical);
    process.exit(0);
  }

  const file = args[0]!;
  const pkg = readJson(file) as FormalSpecPackage;
  const result = hashFormalSpecPackage(pkg);

  // Default: machine-friendly single line hash + optional verbose on stderr flag
  if (args.includes("--verbose") || args.includes("-v")) {
    console.log(JSON.stringify(result, null, 2));
  } else {
    console.log(result.formalSpecHash);
  }
}

main();
