# P2 — Recomendação Fundamentada de Configuração (Vestibular UNIVESP 2026)

Assistente informativo baseado em LLM, desenvolvido de forma incremental para responder empiricamente à pergunta técnica:

> *"Qual configuração do LLM escolhido deve ser recomendada para responder dúvidas sobre documentos oficiais do Vestibular UNIVESP 2026, e quais evidências sustentam essa escolha e o uso ou não de RAG?"*

**Marco atual do repositório:** `p2-avancado` (Nível Avançado — Pipeline RAG Completo com `gemini-embedding-001`, Avaliação Separada de Recuperação e Geração, Protocolo de Estabilidade `3x3`, Suíte de 17 Testes e Recomendação Técnica Final com Condições para Piloto).

---

## Recomendação Técnica Final (Síntese Executiva)

- **Configuração recomendada para piloto:** **`cfg_b_rag_json`** — `gemini-3.5-flash-lite` com `temperature=0.1`, `top_p=0.95`, `max_output_tokens=700`, saída estruturada em JSON via schema Pydantic (`StructuredAnswer`), **RAG obrigatório** (`Dense`, `top_k=8` com `gemini-embedding-001`), *retry* exponencial limitado e *checkpoint* retomável.
- **Por que RAG é indispensável:** nos 7 casos factuais do edital 2026, o RAG elevou a nota ponderada de `1,29` para **`2,74` (`+1,46` pontos)** em `cfg_b_rag_json` (média geral de `1,80` → **`2,80`**), com **`10/10` citações ancoradas** nos trechos recuperados e zero alucinações, ao custo estimado de **`R$ 0,010411` por consulta** (~`R$ 10,41` a cada 1.000 atendimentos).
- **Por que `cfg_b_rag_json` venceu `cfg_a_rag_texto` e `cfg_c_rag_json_temp_0_7`:**
  - Frente ao **texto livre (`cfg_a_rag_texto`, nota `2,86`)**, entregou qualidade quase equivalente (`2,80`) **sem nenhum truncamento** (`cfg_a` truncou `C05` em `696/700` tokens), com **`p95` de latência 2,4x menor** (`3.315,4 ms` vs. `8.028,4 ms`), **-36,9% tokens de saída**, **-16,1% custo por chamada** e contrato JSON validado para integração.
  - Frente a **`temp=0.7` (`cfg_c_rag_json_temp_0_7`, nota `2,70`)**, evitou omissões de datas/horários (`C03` e `C05`), reduziu a mediana de latência pela metade (`1.736,4 ms` vs. `3.396,2 ms`) e precisou de **6x menos *retries*** no protocolo de estabilidade `3x3` (`1` vs. `6`).

---

## 1. Domínio, Tarefa e Público-Alvo

- **Domínio:** Processo Seletivo Vestibular UNIVESP 2026.
- **Tarefa delimitada:** Responder exclusivamente a dúvidas sobre regras, prazos, taxas, isenção/redução, formato da prova, pontuação acrescida e documentação de matrícula previstos nos documentos oficiais.
- **Público-alvo:** Candidatos e interessados no Vestibular UNIVESP 2026.
- **Limites estritos de escopo:** O assistente **não** avalia inscrições ou currículos, **não** prevê notas ou aprovação, **não** substitui a banca/comissão organizadora e **não** deve inventar informações externas não documentadas.

---

## 2. Provedor, Modelos e Referência de Custos

- **Provedor:** Google Gemini API (SDK oficial `google-genai`), executado localmente via Python 3.12.
- **Modelo de geração (fixo em todos os experimentos):** `gemini-3.5-flash-lite`.
- **Modelo de *embeddings* (`p2-avancado`):** `gemini-embedding-001` (`dim=3072`, `input_token_limit=2048`, `311` *chunks* indexados a partir dos 3 PDFs oficiais em `data/index/`).
- **Referência de precificação (custo estimado em R$):** US$ 0,30 / 1M tokens de entrada e US$ 2,50 / 1M tokens de saída (camada paga de referência para projeção em produção, sem cobrança real no plano gratuito), convertidos pela taxa PTAX de venda do BCB em 02/12/2026 (`R$ 5,5912`).

---

## 3. Configurações Comparadas (`p2-basico`, `p2-intermediario` e `p2-avancado`)

O modelo, `top_p=0.95`, `max_output_tokens=700` e `SYSTEM_INSTRUCTION_BASE` permanecem idênticos em todas as execuções, isolando **um fator por comparação** (formato, temperatura e presença de RAG):

| ID da Configuração | Marco | RAG | `temperature` | Formato de Saída | Fator Isolado |
| :--- | :---: | :---: | :---: | :--- | :--- |
| `cfg_a_texto_livre` | Básico / Interm. | Não | `0.1` | Texto livre (`text/plain`) | Linha de base sem RAG |
| `cfg_b_json_estruturado` | Básico / Interm. | Não | `0.1` | JSON Pydantic (`application/json`) | Isola **formato** vs. `cfg_a` |
| `cfg_c_json_temp_0_7` | Intermediário | Não | `0.7` | JSON Pydantic (`application/json`) | Isola **temperatura** vs. `cfg_b` |
| `cfg_a_rag_texto` | Avançado | Sim (`Dense`, `k=8`) | `0.1` | Texto livre (`text/plain`) | Isola **RAG** vs. `cfg_a` |
| **`cfg_b_rag_json`** *(Recomendada)* | Avançado | Sim (`Dense`, `k=8`) | `0.1` | JSON Pydantic (`application/json`) | Isola **RAG** vs. `cfg_b` e **formato** vs. `cfg_a_rag` |
| `cfg_c_rag_json_temp_0_7` | Avançado | Sim (`Dense`, `k=8`) | `0.7` | JSON Pydantic (`application/json`) | Isola **temperatura** com RAG vs. `cfg_b_rag` |

---

## 4. Arquitetura Modular do Fluxo em Etapas (`p2-avancado`)

```text
Entrada (Pergunta / Banco de Casos — data/cases/test_cases.json)
  ├── Etapa 1: Ingestão, Curadoria e Indexação Vetorial Offline
  │     └── Extração por página dos 3 PDFs oficiais, chunking (1200/200 chars) e embeddings L2 via gemini-embedding-001 (src/curate_corpus.py / src/rag_index.py → data/index/)
  ├── Etapa 2: Recuperação Controlada de Contexto (RAG)
  │     └── Busca Dense (top_k=8) ou Hybrid (Dense + BM25 RRF) com auditoria isolada de Recall@k (src/evaluate_retrieval.py / src/run_avancado.py)
  ├── Etapa 3: Execução Resiliente da Consulta ao LLM
  │     └── Prompt congelado + trechos recuperados com classificação de falhas transitórias (503/429/timeout) e retry exponencial (src/config.py / src/llm_client.py)
  ├── Etapa 4: Validação Estrutural e Persistência de Checkpoint
  │     └── Validação Pydantic (StructuredAnswer), cálculo de custo em R$ e gravação retomável (src/pipeline.py / src/run_stability_3x3.py)
  └── Etapa 5: Avaliação Ponderada, Fidelidade e Auditoria de Segurança
        └── Rubrica a priori, checagem de citações ancoradas e varredura de segredos em logs (src/evaluate_*.py / src/audit_summary.py)
```

---

## 5. Síntese Consolidada de Resultados

### 5.1 Avaliação Isolada de Recuperação (`p2-avancado`, 7 casos factuais + 3 não factuais)

| Modo de Recuperação | `Fact Recall@3` (`Full-Hit`) | `Fact Recall@5` (`Full-Hit`) | `Fact Recall@8` (`Full-Hit`) | Decisão Empírica |
| :--- | :---: | :---: | :---: | :--- |
| **`Dense` (vetorial puro)** | 76,19% (`4/7`) | 83,33% (`5/7`) | **90,48% (`6/7`)** | **Selecionado (`top_k=8`):** maior recall global; preservou `C07=1,00` e fechou `C09=1,00`. |
| `Hybrid` (`Dense + BM25 RRF`) | 76,19% (`4/7`) | 83,33% (`5/7`) | 88,10% (`5/7`) | Resolveu `C09` em `k=5` e melhorou `C03` (`0,67`), mas degradou `C07` (`1,00 → 0,50`). |

### 5.2 Comparação Direta Sem RAG (`p2-intermediario`) vs. Com RAG (`p2-avancado`)

| Configuração | RAG | Sucesso | JSON Válido | Retries | Nota Média (0–3) | Nota Factuais (7) | Trunc. | Fontes Fiéis | Mediana | p95 *(Máx.)* | Custo/OK (R$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `cfg_a_texto_livre` | Não | 10/10 | N/A | 0 | 2,15 | 1,79 | 0 | N/A | 3.771,6 ms | 17.708,3 ms *(19.495,5)* | R$ 0,003164 |
| `cfg_b_json_estruturado` | Não | 9/10 | 9/9 | 2 | 1,80 *(2,00 OK)* | 1,29 | 0 | N/A | 2.853,1 ms | 13.408,0 ms *(13.575,5)* | R$ 0,002193 |
| `cfg_c_json_temp_0_7` | Não | 10/10 | 10/10 | 2 | 1,95 | 1,50 | 0 | N/A | 1.388,9 ms | 11.715,7 ms *(12.969,7)* | R$ 0,002114 |
| `cfg_a_rag_texto` | Sim | 10/10 | N/A | 0 | **2,86** | **2,80** | **1** (`C05`) | 10/10 | 3.077,9 ms | 8.028,4 ms *(8.190,7)* | R$ 0,012410 |
| **`cfg_b_rag_json`** | **Sim** | **10/10** | **10/10** | **1** | **2,80** | **2,74** | **0** | **10/10** | **1.736,4 ms** | **3.315,4 ms** *(4.287,7)* | **R$ 0,010411** |
| `cfg_c_rag_json_temp_0_7` | Sim | 10/10 | 10/10 | 2 | 2,70 | 2,60 | 0 | 10/10 | 3.396,2 ms | 7.334,3 ms *(7.979,9)* | R$ 0,010294 |

### 5.3 Protocolo de Estabilidade `3x3` (`C05`, `C09`, `C10` × 3 repetições = 18 chamadas)

| Configuração | Sucesso / JSON | Retries | Acordo de `status` | Invariantes (`FullPass`) | Desvio-Padrão Saída (médio/caso) | Mediana | p95 | Custo Total (9 chamadas) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`cfg_b_rag_json`** | **9/9 (100%)** | **1** | **100%** | **100% (`9/9`)** | ±18,5 tokens | 7.140,8 ms | 9.091,9 ms | **R$ 0,088571** |
| `cfg_c_rag_json_temp_0_7` | 9/9 (100%) | 6 | 100% | 100% (`9/9`) | ±12,6 tokens | 2.654,2 ms | 8.088,7 ms | R$ 0,089927 |

*(A tabela do `p2-basico`, a análise caso a caso, a auditoria da IDE agêntica e as condições detalhadas para piloto constam em [`RELATORIO_EXECUCAO.md`](RELATORIO_EXECUCAO.md).)*

---

## 6. Corpus Oficial Curado (`data/corpus/`) e Índice Vetorial (`data/index/`)

1. `01_manual_candidato_2026.pdf` — Manual do Candidato Vestibular UNIVESP 2026 (Revisado, 62 págs., `134` *chunks*).
2. `02_portaria_01_2026_normas.pdf` — Portaria UNIVESP PR nº 01/2026, via SEI oficial (66 págs., `163` *chunks*).
3. `03_portaria_28_2026_matricula.pdf` — Portaria UNIVESP PR nº 28/2026, Normas Operacionais de Matrícula (6 págs., `14` *chunks*).

Metadados da curadoria em [`data/corpus/CORPUS_METADATA.json`](data/corpus/CORPUS_METADATA.json) e metadados do índice vetorial (`311` *chunks*, `3072` dimensões) em [`data/index/index_meta.json`](data/index/index_meta.json).

---

## 7. Instalação e Configuração do Ambiente

```powershell
# 1. Criar e ativar o ambiente virtual
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Instalar dependências
pip install -r requirements.txt

# 3. Configurar variáveis de ambiente (nunca versionar o .env)
Copy-Item .env.example .env
# Edite o .env e insira sua GEMINI_API_KEY
```

---

## 8. Comandos para Reprodução Completa (`p2-basico` → `p2-avancado`)

```powershell
# Validar conectividade e modelos ativos na Gemini API
python src/check_api.py

# Executar a suíte completa de testes automatizados (17 testes offline, sem chamadas à API)
pytest -v

# Reproduzir o nível básico (6 casos x 2 configurações, sem RAG)
python -m src.run_basico
python -m src.evaluate_basico

# Reproduzir o nível intermediário (10 casos x 3 configurações, sem RAG, com retry/checkpoint)
python -m src.run_intermediario
python -m src.evaluate_intermediario

# Reproduzir o nível avançado (avaliação isolada de recuperação, geração RAG e estabilidade 3x3)
# Opcional: reconstruir o índice do zero (~5 min na cota gratuita de 100 embeddings/min)
# python -m src.rag_index --rebuild
python -m src.evaluate_retrieval
python -m src.run_avancado
python -m src.evaluate_avancado
python -m src.run_stability_3x3

# Auditar resumo consolidado e varrer logs em busca de vazamento de segredos (100% offline)
python -m src.audit_summary --csv results\avancado_evaluated.csv
```

> **Dica de Reprodução (Avaliadores):** a pasta `data/index/` já contém os `311` *chunks* e *embeddings* pré-computados, evitando a reindexação de ~5 min e o risco de `429 RESOURCE_EXHAUSTED` no limite gratuito de `100 embeddings/min`. Para validação **100% offline** (sem consumir cota da API), execute `pytest -v`, `python -m src.evaluate_avancado` e `python -m src.audit_summary --csv results\avancado_evaluated.csv`. Caso tenha `GEMINI_API_KEY` configurada e queira reexecutar a etapa de recuperação sem refazer o índice, rode diretamente `python -m src.evaluate_retrieval` (apenas 1 lote com 10 *embeddings* de consulta).

---

## 9. Estrutura de Pastas

```text
p2-recomendacao-configuracao/
├── data/
│   ├── cases/
│   │   ├── rubric.json                          # Rubrica ponderada a priori e referência de preços/câmbio
│   │   └── test_cases.json                      # Banco de 10 casos de teste (C01-C06 básico; C01-C10 interm./avançado)
│   ├── corpus/
│   │   ├── 01_manual_candidato_2026.pdf
│   │   ├── 02_portaria_01_2026_normas.pdf
│   │   ├── 03_portaria_28_2026_matricula.pdf
│   │   └── CORPUS_METADATA.json                 # Metadados e auditoria da curadoria
│   └── index/
│       ├── chunks.json                          # 311 trechos normalizados com metadados de documento e páginas
│       ├── embeddings.npy                       # Matriz L2-normalizada (311 x 3072, gemini-embedding-001)
│       └── index_meta.json                      # Parâmetros e estatísticas da indexação
├── results/
│   ├── checkpoints/                             # Checkpoints retomáveis (intermediario e avancado)
│   ├── logs/                                    # Logs estruturados JSONL (auditados: 0 segredos)
│   ├── basico_*.{csv,md}                        # Evidências do marco p2-basico
│   ├── intermediario_*.{csv,md}                 # Evidências do marco p2-intermediario
│   ├── rag_retrieval_eval.{csv,json}            # Avaliação isolada de recuperação (Dense vs. Hybrid)
│   ├── avancado_retrieved_context.json          # Contextos top_k=8 congelados para isolamento experimental
│   ├── avancado_*.{csv,md,json}                 # Evidências e avaliação do marco p2-avancado
│   └── avancado_stability_3x3.{csv,json}        # Evidências do protocolo de estabilidade 3x3
├── src/
│   ├── check_api.py                             # Conectividade e listagem de modelos
│   ├── curate_corpus.py                         # Curadoria reprodutível dos PDFs oficiais
│   ├── config.py                                # Configurações congeladas, schema StructuredAnswer e custo em R$
│   ├── llm_client.py                            # Cliente Gemini API com retry exponencial limitado
│   ├── pipeline.py                              # Orquestrador modular com checkpoint e suporte a RAG
│   ├── rag_index.py                             # Extração, chunking, embeddings (rate-limited), Dense e BM25+RRF
│   ├── evaluate_retrieval.py                    # Avaliação isolada de Recall@3/@5/@8 (Dense vs. Hybrid)
│   ├── run_basico.py / evaluate_basico.py       # Execução e avaliação do nível básico
│   ├── run_intermediario.py / evaluate_intermediario.py
│   ├── run_avancado.py / evaluate_avancado.py   # Execução RAG, avaliação ponderada e fidelidade de fontes
│   ├── run_stability_3x3.py                     # Protocolo de estabilidade 3x3 (variância de respostas/latência)
│   └── audit_summary.py                         # CLI de resumo auditado e varredura de segredos em logs
├── tests/
│   ├── test_pipeline.py                         # Testes de isolamento, custo, schema, retry e checkpoint (7 testes)
│   ├── test_audit_summary.py                    # Testes do auditor CLI e scanner de segredos (4 testes)
│   └── test_rag.py                              # Testes offline de chunking, BM25/RRF, 429 retry, RAG e citações (6 testes)
├── .env.example
├── .gitignore
├── pytest.ini
├── requirements.txt
├── README.md
└── RELATORIO_EXECUCAO.md
```

---

## 10. Limitações Conhecidas e Condições para Piloto

- **Déficit residual de recuperação em `C03` (`Recall@8 = 0,33`):** trechos repetitivos de calendário ocuparam o *top-8*, ocultando `03_portaria_28_2026_matricula.pdf` pág. 1 (`sei.univesp.br` e PDF/JPEG). Embora o LLM tenha respondido com abstenção honesta sem inventar dados, o piloto deve incluir **diversificação por documento ou *reranking*** antes da geração.
- **Restrições do Free Tier e *jitter* de latência:** o limite de `100 embeddings/min` (`429`), falhas `503 UNAVAILABLE` e picos de latência (`840 ms` a `9.195 ms` no `3x3`) exigem migração para **camada paga com cota dedicada**, *timeout* de cliente `>= 20 s` e *retry* exponencial ativo no piloto.
- **Contrato de consumo JSON e calibração de status:** consumidores devem sempre validar a saída via `StructuredAnswer` (pois campos com *default* podem ser omitidos no JSON bruto, como ocorreu em `C08 | cfg_b`), e o prompt do piloto deve refinar a distinção entre `informacao_ausente` vs. `fora_de_escopo` (`C06`) e reforçar a desambiguação de perguntas amplas (`C07`).

---

## 11. Relatório Técnico e Vídeo de Demonstração

- **Relatório de Execução Completo:** [`RELATORIO_EXECUCAO.md`](RELATORIO_EXECUCAO.md)
- **Vídeo de Demonstração (YouTube não listado, 6m29s):** [[https://youtu.be/UIOKp1DKqj4](https://youtu.be/UIOKp1DKqj4)]([https://youtu.be/UIOKp1DKqj4](https://youtu.be/UIOKp1DKqj4))
