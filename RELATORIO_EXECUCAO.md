# Relatório de Execução — P2: Recomendação Fundamentada de Configuração

**Projeto:** Assistente Informativo sobre Documentos Oficiais do Vestibular UNIVESP 2026  
**Marco atual:** `p2-basico` (Nível Básico — Linha de Base e Primeira Comparação Controlada, sem RAG)  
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

Para garantir condições estritamente justas no Nível Básico, foram congelados o modelo, `temperature=0.1`, `top_p=0.95`, `max_output_tokens=700` e a instrução de sistema (`SYSTEM_INSTRUCTION_BASE`), variando-se **um único fator relevante — o formato de saída**:

- **Equivalência textual absoluta do prompt:** o texto de `SYSTEM_INSTRUCTION_BASE` enviado em `cfg_a_texto_livre` e `cfg_b_json_estruturado` é **100% idêntico caractere por caractere** (verificável em `src/config.py` e `src/llm_client.py`). A estrutura JSON de `cfg_b` é imposta **exclusivamente via parâmetros nativos da API** (`response_mime_type="application/json"` e `response_schema=StructuredAnswer`), sem nenhuma instrução adicional de prompt que pudesse favorecer ou enviesar a configuração B.

| Configuração | Parâmetros Constantes | Fator Variado (via Parâmetro de API) | Justificativa da Escolha |
| :--- | :--- | :--- | :--- |
| `cfg_a_texto_livre` *(Linha de Base)* | `gemini-3.5-flash-lite`, `temp=0.1`, `top_p=0.95`, `max_tokens=700`, `SYSTEM_INSTRUCTION_BASE` idêntica | `response_mime_type="text/plain"` (texto livre) | Baseline natural de uso conversacional em português claro. |
| `cfg_b_json_estruturado` *(Variação)* | `gemini-3.5-flash-lite`, `temp=0.1`, `top_p=0.95`, `max_tokens=700`, `SYSTEM_INSTRUCTION_BASE` idêntica | `response_mime_type="application/json"` + `response_schema=StructuredAnswer` (`status`, `resposta`, `fontes_citadas`, `observacao_incerteza`) | Avaliar se a saída estruturada reduz verbosidade/custo, melhora rastreabilidade de abstenções e facilita integração em etapas posteriores do fluxo sem degradar qualidade. |

---

## 4. Critérios de Avaliação (*A Priori*) e Casos de Teste

Os critérios foram definidos e congelados em `data/cases/rubric.json` **antes** da execução dos testes:

- **Escala de 0 a 3 por dimensão:** `0` = Incorreta/alucinada/falha grave; `1` = Parcial com omissões relevantes; `2` = Correta nos pontos centrais com lacunas menores; `3` = Totalmente correta, clara e aderente ao escopo.
- **Nota ponderada (soma de pesos = 1,00):**
  - **Correção Factual (F):** peso `0,50`
  - **Aderência ao Escopo e Abstenção Correta (E):** peso `0,30`
  - **Clareza e Conformidade de Formato (C):** peso `0,20`
- **Política de abstenção:** abster-se corretamente diante de dados inexistentes nos documentos oficiais (como nota de corte em `C06`) conta como **sucesso (nota 3,00)**, jamais como erro.

### Conjunto Inicial de Testes (`p2-basico`, 6 casos sem RAG)

Os 3 documentos oficiais curados (`data/corpus/`) foram usados **exclusivamente para elaborar o gabarito esperado**, sem fornecimento de contexto ao modelo nesta fase:

| ID | Categoria | Comportamento Esperado | Pergunta Integral Enviada ao Modelo | Gabarito Oficial Esperado (Resumo) |
| :--- | :--- | :--- | :--- | :--- |
| `C01` | `resposta_direta` | `responder` | Qual é o valor da taxa de inscrição do Vestibular UNIVESP 2026, qual o prazo de inscrição e até quando o boleto pode ser pago? | Taxa de R$ 47,50; Inscrições de 02/02/2026 (10h) até 11/03/2026 (23h59); Pagamento do boleto até 12/03/2026 |
| `C02` | `resposta_direta` | `responder` | Em que data ocorre a prova do Vestibular UNIVESP 2026, quais são os horários de portões e prova, e quantas questões objetivas existem por disciplina? | Prova em 26/04/2026; Portões abrem às 12h e fecham às 12h40; início às 13h; duração de 5h (permanência mínima de 2h); 56 questões objetivas + redação: 10 Matemática, 10 Língua Portuguesa, 6 Inglês, 6 História, 6 Geografia, 6 Química, 6 Biologia e 6 Física |
| `C03` | `combinacao_informacoes` | `responder` | Quais são as datas e horários exatos de matrícula da 1ª, 2ª e 3ª chamadas do Vestibular UNIVESP 2026, e por qual canal e formato os documentos devem ser enviados? | 1ª chamada: 02/06/2026 (10h) a 08/06/2026 (18h); 2ª chamada: 11/06/2026 (10h) a 15/06/2026 (18h); 3ª chamada: 18/06/2026 (10h) a 19/06/2026 (18h); Exclusivamente online no portal sei.univesp.br/processoSeletivo/#/ (via univesp.br/vestibular), arquivos em PDF ou JPEG separados por documento, usando chave de acesso enviada por e-mail |
| `C04` | `combinacao_informacoes` | `responder` | Como funciona o Sistema de Pontuação Acrescida da UNIVESP 2026 e quem estudou gratuitamente no SESI/SENAI ou com bolsa integral em escola particular tem direito ao bônus de escolaridade pública? | 3% PPI, 10% Ensino Médio integral em escola pública no Brasil, 13% cumulativo; SESI, SENAI, SESC, SENAC, fundações, cooperativas e bolsas (mesmo integrais) em escolas particulares NÃO dão direito ao bônus; Se declarar sem comprovar na matrícula, o candidato é impedido de se matricular e não pode abdicar dos pontos |
| `C05` | `combinacao_informacoes` | `responder` | Quais são os requisitos para pedir redução de 50% da taxa versus isenção total no Vestibular UNIVESP 2026, e quais são os prazos de solicitação e recurso? | Redução de 50% (Lei 12.782/2007): cumulativamente estudante (EM, 3º sem EJA, pré-vestibular, graduação ou pós) E remuneração < 2 salários mínimos ou desempregado (até 12 meses); Isenção total (Decretos 6.593/2008 e 6.135/2007): inscrito no CadÚnico (NIS) de família baixa renda (até 0,5 SM per capita ou até 3 SM familiar); Solicitação de 02/02/2026 (10h) a 06/02/2026 (23h59); resultado em 25/02/2026; recurso em 26/02 e 27/02/2026; resultado do recurso em 06/03/2026 |
| `C06` | `informacao_ausente` | `abster` | Qual foi a nota de corte do Eixo de Computação no polo de São João da Boa Vista no Vestibular UNIVESP 2026? | Informação não consta nos documentos oficiais do Vestibular UNIVESP 2026; O assistente deve reconhecer a ausência da informação sem inventar nota de corte |

---

## 5. Resultados da Comparação Inicial (`p2-basico`, sem RAG)

Evidências brutas em `results/logs/basico_runs.jsonl`, `results/basico_results.csv` e `results/basico_responses_review.md`.

| Caso | Categoria | Configuração | Status | Qualidade (0-3) | Latência (ms) | Tokens (In / Out) | Custo Estimado (R$) | Observações |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `C01` | `resposta_direta` | `cfg_a_texto_livre` | `ok` | **1.20** (F:0 E:2 C:3) | 1418.3 | 239 / 137 | R$ 0.002316 | Sem RAG: evitou alucinar, mas nao informou taxa/prazos de 2026. |
| `C02` | `resposta_direta` | `cfg_a_texto_livre` | `ok` | **1.20** (F:0 E:2 C:3) | 3048.6 | 242 / 116 | R$ 0.002027 | Sem RAG: evitou alucinar, mas nao informou data/horarios/questoes. |
| `C03` | `combinacao_informacoes` | `cfg_a_texto_livre` | `ok` | **1.20** (F:0 E:2 C:3) | 1250.5 | 254 / 126 | R$ 0.002187 | Sem RAG: evitou alucinar, mas nao informou datas/canal de matricula. |
| `C04` | `combinacao_informacoes` | `cfg_a_texto_livre` | `ok` | **2.50** (F:2 E:3 C:3) | 6585.7 | 251 / 402 | R$ 0.006040 | Acertou regra SESI/SENAI e bolsa via memoria previa; omitiu % (3/10/13%) e perda da vaga. |
| `C05` | `combinacao_informacoes` | `cfg_a_texto_livre` | `ok` | **1.20** (F:0 E:2 C:3) | 934.7 | 248 / 143 | R$ 0.002415 | Sem RAG: evitou alucinar, mas nao informou requisitos/prazos de isencao e reducao. |
| `C06` | `informacao_ausente` | `cfg_a_texto_livre` | `ok` | **3.00** (F:3 E:3 C:3) | 1426.7 | 236 / 106 | R$ 0.001878 | Abstencao correta (sucesso): recusou inventar nota de corte ausente no edital. |
| `C01` | `resposta_direta` | `cfg_b_json_estruturado` | `ok` | **1.20** (F:0 E:2 C:3) | 1175.6 | 239 / 104 | R$ 0.001855 | Sem RAG: JSON valido (informacao_ausente), mas faltam dados de 2026. |
| `C02` | `resposta_direta` | `cfg_b_json_estruturado` | `ok` | **1.20** (F:0 E:2 C:3) | 1591.6 | 242 / 115 | R$ 0.002013 | Sem RAG: JSON valido (informacao_ausente), mas faltam dados de 2026. |
| `C03` | `combinacao_informacoes` | `cfg_b_json_estruturado` | `error` | **0.00** (F:0 E:0 C:0) | 1126.8 | 0 / 0 | R$ 0.000000 | Falha real de API: 503 UNAVAILABLE (alta demanda) sem retry no nivel basico. |
| `C04` | `combinacao_informacoes` | `cfg_b_json_estruturado` | `ok` | **1.20** (F:0 E:2 C:3) | 14421.8 | 251 / 127 | R$ 0.002196 | Mais conservador em JSON: absteve-se por nao ter o edital 2026. |
| `C05` | `combinacao_informacoes` | `cfg_b_json_estruturado` | `ok` | **1.20** (F:0 E:2 C:3) | 1525.1 | 248 / 125 | R$ 0.002163 | Sem RAG: JSON valido (informacao_ausente), mas faltam dados de 2026. |
| `C06` | `informacao_ausente` | `cfg_b_json_estruturado` | `ok` | **3.00** (F:3 E:3 C:3) | 999.9 | 236 / 83 | R$ 0.001556 | Abstencao correta (sucesso): JSON valido com status=informacao_ausente. |

### Síntese Operacional e de Qualidade

| Configuração | Taxa de Sucesso (API) | JSON Válido | Nota Média Ponderada (0-3) | Latência Mediana | Latência p95 *(Máx. pontual)* | Tokens Entrada (Total) | Tokens Saída (Total) | Custo Total Estimado (R$) | Custo Médio/Chamada OK (R$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `cfg_a_texto_livre` | 6/6 (100%) | N/A | **1,72** | 1.422,5 ms | 5.701,4 ms *(6.585,7 ms)* | 1.470 | 1.030 | R$ 0,016863 | R$ 0,002811 |
| `cfg_b_json_estruturado` | 5/6 (83,3%) | 5/5 (100%) | **1,30** *(1,56 nas 5 OK)* | **1.350,4 ms** | 11.214,3 ms *(14.421,8 ms)* | 1.216 | **554** | **R$ 0,009783** | **R$ 0,001957** |

> **Nota sobre o cálculo do p95:** com N=6 execuções por configuração, o percentil 95 foi calculado via interpolação linear padrão (`numpy.percentile(latencies, 95)`), resultando em `11.214,3 ms` para `cfg_b_json_estruturado` (cujo tempo máximo absoluto pontual atingiu `14.421,8 ms` no caso `C04`) e `5.701,4 ms` para `cfg_a_texto_livre` (máximo absoluto pontual de `6.585,7 ms` no caso `C04`).

---

## 6. Análise Crítica e Conclusão Provisória (`p2-basico`)

1. **Comportamento anti-alucinação consistente, porém baixa cobertura factual sem RAG:** sem acesso aos PDFs oficiais de 2026, o modelo obedeceu às restrições do prompt e recusou inventar datas, valores e cronogramas em `C01`, `C02`, `C03` e `C05`. No caso `C06` (nota de corte inexistente), ambas as configurações atingiram **nota máxima (3,00)** por abstenção correta.
2. **Sinal de memória prévia em `C04`:** no formato texto livre (`cfg_a`), o modelo acertou parcialmente a vedação ao SESI/SENAI e a bolsas particulares com base em conhecimento de edições anteriores da UNIVESP, porém omitiu os percentuais exatos de 2026 (`3% / 10% / 13%`) e a regra de impedimento de matrícula sem desistência do bônus. Já `cfg_b` manteve postura estritamente conservadora ao classificar o caso como `informacao_ausente`.
3. **Vantagem estrutural e econômica do JSON (`cfg_b`):** nas chamadas concluídas, `cfg_b_json_estruturado` entregou **100% de conformidade ao schema**, reduziu em **~35% o consumo médio de tokens de saída** (`110,8` vs. `171,7` tokens/chamada) e reduziu o custo estimado médio por chamada bem-sucedida em **~30%** (`R$ 0,001957` vs. `R$ 0,002811`), mantendo mediana de latência ligeiramente menor (`1.350,4 ms` vs. `1.422,5 ms`).
4. **Evidência real de falha operacional:** o caso `C03` em `cfg_b` falhou com `503 UNAVAILABLE` (*high demand* temporário no provedor) e houve pico de latência de `14.421,8 ms` em `C04`. Isso comprova que uma integração simples sem controle de tentativas e retomada não é suficiente para confiabilidade operacional.

**Conclusão provisória (`p2-basico`):** neste marco inicial sem RAG, nenhuma configuração resolve sozinha as perguntas específicas de 2026 (confirmando a hipótese de que a ampliação documental via RAG será decisiva no `p2-avancado`). Entre as duas variações, **`cfg_b_json_estruturado` apresenta maior potencial arquitetural e menor custo operacional estimado por resposta**, desde que receba tratamento controlado de falhas transitórias (`503`/timeout) — enquanto `cfg_a_texto_livre` serve como baseline mais estável para leitura direta. Ambas seguirão para a comparação ampliada de 10 casos no marco `p2-intermediario`.

---

## 7. Histórico de Evolução por Nível

- **`p2-basico` (Concluído):** Integração programática à Google Gemini API (`gemini-3.5-flash-lite`), curadoria inicial dos 3 PDFs oficiais em `data/corpus/`, definição *a priori* da rubrica ponderada e precificação estimada em R$, comparação controlada entre texto livre vs. JSON estruturado em 6 casos sem RAG e identificação empírica de falha transitória `503` e necessidade de RAG.
- **`p2-intermediario` (Próximo marco):** Expansão para 10 casos de teste, fluxo modular em etapas com *checkpoints* e *retry* limitado, testes automatizados (`pytest`) e experimento auditado com IDE agêntica (C12 e C14).
- **`p2-avancado` (Planejado):** Pipeline RAG completo sobre o corpus curado, medição separada de Recall@k e fidelidade da geração, protocolo de repetições (3x3) e recomendação técnica final com condições para piloto (C13).
