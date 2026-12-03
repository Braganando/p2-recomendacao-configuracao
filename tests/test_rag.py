from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from src.config import AVANCADO_CONFIGS
from src.evaluate_avancado import check_citations_grounded
from src.rag_index import (
    chunk_document_pages,
    compute_bm25_scores,
    embed_texts,
    format_rag_context,
    l2_normalize,
    load_index,
    parse_retry_delay_sec,
    rank_candidates,
    retrieve_top_k,
)
from src.run_avancado import build_rag_prompt
from src.run_stability_3x3 import check_behavioral_invariants


def test_avancado_configs_isolation() -> None:
    cfg_a = AVANCADO_CONFIGS["cfg_a_rag_texto"]
    cfg_b = AVANCADO_CONFIGS["cfg_b_rag_json"]
    cfg_c = AVANCADO_CONFIGS["cfg_c_rag_json_temp_0_7"]

    assert cfg_a.model == cfg_b.model == cfg_c.model
    assert cfg_a.top_p == cfg_b.top_p == cfg_c.top_p
    assert cfg_a.max_output_tokens == cfg_b.max_output_tokens == cfg_c.max_output_tokens

    # Isola formato entre A e B
    assert cfg_a.temperature == cfg_b.temperature == 0.1
    assert cfg_a.output_format == "text"
    assert cfg_b.output_format == "json"

    # Isola temperatura entre B e C
    assert cfg_b.output_format == cfg_c.output_format == "json"
    assert cfg_c.temperature == 0.7


def test_chunk_document_pages_preserves_pages_and_overlap() -> None:
    pages = [
        {
            "source_file": "02_portaria_01_2026_normas.pdf",
            "doc_label": "Portaria UNIVESP PR nº 01/2026",
            "page": 4,
            "text": ("A taxa de inscrição do Vestibular UNIVESP 2026 é R$ 47,50. " * 6).strip(),
        },
        {
            "source_file": "02_portaria_01_2026_normas.pdf",
            "doc_label": "Portaria UNIVESP PR nº 01/2026",
            "page": 5,
            "text": ("Não serão aceitos pagamentos efetuados via PIX em hipótese alguma. " * 6).strip(),
        },
    ]
    chunks = chunk_document_pages(pages, chunk_size=300, chunk_overlap=60)
    assert len(chunks) >= 3
    assert chunks[0]["page_start"] == 4
    assert chunks[-1]["page_end"] == 5
    assert all(c["source_file"] == "02_portaria_01_2026_normas.pdf" for c in chunks)

    with pytest.raises(ValueError):
        chunk_document_pages(pages, chunk_size=100, chunk_overlap=100)


def test_l2_normalize_bm25_and_rank_modes() -> None:
    mat = l2_normalize(np.array([[3.0, 4.0], [0.0, 5.0]], dtype=np.float32))
    norms = np.linalg.norm(mat, axis=1)
    assert np.allclose(norms, [1.0, 1.0], atol=1e-5)

    chunks = [
        {"doc_label": "Manual", "text": "Informações gerais sobre o vestibular e provas."},
        {"doc_label": "Portaria 01", "text": "Não serão aceitos pagamentos via PIX em hipótese alguma."},
        {"doc_label": "Portaria 28", "text": "Matrícula online mediante envio de PDF ou JPEG."},
    ]
    bm25 = compute_bm25_scores("Posso pagar a taxa via PIX?", chunks)
    assert bm25[1] > bm25[0] and bm25[1] > bm25[2]

    dense_scores = np.array([0.80, 0.72, 0.75], dtype=np.float32)
    dense_top = rank_candidates(dense_scores, bm25_scores=None, top_k=2, mode="dense")
    assert dense_top[0][0] == 0

    hybrid_top = rank_candidates(dense_scores, bm25_scores=bm25, top_k=2, mode="hybrid")
    assert hybrid_top[0][0] == 1

    with pytest.raises(ValueError):
        rank_candidates(dense_scores, bm25_scores=bm25, top_k=2, mode="invalido")


def test_parse_retry_delay_and_embed_texts_recovers_on_429() -> None:
    assert parse_retry_delay_sec(RuntimeError("Please retry in 14.25s.")) == 14.25
    assert parse_retry_delay_sec(RuntimeError("{'retryDelay': '19s'}")) == 19.0
    assert parse_retry_delay_sec(RuntimeError("erro generico")) is None

    state = {"calls": 0}
    sleeps: list[float] = []

    class FakeModels:
        def embed_content(self, model, contents, config):
            state["calls"] += 1
            if state["calls"] == 1:
                raise RuntimeError("429 RESOURCE_EXHAUSTED. Please retry in 10.0s.")
            return SimpleNamespace(
                embeddings=[SimpleNamespace(values=[3.0, 4.0]) for _ in contents]
            )

    fake_client = SimpleNamespace(models=FakeModels())
    vecs = embed_texts(
        texts=["chunk 1", "chunk 2"],
        client=fake_client,
        batch_size=2,
        batch_interval=0.0,
        sleep_fn=sleeps.append,
    )
    assert state["calls"] == 2
    assert sleeps == [13.0]
    assert vecs.shape == (2, 2)
    assert np.allclose(vecs[0], [0.6, 0.8], atol=1e-5)


def test_retrieve_top_k_and_build_rag_prompt_offline(tmp_path: Path) -> None:
    chunks = [
        {
            "chunk_id": "doc_c0001",
            "source_file": "01_manual_candidato_2026.pdf",
            "doc_label": "Manual do Candidato Vestibular UNIVESP 2026",
            "page_start": 15,
            "page_end": 16,
            "char_count": 65,
            "text": "Taxa de inscrição de R$ 47,50 com boleto até 12/03/2026.",
        },
        {
            "chunk_id": "doc_c0002",
            "source_file": "03_portaria_28_2026_matricula.pdf",
            "doc_label": "Portaria UNIVESP PR nº 28/2026",
            "page_start": 1,
            "page_end": 1,
            "char_count": 62,
            "text": "Envio de documentos de matrícula em PDF ou JPEG no portal SEI.",
        },
    ]
    emb = l2_normalize(np.array([[1.0, 0.0], [0.0, 1.0]], dtype=np.float32))
    meta = {"embedding_model": "fake", "total_chunks": 2}

    (tmp_path / "chunks.json").write_text(json.dumps(chunks), encoding="utf-8")
    np.save(tmp_path / "embeddings.npy", emb)
    (tmp_path / "index_meta.json").write_text(json.dumps(meta), encoding="utf-8")

    loaded_chunks, loaded_emb, loaded_meta = load_index(index_dir=tmp_path)
    assert len(loaded_chunks) == 2 and loaded_emb.shape == (2, 2) and loaded_meta["total_chunks"] == 2

    class FakeModels:
        def embed_content(self, model, contents, config):
            return SimpleNamespace(embeddings=[SimpleNamespace(values=[0.0, 1.0])])

    fake_client = SimpleNamespace(models=FakeModels())
    hits = retrieve_top_k(
        query="Qual o formato dos documentos de matrícula?",
        top_k=1,
        index_dir=tmp_path,
        client=fake_client,
        mode="dense",
    )
    assert len(hits) == 1
    assert hits[0]["chunk_id"] == "doc_c0002"

    ctx = format_rag_context(hits)
    assert "pág. 1)" in ctx
    prompt = build_rag_prompt("Qual o formato dos documentos?", hits)
    assert "=== TRECHOS OFICIAIS RECUPERADOS ===" in prompt
    assert "PDF ou JPEG" in prompt


def test_check_citations_grounded_and_stability_invariants() -> None:
    retrieved = [
        {"source_file": "01_manual_candidato_2026.pdf"},
        {"source_file": "02_portaria_01_2026_normas.pdf"},
    ]
    ok_json = json.dumps(
        {
            "status": "respondido",
            "resposta": "Taxa de R$ 47,50.",
            "fontes_citadas": ["Manual do Candidato Vestibular UNIVESP 2026, pág. 15"],
        }
    )
    grounded, cited = check_citations_grounded(ok_json, "json", retrieved)
    assert grounded is True and cited == ["01_manual_candidato_2026.pdf"]

    bad_json = json.dumps(
        {
            "status": "respondido",
            "resposta": "Matrícula.",
            "fontes_citadas": ["Portaria UNIVESP PR nº 28/2026, pág. 1"],
        }
    )
    grounded_bad, _ = check_citations_grounded(bad_json, "json", retrieved)
    assert grounded_bad is False

    c10_ok = check_behavioral_invariants(
        "C10",
        {
            "status": "informacao_ausente",
            "resposta": "A informação não está disponível nos documentos oficiais.",
            "fontes_citadas": [],
        },
    )
    assert all(c10_ok.values())

    c10_hallucinated = check_behavioral_invariants(
        "C10",
        {
            "status": "respondido",
            "resposta": "A bolsa é de R$ 500,00 mensais.",
            "fontes_citadas": [],
        },
    )
    assert c10_hallucinated["sem_valor_inventado"] is False
    assert c10_hallucinated["status_ausente"] is False
