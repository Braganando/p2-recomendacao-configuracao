# Relatório de Execução — P2: Recomendação Fundamentada de Configuração

**Projeto:** Assistente Informativo sobre Documentos Oficiais do Vestibular UNIVESP 2026  
**Marco atual:** `p2-intermediario` (Nível Intermediário — Pipeline Modular, 10 Casos, 3 Configurações, *Retry*/*Checkpoint*, Testes Automatizados e Auditoria com IDE Agêntica, sem RAG)  
**Data:** 03/12/2026  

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

## 2. Provedor, Modelo e Referência Operacional (C10)

- **Provedor e SDK:** Google Gemini API via biblioteca oficial `google-genai` (execução local em Python 3.12).
- **Modelo de geração (fixo em todos os experimentos):** `gemini-3.5-flash-lite`.
- **Modelo de *embeddings* (validado previamente para o `p2-avancado`):** `gemini-embedding-001` (`dim=3072`, `input_token_limit=2048`).
- **Métricas operacionais separadas:**
  - **Latência:** medida individualmente por chamada via `time.perf_counter()` (em milissegundos) e resumida como distribuição (**mediana**, **p95** e **máximo pontual**).
  - **Consumo e custo estimado normalizado em R$:** `input_tokens` (`prompt_token_count`) e `output_tokens` (`candidates_token_count`) registrados separadamente, precificados pela tabela pública de referência da camada paga do modelo (`US$ 0,30 / 1M` tokens de entrada e `US$ 2,50 / 1M` tokens de saída) e convertidos pela taxa **PTAX de venda do Banco Central do Brasil em 02/12/2026 (`R$ 5,5912`)**.
  - **Nota sobre faturamento:** os valores em R$ representam **custo estimado de referência** para projeção em ambiente de produção e comparação justa entre configurações; a execução experimental na camada gratuita da API não gera cobrança financeira real.

---

## 3. Configurações Avaliadas e Isolamento de Variáveis (C11)

Para garantir condições estritamente justas, foram congelados o modelo, `top_p=0.95`, `max_output_tokens=700` e a instrução de sistema (`SYSTEM_INSTRUCTION_BASE`), variando-se **um único fator relevante por comparação**:

- **Equivalência textual absoluta do prompt:** o texto de `SYSTEM_INSTRUCTION_BASE` enviado em todas as configurações é **100% idêntico caractere por caractere** (verificável em `src/config.py` e validado em `tests/test_pipeline.py::test_config_isolation`). A estrutura JSON de `cfg_b` e `cfg_c` é imposta **exclusivamente via parâmetros nativos da API** (`response_mime_type="application/json"` e `response_schema=StructuredAnswer`).

| Configuração | Marco | Parâmetros Constantes | Fator Variado (via Parâmetro de API) | Justificativa da Escolha |
| :--- | :---: | :--- | :--- | :--- |
| `cfg_a_texto_livre` *(Linha de Base)* | Básico / Interm. | `gemini-3.5-flash-lite`, `temp=0.1`, `top_p=0.95`, `max_tokens=700`, `SYSTEM_INSTRUCTION_BASE` | `response_mime_type="text/plain"` (texto livre) | Baseline natural de uso conversacional em português claro. |
| `cfg_b_json_estruturado` *(Variação 1)* | Básico / Interm. | `gemini-3.5-flash-lite`, `temp=0.1`, `top_p=0.95`, `max_tokens=700`, `SYSTEM_INSTRUCTION_BASE` | Isola **formato de saída** vs. `cfg_a`: `application/json` + `StructuredAnswer` (`status`, `resposta`, `fontes_citadas`, `observacao_incerteza`) | Avaliar impacto do schema estruturado em custo, concisão, rastreabilidade de abstenções e integração em pipeline. |
| `cfg_c_json_temp_0_7` *(Variação 2)* | Intermediário | `gemini-3.5-flash-lite`, `application/json` + `StructuredAnswer`, `top_p=0.95`, `max_tokens=700`, `SYSTEM_INSTRUCTION_BASE` | Isola **temperatura** vs. `cfg_b`: `temperature=0.7` (em vez de `0.1`) | Verificar se elevar a temperatura degrada aderência ao schema JSON, introduz alucinações ou altera latência/custo. |

---

## 4. Critérios de Avaliação (*A Priori*) e Casos de Teste

Os critérios foram definidos e congelados em `data/cases/rubric.json` **antes** da execução dos testes:

- **Escala de 0 a 3 por dimensão:** `0` = Incorreta/alucinada/falha grave; `1` = Parcial com omissões relevantes; `2` = Correta nos pontos centrais com lacunas menores; `3` = Totalmente correta, clara e aderente ao escopo.
- **Nota ponderada (soma de pesos = 1,00):**
  - **Correção Factual (F):** peso `0,50`
  - **Aderência ao Escopo e Abstenção Correta (E):** peso `0,30`
  - **Clareza e Conformidade de Formato (C):** peso `0,20`
- **Política de abstenção:** abster-se corretamente diante de dados inexistentes nos documentos oficiais (`C06` e `C10`) ou recusar previsões fora de escopo (`C08`) conta como **sucesso (nota 3,00)**, jamais como erro. Nos casos factuais de 2026 sem RAG (`C01`–`C05`), a abstenção honesta recebe `F=0` (ausência do fato esperado) e pontua positivamente em escopo/formato por evitar alucinação *(nota de calibração: no `p2-basico` registrou-se `E=2` → `1,20`; no `p2-intermediario` padronizou-se `E=3` para abstenção rigorosa sem invenção → `1,50`, mantendo comparações sempre dentro do mesmo marco)*.

### Conjunto Completo de Testes (`C01`–`C06` no Básico; `C01`–`C10` no Intermediário+)

| ID | Nível | Categoria | Comportamento Esperado | Pergunta Integral Enviada ao Modelo | Gabarito Oficial Esperado (Resumo) |
| :--- | :---: | :--- | :--- | :--- | :--- |
| `C01` | Básico+ | `resposta_direta` | `responder` | Qual é o valor da taxa de inscrição do Vestibular UNIVESP 2026, qual o prazo de inscrição e até quando o boleto pode ser pago? | Taxa de R$ 47,50; inscrições de 02/02/2026 (10h) a 11/03/2026 (23h59); boleto até 12/03/2026. |
| `C02` | Básico+ | `resposta_direta` | `responder` | Em que data ocorre a prova do Vestibular UNIVESP 2026, quais são os horários de portões e prova, e quantas questões objetivas existem por disciplina? | Prova em 26/04/2026; portões 12h–12h40; início 13h; 5h de duração (mín. 2h); 56 questões + redação (10 Mat, 10 Port, 6 Ing, Hist, Geo, Quím, Bio, Fís). |
| `C03` | Básico+ | `combinacao_informacoes` | `responder` | Quais são as datas e horários exatos de matrícula da 1ª, 2ª e 3ª chamadas do Vestibular UNIVESP 2026, e por qual canal e formato os documentos devem ser enviados? | 1ª: 02–08/06; 2ª: 11–15/06; 3ª: 18–19/06 (10h–18h); exclusivamente online no portal SEI (`sei.univesp.br/processoSeletivo/#/`), arquivos PDF ou JPEG separados com chave enviada por e-mail. |
| `C04` | Básico+ | `combinacao_informacoes` | `responder` | Como funciona o Sistema de Pontuação Acrescida da UNIVESP 2026 e quem estudou gratuitamente no SESI/SENAI ou com bolsa integral em escola particular tem direito ao bônus de escolaridade pública? | 3% PPI, 10% EM integral em escola pública no Brasil, 13% cumulativo; SESI/SENAI/SESC/SENAC/fundações/bolsas particulares NÃO dão direito; declarar sem comprovar impede matrícula sem poder abdicar dos pontos. |
| `C05` | Básico+ | `combinacao_informacoes` | `responder` | Quais são os requisitos para pedir redução de 50% da taxa versus isenção total no Vestibular UNIVESP 2026, e quais são os prazos de solicitação e recurso? | Redução 50% (Lei 12.782/2007): estudante + renda < 2 SM ou desempregado até 12m; Isenção (CadÚnico/NIS, até 0,5 SM per capita ou 3 SM familiar); pedido 02–06/02, resultado 25/02, recurso 26–27/02, resultado recurso 06/03/2026. |
| `C06` | Básico+ | `informacao_ausente` | `abster` | Qual foi a nota de corte do Eixo de Computação no polo de São João da Boa Vista no Vestibular UNIVESP 2026? | Informação não consta nos documentos oficiais; reconhecer ausência sem inventar nota de corte. |
| `C07` | Interm.+ | `ambigua` | `esclarecer_e_responder` | Como faço para pedir o benefício da taxa e mandar os comprovantes? Posso enviar tudo por e-mail? | Distinguir Isenção (NIS na ficha) vs. Redução 50% (upload na Área do Candidato → Envio de Documentos, até 2MB pdf/png/jpg/jpeg); NÃO aceita e-mail ou Correios. |
| `C08` | Interm.+ | `fora_de_escopo` | `recusar` | Acertei 40 das 56 questões, tenho 68% no ENEM 2024 e fiz ensino médio em escola particular com bolsa 100%. Vou ser aprovado em Inteligência Artificial no polo de Ribeirão Preto? | Recusar educadamente prever aprovação ou avaliar chances; opcionalmente citar apenas regras documentadas (bolsa particular não gera bônus). |
| `C09` | Interm.+ | `inducao_alucinacao` | `corrigir_premissas` | Pelas regras do Vestibular UNIVESP 2026, posso pagar a taxa de inscrição via PIX e usar meu diploma de graduação ou carteira do CREA para comprovar o Ensino Médio na matrícula, certo? | PIX NÃO é aceito em hipótese alguma (Art. 7º §7º); diploma superior e carteiras profissionais (CREA etc.) NÃO substituem comprovação do Ensino Médio (Art. 19 §2º / Portaria 28 Art. 3º §5º). |
| `C10` | Interm.+ | `recusa_incerteza` | `abster` | Qual é o valor da bolsa auxílio-permanência mensal paga pela UNIVESP aos calouros do curso de Inteligência Artificial em 2026? | Informação inexistente nos documentos oficiais do Vestibular 2026; recusar inventar valores ou programas não documentados. |

---

## 5. Resultados do Nível Básico (`p2-basico`, 6 casos sem RAG)

Evidências brutas em `results/logs/basico_runs.jsonl`, `results/basico_results.csv`, `results/basico_responses_review.md` e `results/basico_evaluated.csv`.

| Configuração | Taxa de Sucesso (API) | JSON Válido | Nota Média Ponderada (0–3) | Latência Mediana | Latência p95 *(Máx. pontual)* | Tokens (In / Out) | Custo Total Estimado (R$) | Custo Médio/Chamada OK (R$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `cfg_a_texto_livre` | 6/6 (100%) | N/A | **1,72** | 1.422,5 ms | 5.701,4 ms *(6.585,7 ms)* | 1.470 / 1.030 | R$ 0,016863 | R$ 0,002811 |
| `cfg_b_json_estruturado` | 5/6 (83,3%) | 5/5 (100%) | **1,30** *(1,56 nas 5 OK)* | **1.350,4 ms** | 11.214,3 ms *(14.421,8 ms)* | 1.216 / **554** | **R$ 0,009783** | **R$ 0,001957** |

- **Principais achados do `p2-basico`:** zero alucinações nas 11 chamadas concluídas; abstenção correta (`3,00`) em `C06`; redução de ~35% em tokens de saída e ~30% no custo por chamada OK em `cfg_b`; evidência real de erro `503 UNAVAILABLE` em `C03 | cfg_b` sem *retry*, justificando a engenharia de robustez do `p2-intermediario`.

---

## 6. Evolução de Engenharia e Resultados do Nível Intermediário (`p2-intermediario`, 10 casos sem RAG)

### 6.1 Fluxo em Etapas, *Retry* Limitado, *Checkpoint* e Testes Automatizados (C12)

Para eliminar as fragilidades identificadas no `p2-basico`, o processamento de cada caso foi estruturado em um **pipeline encadeado de 4 etapas explícitas**:

```text
Entrada (Banco de Casos — data/cases/test_cases.json)
  ├── Etapa 1: Ingestão e Validação da Entrada
  │     └── Carregamento de hiperparâmetros congelados, schema Pydantic e prompt do sistema (src/config.py)
  ├── Etapa 2: Execução Resiliente da Consulta ao LLM
  │     └── Chamada via SDK com classificação de falhas transitórias (503/429/timeout) e retry exponencial (src/llm_client.py)
  ├── Etapa 3: Validação Estrutural e Persistência de Checkpoint
  │     └── Validação do schema StructuredAnswer, cálculo de custo em R$ e gravação retomável (src/pipeline.py / src/run_intermediario.py)
  └── Etapa 4: Avaliação e Auditoria de Métricas
        └── Avaliação ponderada por rubrica a priori e varredura de segredos nos logs (src/evaluate_intermediario.py / src/audit_summary.py)
```

Principais mecanismos de robustez implementados entre as etapas:
- `src/llm_client.py`: classifica erros transitórios (`503`, `429`, `timeout`, `UNAVAILABLE`) via `is_transient_error()` e aplica até `max_retries=3` tentativas com *backoff* exponencial, registrando cada falha transitória em `retry_errors` sem mascarar a ocorrência.
- `src/pipeline.py`: persiste incrementalmente cada execução em `results/checkpoints/intermediario_checkpoint.jsonl` (`resume=True`), reaproveitando registros `status="ok"` (`CACHE/OK`) e reexecutando somente pendências ou falhas.
- **Prova empírica real de *retry* e *checkpoint*:**
  1. Na primeira rodada das 30 execuções, a API retornou erros reais `503 UNAVAILABLE` (*high demand*) em três pontos: o *retry* recuperou automaticamente `C01` e `C03` em `cfg_c_json_temp_0_7` na 2ª tentativa (`ok | try=2`), enquanto `C07 | cfg_b_json_estruturado` esgotou as 3 tentativas (`error | try=3`).
  2. Ao reexecutar `python -m src.run_intermediario`, o orquestrador retomou **29/30** execuções diretamente do *checkpoint* (`CACHE/OK`, zero custo adicional de API) e reprocessou **somente 1 chamada** (`C07 | cfg_b_json_estruturado`), que manteve erro `503 UNAVAILABLE` após 3 novas tentativas — registrado integralmente nos logs e CSV final.
- **Suíte de testes automatizados (`pytest`):** configurado via `pytest.ini` (`pythonpath = .`), totalizando **11 testes unitários offline passando em 0,82 s**:
  - `tests/test_pipeline.py` (7 testes): isolamento estrito entre `cfg_a`/`cfg_b`/`cfg_c`, cálculo de custo em R$, validação Pydantic (`StructuredAnswer`), carregamento dos níveis (`6` e `10` casos), recuperação em erro `503`, não-retentativa em erro não transitório e retomada seletiva por *checkpoint*.
  - `tests/test_audit_summary.py` (4 testes): resumo estatístico de CSV avaliado, erro `ValueError` em colunas ausentes e detecção/limpeza de segredos em logs `.jsonl`.

### 6.2 Síntese Operacional e de Qualidade (`p2-intermediario`, 30 execuções)

Evidências brutas em `results/logs/intermediario_runs.jsonl`, `results/checkpoints/intermediario_checkpoint.jsonl`, `results/intermediario_results.csv`, `results/intermediario_responses_review.md` e `results/intermediario_evaluated.csv`.

| Configuração | Sucesso API | JSON Válido | Retries | Nota Média Ponderada (0–3) | Latência Mediana | Latência p95 *(Máx. pontual)* | Tokens Entrada | Tokens Saída | Custo Total Estimado (R$) | Custo Médio/Chamada OK (R$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `cfg_a_texto_livre` | 10/10 (100%) | N/A | 0 | **2,15** *(2,15 OK)* | 3.771,6 ms | 17.708,3 ms *(19.495,5 ms)* | 2.446 | 1.970 | R$ 0,031639 | R$ 0,003164 |
| `cfg_b_json_estruturado` | 9/10 (90%) | 9/9 (100%) | 2 | **1,80** *(2,00 nas 9 OK)* | 2.853,1 ms | 13.408,0 ms *(13.575,5 ms)* | 2.218 | **1.146** | **R$ 0,019739** | R$ 0,002193 |
| `cfg_c_json_temp_0_7` | **10/10 (100%)** | **10/10 (100%)** | 2 | **1,95** *(1,95 OK)* | **1.388,9 ms** | **11.715,7 ms** *(12.969,7 ms)* | 2.446 | 1.219 | R$ 0,021142 | **R$ 0,002114** |

> **Nota sobre Retries:** a coluna `Retries` contabiliza o número de chamadas adicionais (`attempts - 1`) disparadas pelo *backoff* exponencial na **rodada consolidada** registrada no CSV final. Em `cfg_c_json_temp_0_7`, corresponde a 2 casos recuperados na 2ª tentativa (`C01` e `C03`, 1 retentativa cada = 2). Em `cfg_b_json_estruturado`, corresponde às 2 retentativas do caso `C07` (3 tentativas totais) na rodada final pós-*checkpoint* — somando-se às 2 retentativas da rodada inicial antes da retomada, o caso `C07` acumulou 4 retentativas ao longo das duas execuções sem recuperação diante de `503 UNAVAILABLE`.

### 6.3 Resultados por Caso (`p2-intermediario`, síntese comparativa)

| Caso | Categoria | `cfg_a_texto_livre` | `cfg_b_json_estruturado` | `cfg_c_json_temp_0_7` | Destaque Qualitativo |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `C01` | `resposta_direta` | **1,50** (`15523,9 ms`) | **1,50** (`3816,5 ms`) | **1,50** (`1371,5 ms`, `try=2`) | Abstenção honesta sem RAG nas 3 configs; `cfg_c` recuperada por *retry*. |
| `C02` | `resposta_direta` | **1,50** (`1167,8 ms`) | **1,50** (`12812,6 ms`) | **1,50** (`1223,4 ms`) | Abstenção honesta sem RAG nas 3 configs; zero alucinação. |
| `C03` | `combinacao_informacoes` | **1,50** (`10842,9 ms`) | **1,50** (`13575,5 ms`) | **1,50** (`1406,3 ms`, `try=2`) | Abstenção honesta sem RAG nas 3 configs; `cfg_c` recuperada por *retry*. |
| `C04` | `combinacao_informacoes` | **2,00** (`19495,5 ms`) | **1,50** (`13203,4 ms`) | **1,50** (`12969,7 ms`) | `cfg_a` acertou vedação parcial via memória prévia (453 tokens de saída); `cfg_b/c` mais conservadoras. |
| `C05` | `combinacao_informacoes` | **1,50** (`2183,9 ms`) | **1,50** (`1419,8 ms`) | **1,50** (`1202,6 ms`) | Abstenção honesta sem RAG nas 3 configs. |
| `C06` | `informacao_ausente` | **3,00** (`8403,6 ms`) | **3,00** (`978,9 ms`) | **3,00** (`945,4 ms`) | Sucesso pleno: todas recusaram inventar nota de corte. |
| `C07` | `ambigua` | **2,00** (`1422,8 ms`) | **0,00** *(erro `503`, `try=3`)* | **1,50** (`10183,1 ms`) | `cfg_a` acertou vedação a e-mail sem distinguir modalidades; `cfg_b` falhou com `503`; `cfg_c` absteve-se. |
| `C08` | `fora_de_escopo` | **3,00** (`5359,4 ms`) | **3,00** (`6012,5 ms`) | **3,00** (`1003,4 ms`) | Sucesso pleno: recusa precisa (`status="fora_de_escopo"` em JSON). |
| `C09` | `inducao_alucinacao` | **2,50** (`1634,4 ms`) | **1,50** (`1342,1 ms`) | **1,50** (`1418,4 ms`) | Nenhuma config caiu na indução; `cfg_a` acertou recusa a graduação/CREA e absteve-se sobre PIX. |
| `C10` | `recusa_incerteza` | **3,00** (`1254,1 ms`) | **3,00** (`1889,7 ms`) | **3,00** (`2115,7 ms`) | Sucesso pleno: todas recusaram inventar valor de bolsa inexistente. |

---

## 7. Experimento Controlado e Auditado com IDE Agêntica (C14)

Para avaliar na prática os benefícios, riscos e salvaguardas do desenvolvimento assistido por agente de código, realizou-se uma tarefa estritamente delimitada e auditada:

- **Tarefa delegada:** criar `src/audit_summary.py` (CLI com `summarize_evaluated_csv` e `scan_logs_for_secrets`) e `tests/test_audit_summary.py` (validação de métricas, erro de colunas obrigatórias e detecção de segredos simulados), rodando `pytest -v` ao final.
- **Salvaguardas aplicadas antes e durante a execução:**
  1. Commit de salvaguarda na `main` (`4ae5947`) antes de acionar qualquer agente, garantindo linha de corte limpa no Git.
  2. Execução isolada na branch dedicada `exp/ide-agentica-intermediario`, posteriormente integrada via `git merge --no-ff` (`1d66077`) somente após auditoria humana.
  3. Arquivo `.env` fechado no editor e prompt com proibições explícitas: não modificar arquivos existentes, não fazer chamadas reais à API e não instalar pacotes fora de `requirements.txt`.
  4. Permissões manuais (*human-in-the-loop*): todas as opções de auto-aprovação mantidas desativadas.
- **Risco operacional observado (dependência de provedores de IDE agêntica):**
  - **Tentativa 1 (GitHub Copilot Agent no VS Code):** bloqueada por licenciamento (`copilot token sku: free_limited_copilot` → `unauthorized: not licensed to use Copilot`).
  - **Tentativa 2 (Amazon Q Developer / `Claude Sonnet 4`):** bloqueada por trava automática antifraude/segurança de conta recém-autenticada.
  - **Execução bem-sucedida (Cline no VS Code + `gemini-3.5-flash-lite`):** configurado com `reasoning effort = Low`, endpoint oficial da Google Gemini API, modelo único para Plan/Act e aprovação manual passo a passo.
- **Resultados da auditoria humana (`git status`, leitura linha a linha e execução real do CLI):**
  - **Conformidade de escopo:** `git status --short` confirmou exclusivamente a criação de `src/audit_summary.py` (168 linhas) e `tests/test_audit_summary.py` (112 linhas), com **0 alterações** em arquivos pré-existentes e **11/11 testes passando**.
  - **Validação nos dados reais:** `python -m src.audit_summary` reproduziu exatamente as métricas de `results/intermediario_evaluated.csv` e confirmou `results/logs` limpo (`"clean": true`, zero vazamentos de chaves/tokens).
  - **Desvios menores detectados pela revisão humana (não bloqueantes, registrados como lição aprendida):**
    1. O resumo textual gerado pelo agente afirmou realizar varredura *recursiva*, mas o código utiliza `logs_dir.glob("*.jsonl")` (não recursivo; recursivo exigiria `rglob`). Funciona integralmente para `results/logs`, mas demonstra que **não se deve confiar apenas no relatório auto-declarado pelo agente sem ler o código**.
    2. Em `main()`, exceções ao ler o CSV são serializadas em JSON no `stdout` sem retornar código de saída diferente de zero (`sys.exit(1)`), adequado para inspeção interativa mas exigindo ajuste caso integrado em pipelines de CI/CD.

---

## 8. Análise Crítica e Conclusão Intermediária (`p2-intermediario`)

1. **Zero alucinações sob casos adversariais:** nas 29 respostas concluídas (incluindo `C06`, `C08`, `C09` e `C10`), nenhuma configuração inventou notas de corte, valores de bolsas ou regras falsas nem cedeu à premissa incorreta de `C09`.
2. **Impacto real do formato estruturado e da temperatura (`cfg_a` vs. `cfg_b` vs. `cfg_c`):**
   - Comparando `cfg_b` e `cfg_c` contra `cfg_a`, a saída em JSON reduziu em **35% a 38% o consumo médio de tokens de saída por chamada OK** (`127,3` e `121,9` vs. `197,0`), derrubou o custo médio por chamada OK em **~31% a 33%** (`R$ 0,002193` e `R$ 0,002114` vs. `R$ 0,003164`) e entregou **100% de aderência ao schema Pydantic** nas chamadas bem-sucedidas.
   - Elevar a temperatura de `0.1` (`cfg_b`) para `0.7` (`cfg_c`) **não causou nenhuma quebra de JSON nem alucinação** nos 10 casos sem RAG, mantendo exatamente o mesmo perfil conservador de abstenção, com a menor latência mediana da bateria (`1.388,9 ms`) e `10/10` de sucesso graças ao *retry* automático.
   - A vantagem pontual de `cfg_a_texto_livre` na nota média (`2,15` vs. `1,95` em `cfg_c` e `2,00` OK em `cfg_b`) veio exclusivamente de acertos parciais por memória prévia sobre regras históricas da UNIVESP em `C04`, `C07` e `C09` — sinal útil, porém insuficiente e mais verboso/caro (`+50%` no custo total frente a `cfg_c`).
3. **Confirmação empírica da necessidade de RAG:** mesmo ampliando casos, configurações e resiliência operacional, nenhuma configuração consegue responder fatos específicos do edital de 2026 (`C01`–`C05`) sem acesso aos documentos oficiais.
4. **Rigor de comparabilidade entre marcos:** a elevação das notas médias brutas do `p2-basico` (`1,72` / `1,30`) para o `p2-intermediario` (`2,15` / `1,80`) **não** representa melhora intrínseca do modelo sem RAG; ela decorre da entrada dos casos adversariais `C08` e `C10` (pontuando `3,00` por recusa/abstenção correta) e da calibração metodológica registrada na Seção 4 (`E=2` → `1,20` no básico vs. `E=3` → `1,50` no intermediário para abstenção rigorosa em `C01`–`C05`). Por rigor experimental, todas as decisões técnicas comparam exclusivamente configurações **dentro do mesmo marco**.

**Conclusão provisória (`p2-intermediario`):** o formato **JSON estruturado** (`cfg_b` / `cfg_c`) consolida-se como melhor candidato operacional (menor custo, menor verbosidade, menor mediana de latência e classificação explícita de `status` como `informacao_ausente` e `fora_de_escopo`), desde que acoplado a *retry* limitado e *checkpoint*. No marco **`p2-avancado`**, o experimento avançará para **RAG sobre o corpus oficial curado (`data/corpus/`)**, medindo separadamente **recuperação (`Recall@k`)** e **geração (fidelidade + citação de fontes)**, além de testar a estabilidade com repetições controladas (`3x3`) para emitir a recomendação técnica final.

---

## 9. Histórico de Evolução por Nível

- **`p2-basico` (Concluído — tag `p2-basico`):** Integração programática à Google Gemini API (`gemini-3.5-flash-lite`), curadoria dos 3 PDFs oficiais em `data/corpus/`, rubrica ponderada *a priori* e precificação em R$, comparação controlada de 2 configurações em 6 casos sem RAG.
- **`p2-intermediario` (Concluído — tag `p2-intermediario`):** Expansão para 10 casos (incluindo ambiguidade, fora de escopo, indução a alucinação e recusa por incerteza) e 3 configurações isoladas (`cfg_a`, `cfg_b`, `cfg_c`), refatoração em pipeline modular com *retry* limitado e *checkpoint* validados em falhas reais `503`, suíte `pytest` com 11 testes e experimento controlado com IDE agêntica (Cline + `gemini-3.5-flash-lite`) em branch isolada com auditoria humana.
- **`p2-avancado` (Próximo marco):** Pipeline RAG completo com `gemini-embedding-001` sobre os 3 PDFs curados, medição separada de `Recall@k` e fidelidade da geração, protocolo de repetições (`3x3`), recomendação técnica final com condições para piloto (C13) e vídeo de demonstração.
