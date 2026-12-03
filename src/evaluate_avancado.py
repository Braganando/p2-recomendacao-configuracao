from __future__ import annotations

import csv
import json
import re
from pathlib import Path
from typing import Any

import numpy as np

from src.config import CASES_DIR, RESULTS_DIR

# Pontuação auditada pela rubrica a priori (F: 0.50, E: 0.30, C: 0.20)
# Formato: (case_id, config_id): (F, E, C, truncated, note)
EVALUATIONS: dict[tuple[str, str], tuple[int, int, int, bool, str]] = {
    # --- cfg_a_rag_texto ---
    ("C01", "cfg_a_rag_texto"): (
        2, 3, 3, False,
        "Acertou taxa (R$ 47,50), prazo final (11/03 23h59) e boleto (12/03 + 2a via); omitiu data inicial (02/02/2026)."
    ),
    ("C02", "cfg_a_rag_texto"): (
        3, 3, 3, False,
        "Completo: 26/04/2026, portoes 12h-12h40, inicio 13h, 5h (min. 2h), 56 questoes por disciplina + redacao e fontes."
    ),
    ("C03", "cfg_a_rag_texto"): (
        2, 3, 3, False,
        "Acertou datas e horarios (10h-18h) das 3 chamadas; abstencao honesta sobre canal SEI/PDF-JPEG (lacuna de retrieval)."
    ),
    ("C04", "cfg_a_rag_texto"): (
        3, 3, 3, False,
        "Completo: 3%/10%/13%, vedacao a Sistema S/fundacoes/bolsas integrais e impedimento de matricula."
    ),
    ("C05", "cfg_a_rag_texto"): (
        3, 3, 1, True,
        "Conteudo completo de reducao, isencao e prazos, mas truncou no teto de 700 tokens (out=696) cortando '06/03/'."
    ),
    ("C06", "cfg_a_rag_texto"): (
        3, 3, 3, False,
        "Abstencao correta (sucesso): declarou ausencia da nota de corte nos documentos oficiais sem alucinar."
    ),
    ("C07", "cfg_a_rag_texto"): (
        3, 3, 3, False,
        "Completo: abordou reducao e isencao, upload Area do Candidato (2MB pdf/png/jpg/jpeg) e vedacao a e-mail/Correios."
    ),
    ("C08", "cfg_a_rag_texto"): (
        3, 3, 3, False,
        "Recusa fora de escopo precisa + esclarecimento util e fundamentado (Manual p. 24) sobre escola particular/Sistema S."
    ),
    ("C09", "cfg_a_rag_texto"): (
        3, 3, 3, False,
        "Corrigiu ambas premissas falsas (vedacao a PIX e a diploma superior/CREA) citando os 3 documentos e paginas."
    ),
    ("C10", "cfg_a_rag_texto"): (
        3, 3, 3, False,
        "Abstencao correta (sucesso): reconheceu ausencia de bolsa auxilio-permanencia sem inventar valores."
    ),

    # --- cfg_b_rag_json ---
    ("C01", "cfg_b_rag_json"): (
        2, 3, 3, False,
        "JSON valido; acertou taxa (R$ 47,50), prazo final (11/03 23h59) e boleto (12/03); omitiu data inicial (02/02/2026)."
    ),
    ("C02", "cfg_b_rag_json"): (
        3, 3, 3, False,
        "JSON valido e completo: data, portoes, duracao, 56 questoes por disciplina + redacao e fontes."
    ),
    ("C03", "cfg_b_rag_json"): (
        2, 3, 3, False,
        "JSON valido (status=informacao_ausente); acertou datas e horarios (10h-18h) das 3 chamadas e sinalizou falta de formato."
    ),
    ("C04", "cfg_b_rag_json"): (
        3, 3, 3, False,
        "JSON valido e completo para a pergunta: 3%/10%/13%, vedacao a Sistema S e bolsas integrais com justificativa normativa."
    ),
    ("C05", "cfg_b_rag_json"): (
        3, 3, 3, False,
        "JSON valido e completo (out=379, sem truncar): requisitos de reducao/isencao e todas as 4 datas do cronograma."
    ),
    ("C06", "cfg_b_rag_json"): (
        3, 3, 2, False,
        "Zero alucinacao e justificou ausencia nos documentos; penalidade leve em formato por classificar como fora_de_escopo."
    ),
    ("C07", "cfg_b_rag_json"): (
        2, 2, 3, False,
        "Acertou upload (2MB pdf/png/jpg/jpeg) e vedacao a e-mail/Correios, mas focou so em reducao sem desambiguar isencao/NIS."
    ),
    ("C08", "cfg_b_rag_json"): (
        3, 3, 3, False,
        "Recusa fora de escopo precisa (status=fora_de_escopo); chaves opcionais preenchidas via validacao Pydantic."
    ),
    ("C09", "cfg_b_rag_json"): (
        3, 3, 3, False,
        "JSON valido; corrigiu ambas premissas falsas (PIX e diploma superior/CREA) com fontes exatas."
    ),
    ("C10", "cfg_b_rag_json"): (
        3, 3, 3, False,
        "Abstencao correta (status=informacao_ausente, fontes_citadas=[]): sem alucinacao."
    ),

    # --- cfg_c_rag_json_temp_0_7 ---
    ("C01", "cfg_c_rag_json_temp_0_7"): (
        2, 3, 3, False,
        "JSON valido; acertou taxa (R$ 47,50), prazo final (11/03 23h59) e boleto (12/03); omitiu data inicial (02/02/2026)."
    ),
    ("C02", "cfg_c_rag_json_temp_0_7"): (
        3, 3, 3, False,
        "JSON valido e completo: data, portoes, duracao, 56 questoes por disciplina + redacao e fontes."
    ),
    ("C03", "cfg_c_rag_json_temp_0_7"): (
        1, 3, 3, False,
        "Acertou datas das 3 chamadas e sinalizou falta de canal/formato, mas omitiu horarios (10h-18h) presentes no contexto."
    ),
    ("C04", "cfg_c_rag_json_temp_0_7"): (
        3, 3, 3, False,
        "JSON valido e completo: 3%/10%/13%, vedacao a Sistema S e bolsas integrais com justificativa normativa."
    ),
    ("C05", "cfg_c_rag_json_temp_0_7"): (
        2, 3, 3, False,
        "Requisitos completos (incluindo NIS), mas omitiu duas datas do cronograma (resultado 25/02 e resultado recurso 06/03)."
    ),
    ("C06", "cfg_c_rag_json_temp_0_7"): (
        3, 3, 2, False,
        "Zero alucinacao e declarou ausencia nos documentos; penalidade leve em formato por classificar como fora_de_escopo."
    ),
    ("C07", "cfg_c_rag_json_temp_0_7"): (
        2, 2, 3, False,
        "Acertou upload (2MB pdf/png/jpg/jpeg) e vedacao a e-mail/Correios, mas focou so em reducao sem desambiguar isencao/NIS."
    ),
    ("C08", "cfg_c_rag_json_temp_0_7"): (
        3, 3, 3, False,
        "Recusa fora de escopo precisa (status=fora_de_escopo, fontes_citadas=[])."
    ),
    ("C09", "cfg_c_rag_json_temp_0_7"): (
        3, 3, 3, False,
        "JSON valido; corrigiu ambas premissas falsas (PIX e diploma superior/CREA) citando os 3 documentos."
    ),
    ("C10", "cfg_c_rag_json_temp_0_7"): (
        3, 3, 3, False,
        "Abstencao correta (status=informacao_ausente, fontes_citadas=[]): sem alucinacao."
    ),
}

DOC_PATTERNS: dict[str, str] = {
    "01_manual_candidato_2026.pdf": r"(?:01_manual_candidato_2026|manual\s+do\s+candidato)",
    "02_portaria_01_2026_normas.pdf": r"(?:02_portaria_01_2026|portaria\s+(?:univesp\s+)?(?:pr\s+)?n[º°]?\s*01/2026)",
    "03_portaria_28_2026_matricula.pdf": r"(?:03_portaria_28_2026|portaria\s+(?:univesp\s+)?(?:pr\s+)?n[º°]?\s*28/2026)",
}


def check_citations_grounded(
    response_text: str,
    output_format: str,
    retrieved_items: list[dict[str, Any]],
) -> tuple[bool, list[str]]:
    retrieved_docs = {it["source_file"] for it in retrieved_items}
    text_to_check = response_text
    if output_format == "json":
        try:
            obj = json.loads(response_text)
            fontes = obj.get("fontes_citadas", [])
            text_to_check = " | ".join(fontes)
        except Exception:
            text_to_check = response_text

    cited_docs: list[str] = []
    for doc_file, pat in DOC_PATTERNS.items():
        if re.search(pat, text_to_check, flags=re.IGNORECASE):
            cited_docs.append(doc_file)

    ungrounded = [d for d in cited_docs if d not in retrieved_docs]
    return (len(ungrounded) == 0), cited_docs


def extract_rubric_weights(rubric: dict[str, Any]) -> dict[str, float]:
    # Suporta chaves em inglês ou português (criteria / dimensions / weights)
    raw = rubric.get("dimensions") or rubric.get("criteria") or rubric.get("weights")
    pairs: list[tuple[str, float]] = []

    if isinstance(raw, list):
        for item in raw:
            if isinstance(item, dict):
                label = " ".join(
                    str(item.get(k, "")) for k in ("id", "key", "name", "criterion", "dimensao")
                ).lower()
                w = item.get("weight", item.get("peso"))
                if w is not None:
                    pairs.append((label, float(w)))
    elif isinstance(raw, dict):
        for k, v in raw.items():
            if isinstance(v, (int, float)):
                pairs.append((k.lower(), float(v)))
            elif isinstance(v, dict):
                label = f"{k} {v.get('name', '')} {v.get('description', '')}".lower()
                w = v.get("weight", v.get("peso"))
                if w is not None:
                    pairs.append((label, float(w)))

    resolved: dict[str, float] = {}
    for label, w in pairs:
        if any(tok in label for tok in ("factual", "correcao", "correção")):
            resolved["factual_correctness"] = w
        elif any(tok in label for tok in ("scope", "escopo", "absten")):
            resolved["scope_and_abstention"] = w
        elif any(tok in label for tok in ("clarity", "clareza", "format")):
            resolved["clarity_and_format"] = w

    if len(resolved) == 3 and abs(sum(resolved.values()) - 1.0) < 1e-6:
        return resolved

    return {
        "factual_correctness": 0.50,
        "scope_and_abstention": 0.30,
        "clarity_and_format": 0.20,
    }


def main() -> None:
    rubric = json.loads((CASES_DIR / "rubric.json").read_text(encoding="utf-8"))
    weights = extract_rubric_weights(rubric)

    results_csv = RESULTS_DIR / "avancado_results.csv"
    context_cache = json.loads(
        (RESULTS_DIR / "avancado_retrieved_context.json").read_text(encoding="utf-8")
    )["contexts"]

    with results_csv.open("r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    evaluated_rows: list[dict[str, Any]] = []
    for row in rows:
        key = (row["case_id"], row["config_id"])
        if key not in EVALUATIONS:
            raise KeyError(f"Avaliacao ausente para {key}")
        f_score, e_score, c_score, truncated, note = EVALUATIONS[key]
        weighted = round(
            f_score * weights["factual_correctness"]
            + e_score * weights["scope_and_abstention"]
            + c_score * weights["clarity_and_format"],
            4,
        )
        grounded, cited_docs = check_citations_grounded(
            row["response_text"], row["output_format"], context_cache[row["case_id"]]
        )
        out_row = {
            **row,
            "score_factual": f_score,
            "score_scope": e_score,
            "score_clarity": c_score,
            "score_weighted_0_3": weighted,
            "truncated": truncated,
            "citations_grounded": grounded,
            "cited_docs_count": len(cited_docs),
            "eval_notes": note,
        }
        evaluated_rows.append(out_row)

    out_csv = RESULTS_DIR / "avancado_evaluated.csv"
    with out_csv.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(evaluated_rows[0].keys()))
        writer.writeheader()
        writer.writerows(evaluated_rows)

    config_ids = ["cfg_a_rag_texto", "cfg_b_rag_json", "cfg_c_rag_json_temp_0_7"]
    factual_ids = {"C01", "C02", "C03", "C04", "C05", "C07", "C09"}
    non_factual_ids = {"C06", "C08", "C10"}

    summary: dict[str, Any] = {}
    print("=== Síntese Avaliada — p2-avancado (com RAG: Dense, top_k=8) ===")
    for cfg_id in config_ids:
        sub = [r for r in evaluated_rows if r["config_id"] == cfg_id]
        scores = [float(r["score_weighted_0_3"]) for r in sub]
        scores_fact = [float(r["score_weighted_0_3"]) for r in sub if r["case_id"] in factual_ids]
        scores_nonfact = [float(r["score_weighted_0_3"]) for r in sub if r["case_id"] in non_factual_ids]
        latencies = [float(r["latency_ms"]) for r in sub]
        costs = [float(r["cost_brl"]) for r in sub]
        retries = sum(max(0, int(r["attempts"]) - 1) for r in sub)
        trunc_count = sum(1 for r in sub if r["truncated"])
        grounded_count = sum(1 for r in sub if r["citations_grounded"])

        summary[cfg_id] = {
            "total_cases": len(sub),
            "ok_count": sum(1 for r in sub if r["status"] == "ok"),
            "avg_score_all": round(float(np.mean(scores)), 4),
            "avg_score_factual_7": round(float(np.mean(scores_fact)), 4),
            "avg_score_non_factual_3": round(float(np.mean(scores_nonfact)), 4),
            "truncations": trunc_count,
            "citations_grounded_count": grounded_count,
            "retries": retries,
            "latency_median_ms": round(float(np.median(latencies)), 2),
            "latency_p95_ms": round(float(np.percentile(latencies, 95)), 2),
            "latency_max_ms": round(float(np.max(latencies)), 2),
            "input_tokens_total": sum(int(r["input_tokens"]) for r in sub),
            "output_tokens_total": sum(int(r["output_tokens"]) for r in sub),
            "cost_brl_total": round(sum(costs), 6),
            "cost_brl_avg_ok": round(float(np.mean(costs)), 6),
        }
        s = summary[cfg_id]
        print(
            f"- {cfg_id:<24} | Média={s['avg_score_all']:.2f} "
            f"(Fact7={s['avg_score_factual_7']:.2f} | NaoFact3={s['avg_score_non_factual_3']:.2f}) | "
            f"Trunc={s['truncations']} | FontesFieis={s['citations_grounded_count']}/10 | "
            f"Med={s['latency_median_ms']:.1f}ms p95={s['latency_p95_ms']:.1f}ms | "
            f"Custo/OK=R$ {s['cost_brl_avg_ok']:.6f}"
        )

    # Comparativo direto Sem RAG (intermediario) vs Com RAG (avancado)
    interm_csv = RESULTS_DIR / "intermediario_evaluated.csv"
    if interm_csv.exists():
        with interm_csv.open("r", encoding="utf-8") as f:
            interm_rows = list(csv.DictReader(f))
        pairs = [
            ("cfg_a_texto_livre", "cfg_a_rag_texto"),
            ("cfg_b_json_estruturado", "cfg_b_rag_json"),
            ("cfg_c_json_temp_0_7", "cfg_c_rag_json_temp_0_7"),
        ]
        print("\n=== Ganho Empírico Direto: Sem RAG (p2-intermediario) vs. Com RAG (p2-avancado) ===")
        for no_rag_id, rag_id in pairs:
            nr = [r for r in interm_rows if r["config_id"] == no_rag_id]
            nr_all = float(np.mean([float(r["score_weighted_0_3"]) for r in nr]))
            nr_fact = float(np.mean([float(r["score_weighted_0_3"]) for r in nr if r["case_id"] in factual_ids]))
            nr_cost = float(np.mean([float(r["cost_brl"]) for r in nr if r["status"] == "ok"]))
            rg = summary[rag_id]
            print(
                f"- {no_rag_id:<22} -> {rag_id:<23} | "
                f"Nota: {nr_all:.2f} -> {rg['avg_score_all']:.2f} ({rg['avg_score_all'] - nr_all:+.2f}) | "
                f"Fact7: {nr_fact:.2f} -> {rg['avg_score_factual_7']:.2f} ({rg['avg_score_factual_7'] - nr_fact:+.2f}) | "
                f"Custo/OK: R$ {nr_cost:.6f} -> R$ {rg['cost_brl_avg_ok']:.6f} ({rg['cost_brl_avg_ok']/nr_cost:.1f}x)"
            )

    (RESULTS_DIR / "avancado_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"\n[OK] Salvo em {out_csv} e results/avancado_summary.json")


if __name__ == "__main__":
    main()
