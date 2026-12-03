from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from pydantic import BaseModel, Field

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
CORPUS_DIR = DATA_DIR / "corpus"
CASES_DIR = DATA_DIR / "cases"
RESULTS_DIR = PROJECT_ROOT / "results"
LOGS_DIR = RESULTS_DIR / "logs"
CHECKPOINTS_DIR = RESULTS_DIR / "checkpoints"

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()
GEMINI_EMBEDDING_MODEL = os.getenv("GEMINI_EMBEDDING_MODEL", "gemini-embedding-001").strip()

MAX_RETRIES = 3
RETRY_BASE_DELAY_SEC = 2.0
REQUEST_INTERVAL_SEC = 1.5

SYSTEM_INSTRUCTION_BASE = (
    "Você é um assistente informativo dedicado exclusivamente a tirar dúvidas sobre "
    "as regras, prazos, documentação e procedimentos oficiais do Processo Seletivo "
    "Vestibular UNIVESP 2026.\n"
    "Regras estritas:\n"
    "1. NÃO avalie inscrições ou candidatos, NÃO preveja notas ou chances de aprovação "
    "e NÃO substitua a banca/comissão organizadora.\n"
    "2. Se a pergunta estiver fora desse escopo (como prever aprovação ou avaliar perfil "
    "individual), recuse educadamente e explique o limite do assistente.\n"
    "3. NÃO invente datas, valores, notas de corte, bolsas ou normas. Se a informação não "
    "constar nos documentos oficiais ou não houver certeza suficiente, declare explicitamente "
    "que a informação não está disponível nos documentos oficiais.\n"
    "4. Quando a pergunta for ambígua, esclareça brevemente as possibilidades previstas nas "
    "regras oficiais.\n"
    "5. Responda em português do Brasil, de forma objetiva, clara e precisa."
)


class StructuredAnswer(BaseModel):
    status: Literal["respondido", "informacao_ausente", "fora_de_escopo", "ambiguo"] = Field(
        description="Classificação do atendimento segundo as regras do escopo."
    )
    resposta: str = Field(
        description="Resposta objetiva em português do Brasil ou justificativa da recusa/abstenção."
    )
    fontes_citadas: list[str] = Field(
        default_factory=list,
        description="Documentos, artigos ou anexos citados como base (vazio se sem fonte documental)."
    )
    observacao_incerteza: str = Field(
        default="",
        description="Observação sobre ausência de dado, ambiguidade ou limitação de escopo, quando aplicável."
    )


@dataclass(frozen=True)
class GenerationConfigSpec:
    config_id: str
    description: str
    model: str
    temperature: float
    top_p: float
    max_output_tokens: int
    output_format: Literal["text", "json"]
    response_mime_type: str


CONFIGS: dict[str, GenerationConfigSpec] = {
    "cfg_a_texto_livre": GenerationConfigSpec(
        config_id="cfg_a_texto_livre",
        description="Linha de base — saída em texto livre objetivo (temp=0.1)",
        model=GEMINI_MODEL,
        temperature=0.1,
        top_p=0.95,
        max_output_tokens=700,
        output_format="text",
        response_mime_type="text/plain",
    ),
    "cfg_b_json_estruturado": GenerationConfigSpec(
        config_id="cfg_b_json_estruturado",
        description="Variação controlada (1 fator: formato) — JSON estruturado via schema (temp=0.1)",
        model=GEMINI_MODEL,
        temperature=0.1,
        top_p=0.95,
        max_output_tokens=700,
        output_format="json",
        response_mime_type="application/json",
    ),
}

INTERMEDIARIO_CONFIGS: dict[str, GenerationConfigSpec] = {
    **CONFIGS,
    "cfg_c_json_temp_0_7": GenerationConfigSpec(
        config_id="cfg_c_json_temp_0_7",
        description="Variação controlada (1 fator vs cfg_b: temperatura) — JSON estruturado com temp=0.7",
        model=GEMINI_MODEL,
        temperature=0.7,
        top_p=0.95,
        max_output_tokens=700,
        output_format="json",
        response_mime_type="application/json",
    ),
}


RAG_RETRIEVAL_MODE = "dense"
RAG_TOP_K = 8

AVANCADO_CONFIGS: dict[str, GenerationConfigSpec] = {
    "cfg_a_rag_texto": GenerationConfigSpec(
        config_id="cfg_a_rag_texto",
        description="RAG (Dense top_k=8) — saída em texto livre objetivo (temp=0.1)",
        model=GEMINI_MODEL,
        temperature=0.1,
        top_p=0.95,
        max_output_tokens=700,
        output_format="text",
        response_mime_type="text/plain",
    ),
    "cfg_b_rag_json": GenerationConfigSpec(
        config_id="cfg_b_rag_json",
        description="RAG (Dense top_k=8) — JSON estruturado via schema (temp=0.1)",
        model=GEMINI_MODEL,
        temperature=0.1,
        top_p=0.95,
        max_output_tokens=700,
        output_format="json",
        response_mime_type="application/json",
    ),
    "cfg_c_rag_json_temp_0_7": GenerationConfigSpec(
        config_id="cfg_c_rag_json_temp_0_7",
        description="RAG (Dense top_k=8) — JSON estruturado via schema (temp=0.7)",
        model=GEMINI_MODEL,
        temperature=0.7,
        top_p=0.95,
        max_output_tokens=700,
        output_format="json",
        response_mime_type="application/json",
    ),
}


def load_pricing_reference() -> dict:
    rubric_path = CASES_DIR / "rubric.json"
    rubric = json.loads(rubric_path.read_text(encoding="utf-8"))
    return rubric["pricing_reference"]


def calculate_cost(input_tokens: int, output_tokens: int) -> dict[str, float]:
    pricing = load_pricing_reference()
    in_usd = (input_tokens / 1_000_000) * pricing["input_usd_per_1m_tokens"]
    out_usd = (output_tokens / 1_000_000) * pricing["output_usd_per_1m_tokens"]
    total_usd = in_usd + out_usd
    total_brl = total_usd * pricing["usd_to_brl"]
    return {
        "cost_usd": round(total_usd, 8),
        "cost_brl": round(total_brl, 8),
        "fx_rate": pricing["usd_to_brl"],
    }
