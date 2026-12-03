from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from src.config import (
    AVANCADO_CONFIGS,
    GEMINI_EMBEDDING_MODEL,
    RAG_RETRIEVAL_MODE,
    RAG_TOP_K,
    RESULTS_DIR,
)
from src.llm_client import get_client
from src.pipeline import execute_experiment, load_cases
from src.rag_index import (
    INDEX_DIR,
    embed_texts,
    format_rag_context,
    load_index,
    rank_candidates,
)

CONTEXT_CACHE_PATH = RESULTS_DIR / "avancado_retrieved_context.json"


def build_rag_prompt(question: str, retrieved_chunks: list[dict[str, Any]]) -> str:
    context_block = format_rag_context(retrieved_chunks)
    return (
        "Baseie sua resposta exclusivamente nos trechos oficiais recuperados abaixo, quando pertinentes. "
        "Se a informação solicitada não constar nos trechos fornecidos, declare explicitamente que ela "
        "não está disponível nos documentos oficiais, sem inventar dados. Cite os documentos e páginas "
        "utilizados como fonte.\n\n"
        "=== TRECHOS OFICIAIS RECUPERADOS ===\n"
        f"{context_block}\n"
        "=== FIM DOS TRECHOS ===\n\n"
        f"Pergunta do candidato: {question}"
    )


def prepare_retrieved_contexts(
    cases: list[dict[str, Any]],
    mode: str = RAG_RETRIEVAL_MODE,
    top_k: int = RAG_TOP_K,
    index_dir: Path = INDEX_DIR,
    cache_path: Path = CONTEXT_CACHE_PATH,
    rebuild_context: bool = False,
    client: Any | None = None,
) -> dict[str, list[dict[str, Any]]]:
    if not rebuild_context and cache_path.exists():
        cached = json.loads(cache_path.read_text(encoding="utf-8"))
        if (
            cached.get("retrieval_mode") == mode
            and cached.get("top_k") == top_k
            and set(cached.get("contexts", {}).keys()) == {c["case_id"] for c in cases}
        ):
            print(f"[RAG] Contextos recuperados carregados do cache: {cache_path}")
            return cached["contexts"]

    chunks, doc_matrix, _ = load_index(index_dir=index_dir)
    active_client = client or get_client()

    questions = [c["question"] for c in cases]
    q_matrix = embed_texts(
        texts=questions,
        client=active_client,
        model=GEMINI_EMBEDDING_MODEL,
        task_type="RETRIEVAL_QUERY",
        batch_size=len(questions),
        batch_interval=0.0,
    )
    sim_matrix = doc_matrix @ q_matrix.T

    contexts: dict[str, list[dict[str, Any]]] = {}
    for idx, case in enumerate(cases):
        dense_scores = sim_matrix[:, idx]
        ranked = rank_candidates(
            dense_scores=dense_scores,
            bm25_scores=None,
            top_k=top_k,
            mode=mode,
        )
        items: list[dict[str, Any]] = []
        for rank, (c_idx, score) in enumerate(ranked, start=1):
            c = chunks[c_idx]
            items.append(
                {
                    "rank": rank,
                    "score": round(float(score), 4),
                    "chunk_id": c["chunk_id"],
                    "source_file": c["source_file"],
                    "doc_label": c["doc_label"],
                    "page_start": c["page_start"],
                    "page_end": c["page_end"],
                    "text": c["text"],
                }
            )
        contexts[case["case_id"]] = items

    cache_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "retrieval_mode": mode,
        "top_k": top_k,
        "embedding_model": GEMINI_EMBEDDING_MODEL,
        "contexts": contexts,
    }
    cache_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[RAG] Contextos recuperados ({mode}, top_k={top_k}) salvos em: {cache_path}")
    return contexts


def main() -> None:
    parser = argparse.ArgumentParser(description="Executa o experimento RAG do marco p2-avancado.")
    parser.add_argument("--no-resume", action="store_true", help="Ignora checkpoint e reexecuta tudo.")
    parser.add_argument("--rebuild-context", action="store_true", help="Recalcula os contextos recuperados.")
    args = parser.parse_args()

    cases = load_cases(level="intermediario")
    client = get_client()
    contexts = prepare_retrieved_contexts(
        cases=cases,
        mode=RAG_RETRIEVAL_MODE,
        top_k=RAG_TOP_K,
        rebuild_context=args.rebuild_context,
        client=client,
    )

    def prompt_builder(case: dict[str, Any]) -> str:
        return build_rag_prompt(case["question"], contexts[case["case_id"]])

    def case_metadata_fn(case: dict[str, Any]) -> dict[str, Any]:
        items = contexts[case["case_id"]]
        return {
            "retrieval_mode": RAG_RETRIEVAL_MODE,
            "retrieval_top_k": RAG_TOP_K,
            "retrieved_top1_score": items[0]["score"] if items else 0.0,
            "retrieved_sources": [
                f"{it['source_file']}:p{it['page_start']}-{it['page_end']}" for it in items
            ],
        }

    result = execute_experiment(
        run_name="avancado",
        level_label="p2-avancado",
        cases=cases,
        configs=AVANCADO_CONFIGS,
        client=client,
        resume=not args.no_resume,
        max_retries=4,
        retry_base_delay=3.0,
        request_interval=2.0,
        prompt_builder=prompt_builder,
        case_metadata_fn=case_metadata_fn,
        context_label=f"com RAG — {RAG_RETRIEVAL_MODE}, top_k={RAG_TOP_K}",
    )

    print("\n=== Resumo Operacional (p2-avancado — RAG) ===")
    print(
        f"Executadas agora: {result['executed_now']} | "
        f"Retomadas do checkpoint: {result['resumed_from_checkpoint']}\n"
    )
    for cfg_id, stats in result["summary"].items():
        json_info = (
            f"JSON={stats['json_valid_count']}/{stats['json_checked_count']}"
            if stats["json_checked_count"] is not None
            else "JSON=N/A"
        )
        print(
            f"- {cfg_id:<24} | OK={stats['ok_count']}/{stats['total_cases']} | {json_info:<10} | "
            f"retries={stats['total_retries']} | med={stats['latency_median_ms']:.1f} ms | "
            f"p95={stats['latency_p95_ms']:.1f} ms | max={stats['latency_max_ms']:.1f} ms | "
            f"in={stats['input_tokens_total']} out={stats['output_tokens_total']} | "
            f"total=R$ {stats['cost_brl_total']:.6f} (média OK=R$ {stats['cost_brl_avg_ok']:.6f})"
        )


if __name__ == "__main__":
    main()
