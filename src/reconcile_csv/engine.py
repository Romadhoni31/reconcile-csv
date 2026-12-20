from __future__ import annotations

import csv
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _detect_delimiter(path: Path) -> str:
    return "\t" if path.suffix.lower() == ".tsv" else ","


def _index_file(path: Path, keys: list[str], delimiter: str | None = None) -> tuple[dict[tuple[str, ...], dict[str, str]], int]:
    resolved = path.expanduser().resolve()
    if not resolved.is_file():
        raise FileNotFoundError(f"File tidak ditemukan: {resolved}")

    sep = delimiter or _detect_delimiter(resolved)
    indexed: dict[tuple[str, ...], dict[str, str]] = {}
    dup_keys = 0

    with resolved.open("r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh, delimiter=sep)
        for row in reader:
            cleaned = {(k or "").strip(): (v or "").strip() for k, v in row.items()}
            key = tuple(cleaned.get(k, "") for k in keys)
            if key in indexed:
                dup_keys += 1
            else:
                indexed[key] = cleaned

    return indexed, dup_keys


def reconcile_files(
    left_path: Path,
    right_path: Path,
    keys: list[str],
    cols: list[str] | None = None,
    tolerance: float = 0.0,
    max_samples: int = 20,
) -> dict[str, Any]:
    left_map, left_dups = _index_file(left_path, keys)
    right_map, right_dups = _index_file(right_path, keys)

    left_keys = set(left_map.keys())
    right_keys = set(right_map.keys())

    only_left = sorted(left_keys - right_keys)
    only_right = sorted(right_keys - left_keys)
    common = sorted(left_keys & right_keys)

    compare_cols = cols or sorted(
        (set(next(iter(left_map.values())).keys()) if left_map else set())
        & (set(next(iter(right_map.values())).keys()) if right_map else set())
        - set(keys)
    )

    mismatches: list[dict[str, Any]] = []
    for k in common:
        lr = left_map[k]
        rr = right_map[k]
        for c in compare_cols:
            lv = lr.get(c, "")
            rv = rr.get(c, "")
            if lv == rv:
                continue
            try:
                diff = abs(float(lv) - float(rv))
                if diff <= tolerance:
                    continue
                mismatches.append({"key": list(k), "column": c, "left": lv, "right": rv, "diff": round(diff, 6)})
            except ValueError:
                mismatches.append({"key": list(k), "column": c, "left": lv, "right": rv})

    has_fail = bool(only_left or only_right or mismatches)
    has_warn = bool(left_dups or right_dups)

    if has_fail:
        status, exit_code = "FAIL", 2
    elif has_warn:
        status, exit_code = "WARN", 1
    else:
        status, exit_code = "OK", 0

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "left": str(left_path.expanduser().resolve()),
        "right": str(right_path.expanduser().resolve()),
        "keys": keys,
        "status": status,
        "exit_code": exit_code,
        "counts": {
            "left_rows": len(left_map),
            "right_rows": len(right_map),
            "only_left": len(only_left),
            "only_right": len(only_right),
            "mismatches": len(mismatches),
            "left_dup_keys": left_dups,
            "right_dup_keys": right_dups,
        },
        "samples": {
            "only_left": [list(k) for k in only_left[:max_samples]],
            "only_right": [list(k) for k in only_right[:max_samples]],
            "mismatches": mismatches[:max_samples],
        },
    }
