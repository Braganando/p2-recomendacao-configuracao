# P2 — Recomendação Fundamentada de Configuração (Vestibular UNIVESP 2026)

Assistente informativo baseado em LLM, desenvolvido de forma incremental para responder empiricamente à pergunta técnica:

> *"Qual configuração do LLM escolhido deve ser recomendada para responder dúvidas sobre documentos oficiais do Vestibular UNIVESP 2026, e quais evidências sustentam essa escolha e o uso ou não de RAG?"*

**Marco atual do repositório:** `p2-basico` (Nível Básico — Linha de Base e Primeira Comparação Controlada, sem RAG).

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

## 3. Configurações Comparadas (`p2-basico`)

Para garantir comparação justa (isolamento de variáveis), todos os hiperparâmetros e a instrução de sistema (`SYSTEM_INSTRUCTION_BASE`) foram mantidos 100% idênticos, variando-se **apenas o formato de saída via parâmetro de API**:

| ID da Configuração | Modelo | `temperature` | `top_p` | `max_output_tokens` | Fator Variado (Formato de Saída) |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `cfg_a_texto_livre` | `gemini-3.5-flash-lite` | `0.1` | `0.95` | `700` | Texto livre (`text/plain`) — Linha de base |
| `cfg_b_json_estruturado` | `gemini-3.5-flash-lite` | `0.1` | `0.95` | `700` | JSON estruturado via schema Pydantic (`application/json`) |

---

## 4. Arquitetura Resumida do Fluxo (`p2-basico`)

```text
Entrada (Pergunta do Usuário — data/cases/test_cases.json)
  → Carregamento de Parâmetros Congelados e Prompt do Sistema (src/config.py)
  → Chamada Programática via SDK google-genai com Medição de Latência e Tokens (src/llm_client.py)
  → Processamento de Saída (Texto Puro ou Validação de Schema Pydantic StructuredAnswer)
  → Registro Auditável de Execução e Métricas (results/logs/basico_runs.jsonl e results/basico_results.csv)
  → Avaliação Ponderada pela Rubrica A Priori (src/evaluate_basico.py → results/basico_evaluated.csv)
```

---

## 5. Síntese de Resultados (`p2-basico`, 6 casos sem RAG)

| Configuração | Sucesso API | Qualidade Média (0–3) | Latência Mediana | Latência p95 *(Máx. pontual)* | Tokens (In / Out) | Custo Total Estimado (R$) | Custo Médio/Chamada OK (R$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `cfg_a_texto_livre` | 6/6 (100%) | **1,72** | 1.422,5 ms | 5.701,4 ms *(6.585,7 ms)* | 1.470 / 1.030 | R$ 0,016863 | R$ 0,002811 |
| `cfg_b_json_estruturado` | 5/6 (83,3%)* | **1,30** *(1,56 nas 5 OK)* | **1.350,4 ms** | 11.214,3 ms *(14.421,8 ms)* | 1.216 / **554** | **R$ 0,009783** | **R$ 0,001957** |

*\*Nota: `cfg_b_json_estruturado` teve 100% de JSON válido nas 5 chamadas concluídas e 1 erro transitório `503 UNAVAILABLE` no caso `C03`. Percentil 95 calculado por interpolação linear padrão (`numpy.percentile`) sobre N=6 execuções. Análise detalhada e tabela caso a caso constam em [`RELATORIO_EXECUCAO.md`](RELATORIO_EXECUCAO.md).*

---

## 6. Corpus Oficial Curado (`data/corpus/`)

Nesta etapa (`p2-basico`), os documentos oficiais são utilizados **apenas para compor o gabarito esperado** (o modelo ainda não consulta a base via RAG). Os três PDFs curados já estão organizados para uso no `p2-avancado`:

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

## 8. Comandos para Reprodução (`p2-basico`)

```powershell
# Validar conectividade e modelos ativos na Gemini API
python src/check_api.py

# Executar a linha de base e a comparação inicial (6 casos x 2 configurações, sem RAG)
python -m src.run_basico

# Consolidar a tabela avaliada pela rubrica ponderada (0 a 3)
python -m src.evaluate_basico
```

---

## 9. Estrutura de Pastas

```text
p2-recomendacao-configuracao/
├── data/
│   ├── cases/
│   │   ├── rubric.json                 # Rubrica ponderada a priori e referência de preços/câmbio
│   │   └── test_cases.json             # Banco de casos de teste (C01-C06 no básico; C01-C10 no intermediário+)
│   └── corpus/
│       ├── 01_manual_candidato_2026.pdf
│       ├── 02_portaria_01_2026_normas.pdf
│       ├── 03_portaria_28_2026_matricula.pdf
│       └── CORPUS_METADATA.json        # Metadados e auditoria da curadoria
├── results/
│   ├── logs/
│   │   └── basico_runs.jsonl           # Logs estruturados de cada chamada (sem credenciais)
│   ├── basico_results.csv              # Métricas operacionais brutas
│   ├── basico_responses_review.md      # Respostas completas para auditoria
│   └── basico_evaluated.csv            # Tabela final pontuada pela rubrica
├── src/
│   ├── check_api.py                    # Teste de conectividade e listagem de modelos
│   ├── curate_corpus.py                # Script reprodutível de curadoria dos PDFs
│   ├── config.py                       # Configurações congeladas, schema JSON e cálculo de custo em R$
│   ├── llm_client.py                   # Cliente programático da Gemini API
│   ├── run_basico.py                   # Runner experimental do nível básico
│   └── evaluate_basico.py              # Consolidação da avaliação ponderada
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md
└── RELATORIO_EXECUCAO.md
```

---

## 10. Limitações Conhecidas (`p2-basico`)

- **Ausência de RAG:** sem acesso aos editais de 2026, o modelo abstém-se corretamente de inventar datas/valores, resultando em baixa cobertura factual nos casos específicos da edição (`C01`–`C05`).
- **Ausência de *retry* e *checkpoints*:** erros transitórios de API (como o `503 UNAVAILABLE` ocorrido no caso `C03` com `cfg_b_json_estruturado`) interrompem a chamada sem retomada automática — limitação que será tratada no marco `p2-intermediario`.

---

## 11. Relatório Técnico e Vídeo de Demonstração

- **Relatório de Execução:** [`RELATORIO_EXECUCAO.md`](RELATORIO_EXECUCAO.md)
- **Vídeo de Demonstração (YouTube não listado, até 7 min):** *a ser publicado na consolidação do marco `p2-avancado`.*
