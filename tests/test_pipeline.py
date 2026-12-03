from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from src.config import (
    INTERMEDIARIO_CONFIGS,
    StructuredAnswer,
    calculate_cost,
)
from src.llm_client import call_llm, is_transient_error
from src.pipeline import execute_experiment, load_cases


def test_config_isolation() -> None:
    cfg_a = INTERMEDIARIO_CONFIGS["cfg_a_texto_livre"]
    cfg_b = INTERMEDIARIO_CONFIGS["cfg_b_json_estruturado"]
    cfg_c = INTERMEDIARIO_CONFIGS["cfg_c_json_temp_0_7"]

    # cfg_a vs cfg_b: isola apenas formato de saída
    assert cfg_a.model == cfg_b.model
    assert cfg_a.temperature == cfg_b.temperature == 0.1
    assert cfg_a.top_p == cfg_b.top_p == 0.95
    assert cfg_a.max_output_tokens == cfg_b.max_output_tokens == 700
    assert cfg_a.output_format == "text"
    assert cfg_b.output_format == "json"

    # cfg_b vs cfg_c: isola apenas temperatura
    assert cfg_b.model == cfg_c.model
    assert cfg_b.output_format == cfg_c.output_format == "json"
    assert cfg_b.top_p == cfg_c.top_p == 0.95
    assert cfg_b.max_output_tokens == cfg_c.max_output_tokens == 700
    assert cfg_c.temperature == 0.7


def test_calculate_cost_brl() -> None:
    res = calculate_cost(input_tokens=1_000_000, output_tokens=1_000_000)
    assert res["cost_usd"] == pytest.approx(2.80, rel=1e-6)
    assert res["cost_brl"] == pytest.approx(2.80 * res["fx_rate"], rel=1e-6)


def test_structured_answer_schema() -> None:
    valid = StructuredAnswer.model_validate(
        {
            "status": "informacao_ausente",
            "resposta": "Dado não consta no edital.",
            "fontes_citadas": [],
            "observacao_incerteza": "Ausente nos documentos oficiais.",
        }
    )
    assert valid.status == "informacao_ausente"

    with pytest.raises(ValidationError):
        StructuredAnswer.model_validate(
            {
                "status": "status_invalido",
                "resposta": "Teste",
            }
        )


def test_load_cases_levels() -> None:
    basico = load_cases(level="basico")
    intermediario = load_cases(level="intermediario")
    assert len(basico) == 6
    assert len(intermediario) == 10
    assert [c["case_id"] for c in basico] == ["C01", "C02", "C03", "C04", "C05", "C06"]


def test_retry_recovers_on_transient_503() -> None:
    state = {"calls": 0}
    delays: list[float] = []

    class FakeModels:
        def generate_content(self, **kwargs):
            state["calls"] += 1
            if state["calls"] == 1:
                raise RuntimeError("503 UNAVAILABLE: high demand")
            payload = json.dumps(
                {
                    "status": "respondido",
                    "resposta": "Taxa de R$ 47,50.",
                    "fontes_citadas": ["Manual 2026"],
                    "observacao_incerteza": "",
                }
            )
            return SimpleNamespace(
                text=payload,
                usage_metadata=SimpleNamespace(
                    prompt_token_count=120,
                    candidates_token_count=45,
                ),
            )

    res = call_llm(
        prompt="Qual a taxa?",
        spec=INTERMEDIARIO_CONFIGS["cfg_b_json_estruturado"],
        client=SimpleNamespace(models=FakeModels()),
        max_retries=3,
        retry_base_delay=2.0,
        sleep_fn=delays.append,
    )
    assert res.status == "ok"
    assert res.json_valid is True
    assert res.attempts == 2
    assert delays == [2.0]
    assert len(res.retry_errors) == 1
    assert is_transient_error(RuntimeError("503 UNAVAILABLE"))


def test_no_retry_on_non_transient_error() -> None:
    delays: list[float] = []

    class FakeModels:
        def generate_content(self, **kwargs):
            raise ValueError("Invalid argument: bad schema")

    res = call_llm(
        prompt="Teste",
        spec=INTERMEDIARIO_CONFIGS["cfg_a_texto_livre"],
        client=SimpleNamespace(models=FakeModels()),
        max_retries=3,
        sleep_fn=delays.append,
    )
    assert res.status == "error"
    assert res.attempts == 1
    assert delays == []
    assert res.retry_errors == []


def test_checkpoint_resumes_ok_and_retries_error(tmp_path: Path) -> None:
    calls_by_prompt: dict[str, int] = {}

    class FakeModels:
        def generate_content(self, **kwargs):
            prompt = kwargs["contents"]
            calls_by_prompt[prompt] = calls_by_prompt.get(prompt, 0) + 1
            if prompt == "q2" and calls_by_prompt[prompt] == 1:
                raise ValueError("Falha simulada na primeira rodada")
            return SimpleNamespace(
                text=f"ok-{prompt}",
                usage_metadata=SimpleNamespace(
                    prompt_token_count=50,
                    candidates_token_count=20,
                ),
            )

    client = SimpleNamespace(models=FakeModels())
    cases = [
        {"case_id": "C01", "category": "t", "expected_behavior": "answer", "question": "q1", "expected_facts": ["f1"]},
        {"case_id": "C02", "category": "t", "expected_behavior": "answer", "question": "q2", "expected_facts": ["f2"]},
    ]
    cfgs = {"cfg_a_texto_livre": INTERMEDIARIO_CONFIGS["cfg_a_texto_livre"]}

    r1 = execute_experiment(
        run_name="test_run",
        level_label="p2-intermediario",
        cases=cases,
        configs=cfgs,
        client=client,
        results_dir=tmp_path,
        resume=True,
        max_retries=1,
        request_interval=0.0,
        sleep_fn=lambda _: None,
        verbose=False,
    )
    assert r1["summary"]["cfg_a_texto_livre"]["ok_count"] == 1
    assert r1["summary"]["cfg_a_texto_livre"]["error_count"] == 1

    r2 = execute_experiment(
        run_name="test_run",
        level_label="p2-intermediario",
        cases=cases,
        configs=cfgs,
        client=client,
        results_dir=tmp_path,
        resume=True,
        max_retries=1,
        request_interval=0.0,
        sleep_fn=lambda _: None,
        verbose=False,
    )
    assert r2["resumed_from_checkpoint"] == 1
    assert r2["executed_now"] == 1
    assert r2["summary"]["cfg_a_texto_livre"]["ok_count"] == 2
    assert calls_by_prompt == {"q1": 1, "q2": 2}
