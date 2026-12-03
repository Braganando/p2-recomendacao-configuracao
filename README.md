# P2 — Recomendação Fundamentada de Configuração (Vestibular UNIVESP 2026)

Assistente informativo baseado em LLM, desenvolvido de forma incremental para responder empiricamente à pergunta técnica:

> *"Qual configuração do LLM escolhido deve ser recomendada para responder dúvidas sobre documentos oficiais do Vestibular UNIVESP 2026, e quais evidências sustentam essa escolha e o uso ou não de RAG?"*

**Marco atual do repositório:** `p2-intermediario` (Nível Intermediário — Pipeline Modular, 10 Casos, 3 Configurações, *Retry*/*Checkpoint*, Testes Automatizados e Auditoria com IDE Agêntica, ainda sem RAG).

---

## 1. Domínio, Tarefa e Público-Alvo

- **Domínio:** Processo Seletivo Vestibular UNIVESP 2026.
- **Tarefa delimitada:** Responder exclusivamente a dúvidas sobre regras, prazos, taxas, isenção/redução, formato da prova, pontuação acrescida e documentação de matrícula previstos nos documentos oficiais.
- **Público-alvo:** Candidatos e interessados no Vestibular UNIVESP 2026.
- **Limites estritos de escopo:** O assistente **não** avalia inscrições ou currículos, **não** prevê notas ou aprovação, **não** substitui a banca/comissão organizadora e **não** deve inventar informações externas não documentadas.

---

## 2. Provedor e Modelo de LLM

- **Provedor:** Google Gemini API (SDK oficial `google-genai`), executado localmente via terminal Python 3.12.
- **Modelo de geração (fixo em todos os experimentos):** `gemini-3.5-flash-lite`.
- **Modelo de *embeddings* (validado para a fase `p2-avancado`):** `gemini-embedding-001` (`dim=3072`, `input_token_limit=2048`).
- **Referência de precificação (custo estimado em R$):** US$ 0,30 / 1M tokens de entrada e US$ 2,50 / 1M tokens de saída (tabela pública de referência da camada paga para projeção em produção, sem cobrança real no plano gratuito), convertidos pela taxa PTAX de venda do Banco Central do Brasil em 02/12/2026 (`R$ 5,5912`).

---

## 3. Configurações Comparadas (`p2-basico` e `p2-intermediario`)

Para garantir comparação justa (isolamento estrito de variáveis), o modelo, `top_p=0.95`, `max_output_tokens=700` e a instrução de sistema (`SYSTEM_INSTRUCTION_BASE`) permanecem 100% idênticos, variando-se **um único fator por par comparado**:

| ID da Configuração | Marco | Modelo | `temperature` | `top_p` | `max_output_tokens` | Fator Variado (via Parâmetro de API) |
| :--- | :---: | :--- | :---: | :---: | :---: | :--- |
| `cfg_a_texto_livre` | Básico / Interm. | `gemini-3.5-flash-lite` | `0.1` | `0.95` | `700` | Texto livre (`text/plain`) — Linha de base |
| `cfg_b_json_estruturado` | Básico / Interm. | `gemini-3.5-flash-lite` | `0.1` | `0.95` | `700` | Isola **formato de saída** vs. `cfg_a`: JSON via schema Pydantic (`application/json`) |
| `cfg_c_json_temp_0_7` | Intermediário | `gemini-3.5-flash-lite` | `0.7` | `0.95` | `700` | Isola **temperatura** vs. `cfg_b`: `0.7` mantendo o mesmo schema JSON |

---

## 4. Arquitetura Modular do Fluxo em Etapas (`p2-intermediario`)

```text
Entrada (Banco de Casos — data/cases/test_cases.json: C01–C06 básico; C01–C10 intermediário)
  ├── Etapa 1: Ingestão e Validação da Entrada
  │     └── Carregamento de hiperparâmetros congelados, schema Pydantic e prompt do sistema (src/config.py)
  ├── Etapa 2: Execução Resiliente da Consulta ao LLM
  │     └── Chamada via SDK com classificação de falhas transitórias (503/429/timeout) e retry exponencial (src/llm_client.py)
  ├── Etapa 3: Validação Estrutural e Persistência de Checkpoint
  │     └── Validação do schema StructuredAnswer, cálculo de custo em R$ e gravação retomável (src/pipeline.py / src/run_*.py)
  └── Etapa 4: Avaliação e Auditoria de Métricas
        └── Avaliação ponderada por rubrica a priori e varredura de segredos nos logs (src/evaluate_*.py / src/audit_summary.py)
```

---

## 5. Síntese de Resultados

### Nível Básico (`p2-basico`, 6 casos x 2 configurações, sem RAG)

| Configuração | Sucesso API | Qualidade Média (0–3) | Latência Mediana | Latência p95 *(Máx. pontual)* | Tokens (In / Out) | Custo Total Estimado (R$) | Custo Médio/Chamada OK (R$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `cfg_a_texto_livre` | 6/6 (100%) | **1,72** | 1.422,5 ms | 5.701,4 ms *(6.585,7 ms)* | 1.470 / 1.030 | R$ 0,016863 | R$ 0,002811 |
| `cfg_b_json_estruturado` | 5/6 (83,3%)* | **1,30** *(1,56 nas 5 OK)* | **1.350,4 ms** | 11.214,3 ms *(14.421,8 ms)* | 1.216 / **554** | **R$ 0,009783** | **R$ 0,001957** |

### Nível Intermediário (`p2-intermediario`, 10 casos x 3 configurações, sem RAG)

| Configuração | Sucesso API | JSON Válido | Retries | Qualidade Média (0–3) | Latência Mediana | Latência p95 *(Máx. pontual)* | Tokens (In / Out) | Custo Total Estimado (R$) | Custo Médio/Chamada OK (R$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `cfg_a_texto_livre` | 10/10 (100%) | N/A | 0 | **2,15** *(2,15 OK)* | 3.771,6 ms | 17.708,3 ms *(19.495,5 ms)* | 2.446 / 1.970 | R$ 0,031639 | R$ 0,003164 |
| `cfg_b_json_estruturado` | 9/10 (90%)* | 9/9 (100%) | 2 | **1,80** *(2,00 nas 9 OK)* | 2.853,1 ms | 13.408,0 ms *(13.575,5 ms)* | 2.218 / **1.146** | **R$ 0,019739** | R$ 0,002193 |
| `cfg_c_json_temp_0_7` | **10/10 (100%)** | **10/10 (100%)** | 2 | **1,95** *(1,95 OK)* | **1.388,9 ms** | **11.715,7 ms** *(12.969,7 ms)* | 2.446 / 1.219 | R$ 0,021142 | **R$ 0,002114** |

*\*Notas:*
*- **Nota sobre Retries:** indica o número de chamadas adicionais (`attempts - 1`) disparadas pelo backoff exponencial na rodada consolidada do CSV (`cfg_c_json_temp_0_7`: 1 retentativa em `C01` + 1 em `C03` = 2, ambas recuperadas com sucesso; `cfg_b_json_estruturado`: 2 retentativas no caso `C07` na rodada final após checkpoint, além de 2 retentativas na rodada inicial antes da retomada, totalizando 3 tentativas por rodada sem sucesso devido a `503 UNAVAILABLE`).*
*- **Retomada por checkpoint e comparabilidade:** na reexecução, `29/30` chamadas foram reaproveitadas de `CACHE/OK` e apenas `C07 | cfg_b` foi reprocessada. As comparações de nota média devem ser feitas estritamente entre configurações do **mesmo marco** (o `p2-intermediario` incluiu `C07`–`C10` e padronizou a abstenção rigorosa de `C01`–`C05` em `E=3` → `1,50`). Detalhes completos e auditoria da IDE agêntica constam em [`RELATORIO_EXECUCAO.md`](RELATORIO_EXECUCAO.md).*

---

## 6. Corpus Oficial Curado (`data/corpus/`)

Até o marco `p2-intermediario`, os documentos oficiais são utilizados **apenas para compor o gabarito esperado** (o modelo ainda não consulta a base via RAG). Os três PDFs curados já estão preparados para a fase `p2-avancado`:

1. `01_manual_candidato_2026.pdf` — Manual do Candidato Vestibular UNIVESP 2026 (Revisado, 62 págs.).
2. `02_portaria_01_2026_normas.pdf` — Portaria UNIVESP PR nº 01/2026, via SEI oficial (66 págs., removida duplicação interna do arquivo bruto).
3. `03_portaria_28_2026_matricula.pdf` — Portaria UNIVESP PR nº 28/2026, Normas Operacionais de Matrícula (27/05/2026, 6 págs.).

Metadados completos, arquivos brutos descartados e regra de resolução de inconsistência documental constam em [`data/corpus/CORPUS_METADATA.json`](data/corpus/CORPUS_METADATA.json).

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

## 8. Comandos para Reprodução (`p2-basico` e `p2-intermediario`)

```powershell
# Validar conectividade e modelos ativos na Gemini API
python src/check_api.py

# Executar a suíte de testes automatizados (11 testes offline, sem chamadas reais à API)
pytest -v

# Reproduzir o nível básico (6 casos x 2 configurações, sem RAG)
python -m src.run_basico
python -m src.evaluate_basico

# Reproduzir o nível intermediário (10 casos x 3 configurações, com retry e checkpoint)
python -m src.run_intermediario
python -m src.evaluate_intermediario

# Auditar resumo de métricas e varrer logs em busca de vazamento de segredos
python -m src.audit_summary
```

---

## 9. Estrutura de Pastas

```text
p2-recomendacao-configuracao/
├── data/
│   ├── cases/
│   │   ├── rubric.json                          # Rubrica ponderada a priori e referência de preços/câmbio
│   │   └── test_cases.json                      # Banco de casos de teste (C01-C06 básico; C01-C10 intermediário+)
│   └── corpus/
│       ├── 01_manual_candidato_2026.pdf
│       ├── 02_portaria_01_2026_normas.pdf
│       ├── 03_portaria_28_2026_matricula.pdf
│       └── CORPUS_METADATA.json                 # Metadados e auditoria da curadoria
├── results/
│   ├── checkpoints/
│   │   └── intermediario_checkpoint.jsonl       # Checkpoint incremental retomável do nível intermediário
│   ├── logs/
│   │   ├── basico_runs.jsonl                    # Logs estruturados do nível básico (sem credenciais)
│   │   └── intermediario_runs.jsonl             # Logs estruturados do nível intermediário (sem credenciais)
│   ├── basico_results.csv                       # Métricas operacionais brutas (básico)
│   ├── basico_responses_review.md               # Respostas completas para auditoria (básico)
│   ├── basico_evaluated.csv                     # Tabela final pontuada pela rubrica (básico)
│   ├── intermediario_results.csv                # Métricas operacionais brutas (intermediário)
│   ├── intermediario_responses_review.md        # Respostas completas para auditoria (intermediário)
│   └── intermediario_evaluated.csv              # Tabela final pontuada pela rubrica (intermediário)
├── src/
│   ├── check_api.py                             # Teste de conectividade e listagem de modelos
│   ├── curate_corpus.py                         # Script reprodutível de curadoria dos PDFs
│   ├── config.py                                # Configurações congeladas, schema JSON e cálculo de custo em R$
│   ├── llm_client.py                            # Cliente programático com retry limitado e backoff exponencial
│   ├── pipeline.py                              # Orquestrador modular com checkpoint e persistência estruturada
│   ├── run_basico.py                            # Runner experimental do nível básico
│   ├── evaluate_basico.py                       # Consolidação da avaliação ponderada (básico)
│   ├── run_intermediario.py                     # Runner experimental do nível intermediário
│   ├── evaluate_intermediario.py                # Consolidação da avaliação ponderada (intermediário)
│   └── audit_summary.py                         # CLI de resumo auditado e varredura de segredos em logs
├── tests/
│   ├── test_pipeline.py                         # Testes de isolamento, custo, schema, retry e checkpoint (7 testes)
│   └── test_audit_summary.py                    # Testes do módulo de auditoria e varredura de segredos (4 testes)
├── .env.example
├── .gitignore
├── pytest.ini
├── requirements.txt
├── README.md
└── RELATORIO_EXECUCAO.md
```

---

## 10. Limitações Conhecidas (`p2-intermediario`)

- **Ausência de RAG:** mesmo com pipeline modular, *retry*, *checkpoint* e 10 casos, o modelo sem acesso aos PDFs oficiais de 2026 continua abstendo-se corretamente nos casos específicos da edição (`C01`–`C05`), comprovando que o gargalo atual é informacional (a ser endereçado no `p2-avancado`).
- **Indisponibilidade transitória da API (`503 UNAVAILABLE`):** embora o *retry* tenha recuperado `C01` e `C03` em `cfg_c_json_temp_0_7`, o caso `C07` em `cfg_b_json_estruturado` permaneceu indisponível mesmo após nova rodada via *checkpoint*, indicando a necessidade de *fallback* ou janela maior de retentativa em produção.
- **Escopo da varredura de segredos e código de saída CLI:** a auditoria humana de `src/audit_summary.py` identificou que `scan_logs_for_secrets` usa `glob("*.jsonl")` (não recursivo) e que erros de CSV na CLI não encerram com `sys.exit(1)` — adequado para auditoria local em `results/logs`, mas ponto de melhoria para pipelines de CI/CD.

---

## 11. Relatório Técnico e Vídeo de Demonstração

- **Relatório de Execução:** [`RELATORIO_EXECUCAO.md`](RELATORIO_EXECUCAO.md)
- **Vídeo de Demonstração (YouTube não listado, até 7 min):** *a ser publicado na consolidação do marco `p2-avancado`.*
