from __future__ import annotations

import csv
from pathlib import Path

import pytest

from src.audit_summary import scan_logs_for_secrets, summarize_evaluated_csv


def test_summarize_evaluated_csv_success(tmp_path: Path) -> None:
    csv_file = tmp_path / "test_evaluated.csv"
    fieldnames = [
        "config_id",
        "status",
        "score_weighted_0_3",
        "latency_ms",
        "cost_brl",
        "attempts",
    ]
    rows = [
        {
            "config_id": "cfg_a_texto_livre",
            "status": "ok",
            "score_weighted_0_3": "2.5",
            "latency_ms": "1000.0",
            "cost_brl": "0.002",
            "attempts": "1",
        },
        {
            "config_id": "cfg_a_texto_livre",
            "status": "ok",
            "score_weighted_0_3": "2.0",
            "latency_ms": "2000.0",
            "cost_brl": "0.004",
            "attempts": "2",
        },
        {
            "config_id": "cfg_b_json_estruturado",
            "status": "error",
            "score_weighted_0_3": "0.0",
            "latency_ms": "500.0",
            "cost_brl": "0.0",
            "attempts": "1",
        },
    ]

    with csv_file.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    summary = summarize_evaluated_csv(csv_file)

    assert "cfg_a_texto_livre" in summary
    assert "cfg_b_json_estruturado" in summary

    cfg_a = summary["cfg_a_texto_livre"]
    assert cfg_a["total_cases"] == 2
    assert cfg_a["ok_count"] == 2
    assert cfg_a["avg_score_all"] == pytest.approx(2.25)
    assert cfg_a["avg_score_ok"] == pytest.approx(2.25)
    assert cfg_a["latency_median_ms"] == 1500.0
    assert cfg_a["latency_max_ms"] == 2000.0
    assert cfg_a["total_retries"] == 1  # 2 attempts - 1 = 1 retry
    assert cfg_a["cost_brl_total"] == pytest.approx(0.006)
    assert cfg_a["cost_brl_avg_ok"] == pytest.approx(0.003)

    cfg_b = summary["cfg_b_json_estruturado"]
    assert cfg_b["total_cases"] == 1
    assert cfg_b["ok_count"] == 0
    assert cfg_b["avg_score_all"] == 0.0
    assert cfg_b["avg_score_ok"] == 0.0
    assert cfg_b["total_retries"] == 0


def test_summarize_evaluated_csv_missing_columns(tmp_path: Path) -> None:
    csv_file = tmp_path / "invalid_evaluated.csv"
    fieldnames = ["config_id", "status"]  # Missing score_weighted_0_3, latency_ms, cost_brl
    rows = [{"config_id": "cfg_a", "status": "ok"}]

    with csv_file.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    with pytest.raises(ValueError, match="Missing required columns"):
        summarize_evaluated_csv(csv_file)


def test_scan_logs_for_secrets_clean(tmp_path: Path) -> None:
    logs_dir = tmp_path / "logs"
    logs_dir.mkdir()
    log_file = logs_dir / "clean_runs.jsonl"
    log_file.write_text('{"event": "start", "message": "hello world"}\n', encoding="utf-8")

    findings = scan_logs_for_secrets(logs_dir)
    assert findings == []


def test_scan_logs_for_secrets_found(tmp_path: Path) -> None:
    logs_dir = tmp_path / "logs"
    logs_dir.mkdir()
    log_file = logs_dir / "leaky_runs.jsonl"
    log_file.write_text(
        '{"event": "start"}\n{"error": "API key used: AIzaSyFakeKey1234567890abcdef"}\n',
        encoding="utf-8",
    )

    findings = scan_logs_for_secrets(logs_dir)
    assert len(findings) > 0
    assert any("AIza" in f for f in findings)
