from __future__ import annotations

import csv
import json
import re
from pathlib import Path
from typing import Any

import numpy as np
from google import genai

from src.config import GEMINI_API_KEY, GEMINI_EMBEDDING_MODEL, RESULTS_DIR
from src.pipeline import load_cases
from src.rag_index import (
    INDEX_DIR,
    compute_bm25_scores,
    embed_texts,
    load_index,
    rank_candidates,
)

RETRIEVAL_ANCHORS: dict[str, dict[str, str]] = {
    "C01": {
        "taxa_47_50": r"47,50",
        "prazo_inscricao": r"(?:02/02/2026|11/03/2026)",
        "boleto_12_03": r"12/03/2026",
    },
    "C02": {
        "data_prova": r"26/04/2026",
        "horarios_duracao": r"(?:12h40|13h00|13h|duração\s+de\s+5)",
        "questoes_disciplinas": r"(?:56\s*\(?cinquenta\s+e\s+seis\)?\s*questões|56\s+questões|matemática.*10|10.*matemática)",
    },
    "C03": {
        "datas_chamadas": r"(?:02/06/2026|08/06/2026|11/06/2026|18/06/2026)",
        "canal_sei": r"(?:sei\.univesp\.br|processoSeletivo|univesp\.br/vestibular)",
        "formato_pdf_jpeg": r"(?:PDF.*JPEG|JPEG.*PDF|formato\s+PDF)",
    },
    "C04": {
        "percentuais_3_10_13": r"(?:3%|10%|13%|três\s+por\s+cento|dez\s+por\s+cento)",
        "vedacao_sesi_bolsa": r"(?:SESI|SENAI|bolsa)",
        "impedimento_matricula": r"(?:impedid|abdicar)",
    },
    "C05": {
        "reducao_50": r"(?:12\.782|redução\s+de\s+50%|dois\s+salários|2\s+salários)",
        "isencao_cadunico": r"(?:CadÚnico|6\.593|isenção)",
        "prazos_isencao": r"(?:06/02/2026|25/02/2026|26/02/2026|06/03/2026)",
    },
    "C07": {
        "upload_ou_nis": r"(?:Área\s+do\s+Candidato|Envio\s+de\s+Documentos|2\s*MB|NIS)",
        "vedacao_email_correios": r"(?:e-mail|correios)",
    },
    "C09": {
        "vedacao_pix": r"\bPIX\b",
        "vedacao_diploma_crea": r"(?:CREA|curso\s+superior|graduação|conselhos\s+profissionais)",
    },
}


def normalize_for_match(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def evaluate_case_anchors(
    retrieved_chunks: list[dict[str, Any]],
    anchors: dict[str, str],
) -> dict[str, Any]:
    combined = normalize_for_match("\n".join(c["text"] for c in retrieved_chunks))
    matched: list[str] = []
    missing: list[str] = []
    for name, pattern in anchors.items():
        if re.search(pattern, combined, flags=re.IGNORECASE):
            matched.append(name)
        else:
            missing.append(name)
    total = len(anchors)
    recall = (len(matched) / total) if total > 0 else None
    return {
        "matched": matched,
        "missing": missing,
        "matched_count": len(matched),
        "total_anchors": total,
        "fact_recall": round(recall, 4) if recall is not None else None,
        "full_hit": (len(matched) == total) if total > 0 else None,
        "any_hit": (len(matched) > 0) if total > 0 else None,
    }


def evaluate_mode(
    mode: str,
    cases: list[dict[str, Any]],
    chunks: list[dict[str, Any]],
    sim_matrix: np.ndarray,
    bm25_list: list[np.ndarray],
    k_values: tuple[int, ...],
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    max_k = max(k_values)
    case_reports: list[dict[str, Any]] = []
    csv_rows: list[dict[str, Any]] = []

    for idx, case in enumerate(cases):
        case_id = case["case_id"]
        dense_scores = sim_matrix[:, idx]
        bm25_scores = bm25_list[idx]
        ranked = rank_candidates(
            dense_scores=dense_scores,
            bm25_scores=bm25_scores if mode == "hybrid" else None,
            top_k=max_k,
            mode=mode,
        )

        top_chunks: list[dict[str, Any]] = []
        for rank, (c_idx, fused_score) in enumerate(ranked, start=1):
            c = chunks[c_idx]
            top_chunks.append(
                {
                    "rank": rank,
                    "score": round(fused_score, 4),
                    "dense_score": round(float(dense_scores[c_idx]), 4),
                    "bm25_score": round(float(bm25_scores[c_idx]), 4),
                    "chunk_id": c["chunk_id"],
                    "source_file": c["source_file"],
                    "doc_label": c["doc_label"],
                    "page_start": c["page_start"],
                    "page_end": c["page_end"],
                    "text": c["text"],
                }
            )

        anchors = RETRIEVAL_ANCHORS.get(case_id)
        is_factual = anchors is not None
        metrics_by_k: dict[str, Any] = {}

        row: dict[str, Any] = {
            "mode": mode,
            "case_id": case_id,
            "category": case["category"],
            "is_factual": is_factual,
            "top1_dense_score": top_chunks[0]["dense_score"] if top_chunks else 0.0,
            "top1_source": f"{top_chunks[0]['source_file']}:p{top_chunks[0]['page_start']}-{top_chunks[0]['page_end']}",
        }

        for k in k_values:
            if is_factual and anchors is not None:
                res_k = evaluate_case_anchors(top_chunks[:k], anchors)
                metrics_by_k[f"k{k}"] = res_k
                row[f"recall_at_{k}"] = res_k["fact_recall"]
                row[f"full_hit_at_{k}"] = res_k["full_hit"]
                row[f"missing_at_{k}"] = ";".join(res_k["missing"])
            else:
                metrics_by_k[f"k{k}"] = None
                row[f"recall_at_{k}"] = ""
                row[f"full_hit_at_{k}"] = ""
                row[f"missing_at_{k}"] = ""

        csv_rows.append(row)
        case_reports.append(
            {
                "case_id": case_id,
                "category": case["category"],
                "expected_behavior": case["expected_behavior"],
                "question": case["question"],
                "is_factual": is_factual,
                "top1_dense_score": row["top1_dense_score"],
                "metrics_by_k": metrics_by_k,
                "top_chunks": [
                    {
                        "rank": c["rank"],
                        "score": c["score"],
                        "dense_score": c["dense_score"],
                        "bm25_score": c["bm25_score"],
                        "chunk_id": c["chunk_id"],
                        "source_file": c["source_file"],
                        "page_start": c["page_start"],
                        "page_end": c["page_end"],
                        "preview": normalize_for_match(c["text"])[:200],
                    }
                    for c in top_chunks
                ],
            }
        )

    factual_reports = [r for r in case_reports if r["is_factual"]]
    non_factual_reports = [r for r in case_reports if not r["is_factual"]]

    aggregate: dict[str, Any] = {
        "mode": mode,
        "factual_cases_count": len(factual_reports),
        "non_factual_cases_count": len(non_factual_reports),
        "factual_top1_dense_mean": round(
            float(np.mean([r["top1_dense_score"] for r in factual_reports])), 4
        ),
        "non_factual_top1_dense_mean": round(
            float(np.mean([r["top1_dense_score"] for r in non_factual_reports])), 4
        ),
        "by_k": {},
    }

    for k in k_values:
        key = f"k{k}"
        recalls = [r["metrics_by_k"][key]["fact_recall"] for r in factual_reports]
        full_hits = [1 if r["metrics_by_k"][key]["full_hit"] else 0 for r in factual_reports]
        any_hits = [1 if r["metrics_by_k"][key]["any_hit"] else 0 for r in factual_reports]
        aggregate["by_k"][key] = {
            "macro_fact_recall": round(float(np.mean(recalls)), 4),
            "full_hit_count": sum(full_hits),
            "full_hit_rate": round(sum(full_hits) / len(factual_reports), 4),
            "any_hit_count": sum(any_hits),
            "any_hit_rate": round(sum(any_hits) / len(factual_reports), 4),
        }

    return aggregate, case_reports, csv_rows


def run_retrieval_evaluation(
    k_values: tuple[int, ...] = (3, 5, 8),
    modes: tuple[str, ...] = ("dense", "hybrid"),
    index_dir: Path = INDEX_DIR,
    results_dir: Path = RESULTS_DIR,
    client: Any = None,
) -> dict[str, Any]:
    chunks, doc_matrix, index_meta = load_index(index_dir=index_dir)
    cases = load_cases(level="intermediario")

    if client is None:
        if not GEMINI_API_KEY:
            raise RuntimeError("GEMINI_API_KEY não configurada no .env")
        client = genai.Client(api_key=GEMINI_API_KEY)

    questions = [c["question"] for c in cases]
    q_matrix = embed_texts(
        texts=questions,
        client=client,
        model=GEMINI_EMBEDDING_MODEL,
        task_type="RETRIEVAL_QUERY",
        batch_size=len(questions),
        batch_interval=0.0,
    )

    sim_matrix = doc_matrix @ q_matrix.T
    bm25_list = [compute_bm25_scores(q, chunks) for q in questions]

    results_by_mode: dict[str, Any] = {}
    all_csv_rows: list[dict[str, Any]] = []

    for mode in modes:
        agg, reports, rows = evaluate_mode(
            mode=mode,
            cases=cases,
            chunks=chunks,
            sim_matrix=sim_matrix,
            bm25_list=bm25_list,
            k_values=k_values,
        )
        results_by_mode[mode] = {"aggregate": agg, "cases": reports}
        all_csv_rows.extend(rows)

    results_dir.mkdir(parents=True, exist_ok=True)
    json_path = results_dir / "rag_retrieval_eval.json"
    csv_path = results_dir / "rag_retrieval_eval.csv"

    payload = {
        "index_meta": {
            "embedding_model": index_meta["embedding_model"],
            "chunk_size": index_meta["chunk_size"],
            "chunk_overlap": index_meta["chunk_overlap"],
            "total_chunks": index_meta["total_chunks"],
        },
        "modes": results_by_mode,
    }
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(all_csv_rows[0].keys()))
        writer.writeheader()
        writer.writerows(all_csv_rows)

    return payload


def main() -> None:
    payload = run_retrieval_evaluation()
    print("=== Comparação Isolada de Recuperação: Dense vs. Hybrid (Dense + BM25 RRF) ===")
    for mode, data in payload["modes"].items():
        agg = data["aggregate"]
        print(f"\n[Modo: {mode.upper()}]")
        for k_key, stats in agg["by_k"].items():
            print(
                f"  - {k_key.upper()}: Fact Recall={stats['macro_fact_recall']:.2%} | "
                f"Full-Hit={stats['full_hit_count']}/{agg['factual_cases_count']} ({stats['full_hit_rate']:.2%}) | "
                f"Any-Hit={stats['any_hit_count']}/{agg['factual_cases_count']} ({stats['any_hit_rate']:.2%})"
            )

    print("\n=== Comparação Caso a Caso (Factuais) em K=5 e K=8 ===")
    dense_map = {c["case_id"]: c for c in payload["modes"]["dense"]["cases"]}
    hybrid_map = {c["case_id"]: c for c in payload["modes"]["hybrid"]["cases"]}
    for cid in dense_map:
        dc = dense_map[cid]
        hc = hybrid_map[cid]
        if not dc["is_factual"]:
            continue
        print(
            f"{cid} | Dense  R@5={dc['metrics_by_k']['k5']['fact_recall']:.2f} (miss={dc['metrics_by_k']['k5']['missing']}) "
            f"| Hybrid R@5={hc['metrics_by_k']['k5']['fact_recall']:.2f} R@8={hc['metrics_by_k']['k8']['fact_recall']:.2f} "
            f"(miss@5={hc['metrics_by_k']['k5']['missing']}, miss@8={hc['metrics_by_k']['k8']['missing']})"
        )


if __name__ == "__main__":
    main()
