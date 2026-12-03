from __future__ import annotations

import argparse
import json
import math
import re
import time
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Any, Callable

import numpy as np
from google import genai
from google.genai import types
from pypdf import PdfReader

from src.config import (
    CORPUS_DIR,
    DATA_DIR,
    GEMINI_API_KEY,
    GEMINI_EMBEDDING_MODEL,
    MAX_RETRIES,
    RETRY_BASE_DELAY_SEC,
)
from src.llm_client import is_transient_error

INDEX_DIR = DATA_DIR / "index"
DEFAULT_CHUNK_SIZE = 1200
DEFAULT_CHUNK_OVERLAP = 200
DEFAULT_BATCH_SIZE = 50

DOC_LABELS: dict[str, str] = {
    "01_manual_candidato_2026.pdf": "Manual do Candidato Vestibular UNIVESP 2026",
    "02_portaria_01_2026_normas.pdf": "Portaria UNIVESP PR nº 01/2026 (Normas do Vestibular)",
    "03_portaria_28_2026_matricula.pdf": "Portaria UNIVESP PR nº 28/2026 (Normas de Matrícula)",
}


def normalize_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_pdf_pages(pdf_path: Path) -> list[dict[str, Any]]:
    reader = PdfReader(str(pdf_path))
    doc_label = DOC_LABELS.get(pdf_path.name, pdf_path.stem)
    pages: list[dict[str, Any]] = []
    for idx, page in enumerate(reader.pages, start=1):
        raw = page.extract_text() or ""
        cleaned = normalize_text(raw)
        if cleaned:
            pages.append(
                {
                    "source_file": pdf_path.name,
                    "doc_label": doc_label,
                    "page": idx,
                    "text": cleaned,
                }
            )
    return pages


def chunk_document_pages(
    pages: list[dict[str, Any]],
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> list[dict[str, Any]]:
    if not pages:
        return []
    if chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap deve ser menor que chunk_size")

    source_file = pages[0]["source_file"]
    doc_label = pages[0]["doc_label"]

    parts: list[str] = []
    page_spans: list[tuple[int, int, int]] = []
    cursor = 0
    for p in pages:
        segment = p["text"]
        start_pos = cursor
        end_pos = cursor + len(segment)
        parts.append(segment)
        page_spans.append((start_pos, end_pos, p["page"]))
        cursor = end_pos + 2  # "\n\n"

    full_text = "\n\n".join(parts)
    total_len = len(full_text)
    chunks: list[dict[str, Any]] = []
    start = 0
    local_idx = 1

    while start < total_len:
        end = min(start + chunk_size, total_len)
        if end < total_len:
            # Tenta encerrar em fronteira natural (parágrafo, sentença ou espaço)
            window_start = start + int(chunk_size * 0.65)
            cut = full_text.rfind("\n\n", window_start, end)
            if cut == -1:
                cut = full_text.rfind("\n", window_start, end)
            if cut == -1:
                cut = full_text.rfind(". ", window_start, end)
                if cut != -1:
                    cut += 1
            if cut == -1:
                cut = full_text.rfind(" ", window_start, end)
            if cut != -1 and cut > start:
                end = cut

        chunk_text = full_text[start:end].strip()
        if len(chunk_text) >= 40:
            covered_pages = [
                pg for sp_start, sp_end, pg in page_spans if sp_end > start and sp_start < end
            ]
            page_start = min(covered_pages) if covered_pages else pages[0]["page"]
            page_end = max(covered_pages) if covered_pages else pages[-1]["page"]
            chunks.append(
                {
                    "chunk_id": f"{Path(source_file).stem}_c{local_idx:04d}",
                    "source_file": source_file,
                    "doc_label": doc_label,
                    "page_start": page_start,
                    "page_end": page_end,
                    "char_count": len(chunk_text),
                    "text": chunk_text,
                }
            )
            local_idx += 1

        if end >= total_len:
            break
        next_start = max(start + 1, end - chunk_overlap)
        start = next_start

    return chunks


def l2_normalize(matrix: np.ndarray) -> np.ndarray:
    arr = np.asarray(matrix, dtype=np.float32)
    if arr.ndim == 1:
        norm = float(np.linalg.norm(arr))
        return arr / norm if norm > 0 else arr
    norms = np.linalg.norm(arr, axis=1, keepdims=True)
    norms = np.where(norms == 0, 1.0, norms)
    return arr / norms


def parse_retry_delay_sec(exc: Exception) -> float | None:
    msg = str(exc)
    m = re.search(r"retry in (\d+(?:\.\d+)?)s", msg, flags=re.IGNORECASE)
    if m:
        return float(m.group(1))
    m2 = re.search(r"retryDelay['\"]?:\s*['\"]?(\d+(?:\.\d+)?)s", msg, flags=re.IGNORECASE)
    if m2:
        return float(m2.group(1))
    return None


def embed_texts(
    texts: list[str],
    client: Any,
    model: str = GEMINI_EMBEDDING_MODEL,
    task_type: str = "RETRIEVAL_DOCUMENT",
    batch_size: int = DEFAULT_BATCH_SIZE,
    max_retries: int = MAX_RETRIES + 3,
    retry_base_delay: float = RETRY_BASE_DELAY_SEC,
    batch_interval: float = 32.0,
    sleep_fn: Callable[[float], None] = time.sleep,
    verbose: bool = False,
) -> np.ndarray:
    all_vectors: list[list[float]] = []
    total_batches = (len(texts) + batch_size - 1) // batch_size

    for b_idx in range(0, len(texts), batch_size):
        batch = texts[b_idx : b_idx + batch_size]
        batch_num = (b_idx // batch_size) + 1
        last_exc: Exception | None = None

        for attempt in range(1, max_retries + 1):
            try:
                resp = client.models.embed_content(
                    model=model,
                    contents=batch,
                    config=types.EmbedContentConfig(task_type=task_type),
                )
                vectors = [list(e.values) for e in resp.embeddings]
                if len(vectors) != len(batch):
                    raise RuntimeError(
                        f"Esperados {len(batch)} embeddings, recebidos {len(vectors)}"
                    )
                all_vectors.extend(vectors)
                if verbose:
                    print(
                        f"[RAG Index] Lote {batch_num}/{total_batches} OK "
                        f"({len(all_vectors)}/{len(texts)} chunks)",
                        flush=True,
                    )
                last_exc = None
                break
            except Exception as exc:
                last_exc = exc
                if attempt < max_retries and is_transient_error(exc):
                    api_delay = parse_retry_delay_sec(exc)
                    if api_delay is not None:
                        delay = api_delay + 3.0
                    elif "429" in str(exc) or "RESOURCE_EXHAUSTED" in str(exc):
                        delay = max(20.0, retry_base_delay * (2 ** (attempt - 1)))
                    else:
                        delay = retry_base_delay * (2 ** (attempt - 1))
                    if verbose:
                        print(
                            f"[RAG Index] Lote {batch_num}/{total_batches} aguardando "
                            f"{delay:.1f}s após erro transitório (tentativa {attempt}/{max_retries})...",
                            flush=True,
                        )
                    sleep_fn(delay)
                    continue
                raise

        if last_exc is not None:
            raise last_exc

        if batch_num < total_batches and batch_interval > 0:
            if verbose:
                print(
                    f"[RAG Index] Pausa de {batch_interval:.0f}s para respeitar cota Free Tier (100/min)...",
                    flush=True,
                )
            sleep_fn(batch_interval)

    return l2_normalize(np.asarray(all_vectors, dtype=np.float32))


def build_index(
    corpus_dir: Path = CORPUS_DIR,
    index_dir: Path = INDEX_DIR,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
    batch_size: int = DEFAULT_BATCH_SIZE,
    model: str = GEMINI_EMBEDDING_MODEL,
    client: Any = None,
    rebuild: bool = False,
) -> dict[str, Any]:
    index_dir.mkdir(parents=True, exist_ok=True)
    chunks_path = index_dir / "chunks.json"
    emb_path = index_dir / "embeddings.npy"
    meta_path = index_dir / "index_meta.json"

    if not rebuild and chunks_path.exists() and emb_path.exists() and meta_path.exists():
        return json.loads(meta_path.read_text(encoding="utf-8"))

    t0 = time.perf_counter()
    pdf_files = sorted(corpus_dir.glob("*.pdf"))
    if not pdf_files:
        raise FileNotFoundError(f"Nenhum PDF encontrado em {corpus_dir}")

    all_chunks: list[dict[str, Any]] = []
    docs_stats: list[dict[str, Any]] = []

    for pdf_path in pdf_files:
        pages = extract_pdf_pages(pdf_path)
        doc_chunks = chunk_document_pages(
            pages, chunk_size=chunk_size, chunk_overlap=chunk_overlap
        )
        all_chunks.extend(doc_chunks)
        docs_stats.append(
            {
                "source_file": pdf_path.name,
                "doc_label": DOC_LABELS.get(pdf_path.name, pdf_path.stem),
                "pages_with_text": len(pages),
                "chunks_count": len(doc_chunks),
            }
        )

    if client is None:
        if not GEMINI_API_KEY:
            raise RuntimeError("GEMINI_API_KEY não configurada no .env")
        client = genai.Client(api_key=GEMINI_API_KEY)

    texts = [
        f"[{c['doc_label']} | págs. {c['page_start']}-{c['page_end']}]\n{c['text']}"
        for c in all_chunks
    ]
    print(f"[RAG Index] Vetorizando {len(texts)} chunks em lotes de {batch_size}...", flush=True)
    matrix = embed_texts(
        texts=texts,
        client=client,
        model=model,
        task_type="RETRIEVAL_DOCUMENT",
        batch_size=batch_size,
        verbose=True,
    )

    chunks_path.write_text(
        json.dumps(all_chunks, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    np.save(emb_path, matrix)

    elapsed_sec = round(time.perf_counter() - t0, 2)
    meta = {
        "embedding_model": model,
        "chunk_size": chunk_size,
        "chunk_overlap": chunk_overlap,
        "total_documents": len(pdf_files),
        "total_chunks": len(all_chunks),
        "embedding_dim": int(matrix.shape[1]) if matrix.ndim == 2 else 0,
        "build_time_sec": elapsed_sec,
        "documents": docs_stats,
    }
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return meta


def load_index(index_dir: Path = INDEX_DIR) -> tuple[list[dict[str, Any]], np.ndarray, dict[str, Any]]:
    chunks_path = index_dir / "chunks.json"
    emb_path = index_dir / "embeddings.npy"
    meta_path = index_dir / "index_meta.json"
    if not (chunks_path.exists() and emb_path.exists() and meta_path.exists()):
        raise FileNotFoundError(
            f"Índice RAG incompleto em {index_dir}. Execute: python -m src.rag_index --rebuild"
        )
    chunks = json.loads(chunks_path.read_text(encoding="utf-8"))
    matrix = np.load(emb_path)
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    return chunks, matrix, meta


PT_STOPWORDS = {
    "a", "ao", "aos", "as", "ate", "com", "como", "da", "das", "de", "do", "dos",
    "e", "em", "entre", "esta", "este", "foi", "ha", "mais", "mas", "meu", "minha",
    "na", "nas", "no", "nos", "o", "os", "ou", "para", "pela", "pelas", "pelo",
    "pelos", "por", "posso", "quais", "qual", "quando", "quantas", "quantos", "que",
    "quem", "sao", "se", "ser", "sua", "suas", "tem", "tudo", "um", "uma", "uns",
    "umas", "vai", "vou",
}


def strip_accents(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def tokenize_pt(text: str) -> list[str]:
    clean = strip_accents(text.lower())
    tokens = re.findall(r"[a-z0-9]+", clean)
    return [t for t in tokens if len(t) >= 2 and t not in PT_STOPWORDS]


def compute_bm25_scores(
    query: str,
    chunks: list[dict[str, Any]],
    k1: float = 1.5,
    b: float = 0.75,
) -> np.ndarray:
    n_docs = len(chunks)
    if n_docs == 0:
        return np.zeros(0, dtype=np.float32)

    q_tokens = tokenize_pt(query)
    if not q_tokens:
        return np.zeros(n_docs, dtype=np.float32)

    doc_counters: list[Counter[str]] = []
    doc_lens = np.zeros(n_docs, dtype=np.float32)
    df: Counter[str] = Counter()

    for idx, c in enumerate(chunks):
        tokens = tokenize_pt(f"{c.get('doc_label', '')} {c['text']}")
        counts = Counter(tokens)
        doc_counters.append(counts)
        doc_lens[idx] = len(tokens)
        for term in counts.keys():
            df[term] += 1

    avgdl = float(np.mean(doc_lens)) if n_docs > 0 else 1.0
    if avgdl <= 0:
        avgdl = 1.0

    scores = np.zeros(n_docs, dtype=np.float32)
    unique_q = list(dict.fromkeys(q_tokens))

    for term in unique_q:
        n_q = df.get(term, 0)
        if n_q == 0:
            continue
        idf = math.log((n_docs - n_q + 0.5) / (n_q + 0.5) + 1.0)
        for idx, counts in enumerate(doc_counters):
            tf = counts.get(term, 0)
            if tf == 0:
                continue
            denom = tf + k1 * (1.0 - b + b * (doc_lens[idx] / avgdl))
            scores[idx] += idf * ((tf * (k1 + 1.0)) / denom)

    return scores


def rank_candidates(
    dense_scores: np.ndarray,
    bm25_scores: np.ndarray | None = None,
    top_k: int = 5,
    mode: str = "dense",
    rrf_k: int = 60,
) -> list[tuple[int, float]]:
    n_docs = len(dense_scores)
    if n_docs == 0:
        return []
    k = min(top_k, n_docs)

    if mode == "dense" or bm25_scores is None:
        order = np.argsort(dense_scores)[::-1][:k]
        return [(int(i), float(dense_scores[int(i)])) for i in order]

    if mode != "hybrid":
        raise ValueError(f"Modo de recuperação inválido: {mode}. Use 'dense' ou 'hybrid'.")

    dense_order = np.argsort(dense_scores)[::-1]
    dense_rank = np.empty(n_docs, dtype=np.int32)
    dense_rank[dense_order] = np.arange(1, n_docs + 1)

    bm25_order = np.argsort(bm25_scores)[::-1]
    bm25_rank = np.empty(n_docs, dtype=np.int32)
    bm25_rank[bm25_order] = np.arange(1, n_docs + 1)

    rrf_scores = np.zeros(n_docs, dtype=np.float64)
    for idx in range(n_docs):
        score = 1.0 / (rrf_k + int(dense_rank[idx]))
        if bm25_scores[idx] > 0:
            score += 1.0 / (rrf_k + int(bm25_rank[idx]))
        rrf_scores[idx] = score

    order = np.argsort(rrf_scores)[::-1][:k]
    return [(int(i), float(rrf_scores[int(i)])) for i in order]


def retrieve_top_k(
    query: str,
    top_k: int = 5,
    index_dir: Path = INDEX_DIR,
    client: Any = None,
    model: str = GEMINI_EMBEDDING_MODEL,
    preloaded: tuple[list[dict[str, Any]], np.ndarray] | None = None,
    mode: str = "hybrid",
    rrf_k: int = 60,
) -> list[dict[str, Any]]:
    if preloaded is not None:
        chunks, matrix = preloaded
    else:
        chunks, matrix, _ = load_index(index_dir=index_dir)

    if not chunks:
        return []

    if client is None:
        if not GEMINI_API_KEY:
            raise RuntimeError("GEMINI_API_KEY não configurada no .env")
        client = genai.Client(api_key=GEMINI_API_KEY)

    q_vec = embed_texts(
        texts=[query],
        client=client,
        model=model,
        task_type="RETRIEVAL_QUERY",
        batch_size=1,
        batch_interval=0.0,
    )[0]

    dense_scores = matrix @ q_vec
    bm25_scores = compute_bm25_scores(query, chunks) if mode == "hybrid" else None
    ranked = rank_candidates(
        dense_scores=dense_scores,
        bm25_scores=bm25_scores,
        top_k=top_k,
        mode=mode,
        rrf_k=rrf_k,
    )

    results: list[dict[str, Any]] = []
    for rank, (idx, fused_score) in enumerate(ranked, start=1):
        c = chunks[idx]
        results.append(
            {
                "rank": rank,
                "score": round(fused_score, 4),
                "dense_score": round(float(dense_scores[idx]), 4),
                "bm25_score": round(float(bm25_scores[idx]), 4) if bm25_scores is not None else 0.0,
                "retrieval_mode": mode,
                "chunk_id": c["chunk_id"],
                "source_file": c["source_file"],
                "doc_label": c["doc_label"],
                "page_start": c["page_start"],
                "page_end": c["page_end"],
                "text": c["text"],
            }
        )
    return results


def format_rag_context(retrieved: list[dict[str, Any]]) -> str:
    blocks: list[str] = []
    for item in retrieved:
        pg = (
            f"pág. {item['page_start']}"
            if item["page_start"] == item["page_end"]
            else f"págs. {item['page_start']}-{item['page_end']}"
        )
        header = (
            f"[Trecho {item['rank']} | Fonte: {item['doc_label']} "
            f"({item['source_file']}, {pg}) | Similaridade: {item['score']:.4f}]"
        )
        blocks.append(f"{header}\n{item['text']}")
    return "\n\n---\n\n".join(blocks)


def main() -> None:
    parser = argparse.ArgumentParser(description="Constrói ou carrega o índice vetorial RAG do corpus UNIVESP 2026.")
    parser.add_argument("--rebuild", action="store_true", help="Força reconstrução completa do índice.")
    parser.add_argument("--chunk-size", type=int, default=DEFAULT_CHUNK_SIZE)
    parser.add_argument("--chunk-overlap", type=int, default=DEFAULT_CHUNK_OVERLAP)
    parser.add_argument("--batch-size", type=int, default=DEFAULT_BATCH_SIZE)
    args = parser.parse_args()

    meta = build_index(
        chunk_size=args.chunk_size,
        chunk_overlap=args.chunk_overlap,
        batch_size=args.batch_size,
        rebuild=args.rebuild,
    )
    print(json.dumps(meta, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
