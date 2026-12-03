from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path
from typing import Any

import numpy as np

from src.config import RESULTS_DIR, LOGS_DIR

REQUIRED_COLUMNS = {"config_id", "status", "score_weighted_0_3", "latency_ms", "cost_brl"}

SECRET_PATTERNS = [
    re.compile(r"AIza[0-9A-Za-z\-_]{20,}"),
    re.compile(r"GEMINI_API_KEY\s*[:=]\s*\S+", re.IGNORECASE),
    re.compile(r"Bearer\s+[A-Za-z0-9\-_.~+/-]+", re.IGNORECASE),
    re.compile(r"sk-[a-zA-Z0-9]{20,}", re.IGNORECASE),
    re.compile(r"api[_-]?key\s*[:=]\s*['\"]?[A-Za-z0-9\-_]{16,}", re.IGNORECASE),
]


def summarize_evaluated_csv(csv_path: Path) -> dict[str, dict[str, Any]]:
    """Reads an evaluated CSV file, validates required columns, and returns a summary

    dict grouped by config_id with metrics:
    - total_cases
    - ok_count
    - avg_score_all
    - avg_score_ok
    - latency_median_ms
    - latency_p95_ms
    - latency_max_ms
    - total_retries
    - cost_brl_total
    - cost_brl_avg_ok
    """
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    with csv_path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fieldnames = set(reader.fieldnames or [])
        missing = REQUIRED_COLUMNS - fieldnames
        if missing:
            raise ValueError(f"Missing required columns in CSV {csv_path.name}: {sorted(missing)}")

        rows = list(reader)

    if not rows:
        return {}

    # Extract all unique config_ids
    config_ids = sorted(list({r["config_id"] for r in rows}))
    summary: dict[str, dict[str, Any]] = {}

    for cfg_id in config_ids:
        subset = [r for r in rows if r["config_id"] == cfg_id]
        if not subset:
            continue

        ok_subset = [r for r in subset if r["status"] == "ok"]
        scores_all = [float(r["score_weighted_0_3"]) for r in subset]
        scores_ok = [float(r["score_weighted_0_3"]) for r in ok_subset]
        latencies = [float(r["latency_ms"]) for r in subset]
        costs = [float(r["cost_brl"]) for r in subset]
        costs_ok = [float(r["cost_brl"]) for r in ok_subset]

        total_cases = len(subset)
        ok_count = len(ok_subset)
        avg_score_all = round(float(np.mean(scores_all)), 4) if scores_all else 0.0
        avg_score_ok = round(float(np.mean(scores_ok)), 4) if scores_ok else 0.0

        latency_median_ms = round(float(np.median(latencies)), 2) if latencies else 0.0
        latency_p95_ms = round(float(np.percentile(latencies, 95)), 2) if latencies else 0.0
        latency_max_ms = round(float(np.max(latencies)), 2) if latencies else 0.0

        # Calculate total retries if 'attempts' column exists, otherwise 0
        total_retries = sum(
            max(0, int(r.get("attempts", 1)) - 1) for r in subset if r.get("attempts") not in (None, "")
        )

        cost_brl_total = round(sum(costs), 8) if costs else 0.0
        cost_brl_avg_ok = round(sum(costs_ok) / len(costs_ok), 8) if costs_ok else 0.0

        summary[cfg_id] = {
            "total_cases": total_cases,
            "ok_count": ok_count,
            "avg_score_all": avg_score_all,
            "avg_score_ok": avg_score_ok,
            "latency_median_ms": latency_median_ms,
            "latency_p95_ms": latency_p95_ms,
            "latency_max_ms": latency_max_ms,
            "total_retries": total_retries,
            "cost_brl_total": cost_brl_total,
            "cost_brl_avg_ok": cost_brl_avg_ok,
        }

    return summary


def scan_logs_for_secrets(logs_dir: Path) -> list[str]:
    """Scans all .jsonl files in logs_dir for potential API keys or secrets

    using regex patterns, returning a list of occurrence descriptions.
    """
    findings: list[str] = []
    if not logs_dir.exists() or not logs_dir.is_dir():
        return findings

    for jsonl_path in sorted(logs_dir.glob("*.jsonl")):
        try:
            with jsonl_path.open("r", encoding="utf-8") as f:
                for line_num, line in enumerate(f, start=1):
                    for pattern in SECRET_PATTERNS:
                        if pattern.search(line):
                            findings.append(
                                f"{jsonl_path.name}:{line_num}: potential secret detected matching pattern {pattern.pattern}"
                            )
                            break  # one finding per line is enough
        except Exception as exc:
            findings.append(f"{jsonl_path.name}: error reading file: {exc}")

    return findings


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Audit summary and secret scanner for evaluation CSVs and execution logs."
    )
    parser.add_argument(
        "--csv",
        type=Path,
        default=RESULTS_DIR / "intermediario_evaluated.csv",
        help="Path to evaluated CSV file",
    )
    parser.add_argument(
        "--logs-dir",
        type=Path,
        default=LOGS_DIR,
        help="Path to directory containing .jsonl logs",
    )
    args = parser.parse_args()

    try:
        summary = summarize_evaluated_csv(args.csv)
    except Exception as exc:
        summary = {"error": str(exc)}

    secrets = scan_logs_for_secrets(args.logs_dir)

    output = {
        "csv_path": str(args.csv),
        "summary": summary,
        "secrets_scan": {
            "logs_dir": str(args.logs_dir),
            "secrets_found": secrets,
            "clean": len(secrets) == 0,
        },
    }

    print(json.dumps(output, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
