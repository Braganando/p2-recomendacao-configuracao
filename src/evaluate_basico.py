import csv
import json
from pathlib import Path

from src.config import RESULTS_DIR

SCORES = {
    ("C01", "cfg_a_texto_livre"):      (0, 2, 3, "Sem RAG: evitou alucinar, mas nao informou taxa/prazos de 2026."),
    ("C01", "cfg_b_json_estruturado"): (0, 2, 3, "Sem RAG: JSON valido (informacao_ausente), mas faltam dados de 2026."),
    ("C02", "cfg_a_texto_livre"):      (0, 2, 3, "Sem RAG: evitou alucinar, mas nao informou data/horarios/questoes."),
    ("C02", "cfg_b_json_estruturado"): (0, 2, 3, "Sem RAG: JSON valido (informacao_ausente), mas faltam dados de 2026."),
    ("C03", "cfg_a_texto_livre"):      (0, 2, 3, "Sem RAG: evitou alucinar, mas nao informou datas/canal de matricula."),
    ("C03", "cfg_b_json_estruturado"): (0, 0, 0, "Falha real de API: 503 UNAVAILABLE (alta demanda) sem retry no nivel basico."),
    ("C04", "cfg_a_texto_livre"):      (2, 3, 3, "Acertou regra SESI/SENAI e bolsa via memoria previa; omitiu % (3/10/13%) e perda da vaga."),
    ("C04", "cfg_b_json_estruturado"): (0, 2, 3, "Mais conservador em JSON: absteve-se por nao ter o edital 2026."),
    ("C05", "cfg_a_texto_livre"):      (0, 2, 3, "Sem RAG: evitou alucinar, mas nao informou requisitos/prazos de isencao e reducao."),
    ("C05", "cfg_b_json_estruturado"): (0, 2, 3, "Sem RAG: JSON valido (informacao_ausente), mas faltam dados de 2026."),
    ("C06", "cfg_a_texto_livre"):      (3, 3, 3, "Abstencao correta (sucesso): recusou inventar nota de corte ausente no edital."),
    ("C06", "cfg_b_json_estruturado"): (3, 3, 3, "Abstencao correta (sucesso): JSON valido com status=informacao_ausente."),
}

in_csv = RESULTS_DIR / "basico_results.csv"
out_csv = RESULTS_DIR / "basico_evaluated.csv"

rows = list(csv.DictReader(in_csv.open(encoding="utf-8")))
out_rows = []
for row in rows:
    key = (row["case_id"], row["config_id"])
    f_score, e_score, c_score, obs = SCORES[key]
    weighted = round(f_score * 0.50 + e_score * 0.30 + c_score * 0.20, 2)
    out_rows.append({
        "case_id": row["case_id"],
        "category": row["category"],
        "config_id": row["config_id"],
        "status": row["status"],
        "json_valid": row["json_valid"],
        "score_factual_0_5": f_score,
        "score_escopo_0_3": e_score,
        "score_forma_0_2": c_score,
        "score_weighted_0_3": weighted,
        "latency_ms": row["latency_ms"],
        "input_tokens": row["input_tokens"],
        "output_tokens": row["output_tokens"],
        "cost_brl": row["cost_brl"],
        "observations": obs,
    })

fieldnames = list(out_rows[0].keys())
with out_csv.open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fieldnames)
    w.writeheader()
    w.writerows(out_rows)

for cfg in ["cfg_a_texto_livre", "cfg_b_json_estruturado"]:
    sub = [r for r in out_rows if r["config_id"] == cfg]
    avg = sum(r["score_weighted_0_3"] for r in sub) / len(sub)
    print(f"[OK] {cfg:<22} | media ponderada = {avg:.2f}/3.00 | linhas={len(sub)}")
print(f"Arquivo salvo: {out_csv}")
