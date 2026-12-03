from __future__ import annotations

import csv
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

import numpy as np

from src.config import (
    CASES_DIR,
    MAX_RETRIES,
    REQUEST_INTERVAL_SEC,
    RESULTS_DIR,
    RETRY_BASE_DELAY_SEC,
    SYSTEM_INSTRUCTION_BASE,
    GenerationConfigSpec,
)
from src.llm_client import call_llm, get_client

CODE_FENCE = chr(96) * 3


def load_cases(
    level: str = "intermediario",
    cases_path: Path | None = None,
) -> list[dict[str, Any]]:
    path = cases_path or (CASES_DIR / "test_cases.json")
    all_cases = json.loads(path.read_text(encoding="utf-8"))
    if level == "basico":
        return [c for c in all_cases if c.get("level_min") == "basico"]
    if level == "intermediario":
        return [c for c in all_cases if c.get("level_min") in {"basico", "intermediario"}]
    return all_cases


class CheckpointStore:
    """Persiste resultados parciais em JSONL para permitir retomada segura."""

    def __init__(self, checkpoint_path: Path) -> None:
        self.checkpoint_path = checkpoint_path
        self.checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
        self._records: dict[tuple[str, str], dict[str, Any]] = {}
        self._load()

    def _load(self) -> None:
        if not self.checkpoint_path.exists():
            return
        for line in self.checkpoint_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            key = (rec["config_id"], rec["case_id"])
            self._records[key] = rec

    def get(self, config_id: str, case_id: str) -> dict[str, Any] | None:
        return self._records.get((config_id, case_id))

    def has_ok(self, config_id: str, case_id: str) -> bool:
        rec = self.get(config_id, case_id)
        return rec is not None and rec.get("status") == "ok"

    def save_record(self, record: dict[str, Any]) -> None:
        key = (record["config_id"], record["case_id"])
        self._records[key] = record
        with self.checkpoint_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")


def compute_operational_summary(
    records: list[dict[str, Any]],
    config_ids: list[str],
) -> dict[str, dict[str, Any]]:
    summary: dict[str, dict[str, Any]] = {}
    for cfg_id in config_ids:
        subset = [r for r in records if r["config_id"] == cfg_id]
        if not subset:
            continue
        latencies = [float(r["latency_ms"]) for r in subset]
        ok_rows = [r for r in subset if r["status"] == "ok"]
        json_rows = [r for r in subset if r["json_valid"] is not None]
        json_valid_count = sum(1 for r in json_rows if r["json_valid"] is True)
        total_retries = sum(max(0, int(r.get("attempts", 1)) - 1) for r in subset)
        in_sum = sum(int(r["input_tokens"]) for r in subset)
        out_sum = sum(int(r["output_tokens"]) for r in subset)
        brl_sum = round(sum(float(r["cost_brl"]) for r in subset), 8)
        avg_brl_ok = round(
            sum(float(r["cost_brl"]) for r in ok_rows) / len(ok_rows), 8
        ) if ok_rows else 0.0

        summary[cfg_id] = {
            "total_cases": len(subset),
            "ok_count": len(ok_rows),
            "error_count": len(subset) - len(ok_rows),
            "json_valid_count": json_valid_count if json_rows else None,
            "json_checked_count": len(json_rows) if json_rows else None,
            "total_retries": total_retries,
            "latency_median_ms": round(float(np.median(latencies)), 2),
            "latency_p95_ms": round(float(np.percentile(latencies, 95)), 2),
            "latency_max_ms": round(float(np.max(latencies)), 2),
            "input_tokens_total": in_sum,
            "output_tokens_total": out_sum,
            "cost_brl_total": brl_sum,
            "cost_brl_avg_ok": avg_brl_ok,
        }
    return summary


def export_artifacts(
    run_name: str,
    level_label: str,
    cases: list[dict[str, Any]],
    configs: dict[str, GenerationConfigSpec],
    records: list[dict[str, Any]],
    results_dir: Path,
    context_label: str = "sem RAG",
) -> dict[str, Path]:
    logs_dir = results_dir / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    results_dir.mkdir(parents=True, exist_ok=True)

    jsonl_path = logs_dir / f"{run_name}_runs.jsonl"
    csv_path = results_dir / f"{run_name}_results.csv"
    review_md_path = results_dir / f"{run_name}_responses_review.md"

    with jsonl_path.open("w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    fieldnames = [
        "timestamp_utc", "level", "case_id", "category", "config_id", "model",
        "temperature", "top_p", "max_output_tokens", "output_format",
        "status", "json_valid", "attempts", "latency_ms", "total_elapsed_ms",
        "input_tokens", "output_tokens", "total_tokens", "cost_usd", "cost_brl",
        "error", "retry_errors", "response_text",
    ]
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for rec in records:
            row = {k: rec.get(k, "") for k in fieldnames}
            if isinstance(row["retry_errors"], list):
                row["retry_errors"] = " | ".join(row["retry_errors"])
            writer.writerow(row)

    md_lines = [f"# Revisão das Respostas — {level_label} ({context_label})\n"]
    for case in cases:
        md_lines.append(f"## {case['case_id']} ({case['category']})\n")
        md_lines.append(f"**Pergunta:** {case['question']}\n")
        md_lines.append("**Fatos esperados (gabarito oficial):**")
        for fact in case["expected_facts"]:
            md_lines.append(f"- {fact}")
        md_lines.append("")
        for spec_id in configs:
            rec = next(
                r for r in records
                if r["case_id"] == case["case_id"] and r["config_id"] == spec_id
            )
            md_lines.append(
                f"### {spec_id} | status={rec['status']} | attempts={rec['attempts']} | "
                f"{rec['latency_ms']} ms | in={rec['input_tokens']} / out={rec['output_tokens']} | "
                f"R$ {rec['cost_brl']:.6f}"
            )
            md_lines.append(CODE_FENCE)
            md_lines.append(rec["response_text"] or f"[ERRO] {rec['error']}")
            md_lines.append(f"{CODE_FENCE}\n")
    review_md_path.write_text("\n".join(md_lines), encoding="utf-8")

    return {
        "jsonl": jsonl_path,
        "csv": csv_path,
        "review_md": review_md_path,
    }


def execute_experiment(
    run_name: str,
    level_label: str,
    cases: list[dict[str, Any]],
    configs: dict[str, GenerationConfigSpec],
    client: Any | None = None,
    results_dir: Path | None = None,
    resume: bool = True,
    max_retries: int = MAX_RETRIES,
    retry_base_delay: float = RETRY_BASE_DELAY_SEC,
    request_interval: float = REQUEST_INTERVAL_SEC,
    sleep_fn: Callable[[float], None] = time.sleep,
    system_instruction: str = SYSTEM_INSTRUCTION_BASE,
    verbose: bool = True,
    prompt_builder: Callable[[dict[str, Any]], str] | None = None,
    case_metadata_fn: Callable[[dict[str, Any]], dict[str, Any]] | None = None,
    context_label: str = "sem RAG",
) -> dict[str, Any]:
    out_dir = results_dir or RESULTS_DIR
    checkpoint_path = out_dir / "checkpoints" / f"{run_name}_checkpoint.jsonl"
    if not resume and checkpoint_path.exists():
        checkpoint_path.unlink()

    store = CheckpointStore(checkpoint_path)
    active_client = client or get_client()

    total_runs = len(cases) * len(configs)
    ordered_records: list[dict[str, Any]] = []
    resumed_count = 0
    executed_count = 0
    step = 0

    if verbose:
        print(
            f"Iniciando {level_label} ({run_name}): "
            f"{len(cases)} casos x {len(configs)} configs = {total_runs} execuções "
            f"(resume={resume}, max_retries={max_retries})\n"
        )

    for spec in configs.values():
        for case in cases:
            step += 1
            if resume and store.has_ok(spec.config_id, case["case_id"]):
                rec = store.get(spec.config_id, case["case_id"])
                assert rec is not None
                ordered_records.append(rec)
                resumed_count += 1
                if verbose:
                    print(
                        f"[{step:02d}/{total_runs}] {case['case_id']} | {spec.config_id:<22} | "
                        f"CACHE/OK     | {rec['latency_ms']:7.1f} ms | "
                        f"in={rec['input_tokens']:4d} out={rec['output_tokens']:4d} | "
                        f"R$ {rec['cost_brl']:.6f}"
                    )
                continue

            prompt_text = prompt_builder(case) if prompt_builder else case["question"]
            res = call_llm(
                prompt=prompt_text,
                spec=spec,
                system_instruction=system_instruction,
                client=active_client,
                max_retries=max_retries,
                retry_base_delay=retry_base_delay,
                sleep_fn=sleep_fn,
            )
            rec = {
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                "level": level_label,
                "case_id": case["case_id"],
                "category": case["category"],
                "expected_behavior": case["expected_behavior"],
                "config_id": spec.config_id,
                "model": spec.model,
                "temperature": spec.temperature,
                "top_p": spec.top_p,
                "max_output_tokens": spec.max_output_tokens,
                "output_format": spec.output_format,
                "status": res.status,
                "json_valid": res.json_valid,
                "attempts": res.attempts,
                "latency_ms": res.latency_ms,
                "total_elapsed_ms": res.total_elapsed_ms,
                "input_tokens": res.input_tokens,
                "output_tokens": res.output_tokens,
                "total_tokens": res.total_tokens,
                "cost_usd": res.cost_usd,
                "cost_brl": res.cost_brl,
                "error": res.error or "",
                "retry_errors": res.retry_errors,
                "response_text": res.raw_text,
            }
            if case_metadata_fn:
                rec.update(case_metadata_fn(case))
            store.save_record(rec)
            ordered_records.append(rec)
            executed_count += 1

            if verbose:
                print(
                    f"[{step:02d}/{total_runs}] {case['case_id']} | {spec.config_id:<22} | "
                    f"{res.status:<12} | try={res.attempts} | {res.latency_ms:7.1f} ms | "
                    f"in={res.input_tokens:4d} out={res.output_tokens:4d} | "
                    f"R$ {res.cost_brl:.6f}"
                )

            if step < total_runs and request_interval > 0:
                sleep_fn(request_interval)

    artifacts = export_artifacts(
        run_name=run_name,
        level_label=level_label,
        cases=cases,
        configs=configs,
        records=ordered_records,
        results_dir=out_dir,
        context_label=context_label,
    )
    summary = compute_operational_summary(ordered_records, list(configs.keys()))

    return {
        "records": ordered_records,
        "summary": summary,
        "artifacts": {**artifacts, "checkpoint": checkpoint_path},
        "executed_now": executed_count,
        "resumed_from_checkpoint": resumed_count,
    }
