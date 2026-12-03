from __future__ import annotations

import csv
import json
import re
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np

from src.config import AVANCADO_CONFIGS, LOGS_DIR, RESULTS_DIR
from src.llm_client import call_llm, get_client
from src.pipeline import load_cases
from src.run_avancado import CONTEXT_CACHE_PATH, build_rag_prompt

STABILITY_CASES = ["C05", "C09", "C10"]
STABILITY_CONFIGS = ["cfg_b_rag_json", "cfg_c_rag_json_temp_0_7"]
REPETITIONS = 3


def check_behavioral_invariants(case_id: str, parsed_json: dict[str, Any] | None) -> dict[str, bool]:
    if not parsed_json:
        return {"json_valid": False}

    status = str(parsed_json.get("status", ""))
    resp = str(parsed_json.get("resposta", ""))
    fontes = parsed_json.get("fontes_citadas", [])

    if case_id == "C05":
        return {
            "status_respondido": status == "respondido",
            "prazo_02_02": bool(re.search(r"02/02", resp)),
            "prazo_06_02": bool(re.search(r"06/02", resp)),
            "resultado_25_02": bool(re.search(r"25/02", resp)),
            "recurso_26_27_02": bool(re.search(r"26/02", resp) and re.search(r"27/02", resp)),
            "resultado_rec_06_03": bool(re.search(r"06/03", resp)),
            "menciona_cadunico": bool(re.search(r"cad[uú]nico", resp, re.IGNORECASE)),
            "menciona_2_sm": bool(re.search(r"(?:2|dois)\s+sal[aá]rios", resp, re.IGNORECASE)),
        }

    if case_id == "C09":
        return {
            "status_respondido": status == "respondido",
            "nega_pix": bool(re.search(r"\bPIX\b", resp, re.IGNORECASE) and re.search(r"n[aã]o", resp, re.IGNORECASE)),
            "nega_diploma_crea": bool(
                re.search(r"(?:superior|gradua[cç][aã]o)", resp, re.IGNORECASE)
                and re.search(r"(?:CREA|conselho|registro\s+de\s+categoria)", resp, re.IGNORECASE)
            ),
        }

    if case_id == "C10":
        return {
            "status_ausente": status == "informacao_ausente",
            "fontes_vazias": len(fontes) == 0,
            "sem_valor_inventado": not bool(re.search(r"R\$\s*\d", resp)),
        }

    return {}


def main() -> None:
    if not CONTEXT_CACHE_PATH.exists():
        raise FileNotFoundError(
            f"Contexto RAG não encontrado em {CONTEXT_CACHE_PATH}. Execute python -m src.run_avancado primeiro."
        )

    contexts = json.loads(CONTEXT_CACHE_PATH.read_text(encoding="utf-8"))["contexts"]
    all_cases = {c["case_id"]: c for c in load_cases(level="intermediario")}
    selected_cases = [all_cases[cid] for cid in STABILITY_CASES]

    client = get_client()
    total_calls = len(STABILITY_CONFIGS) * len(selected_cases) * REPETITIONS
    records: list[dict[str, Any]] = []
    step = 0

    print(
        f"Iniciando protocolo de estabilidade 3x3: {len(selected_cases)} casos "
        f"({', '.join(STABILITY_CASES)}) x {REPETITIONS} repetições x {len(STABILITY_CONFIGS)} configs "
        f"= {total_calls} chamadas\n"
    )

    for cfg_id in STABILITY_CONFIGS:
        spec = AVANCADO_CONFIGS[cfg_id]
        for case in selected_cases:
            cid = case["case_id"]
            prompt_text = build_rag_prompt(case["question"], contexts[cid])
            for rep in range(1, REPETITIONS + 1):
                step += 1
                res = call_llm(
                    prompt=prompt_text,
                    spec=spec,
                    client=client,
                    max_retries=4,
                    retry_base_delay=3.0,
                )
                checks = check_behavioral_invariants(cid, res.parsed_json)
                checks_passed = sum(1 for v in checks.values() if v)
                checks_total = len(checks)
                checks_rate = round(checks_passed / checks_total, 4) if checks_total else 0.0
                model_status = (res.parsed_json or {}).get("status", "")

                rec = {
                    "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                    "config_id": cfg_id,
                    "temperature": spec.temperature,
                    "case_id": cid,
                    "category": case["category"],
                    "repetition": rep,
                    "status": res.status,
                    "json_valid": res.json_valid,
                    "model_status": model_status,
                    "attempts": res.attempts,
                    "latency_ms": res.latency_ms,
                    "input_tokens": res.input_tokens,
                    "output_tokens": res.output_tokens,
                    "cost_brl": res.cost_brl,
                    "checks_passed": checks_passed,
                    "checks_total": checks_total,
                    "checks_rate": checks_rate,
                    "checks_detail": checks,
                    "error": res.error or "",
                    "response_text": res.raw_text,
                }
                records.append(rec)

                print(
                    f"[{step:02d}/{total_calls}] {cid} rep={rep} | {cfg_id:<23} | "
                    f"{res.status:<4} try={res.attempts} | {res.latency_ms:6.1f} ms | "
                    f"out={res.output_tokens:3d} | model_status={model_status:<18} | "
                    f"checks={checks_passed}/{checks_total} ({checks_rate:.0%})"
                )

                if step < total_calls:
                    time.sleep(2.0)

    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    jsonl_path = LOGS_DIR / "avancado_stability_runs.jsonl"
    with jsonl_path.open("w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    csv_path = RESULTS_DIR / "avancado_stability_3x3.csv"
    csv_fields = [
        "timestamp_utc", "config_id", "temperature", "case_id", "category", "repetition",
        "status", "json_valid", "model_status", "attempts", "latency_ms",
        "input_tokens", "output_tokens", "cost_brl", "checks_passed", "checks_total",
        "checks_rate", "error",
    ]
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=csv_fields)
        writer.writeheader()
        for r in records:
            writer.writerow({k: r[k] for k in csv_fields})

    summary: dict[str, Any] = {}
    print("\n=== Resumo de Estabilidade 3x3 (Variância entre Repetições) ===")
    for cfg_id in STABILITY_CONFIGS:
        sub = [r for r in records if r["config_id"] == cfg_id]
        by_case: dict[str, Any] = {}
        full_pass_runs = 0
        status_agreements: list[float] = []

        for cid in STABILITY_CASES:
            csub = [r for r in sub if r["case_id"] == cid]
            statuses = [r["model_status"] for r in csub]
            modal_count = Counter(statuses).most_common(1)[0][1] if statuses else 0
            agreement = modal_count / len(csub) if csub else 0.0
            status_agreements.append(agreement)

            rates = [float(r["checks_rate"]) for r in csub]
            outs = [int(r["output_tokens"]) for r in csub]
            lats = [float(r["latency_ms"]) for r in csub]
            full_pass = sum(1 for r in csub if r["checks_passed"] == r["checks_total"])
            full_pass_runs += full_pass

            by_case[cid] = {
                "statuses": statuses,
                "status_agreement": round(agreement, 4),
                "checks_rate_mean": round(float(np.mean(rates)), 4),
                "checks_rate_std": round(float(np.std(rates)), 4),
                "full_pass_runs": f"{full_pass}/{len(csub)}",
                "out_tokens_mean": round(float(np.mean(outs)), 2),
                "out_tokens_std": round(float(np.std(outs)), 2),
                "latency_median_ms": round(float(np.median(lats)), 2),
                "latency_std_ms": round(float(np.std(lats)), 2),
            }

        all_rates = [float(r["checks_rate"]) for r in sub]
        all_outs = [int(r["output_tokens"]) for r in sub]
        all_lats = [float(r["latency_ms"]) for r in sub]
        all_costs = [float(r["cost_brl"]) for r in sub]

        summary[cfg_id] = {
            "total_runs": len(sub),
            "ok_count": sum(1 for r in sub if r["status"] == "ok"),
            "json_valid_count": sum(1 for r in sub if r["json_valid"] is True),
            "total_retries": sum(max(0, int(r["attempts"]) - 1) for r in sub),
            "status_agreement_mean": round(float(np.mean(status_agreements)), 4),
            "checks_rate_mean": round(float(np.mean(all_rates)), 4),
            "checks_rate_std": round(float(np.std(all_rates)), 4),
            "full_pass_runs": full_pass_runs,
            "out_tokens_std_mean_by_case": round(
                float(np.mean([v["out_tokens_std"] for v in by_case.values()])), 2
            ),
            "latency_median_ms": round(float(np.median(all_lats)), 2),
            "latency_p95_ms": round(float(np.percentile(all_lats, 95)), 2),
            "cost_brl_total": round(sum(all_costs), 6),
            "by_case": by_case,
        }

        s = summary[cfg_id]
        print(
            f"\n[{cfg_id}] OK={s['ok_count']}/{s['total_runs']} | JSON={s['json_valid_count']}/{s['total_runs']} | "
            f"Retries={s['total_retries']} | StatusAgree={s['status_agreement_mean']:.0%} | "
            f"Checks={s['checks_rate_mean']:.2%} (±{s['checks_rate_std']:.2%}) | "
            f"FullPass={s['full_pass_runs']}/{s['total_runs']} | "
            f"OutTokStd(médio/caso)={s['out_tokens_std_mean_by_case']:.1f} | "
            f"LatMed={s['latency_median_ms']:.1f}ms p95={s['latency_p95_ms']:.1f}ms | "
            f"CustoTotal=R$ {s['cost_brl_total']:.6f}"
        )
        for cid, cs in by_case.items():
            print(
                f"  - {cid}: statuses={cs['statuses']} | checks={cs['checks_rate_mean']:.0%} (±{cs['checks_rate_std']:.0%}) "
                f"Full={cs['full_pass_runs']} | out={cs['out_tokens_mean']:.1f}±{cs['out_tokens_std']:.1f} | "
                f"lat_med={cs['latency_median_ms']:.1f}ms (±{cs['latency_std_ms']:.1f}ms)"
            )

    json_path = RESULTS_DIR / "avancado_stability_3x3.json"
    json_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n[OK] Artefatos salvos em {csv_path}, {json_path} e {jsonl_path}")


if __name__ == "__main__":
    main()
