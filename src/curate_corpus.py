import json
import shutil
from pathlib import Path
from pypdf import PdfReader, PdfWriter

RAW_DIR = Path("data/raw")
CORPUS_DIR = Path("data/corpus")
CORPUS_DIR.mkdir(parents=True, exist_ok=True)

# 1. Manual do Candidato (62 págs.)
src_manual = RAW_DIR / "Manual_do_Candidato__-_Processo_Seletivo_Vestibular_2026_REVISADO.pdf"
dst_manual = CORPUS_DIR / "01_manual_candidato_2026.pdf"
shutil.copy2(src_manual, dst_manual)

# 2. Portaria PR nº 01/2026 — recorte da via SEI limpa (págs. 69..134 -> índices 68..133)
src_p01 = RAW_DIR / "e4783f5e-2c35-4a33-be4c-fd90ba7be16f.pdf"
dst_p01 = CORPUS_DIR / "02_portaria_01_2026_normas.pdf"
reader_p01 = PdfReader(src_p01)
writer_p01 = PdfWriter()
for page in reader_p01.pages[68:]:
    writer_p01.add_page(page)
with dst_p01.open("wb") as f:
    writer_p01.write(f)

# 3. Portaria PR nº 28/2026 — Normas Operacionais de Matrícula (6 págs.)
src_p28 = RAW_DIR / "SEI_0108989382_DOE__Portaria__Secao_1___Normativo_-1-1.pdf"
dst_p28 = CORPUS_DIR / "03_portaria_28_2026_matricula.pdf"
shutil.copy2(src_p28, dst_p28)

# Auditoria de páginas e extração de texto
docs_info = [
    {
        "doc_id": "DOC-01",
        "filename": dst_manual.name,
        "title": "Manual do Candidato - Processo Seletivo Vestibular Univesp 2026 (Revisado)",
        "source": "UNIVESP (vestibular.univesp.br / univesp.br)",
        "version_date": "2026-01 (Edição Vestibular 2026 - Revisado)",
        "relevant_sections": "Eixos e cursos, cronograma, inscrições, taxa/isenção/redução, prova, matrícula, pontuação acrescida e anexos I-V",
    },
    {
        "doc_id": "DOC-02",
        "filename": dst_p01.name,
        "title": "Portaria UNIVESP PR nº 01/2026 - Normas do Processo Seletivo de 2026",
        "source": "UNIVESP / SEI 253.00000279/2025-34 (DOE-SP 30/01/2026)",
        "version_date": "2026-01-30",
        "relevant_sections": "Artigos 1º ao 26 (regras completas de inscrição, isenção/redução, PCD, prova, desclassificação, chamadas, matrícula, pontuação acrescida) e Anexos I-VI",
        "curation_note": "Removidas as páginas 1-68 do PDF bruto (cópia duplicada do DOE-SP), preservando exclusivamente as 66 páginas da via SEI oficial (págs. 69-134 do original).",
    },
    {
        "doc_id": "DOC-03",
        "filename": dst_p28.name,
        "title": "Portaria UNIVESP PR nº 28/2026 - Normas Operacionais para Matrícula (1º Semestre 2026)",
        "source": "UNIVESP / SEI 253.00000279/2025-34",
        "version_date": "2026-05-27",
        "relevant_sections": "Artigos 1º ao 9º (matrícula online no portal SEI, chave de acesso, upload por documento, horários das 3 chamadas e canais de atendimento 0800/WhatsApp)",
    },
]

for item in docs_info:
    pdf_path = CORPUS_DIR / item["filename"]
    r = PdfReader(pdf_path)
    chars = sum(len((p.extract_text() or "").strip()) for p in r.pages)
    first_line = ((r.pages[0].extract_text() or "").strip().splitlines() or [""])[0][:80]
    item["pages"] = len(r.pages)
    item["extracted_chars"] = chars
    print(f"[OK] {item['doc_id']} | {item['filename']} | {item['pages']} págs | {chars:,} chars | p1='{first_line}'")

metadata = {
    "domain": "Processo Seletivo Vestibular UNIVESP 2026",
    "documents": docs_info,
    "excluded_raw_files": [
        {
            "filename": "SEI_0108989382_DOE__Portaria__Secao_1___Normativo_-1-1 (1).pdf",
            "reason": "Cópia duplicada exata da Portaria PR nº 28/2026.",
        },
        {
            "filename": "Vestibular – Univesp.pdf",
            "reason": "Impressão da página web misturando edições antigas (2017-2025), descartada para evitar contaminação temporal no RAG.",
        },
    ],
    "inconsistency_handling": [
        {
            "topic": "Data de matrícula da 3ª chamada",
            "conflict": "Portaria PR nº 01/2026 (Anexo II) traz erro material '18/06 e 19/06/2025', enquanto o Manual do Candidato (Revisado) e a Portaria PR nº 28/2026 registram '18/06 e 19/06/2026' (das 10h às 18h).",
            "resolution_rule": "Prevalece a norma posterior e específica de matrícula (Portaria PR nº 28/2026, de 27/05/2026) confirmada pelo Manual Revisado: 18/06/2026 (10h) a 19/06/2026 (18h).",
        }
    ],
}

meta_path = CORPUS_DIR / "CORPUS_METADATA.json"
meta_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"\nMetadados salvos em: {meta_path}")
