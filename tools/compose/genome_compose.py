#!/usr/bin/env python3
"""UTxO Genome composition engine — Composition Rules v0.1.

compose(GU₁, …, GUₙ) → Ok package + markers + FormalSpecHash | Rejected

Zero third-party dependencies. Reuses the same FormalSpecHash algorithm as
tools/formal-spec-hash/genome_hash.py.

Usage:
  python3 genome_compose.py a.json b.json
  python3 genome_compose.py --ids srcA,srcB a.json b.json
  python3 genome_compose.py --write composite.json a.json b.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

RULESET = "composition-v0.1"
STRENGTH_RANK = {"weak": 0, "preferred": 1, "required": 2}


# ---------------------------------------------------------------------------
# FormalSpecHash (same rules as genome_hash.py)
# ---------------------------------------------------------------------------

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
        return {k: canonicalize(value[k]) for k in sorted(value.keys())}
    raise TypeError(f"Unsupported type: {type(value)}")


def canonical_json(value: Any) -> str:
    return json.dumps(canonicalize(value), separators=(",", ":"), ensure_ascii=False)


def hash_package(pkg: dict[str, Any]) -> str:
    normalized = dict(pkg)
    normalized["formal_spec_hash_algorithm"] = "blake2b-256"
    canonical = canonical_json(normalized)
    return hashlib.blake2b(canonical.encode("utf-8"), digest_size=32).hexdigest()


def params_equal(a: Any, b: Any) -> bool:
    return canonicalize(a if a is not None else {}) == canonicalize(b if b is not None else {})


def stronger_strength(a: str, b: str) -> str:
    return a if STRENGTH_RANK.get(a, 0) >= STRENGTH_RANK.get(b, 0) else b


# ---------------------------------------------------------------------------
# Kind-specific merge helpers (R5)
# ---------------------------------------------------------------------------

def merge_temporal(pa: dict, pb: dict) -> tuple[dict | None, str | None]:
    """Intersect validity windows. Empty → reject."""
    lo_a = pa.get("lower_bound_slot", pa.get("from_slot"))
    lo_b = pb.get("lower_bound_slot", pb.get("from_slot"))
    hi_a = pa.get("upper_bound_slot", pa.get("to_slot"))
    hi_b = pb.get("upper_bound_slot", pb.get("to_slot"))

    lowers = [x for x in (lo_a, lo_b) if x is not None]
    uppers = [x for x in (hi_a, hi_b) if x is not None]
    new_lo = max(lowers) if lowers else None
    new_hi = min(uppers) if uppers else None

    if new_lo is not None and new_hi is not None and new_lo > new_hi:
        return None, "temporal window intersection is empty"

    out: dict[str, Any] = {}
    if new_lo is not None:
        out["lower_bound_slot"] = new_lo
    if new_hi is not None:
        out["upper_bound_slot"] = new_hi
    # preserve other keys only if equal
    for key in set(pa) | set(pb):
        if key in (
            "lower_bound_slot",
            "upper_bound_slot",
            "from_slot",
            "to_slot",
        ):
            continue
        if key in pa and key in pb and params_equal(pa[key], pb[key]):
            out[key] = pa[key]
        elif key in pa and key not in pb:
            out[key] = pa[key]
        elif key in pb and key not in pa:
            out[key] = pb[key]
        else:
            return None, f"temporal parameter conflict on {key!r}"
    return out, None


def merge_authority(pa: dict, pb: dict) -> tuple[dict | None, str | None]:
    """Stricter threshold: higher m, compatible n / key sets."""
    if params_equal(pa, pb):
        return dict(pa), None

    out = dict(pa)
    for key in pb:
        if key not in out:
            out[key] = pb[key]
            continue
        if params_equal(out[key], pb[key]):
            continue
        if key == "m" and isinstance(out[key], int) and isinstance(pb[key], int):
            out[key] = max(out[key], pb[key])
            continue
        if key == "n" and isinstance(out[key], int) and isinstance(pb[key], int):
            out[key] = min(out[key], pb[key])
            continue
        return None, f"authority parameter conflict on {key!r}"

    m, n = out.get("m"), out.get("n")
    if isinstance(m, int) and isinstance(n, int) and m > n:
        return None, f"authority threshold m={m} > n={n} after merge"
    return out, None


def merge_boundedness(pa: dict, pb: dict) -> tuple[dict | None, str | None]:
    """Tighter numeric bounds win."""
    if params_equal(pa, pb):
        return dict(pa), None
    out = dict(pa)
    for key, vb in pb.items():
        if key not in out:
            out[key] = vb
            continue
        va = out[key]
        if params_equal(va, vb):
            continue
        if isinstance(va, (int, float)) and isinstance(vb, (int, float)):
            # Heuristic: keys containing max/upper → min; min/lower → max
            kl = key.lower()
            if any(s in kl for s in ("max", "upper", "ceil", "limit")):
                out[key] = min(va, vb)
            elif any(s in kl for s in ("min", "lower", "floor")):
                out[key] = max(va, vb)
            else:
                return None, f"boundedness cannot auto-merge {key!r}"
            continue
        return None, f"boundedness parameter conflict on {key!r}"
    return out, None


def merge_freshness(pa: dict, pb: dict) -> tuple[dict | None, str | None]:
    """Tighter (smaller) max_age wins when present."""
    if params_equal(pa, pb):
        return dict(pa), None
    out = dict(pa)
    for key, vb in pb.items():
        if key not in out:
            out[key] = vb
            continue
        va = out[key]
        if params_equal(va, vb):
            continue
        if key in ("max_age", "max_age_slots", "max_age_seconds") and isinstance(
            va, (int, float)
        ) and isinstance(vb, (int, float)):
            out[key] = min(va, vb)
            continue
        return None, f"freshness parameter conflict on {key!r}"
    return out, None


def merge_conservation(pa: dict, pb: dict) -> tuple[dict | None, str | None]:
    """Same quantity/scope must agree; otherwise reject."""
    if params_equal(pa, pb):
        return dict(pa), None
    # Allow if one is empty
    if not pa:
        return dict(pb), None
    if not pb:
        return dict(pa), None
    # quantity identity
    qa, qb = pa.get("quantity"), pb.get("quantity")
    if qa is not None and qb is not None and not params_equal(qa, qb):
        return None, f"conservation quantity mismatch: {qa!r} vs {qb!r}"
    sa, sb = pa.get("scope"), pb.get("scope")
    if sa is not None and sb is not None and not params_equal(sa, sb):
        return None, f"conservation scope mismatch: {sa!r} vs {sb!r}"
    out = dict(pa)
    for k, v in pb.items():
        if k not in out:
            out[k] = v
        elif not params_equal(out[k], v):
            return None, f"conservation parameter conflict on {k!r}"
    return out, None


def merge_separation(pa: dict, pb: dict) -> tuple[dict | None, str | None]:
    """Both must hold; union forbidden_contexts if asset class agrees."""
    if params_equal(pa, pb):
        return dict(pa), None
    ca, cb = pa.get("asset_class"), pb.get("asset_class")
    if ca is not None and cb is not None and not params_equal(ca, cb):
        return None, f"separation asset_class mismatch: {ca!r} vs {cb!r}"
    out = dict(pa)
    for k, v in pb.items():
        if k == "forbidden_contexts":
            fa = list(out.get("forbidden_contexts") or [])
            fb = list(v or [])
            merged = sorted(set(fa) | set(fb))
            out["forbidden_contexts"] = merged
            continue
        if k not in out:
            out[k] = v
        elif not params_equal(out[k], v):
            return None, f"separation parameter conflict on {k!r}"
    return out, None


def merge_parameters(
    kind: str, pa: dict | None, pb: dict | None
) -> tuple[dict | None, str | None, str]:
    """Returns (merged_params, error, rule_id)."""
    a = pa or {}
    b = pb or {}
    if params_equal(a, b):
        return dict(a), None, "R3"

    kind = kind or "other"
    if kind == "temporal":
        m, err = merge_temporal(a, b)
        return m, err, "R5-temporal"
    if kind == "authority":
        m, err = merge_authority(a, b)
        return m, err, "R5-authority"
    if kind == "boundedness":
        m, err = merge_boundedness(a, b)
        return m, err, "R5-boundedness"
    if kind == "freshness":
        m, err = merge_freshness(a, b)
        return m, err, "R5-freshness"
    if kind == "conservation":
        m, err = merge_conservation(a, b)
        return m, err, "R5-conservation"
    if kind == "separation":
        m, err = merge_separation(a, b)
        return m, err, "R5-separation"
    # other / unknown: no implicit merge
    return None, f"incompatible parameters for kind {kind!r} (no auto-merge)", "R4"


# ---------------------------------------------------------------------------
# Core compose
# ---------------------------------------------------------------------------

def load_pkg(path: str) -> dict[str, Any]:
    pkg = json.loads(Path(path).read_text(encoding="utf-8"))
    if pkg.get("format_version") != "genome-spec-v0":
        raise SystemExit(f"{path}: unsupported format_version {pkg.get('format_version')!r}")
    if not isinstance(pkg.get("invariants"), list):
        raise SystemExit(f"{path}: missing invariants array")
    return pkg


def compose(
    packages: list[dict[str, Any]],
    source_ids: list[str] | None = None,
) -> dict[str, Any]:
    """Compose n packages. Returns result dict with status Ok|Rejected."""
    n = len(packages)
    if n == 0:
        return {
            "status": "Rejected",
            "reasons": ["no packages to compose"],
            "ruleset": RULESET,
        }

    ids = source_ids or [f"gu_{i}" for i in range(n)]
    if len(ids) != n:
        raise SystemExit("--ids count must match number of packages")

    # R1 identity
    if n == 1:
        inv = packages[0]["invariants"]
        markers = [
            {
                "invariantName": inv_i["name"],
                "from": ids[0],
                "change": "inherited",
                "rule": "R1",
            }
            for inv_i in inv
            if isinstance(inv_i, dict) and "name" in inv_i
        ]
        composite_pkg = build_composite_package(
            inv, markers, packages, ids, packages[0].get("logic_binding")
        )
        return {
            "status": "Ok",
            "ruleset": RULESET,
            "inheritance": markers,
            "package": composite_pkg,
            "formalSpecHash": hash_package(composite_pkg),
            "reasons": [],
        }

    # Index: name → list of (source_id, invariant)
    by_name: dict[str, list[tuple[str, dict]]] = {}
    for pkg, sid in zip(packages, ids):
        for inv in pkg["invariants"]:
            if not isinstance(inv, dict) or "name" not in inv:
                return {
                    "status": "Rejected",
                    "reasons": [f"{sid}: invariant missing name"],
                    "ruleset": RULESET,
                }
            by_name.setdefault(inv["name"], []).append((sid, inv))

    result_invariants: list[dict] = []
    markers: list[dict] = []
    reasons: list[str] = []

    for name, entries in sorted(by_name.items()):
        if len(entries) == 1:
            # R2 independent union
            sid, inv = entries[0]
            result_invariants.append(dict(inv))
            markers.append(
                {
                    "invariantName": name,
                    "from": sid,
                    "change": "inherited",
                    "rule": "R2",
                }
            )
            continue

        # Multiple sources with same name — fold pairwise
        acc_sid, acc = entries[0]
        acc = dict(acc)
        origin_sids = [acc_sid]
        last_rule = "R3"
        change = "inherited"

        for sid, inv in entries[1:]:
            origin_sids.append(sid)
            inv = dict(inv)
            # kind must agree or reject
            if acc.get("kind") != inv.get("kind"):
                reasons.append(
                    f"{name}: kind mismatch {acc.get('kind')!r} vs {inv.get('kind')!r}"
                )
                return rejected(reasons)

            merged_params, err, rule = merge_parameters(
                str(acc.get("kind") or "other"),
                acc.get("parameters") if isinstance(acc.get("parameters"), dict) else {},
                inv.get("parameters") if isinstance(inv.get("parameters"), dict) else {},
            )
            if err:
                reasons.append(f"{name}: {err} ({rule}/R4)")
                return rejected(reasons)

            new_strength = stronger_strength(
                str(acc.get("strength", "required")),
                str(inv.get("strength", "required")),
            )
            if STRENGTH_RANK.get(new_strength, 0) > STRENGTH_RANK.get(
                str(acc.get("strength", "required")), 0
            ):
                change = "strengthened"

            if not params_equal(acc.get("parameters"), merged_params):
                if change != "strengthened":
                    change = "inherited"  # refined params still inheritance of both

            acc = {
                "name": name,
                "kind": acc.get("kind"),
                "parameters": merged_params,
                "strength": new_strength,
            }
            # notes: drop on composite unless identical
            na, nb = acc.get("notes"), inv.get("notes")
            if na and nb and na == nb:
                acc["notes"] = na
            last_rule = rule

        result_invariants.append(acc)
        markers.append(
            {
                "invariantName": name,
                "from": "+".join(origin_sids),
                "change": change,
                "rule": last_rule,
            }
        )

    logic_binding = {
        "kind": "composite",
        "value": ids,
        "description": f"Composition of {', '.join(ids)} under {RULESET}",
    }
    composite_pkg = build_composite_package(
        result_invariants, markers, packages, ids, logic_binding
    )
    return {
        "status": "Ok",
        "ruleset": RULESET,
        "inheritance": markers,
        "package": composite_pkg,
        "formalSpecHash": hash_package(composite_pkg),
        "reasons": [],
    }


def rejected(reasons: list[str]) -> dict[str, Any]:
    return {
        "status": "Rejected",
        "ruleset": RULESET,
        "inheritance": [],
        "package": None,
        "formalSpecHash": None,
        "reasons": reasons,
    }


def build_composite_package(
    invariants: list[dict],
    markers: list[dict],
    sources: list[dict],
    ids: list[str],
    logic_binding: dict | None,
) -> dict[str, Any]:
    parent_hashes = []
    for pkg in sources:
        parent_hashes.append(hash_package(pkg))

    return {
        "format_version": "genome-spec-v0",
        "invariants": invariants,
        "logic_binding": logic_binding
        or {"kind": "composite", "value": ids},
        "proof_obligations": [],
        "composition_context": {
            "ruleset": RULESET,
            "source_ids": ids,
            "source_hashes": parent_hashes,
            "inheritance": markers,
        },
        "meta": {
            "title": f"Composite ({'+'.join(ids)})",
            "composed_from": ids,
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="UTxO Genome composition engine (rules v0.1)"
    )
    parser.add_argument("packages", nargs="+", help="FormalSpec package JSON files")
    parser.add_argument(
        "--ids",
        help="Comma-separated source ids (default: gu_0, gu_1, …)",
    )
    parser.add_argument(
        "--write",
        metavar="FILE",
        help="Write composite package JSON on success",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Print full result JSON",
    )
    args = parser.parse_args()

    pkgs = [load_pkg(p) for p in args.packages]
    ids = [s.strip() for s in args.ids.split(",")] if args.ids else None
    result = compose(pkgs, ids)

    if result["status"] != "Ok":
        print("Rejected", file=sys.stderr)
        for r in result.get("reasons") or []:
            print(f"  - {r}", file=sys.stderr)
        if args.verbose:
            print(json.dumps(result, indent=2))
        sys.exit(1)

    if args.write:
        Path(args.write).write_text(
            json.dumps(result["package"], indent=2) + "\n", encoding="utf-8"
        )

    if args.verbose:
        # Do not dump entire package twice if writing
        out = {
            "status": result["status"],
            "ruleset": result["ruleset"],
            "formalSpecHash": result["formalSpecHash"],
            "inheritance": result["inheritance"],
            "package": result["package"],
        }
        print(json.dumps(out, indent=2))
    else:
        print(result["formalSpecHash"])


if __name__ == "__main__":
    main()
