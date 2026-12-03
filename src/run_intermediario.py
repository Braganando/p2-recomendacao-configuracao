from __future__ import annotations

import argparse

from src.config import INTERMEDIARIO_CONFIGS
from src.pipeline import execute_experiment, load_cases


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Executa o experimento do Nível Intermediário (10 casos x 3 configs, sem RAG)."
    )
    parser.add_argument(
        "--no-resume",
        action="store_true",
        help="Ignora checkpoint anterior e reexecuta todas as chamadas do zero.",
    )
    args = parser.parse_args()

    cases = load_cases(level="intermediario")
    result = execute_experiment(
        run_name="intermediario",
        level_label="p2-intermediario",
        cases=cases,
        configs=INTERMEDIARIO_CONFIGS,
        resume=not args.no_resume,
    )

    print("\n=== Resumo Operacional (p2-intermediario) ===")
    for cfg_id, stats in result["summary"].items():
        json_info = (
            f"json={stats['json_valid_count']}/{stats['json_checked_count']}"
            if stats["json_checked_count"] is not None
            else "json=N/A"
        )
        print(
            f"- {cfg_id:<22} | ok={stats['ok_count']}/{stats['total_cases']} | "
            f"{json_info:<11} | retries={stats['total_retries']} | "
            f"mediana={stats['latency_median_ms']:.1f} ms | "
            f"p95={stats['latency_p95_ms']:.1f} ms (max={stats['latency_max_ms']:.1f} ms) | "
            f"in={stats['input_tokens_total']} out={stats['output_tokens_total']} | "
            f"custo=R$ {stats['cost_brl_total']:.6f}"
        )

    print(
        f"\nExecutadas agora: {result['executed_now']} | "
        f"Retomadas do checkpoint: {result['resumed_from_checkpoint']}"
    )
    print("Arquivos gerados:")
    for label, path in result["artifacts"].items():
        print(f" - {label}: {path}")


if __name__ == "__main__":
    main()
