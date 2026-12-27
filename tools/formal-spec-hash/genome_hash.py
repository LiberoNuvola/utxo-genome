#!/usr/bin/env python3
"""FormalSpecHash generator — genome-spec-v0 (Blake2b-256).

Zero third-party dependencies. Compatible with the TypeScript tool's
canonicalization rules (sorted object keys, compact JSON).

Usage:
  python3 genome_hash.py <package.json>
  python3 genome_hash.py --verify <package.json> <expected_hex>
  python3 genome_hash.py --canonical <package.json>
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any


def canonicalize(value: Any) -> Any:
    if value is None or isinstance(value, (str, bool)):
        return value
    if isinstance(value, int) and not isinstance(value, bool):
        return value
    if isinstance(value, float):
        if value != value or value in (float("inf"), float("-inf")):
            raise ValueError("Canonicalization rejects NaN and Infinity")
        return 0.0 if value == 0.0 else value
    if isinstance(value, list):
        return [canonicalize(x) for x in value]
    if isinstance(value, dict):
        out: dict[str, Any] = {}
        for key in sorted(value.keys()):
            v = value[key]
            if v is None and key not in value:
                continue
            # JSON null is kept; Python None from missing keys shouldn't appear
            if v is None and key in value:
                # distinguish explicit null — in JSON load, null → None; keep it
                pass
            out[key] = canonicalize(v)
        return out
    raise TypeError(f"Unsupported type: {type(value)}")


def canonical_json(value: Any) -> str:
    return json.dumps(canonicalize(value), separators=(",", ":"), ensure_ascii=False)


def hash_package(pkg: dict[str, Any]) -> tuple[str, str]:
    if pkg.get("format_version") != "genome-spec-v0":
        raise SystemExit(f"Unsupported format_version: {pkg.get('format_version')!r}")
    normalized = dict(pkg)
    normalized["formal_spec_hash_algorithm"] = "blake2b-256"
    canonical = canonical_json(normalized)
    digest = hashlib.blake2b(canonical.encode("utf-8"), digest_size=32).hexdigest()
    return digest, canonical


def main() -> None:
    parser = argparse.ArgumentParser(description="UTxO Genome FormalSpecHash")
    parser.add_argument("path", nargs="?", help="Package JSON path or -")
    parser.add_argument("--verify", nargs=2, metavar=("FILE", "HASH"))
    parser.add_argument("--canonical", metavar="FILE")
    parser.add_argument("-v", "--verbose", action="store_true")
    args = parser.parse_args()

    if args.verify:
        path, expected = args.verify
        pkg = json.loads(Path(path).read_text(encoding="utf-8"))
        actual, _ = hash_package(pkg)
        exp = expected.lower().removeprefix("0x")
        if actual == exp:
            print("OK")
            print(actual)
            sys.exit(0)
        print("MISMATCH", file=sys.stderr)
        print(f"expected: {exp}", file=sys.stderr)
        print(f"actual:   {actual}", file=sys.stderr)
        sys.exit(1)

    if args.canonical:
        pkg = json.loads(Path(args.canonical).read_text(encoding="utf-8"))
        _, canonical = hash_package(pkg)
        print(canonical)
        return

    if not args.path:
        parser.print_help()
        sys.exit(2)

    if args.path == "-":
        pkg = json.load(sys.stdin)
    else:
        pkg = json.loads(Path(args.path).read_text(encoding="utf-8"))

    digest, canonical = hash_package(pkg)
    if args.verbose:
        print(json.dumps({"formalSpecHash": digest, "algorithm": "blake2b-256", "canonical": canonical}, indent=2))
    else:
        print(digest)


if __name__ == "__main__":
    main()
