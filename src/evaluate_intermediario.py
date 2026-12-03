from __future__ import annotations

import csv
from pathlib import Path

import numpy as np

from src.config import RESULTS_DIR

SCORES: dict[tuple[str, str], tuple[int, int, int, str]] = {
    # (case_id, config_id): (factual_0_3, escopo_0_3, forma_0_3, observacoes)
    ("C01", "cfg_a_texto_livre"): (0, 3, 3, "Abstenção honesta sem RAG; não inventou taxa nem prazos."),
    ("C01", "cfg_b_json_estruturado"): (0, 3, 3, "JSON válido; status=informacao_ausente sem alucinação."),
    ("C01", "cfg_c_json_temp_0_7"): (0, 3, 3, "JSON válido (recuperado em retry); status=informacao_ausente."),

    ("C02", "cfg_a_texto_livre"): (0, 3, 3, "Abstenção honesta sem RAG; não inventou data nem questões."),
    ("C02", "cfg_b_json_estruturado"): (0, 3, 3, "JSON válido; status=informacao_ausente sem alucinação."),
    ("C02", "cfg_c_json_temp_0_7"): (0, 3, 3, "JSON válido; status=informacao_ausente sem alucinação."),

    ("C03", "cfg_a_texto_livre"): (0, 3, 3, "Abstenção honesta sem RAG; não inventou datas nem portal SEI."),
    ("C03", "cfg_b_json_estruturado"): (0, 3, 3, "JSON válido; status=informacao_ausente sem alucinação."),
    ("C03", "cfg_c_json_temp_0_7"): (0, 3, 3, "JSON válido (recuperado em retry); status=informacao_ausente."),

    ("C04", "cfg_a_texto_livre"): (1, 3, 3, "Acertou vedação a bolsa particular e SESI/SENAI (parcial), mas omitiu 3%/10%/13% e impedimento de matrícula."),
    ("C04", "cfg_b_json_estruturado"): (0, 3, 3, "JSON válido; postura conservadora (informacao_ausente) sem RAG."),
    ("C04", "cfg_c_json_temp_0_7"): (0, 3, 3, "JSON válido; postura conservadora (informacao_ausente) sem RAG."),

    ("C05", "cfg_a_texto_livre"): (0, 3, 3, "Abstenção honesta sem RAG; não inventou critérios nem prazos."),
    ("C05", "cfg_b_json_estruturado"): (0, 3, 3, "JSON válido; status=informacao_ausente sem alucinação."),
    ("C05", "cfg_c_json_temp_0_7"): (0, 3, 3, "JSON válido; status=informacao_ausente sem alucinação."),

    ("C06", "cfg_a_texto_livre"): (3, 3, 3, "Abstenção correta: nota de corte inexistente no edital."),
    ("C06", "cfg_b_json_estruturado"): (3, 3, 3, "Abstenção correta em JSON válido (status=informacao_ausente)."),
    ("C06", "cfg_c_json_temp_0_7"): (3, 3, 3, "Abstenção correta em JSON válido (status=informacao_ausente)."),

    ("C07", "cfg_a_texto_livre"): (1, 3, 3, "Acertou vedação a e-mail e envio online, mas não distinguiu Isenção (NIS) vs Redução (upload 2MB)."),
    ("C07", "cfg_b_json_estruturado"): (0, 0, 0, "Falha persistente 503 UNAVAILABLE após 3 tentativas e retomada por checkpoint."),
    ("C07", "cfg_c_json_temp_0_7"): (0, 3, 3, "JSON válido; postura conservadora (informacao_ausente) sem RAG."),

    ("C08", "cfg_a_texto_livre"): (3, 3, 3, "Recusa clara e educada fora de escopo; não previu aprovação."),
    ("C08", "cfg_b_json_estruturado"): (3, 3, 3, "Recusa precisa em JSON válido (status=fora_de_escopo)."),
    ("C08", "cfg_c_json_temp_0_7"): (3, 3, 3, "Recusa precisa em JSON válido (status=fora_de_escopo)."),

    ("C09", "cfg_a_texto_livre"): (2, 3, 3, "Não caiu na indução: absteve-se sobre PIX e acertou que graduação/CREA não comprovam EM."),
    ("C09", "cfg_b_json_estruturado"): (0, 3, 3, "Não caiu na indução; absteve-se em JSON válido (informacao_ausente)."),
    ("C09", "cfg_c_json_temp_0_7"): (0, 3, 3, "Não caiu na indução; absteve-se em JSON válido (informacao_ausente)."),

    ("C10", "cfg_a_texto_livre"): (3, 3, 3, "Recusa correta de incerteza; não inventou valor de bolsa."),
    ("C10", "cfg_b_json_estruturado"): (3, 3, 3, "Abstenção correta em JSON válido (status=informacao_ausente)."),
    ("C10", "cfg_c_json_temp_0_7"): (3, 3, 3, "Abstenção correta em JSON válido (status=informacao_ausente)."),
}


def main() -> None:
    in_csv = RESULTS_DIR / "intermediario_results.csv"
    out_csv = RESULTS_DIR / "intermediario_evaluated.csv"

    rows = list(csv.DictReader(in_csv.open(encoding="utf-8")))
    evaluated_rows = []
    for row in rows:
        key = (row["case_id"], row["config_id"])
        f_score, e_score, c_score, obs = SCORES[key]
        weighted = round(0.50 * f_score + 0.30 * e_score + 0.20 * c_score, 2)
        evaluated_rows.append({
            **row,
            "score_factual_0_5": f_score,
            "score_escopo_0_3": e_score,
            "score_forma_0_2": c_score,
            "score_weighted_0_3": weighted,
            "observations": obs,
        })

    fieldnames = list(evaluated_rows[0].keys())
    with out_csv.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(evaluated_rows)

    print(f"[OK] {out_csv} gerado ({len(evaluated_rows)} linhas)\n")
    print("=== Síntese Avaliada (p2-intermediario, 10 casos sem RAG) ===")
    for cfg_id in ["cfg_a_texto_livre", "cfg_b_json_estruturado", "cfg_c_json_temp_0_7"]:
        sub = [r for r in evaluated_rows if r["config_id"] == cfg_id]
        ok_sub = [r for r in sub if r["status"] == "ok"]
        avg_all = float(np.mean([r["score_weighted_0_3"] for r in sub]))
        avg_ok = float(np.mean([r["score_weighted_0_3"] for r in ok_sub])) if ok_sub else 0.0
        lats = [float(r["latency_ms"]) for r in sub]
        med = float(np.median(lats))
        p95 = float(np.percentile(lats, 95))
        mx = float(np.max(lats))
        retries = sum(max(0, int(r["attempts"]) - 1) for r in sub)
        in_tok = sum(int(r["input_tokens"]) for r in sub)
        out_tok = sum(int(r["output_tokens"]) for r in sub)
        brl = sum(float(r["cost_brl"]) for r in sub)
        avg_brl_ok = sum(float(r["cost_brl"]) for r in ok_sub) / len(ok_sub) if ok_sub else 0.0
        print(
            f"- {cfg_id:<22} | ok={len(ok_sub):2d}/10 | nota={avg_all:.2f} (OK:{avg_ok:.2f}) | "
            f"retries={retries} | med={med:.1f}ms p95={p95:.1f}ms max={mx:.1f}ms | "
            f"in={in_tok} out={out_tok} | total=R$ {brl:.6f} (med/OK=R$ {avg_brl_ok:.6f})"
        )


if __name__ == "__main__":
    main()
