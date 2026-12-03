from __future__ import annotations

import csv
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from src.config import CASES_DIR, CONFIGS, LOGS_DIR, RESULTS_DIR
from src.llm_client import call_llm, get_client


def load_basico_cases() -> list[dict]:
    cases_path = CASES_DIR / "test_cases.json"
    all_cases = json.loads(cases_path.read_text(encoding="utf-8"))
    return [c for c in all_cases if c.get("level_min") == "basico"]


def main() -> None:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    cases = load_basico_cases()
    client = get_client()

    jsonl_path = LOGS_DIR / "basico_runs.jsonl"
    csv_path = RESULTS_DIR / "basico_results.csv"
    review_md_path = RESULTS_DIR / "basico_responses_review.md"

    records: list[dict] = []
    total_runs = len(cases) * len(CONFIGS)
    step = 0

    print(f"Iniciando execução Nível Básico (sem RAG): {len(cases)} casos x {len(CONFIGS)} configs = {total_runs} chamadas\n")

    for spec in CONFIGS.values():
        for case in cases:
            step += 1
            res = call_llm(prompt=case["question"], spec=spec, client=client)
            rec = {
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                "level": "p2-basico",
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
                "latency_ms": res.latency_ms,
                "input_tokens": res.input_tokens,
                "output_tokens": res.output_tokens,
                "total_tokens": res.total_tokens,
                "cost_usd": res.cost_usd,
                "cost_brl": res.cost_brl,
                "error": res.error or "",
                "response_text": res.raw_text,
            }
            records.append(rec)
            print(
                f"[{step:02d}/{total_runs}] {case['case_id']} | {spec.config_id:<22} | "
                f"{res.status:<12} | {res.latency_ms:7.1f} ms | "
                f"in={res.input_tokens:4d} out={res.output_tokens:4d} | R$ {res.cost_brl:.6f}"
            )
            if step < total_runs:
                time.sleep(1.5)

    # 1. Salvar JSONL (logs estruturados)
    with jsonl_path.open("w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    # 2. Salvar CSV (tabela operacional)
    fieldnames = [
        "timestamp_utc", "level", "case_id", "category", "config_id", "model",
        "temperature", "top_p", "max_output_tokens", "output_format",
        "status", "json_valid", "latency_ms", "input_tokens", "output_tokens",
        "total_tokens", "cost_usd", "cost_brl", "error", "response_text",
    ]
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for rec in records:
            writer.writerow({k: rec[k] for k in fieldnames})

    # 3. Salvar Markdown para revisão e pontuação pela rubrica
    md_lines = ["# Revisão das Respostas — Nível Básico (`p2-basico`, sem RAG)\n"]
    for case in cases:
        md_lines.append(f"## {case['case_id']} ({case['category']})\n")
        md_lines.append(f"**Pergunta:** {case['question']}\n")
        md_lines.append("**Fatos esperados (gabarito oficial):**")
        for fact in case["expected_facts"]:
            md_lines.append(f"- {fact}")
        md_lines.append("")
        for spec_id in CONFIGS:
            rec = next(r for r in records if r["case_id"] == case["case_id"] and r["config_id"] == spec_id)
            md_lines.append(
                f"### {spec_id} | status={rec['status']} | {rec['latency_ms']} ms | "
                f"in={rec['input_tokens']} / out={rec['output_tokens']} | R$ {rec['cost_brl']:.6f}"
            )
            md_lines.append("```")
            md_lines.append(rec["response_text"] or f"[ERRO] {rec['error']}")
            md_lines.append("```\n")
    review_md_path.write_text("\n".join(md_lines), encoding="utf-8")

    # 4. Resumo operacional por configuração
    print("\n=== Resumo Operacional (p2-basico) ===")
    for spec_id in CONFIGS:
        subset = [r for r in records if r["config_id"] == spec_id]
        latencies = [r["latency_ms"] for r in subset]
        ok_count = sum(1 for r in subset if r["status"] == "ok")
        in_sum = sum(r["input_tokens"] for r in subset)
        out_sum = sum(r["output_tokens"] for r in subset)
        brl_sum = sum(r["cost_brl"] for r in subset)
        print(
            f"- {spec_id:<22} | ok={ok_count}/{len(subset)} | "
            f"lat mediana={np.median(latencies):.1f} ms | p95={np.percentile(latencies, 95):.1f} ms | "
            f"in={in_sum} out={out_sum} | custo total=R$ {brl_sum:.6f}"
        )
    print(f"\nArquivos gerados:\n - {jsonl_path}\n - {csv_path}\n - {review_md_path}")


if __name__ == "__main__":
    main()
