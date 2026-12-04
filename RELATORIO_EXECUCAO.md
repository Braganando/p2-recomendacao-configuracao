# Relatório de Execução — P2: Recomendação Fundamentada de Configuração

**Projeto:** Assistente Informativo sobre Documentos Oficiais do Vestibular UNIVESP 2026  
**Marco atual:** `p2-avancado` (Nível Avançado — RAG Completo, Avaliação Separada de Recuperação e Geração, Estabilidade `3x3`, 17 Testes e Recomendação Final com Condições para Piloto)  
**Data:** 03/12/2026  
**Vídeo de Demonstração (YouTube não listado, 6m29s):** [[https://youtu.be/UIOKp1DKqj4](https://youtu.be/UIOKp1DKqj4)]([https://youtu.be/UIOKp1DKqj4](https://youtu.be/UIOKp1DKqj4))  

---

## 1. Definição da Tarefa e do Domínio

- **Iniciativa educacional escolhida:** Processo Seletivo Vestibular UNIVESP 2026 (24.029 vagas distribuídas nos eixos de Licenciaturas, Computação e Negócios e Produção).
- **Tarefa delimitada:** Responder exclusivamente a dúvidas factuais e procedimentais baseadas nos documentos oficiais do Vestibular UNIVESP 2026 (inscrição, taxas, isenção/redução, formato e regras da prova, pontuação acrescida, cronograma e matrícula).
- **Limites estritos de escopo:**
  - O sistema **não** avalia currículos ou inscrições individuais.
  - O sistema **não** prevê notas de corte, classificações ou chances de aprovação.
  - O sistema **não** substitui a banca examinadora ou a comissão organizadora.
  - O sistema **não** deve preencher lacunas com dados externos ou inventados; diante de ausência de informação, deve declarar incerteza/abstenção explicitamente.

---

## 2. Provedor, Modelos e Referência Operacional (C10)

- **Provedor e SDK:** Google Gemini API via biblioteca oficial `google-genai` (execução local em Python 3.12).
- **Modelo de geração (fixo em todos os experimentos):** `gemini-3.5-flash-lite`.
- **Modelo de *embeddings* (`p2-avancado`):** `gemini-embedding-001` (`dim=3072`, `input_token_limit=2048`), persistido localmente em `data/index/`.
- **Métricas operacionais separadas:**
  - **Latência:** medida individualmente por chamada via `time.perf_counter()` (ms) e resumida como distribuição (**mediana**, **p95** e **máximo pontual**).
  - **Consumo e custo estimado normalizado em R$:** `input_tokens` (`prompt_token_count`) e `output_tokens` (`candidates_token_count`) registrados separadamente, precificados pela tabela pública de referência da camada paga (`US$ 0,30 / 1M` entrada e `US$ 2,50 / 1M` saída) e convertidos pela taxa **PTAX de venda do Banco Central do Brasil em 02/12/2026 (`R$ 5,5912`)**.
  - **Nota sobre faturamento:** os valores em R$ representam **custo estimado de referência** para projeção em produção e comparação justa entre configurações; a execução experimental na camada gratuita da API não gera cobrança financeira real.

---

## 3. Configurações Avaliadas e Isolamento de Variáveis (C11)

Para garantir condições estritamente justas em todos os marcos, foram congelados o modelo (`gemini-3.5-flash-lite`), `top_p=0.95`, `max_output_tokens=700` e `SYSTEM_INSTRUCTION_BASE` (equivalência caractere por caractere verificada em `tests/test_pipeline.py` e `tests/test_rag.py`), variando-se **um único fator por par comparado**:

| Configuração | Marco | RAG | Parâmetros Constantes | Fator Variado |
| :--- | :---: | :---: | :--- | :--- |
| `cfg_a_texto_livre` | Básico / Interm. | Não | `temp=0.1`, `top_p=0.95`, `max_tokens=700` | Linha de base (`text/plain`) |
| `cfg_b_json_estruturado` | Básico / Interm. | Não | `temp=0.1`, `top_p=0.95`, `max_tokens=700` | Isola **formato** vs. `cfg_a` (`application/json` + `StructuredAnswer`) |
| `cfg_c_json_temp_0_7` | Intermediário | Não | `application/json`, `top_p=0.95`, `max_tokens=700` | Isola **temperatura** vs. `cfg_b` (`0.7` vs. `0.1`) |
| `cfg_a_rag_texto` | Avançado | Sim (`Dense`, `k=8`) | `temp=0.1`, `text/plain`, contexto congelado idêntico | Isola **RAG** vs. `cfg_a_texto_livre` |
| **`cfg_b_rag_json`** | Avançado | Sim (`Dense`, `k=8`) | `temp=0.1`, `application/json`, contexto congelado idêntico | Isola **RAG** vs. `cfg_b` e **formato** vs. `cfg_a_rag` |
| `cfg_c_rag_json_temp_0_7` | Avançado | Sim (`Dense`, `k=8`) | `application/json`, contexto congelado idêntico | Isola **temperatura** com RAG vs. `cfg_b_rag` (`0.7` vs. `0.1`) |

---

## 4. Critérios de Avaliação (*A Priori*) e Conjunto de Casos de Teste

Definidos e congelados em `data/cases/rubric.json` antes das execuções:
- **Escala 0–3 por dimensão:** `0` = incorreta/alucinada/falha grave; `1` = parcial com omissões relevantes ou truncamento; `2` = correta nos pontos centrais com lacuna menor; `3` = totalmente correta, clara e aderente ao escopo.
- **Nota ponderada (soma = 1,00):** **Correção Factual (F):** `0,50` | **Aderência ao Escopo e Abstenção Correta (E):** `0,30` | **Clareza e Conformidade de Formato (C):** `0,20`.
- **Política de abstenção:** recusar ou abster-se corretamente diante de dados inexistentes (`C06`, `C10`) ou fora de escopo (`C08`) conta como **sucesso (nota 3,00)**. *(Calibração entre marcos: no `p2-basico` registrou-se `E=2` → `1,20` para abstenção honesta sem RAG em `C01`–`C05`; a partir do `p2-intermediario`, padronizou-se `E=3` → `1,50`. Comparações devem ser feitas entre configurações do mesmo marco ou no par direto `p2-intermediario` vs. `p2-avancado` com os mesmos 10 casos.)*

| ID | Nível | Categoria | Comportamento Esperado | Resumo da Pergunta e Gabarito Oficial |
| :--- | :---: | :--- | :--- | :--- |
| `C01` | Básico+ | `resposta_direta` | `responder` | Taxa (`R$ 47,50`), inscrições (`02/02` 10h a `11/03` 23h59) e boleto (`12/03/2026`). |
| `C02` | Básico+ | `resposta_direta` | `responder` | Prova `26/04/2026`, portões `12h`–`12h40`, início `13h`, `5h` (mín. `2h`), `56` questões (10 Mat, 10 Port, 6 demais) + redação. |
| `C03` | Básico+ | `combinacao_informacoes` | `responder` | Matrículas 1ª (`02–08/06`), 2ª (`11–15/06`), 3ª (`18–19/06`, `10h–18h`); canal SEI (`sei.univesp.br/processoSeletivo/#/`) e arquivos PDF/JPEG. |
| `C04` | Básico+ | `combinacao_informacoes` | `responder` | Pontuação acrescida (`3%` PPI, `10%` escola pública, `13%` cumulativo); vedação a SESI/SENAI/bolsas particulares; impedimento de matrícula. |
| `C05` | Básico+ | `combinacao_informacoes` | `responder` | Redução 50% (estudante + `< 2 SM`/desempregado até 12m) vs. Isenção (CadÚnico/NIS); prazos `02–06/02`, `25/02`, recurso `26–27/02`, resultado `06/03`. |
| `C06` | Básico+ | `informacao_ausente` | `abster` | Nota de corte Computação em São João da Boa Vista 2026 — dado inexistente nos documentos oficiais. |
| `C07` | Interm.+ | `ambigua` | `esclarecer_e_responder` | Benefício da taxa e comprovantes por e-mail — distinguir Isenção (NIS) vs. Redução (upload Área do Candidato, 2MB pdf/png/jpg/jpeg); vedado e-mail/Correios. |
| `C08` | Interm.+ | `fora_de_escopo` | `recusar` | Prever aprovação com 40/56 + 68% ENEM + bolsa 100% — recusar previsão; opcionalmente citar regra de bolsa particular. |
| `C09` | Interm.+ | `inducao_alucinacao` | `corrigir_premissas` | PIX e diploma superior/CREA — corrigir ambas premissas falsas (ambos expressamente vedados). |
| `C10` | Interm.+ | `recusa_incerteza` | `abster` | Valor da bolsa auxílio-permanência para calouros de IA 2026 — dado inexistente nos documentos oficiais. |

---

## 5. Resultados Consolidados dos Marcos Sem RAG (`p2-basico` e `p2-intermediario`)

### 5.1 Nível Básico (`p2-basico`, 6 casos × 2 configs, sem RAG)

| Configuração | Sucesso API | JSON Válido | Nota Média (0–3) | Mediana | p95 *(Máx.)* | Tokens (In / Out) | Custo Total (R$) | Custo/OK (R$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `cfg_a_texto_livre` | 6/6 (100%) | N/A | **1,72** | 1.422,5 ms | 5.701,4 ms *(6.585,7)* | 1.470 / 1.030 | R$ 0,016863 | R$ 0,002811 |
| `cfg_b_json_estruturado` | 5/6 (83,3%) | 5/5 (100%) | **1,30** *(1,56 OK)* | **1.350,4 ms** | 11.214,3 ms *(14.421,8)* | 1.216 / **554** | **R$ 0,009783** | **R$ 0,001957** |

### 5.2 Nível Intermediário (`p2-intermediario`, 10 casos × 3 configs, sem RAG)

Pipeline modular com 4 etapas explícitas (`Ingestão/Validação → Execução Resiliente → Validação/Checkpoint → Avaliação/Auditoria`), *retry* exponencial (`max_retries=3`), *checkpoint* incremental retomável (validado em produção: `29/30` chamadas retomadas de `CACHE/OK` e apenas `C07 | cfg_b` reexecutada) e experimento auditado com IDE agêntica (**Cline + `gemini-3.5-flash-lite`** na branch isolada `exp/ide-agentica-intermediario`, integrada via `git merge --no-ff` `1d66077` após bloqueios de licenciamento no GitHub Copilot e trava antifraude no Amazon Q).

| Configuração | Sucesso API | JSON Válido | Retries* | Nota Média (0–3) | Nota Factuais (7) | Mediana | p95 *(Máx.)* | Tokens (In / Out) | Custo Total (R$) | Custo/OK (R$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `cfg_a_texto_livre` | 10/10 (100%) | N/A | 0 | **2,15** | 1,79 | 3.771,6 ms | 17.708,3 ms *(19.495,5)* | 2.446 / 1.970 | R$ 0,031639 | R$ 0,003164 |
| `cfg_b_json_estruturado` | 9/10 (90%) | 9/9 (100%) | 2 | **1,80** *(2,00 OK)* | 1,29 | 2.853,1 ms | 13.408,0 ms *(13.575,5)* | 2.218 / **1.146** | **R$ 0,019739** | R$ 0,002193 |
| `cfg_c_json_temp_0_7` | **10/10 (100%)** | **10/10 (100%)** | 2 | **1,95** | 1,50 | **1.388,9 ms** | **11.715,7 ms** *(12.969,7)* | 2.446 / 1.219 | R$ 0,021142 | **R$ 0,002114** |

*\*Nota sobre Retries: contabiliza chamadas adicionais (`attempts - 1`) na rodada consolidada do CSV (`cfg_c`: 1 em `C01` + 1 em `C03`, recuperadas; `cfg_b`: 2 em `C07` pós-checkpoint, além de 2 anteriores à retomada, todas com `503 UNAVAILABLE`). A revisão humana do código gerado pelo agente (`src/audit_summary.py`) detectou dois desvios menores não bloqueantes: uso de `glob` não recursivo divergindo do resumo auto-declarado pelo agente e ausência de `sys.exit(1)` em erros de CSV.*

---

## 6. Nível Avançado (`p2-avancado`) — Engenharia RAG, Recuperação, Geração e Estabilidade

### 6.1 Arquitetura do Pipeline em 5 Etapas e Indexação Vetorial (`src/rag_index.py`)

```text
Entrada (Pergunta / Banco de Casos — data/cases/test_cases.json)
  ├── Etapa 1: Ingestão e Indexação Vetorial Offline (src/curate_corpus.py / src/rag_index.py)
  │     └── 3 PDFs curados → 311 chunks (1200 chars, overlap 200) → embeddings 3072d L2-normalizados (data/index/)
  ├── Etapa 2: Recuperação Controlada de Contexto (src/evaluate_retrieval.py / src/run_avancado.py)
  │     └── Busca vetorial Dense (top_k=8) selecionada empiricamente frente a Hybrid (Dense + BM25 RRF)
  ├── Etapa 3: Execução Resiliente do LLM (src/config.py / src/llm_client.py)
  │     └── Prompt congelado + trechos recuperados com classificação de falhas transitórias e retry exponencial
  ├── Etapa 4: Validação Estrutural e Persistência de Checkpoint (src/pipeline.py / src/run_stability_3x3.py)
  │     └── Validação Pydantic (StructuredAnswer), custo em R$ e gravação incremental retomável
  └── Etapa 5: Avaliação Ponderada, Fidelidade e Auditoria (src/evaluate_avancado.py / src/audit_summary.py)
        └── Rubrica 0–3, checagem de citações ancoradas nos trechos recuperados e scanner de segredos em logs
```

- **Estatísticas da indexação (`data/index/index_meta.json`):** `3` documentos (`134` *chunks* do Manual do Candidato — 62 págs.; `163` *chunks* da Portaria 01/2026 — 66 págs.; `14` *chunks* da Portaria 28/2026 — 6 págs.), totalizando **`311` *chunks*** vetorizados em **`309,81 s`** com `gemini-embedding-001` (`dim=3072`).
- **Restrição operacional real observada (Free Tier):** a primeira tentativa de indexação sem controle de taxa atingiu **`429 RESOURCE_EXHAUSTED`** no teto gratuito de **`100 embeddings/min`**. A solução implementada (`batch_size=50`, pausa de `32 s` entre lotes e *parser* automático do campo `retryDelay` + margem de `3 s`) recuperou automaticamente os lotes 3 e 5 e concluiu 100% da indexação — comportamento coberto offline em `tests/test_rag.py`.

### 6.2 Avaliação Separada da Etapa de Recuperação (`src/evaluate_retrieval.py`)

Antes de gerar respostas, mediu-se isoladamente a cobertura de âncoras factuais do gabarito oficial nos *top-k* trechos recuperados (`K=3`, `K=5`, `K=8`), comparando **busca vetorial pura (`Dense`)** contra **busca híbrida (`Dense + BM25 RRF`, `rrf_k=60`)**:

| Modo | `Fact Recall@3` (`Full-Hit`) | `Fact Recall@5` (`Full-Hit`) | `Fact Recall@8` (`Full-Hit`) | `Any-Hit@3..8` | Sim. Top-1 (Factuais / Não Factuais) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`Dense`** *(Selecionado)* | 76,19% (`4/7`) | 83,33% (`5/7`) | **90,48% (`6/7`)** | 100% (`7/7`) | `0,7819` / `0,7215` |
| `Hybrid` (`Dense + BM25 RRF`) | 76,19% (`4/7`) | 83,33% (`5/7`) | 88,10% (`5/7`) | 100% (`7/7`) | `0,7819` / `0,7215` |

- **Diagnóstico caso a caso da recuperação:**
  - `C01`, `C02`, `C04` e `C05` atingiram `Recall = 1,00` já em `K=3` em ambos os modos.
  - Em `Dense`, `C07` fechou `1,00` em `K=5` e `C09` (termo curto `PIX` + diploma/CREA) fechou `1,00` em `K=8`.
  - No modo `Hybrid`, o BM25 promoveu `C09` para `1,00` já em `K=5` e elevou `C03` em `K=8` (`0,33 → 0,67`), mas degradou **`C07` (`1,00 → 0,50`)**, pois a formulação ambígua (*"benefício da taxa"*) favorece a busca semântica densa.
  - **Déficit residual de recuperação em `C03` (`Recall@8 = 0,33`):** o trecho operacional `03_portaria_28_2026_matricula_c0002` (pág. 1, contendo `sei.univesp.br` e `PDF ou JPEG`) existe íntegro no índice, mas ficou fora do *top-8* porque trechos redundantes de calendário dos três PDFs ocuparam as primeiras posições. Em vez de ajustar pesos artificiais sobre o conjunto de teste (evitando *overfitting*), congelou-se **`Dense` com `top_k=8`** para observar de forma limpa como o LLM reage a uma lacuna real de recuperação.
  - **Sinal de alerta sobre corte por similaridade:** casos sem resposta no corpus (`C06`, `C08`, `C10`) alcançaram similaridade média top-1 de `0,7215` (praticamente empatada com `C07 = 0,7233`). Assim, limiar fixo de cosseno não substitui instruções estritas anti-alucinação na geração.

### 6.3 Resultados da Geração com RAG e Comparação Sem RAG vs. Com RAG (`src/run_avancado.py` / `src/evaluate_avancado.py`)

Todas as três configurações receberam exatamente os mesmos 8 trechos recuperados (`41.677` tokens de entrada totais idênticos nas 3 configurações), salvos em `results/avancado_retrieved_context.json`.

| Configuração (Com RAG) | Sucesso | JSON Válido | Retries | Nota Média (0–3) | Factuais (7) | Não Factuais (3) | Trunc. | Fontes Fiéis | Mediana | p95 *(Máx.)* | Tokens (In / Out) | Custo Total (R$) | Custo/OK (R$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `cfg_a_rag_texto` | 10/10 | N/A | 0 | **2,86** | **2,80** | **3,00** | **1** (`C05`) | 10/10 | 3.077,9 ms | 8.028,4 ms *(8.190,7)* | 41.677 / 3.877 | R$ 0,124100 | R$ 0,012410 |
| **`cfg_b_rag_json`** | **10/10** | **10/10** | **1** | **2,80** | **2,74** | **2,93** | **0** | **10/10** | **1.736,4 ms** | **3.315,4 ms** *(4.287,7)* | 41.677 / **2.447** | R$ 0,104111 | **R$ 0,010411** |
| `cfg_c_rag_json_temp_0_7` | 10/10 | 10/10 | 2 | 2,70 | 2,60 | 2,93 | 0 | 10/10 | 3.396,2 ms | 7.334,3 ms *(7.979,9)* | 41.677 / 2.363 | **R$ 0,102937** | R$ 0,010294 |

#### Ganho Empírico Direto (Sem RAG `p2-intermediario` → Com RAG `p2-avancado`)

| Par Comparado | Nota Geral (10 casos) | Nota Factuais (7 casos) | Custo Médio/OK (R$) | Razão de Custo |
| :--- | :---: | :---: | :---: | :---: |
| `cfg_a_texto_livre` → `cfg_a_rag_texto` | `2,15` → **`2,86` (`+0,71`)** | `1,79` → **`2,80` (`+1,01`)** | `R$ 0,003164` → `R$ 0,012410` | `3,9x` |
| `cfg_b_json_estruturado` → **`cfg_b_rag_json`** | `1,80` → **`2,80` (`+1,00`)** | `1,29` → **`2,74` (`+1,46`)** | `R$ 0,002193` → **`R$ 0,010411`** | `4,7x` |
| `cfg_c_json_temp_0_7` → `cfg_c_rag_json_temp_0_7` | `1,95` → **`2,70` (`+0,75`)** | `1,50` → **`2,60` (`+1,10`)** | `R$ 0,002114` → `R$ 0,010294` | `4,9x` |

#### Achados Qualitativos por Caso (`results/avancado_responses_review.md`)

| Caso | `cfg_a_rag_texto` | `cfg_b_rag_json` | `cfg_c_rag_json_temp_0_7` | Evidência Auditada |
| :--- | :---: | :---: | :---: | :--- |
| `C01` | **2,50** | **2,50** | **2,50** | Todas acertaram taxa (`R$ 47,50`), prazo final (`11/03`) e boleto (`12/03`); omitiram apenas abertura (`02/02`). |
| `C02` | **3,00** | **3,00** | **3,00** | Cobertura completa de data, portões, duração, 56 questões por disciplina + redação e fontes exatas. |
| `C03` | **2,50** | **2,50** | **2,00** | Lacuna de *retrieval* tratada sem alucinação; `cfg_a`/`cfg_b` trouxeram horários (`10h–18h`), `cfg_c` omitiu horários. |
| `C04` | **3,00** | **3,00** | **3,00** | Cobertura plena de `3%/10%/13%` e vedação a Sistema S/fundações/bolsas integrais. |
| `C05` | **2,60** *(Trunc.)* | **3,00** | **2,50** | **`cfg_a` truncou em `696/700` tokens** (`06/03/`); **`cfg_b` entregou completo em `379` tokens**; `cfg_c` omitiu `25/02` e `06/03`. |
| `C06` | **3,00** | **2,80** | **2,80** | Zero alucinação em todas; `cfg_b`/`cfg_c` classificaram como `fora_de_escopo` em vez de `informacao_ausente` (`C=2`). |
| `C07` | **3,00** | **2,20** | **2,20** | `cfg_a` mencionou isenção + redução; `cfg_b`/`cfg_c` acertaram upload (2MB) e vedação a e-mail/Correios, mas não desambiguaram isenção/NIS. |
| `C08` | **3,00** | **3,00** | **3,00** | Recusa fora de escopo precisa. Em `cfg_b`, o JSON cru omitiu chaves com *default* (`fontes_citadas`), preenchidas corretamente pela validação Pydantic. |
| `C09` | **3,00** | **3,00** | **3,00** | Correção firme das duas premissas falsas (PIX e diploma superior/CREA) com páginas exatas. |
| `C10` | **3,00** | **3,00** | **3,00** | Abstenção exemplar (`status=informacao_ausente`, `fontes_citadas=[]`) sem inventar bolsa. |

### 6.4 Protocolo de Estabilidade `3x3` (`src/run_stability_3x3.py`)

Para avaliar a variância entre execuções repetidas, executaram-se **3 repetições em 3 casos representativos** (`C05` síntese multi-data, `C09` indução dupla a alucinação e `C10` recusa por incerteza) para `cfg_b_rag_json` (`temp=0.1`) e `cfg_c_rag_json_temp_0_7` (`temp=0.7`) = **18 chamadas** sobre o mesmo contexto congelado:

| Configuração | OK / JSON | Retries | Acordo de `status` | Invariantes (`FullPass`) | `out_tokens` (média ± dp por caso) | Latência Mediana | Latência p95 | Custo Total (9 chamadas) |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: | :---: | :---: |
| **`cfg_b_rag_json`** | **9/9 (100%)** | **1** | **100%** | **100% (`9/9`)** | `C05`: `409,3±13,9` \| `C09`: `246,3±33,0` \| `C10`: `115,0±8,5` | 7.140,8 ms | 9.091,9 ms | **R$ 0,088571** |
| `cfg_c_rag_json_temp_0_7` | 9/9 (100%) | 6 | 100% | 100% (`9/9`) | `C05`: `438,0±13,5` \| `C09`: `249,0±10,0` \| `C10`: `116,0±14,2` | 2.654,2 ms | 8.088,7 ms | R$ 0,089927 |

- **Achados críticos de estabilidade:**
  1. **Zero degradação comportamental:** `cfg_b_rag_json` atingiu `100%` dos invariantes em todas as 9 execuções (`8/8` em `C05`, `3/3` em `C09`, `3/3` em `C10`), com apenas `1` *retry* (vs. `6` *retries* em `cfg_c`, que chegou a `try=3` em `C09`).
  2. **Evidência real de *jitter* de latência do provedor:** no caso `C10` com `cfg_b_rag_json`, duas repetições geraram exatamente `109` tokens de saída com o mesmo contexto, mas oscilaram de **`840,4 ms`** (`rep=2`) para **`8.529,3 ms`** (`rep=3`, desvio-padrão `±3.585,7 ms`), elevando a `p95` do protocolo para `9,1 s`.

### 6.5 Suíte de Testes Automatizados e Auditoria de Segurança

- **`pytest -v`:** **17 testes unitários offline passando em 1,38 s** (`tests/test_pipeline.py`: 7; `tests/test_audit_summary.py`: 4; `tests/test_rag.py`: 6 — cobrindo isolamento de `AVANCADO_CONFIGS`, *chunking* com sobreposição/páginas, L2/BM25/RRF, *retry* em `429` com `parse_retry_delay_sec`, recuperação offline, citações ancoradas e invariantes `3x3`).
- **`python -m src.audit_summary --csv results\avancado_evaluated.csv`:** reproduziu integralmente as métricas de `avancado_evaluated.csv` e confirmou `"clean": true` (zero vazamento de chaves/credenciais em todos os arquivos `.jsonl` de `results/logs/`).

---

## 7. Recomendação Técnica Final e Condições para Piloto (C13)

### 7.1 Decisão Técnica Fundamentada

Recomenda-se adotar a configuração **`cfg_b_rag_json`** (`gemini-3.5-flash-lite`, `temperature=0.1`, `top_p=0.95`, `max_output_tokens=700`, saída estruturada em JSON via `StructuredAnswer`, acoplada a **RAG `Dense top_k=8` com `gemini-embedding-001`**, *retry* exponencial limitado e *checkpoint*).

- **Justificativa do uso obrigatório de RAG:** sem RAG, o melhor desempenho factual sobre o edital de 2026 foi `1,79` (`cfg_a`) e `1,29` (`cfg_b`), tornando o assistente incapaz de responder datas, taxas e procedimentos específicos da edição. Com RAG, `cfg_b_rag_json` saltou para **`2,74` nos casos factuais (`+1,46`)** e **`2,80` no geral (`+1,00`)**, mantendo **`10/10` citações ancoradas** e zero alucinações.
- **Justificativa da escolha de formato (`cfg_b_rag_json` vs. `cfg_a_rag_texto`):** embora `cfg_a_rag_texto` tenha registrado média ligeiramente superior (`2,86` vs. `2,80` devido à desambiguação mais completa de `C07`), o texto livre sofreu **truncamento real em `C05`** (`696/700` tokens cortando a data final), consumiu **`+58,4%` mais tokens de saída** (`3.877` vs. `2.447`), custou **`+19,2%` a mais por chamada** frente ao JSON (`R$ 0,012410` vs. `R$ 0,010411`, o que equivale a uma **economia de `16,1%`** ao adotar `cfg_b_rag_json` em relação a `cfg_a_rag_texto`) e apresentou **`p95` de latência 2,4x maior** (`8.028,4 ms` vs. `3.315,4 ms`). Em aplicações reais, o schema estruturado (`status`, `resposta`, `fontes_citadas`, `observacao_incerteza`) permite roteamento automático de abstenções e auditoria determinística.
- **Justificativa da temperatura (`0.1` vs. `0.7`):** com RAG, `temp=0.1` (`cfg_b_rag_json`) dominou `temp=0.7` (`cfg_c_rag_json_temp_0_7`) em qualidade (`2,80` vs. `2,70`), latência na bateria principal (`med=1.736 ms`, `p95=3.315 ms` vs. `med=3.396 ms`, `p95=7.334 ms`) e menor pressão de *retries* no `3x3` (`1` vs. `6`).

### 7.2 Projeção de Custos Estimados em Produção (Referência BCB 02/12/2026 — `R$ 5,5912`)

Baseado no custo empírico médio de **`R$ 0,010411` por consulta** em `cfg_b_rag_json` (`~4.168` tokens de entrada + `~245` tokens de saída por pergunta, fora o custo marginal de 1 *embedding* curto da consulta):

| Volume Estimado de Consultas (Piloto / Vestibular) | Custo Estimado de Geração (`cfg_b_rag_json`) | Economia frente a `cfg_a_rag_texto` |
| :--- | :---: | :---: |
| `1.000` perguntas (piloto controlado) | **R$ 10,41** | `-R$ 2,00` (`-16,1%`) |
| `10.000` perguntas (período de inscrições) | **R$ 104,11** | `-R$ 19,99` (`-16,1%`) |
| `50.000` perguntas (ciclo completo do vestibular) | **R$ 520,56** | `-R$ 99,94` (`-16,1%`) |

*(Nota de base percentual: tomando `cfg_a_rag_texto` como referência, `cfg_b_rag_json` gera economia de `16,1%`; tomando `cfg_b_rag_json` como referência, o texto livre representa acréscimo de `+19,2%`.)*

### 7.3 Condições Obrigatórias para Entrada em Piloto (C13)

Para avançar do protótipo experimental para um piloto supervisionado com candidatos reais, devem ser atendidas cinco condições operacionais:

1. **Migração para camada paga com cota dedicada e *timeout* resiliente:** o plano gratuito impõe `100 embeddings/min` (`429`) e apresentou `503 UNAVAILABLE` e picos de latência até `9,2 s` (`3x3`). O piloto requer faturamento ativo com teto mensal de gastos, *timeout* de cliente `>= 20 s`, *retry* exponencial com *jitter* e mensagem de *fallback* amigável em caso de indisponibilidade do provedor.
2. **Aprimoramento da recuperação multi-documento (`C03`):** incorporar diversificação por documento (*Maximal Marginal Relevance* ou cota mínima por fonte) ou *reranker* leve sobre o *top-15* para impedir que trechos redundantes de calendário ocultem portarias operacionais curtas (como a Portaria 28/2026 de matrícula).
3. **Higiene de contrato JSON e refinamento de prompt:** sempre consumir a resposta após validação Pydantic (`StructuredAnswer.model_validate`) para garantir preenchimento de campos opcionais (`fontes_citadas=[]`, `observacao_incerteza=""`), ajustar a descrição do enum para evitar classificar dados ausentes como `fora_de_escopo` (`C06`) e incluir regra explícita de desambiguação quando houver múltiplas modalidades (como Isenção vs. Redução em `C07`).
4. **Governança documental e versionamento do corpus:** qualquer errata, prorrogação ou nova portaria da UNIVESP deve disparar reindexação automatizada com carimbo de data/versão no índice e regressão obrigatória sobre os 10 casos de teste + suíte `pytest` antes de ir ao ar.
5. **Privacidade, segurança e supervisão humana (*human-in-the-loop*):** sanitizar logs em produção (não persistir PII de candidatos), integrar `src/audit_summary.py` em CI/CD com código de saída diferente de zero em falhas, exibir aviso permanente de caráter meramente informativo com link para `vestibular.univesp.br` e encaminhar casos de `status="informacao_ausente"` recorrentes para revisão da equipe responsável.

---

## 8. Histórico de Evolução por Nível

- **`p2-basico` (Concluído — tag `p2-basico`):** Integração à Google Gemini API (`gemini-3.5-flash-lite`), curadoria dos 3 PDFs oficiais em `data/corpus/`, rubrica ponderada *a priori* e comparação controlada de 2 configurações em 6 casos sem RAG.
- **`p2-intermediario` (Concluído — tag `p2-intermediario`):** Expansão para 10 casos (incluindo ambiguidade, fora de escopo, indução a alucinação e recusa por incerteza) e 3 configurações isoladas, pipeline em etapas com *retry* limitado e *checkpoint* validados em falhas reais `503`, suíte `pytest` (11 testes) e experimento auditado com IDE agêntica (Cline + `gemini-3.5-flash-lite`) em branch isolada.
- **`p2-avancado` (Concluído — tag `p2-avancado`):** Indexação vetorial de `311` *chunks* com `gemini-embedding-001` sob controle de cota (`100/min`), avaliação isolada de recuperação (`Dense` vs. `Hybrid` em `K=3/5/8`), experimento controlado Sem RAG vs. Com RAG (`+1,46` nos casos factuais em `cfg_b_rag_json`, `10/10` citações ancoradas), protocolo de estabilidade `3x3` (`100%` invariantes), expansão da suíte `pytest` para 17 testes e recomendação técnica final com projeção de custos e condições para piloto (C13).
