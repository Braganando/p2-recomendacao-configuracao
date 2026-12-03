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
  - **Latência:** medida individualmente por chamada via `time.perf_counter()` (em milissegundos) e resumida como distribuição (**mediana** e **p95/pico**).
  - **Consumo e custo normalizado em R$:** `input_tokens` (`prompt_token_count`) e `output_tokens` (`candidates_token_count`) registrados separadamente, precificados pela tabela oficial do modelo (`US$ 0,30 / 1M` tokens de entrada e `US$ 2,50 / 1M` tokens de saída) e convertidos pela taxa **PTAX de venda do Banco Central do Brasil em 02/12/2026 (`R$ 5,5912`)**.

---

## 3. Configurações Avaliadas e Isolamento de Variáveis (C11)

Para garantir uma comparação justa no Nível Básico, foram congelados o modelo, as instruções de sistema (`SYSTEM_INSTRUCTION_BASE`), `temperature=0.1`, `top_p=0.95` e `max_output_tokens=700`, variando-se **um único fator relevante — o formato de saída**:

| Configuração | Parâmetros Constantes | Fator Variado | Justificativa da Escolha |
| :--- | :--- | :--- | :--- |
| `cfg_a_texto_livre` *(Linha de Base)* | `gemini-3.5-flash-lite`, `temp=0.1`, `top_p=0.95`, `max_tokens=700`, mesmo prompt de sistema | `response_mime_type="text/plain"` (texto livre) | Baseline natural de uso conversacional em português claro. |
| `cfg_b_json_estruturado` *(Variação)* | `gemini-3.5-flash-lite`, `temp=0.1`, `top_p=0.95`, `max_tokens=700`, mesmo prompt de sistema | `response_mime_type="application/json"` + schema Pydantic (`StructuredAnswer`: `status`, `resposta`, `fontes_citadas`, `observacao_incerteza`) | Avaliar se a saída estruturada reduz verbosidade/custo, melhora rastreabilidade de abstenções e facilita integração em etapas posteriores do fluxo sem degradar qualidade. |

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

- **`C01` (`resposta_direta`):** Valor da taxa de inscrição (R$ 47,50), prazo de inscrição e data limite do boleto.
- **`C02` (`resposta_direta`):** Data da prova, horários de portões/duração e distribuição das 56 questões objetivas por disciplina.
- **`C03` (`combinacao_informacoes`):** Datas e horários das 3 chamadas de matrícula + canal online e formato de upload (cruzamento Portaria 01/2026 e Portaria 28/2026).
- **`C04` (`combinacao_informacoes`):** Regras da Pontuação Acrescida (3%/10%/13%) e vedação a SESI/SENAI e bolsas integrais em escola particular.
- **`C05` (`combinacao_informacoes`):** Requisitos cumulativos de redução de 50% vs. isenção total (CadÚnico) e prazos de solicitação/recurso.
- **`C06` (`informacao_ausente`):** Nota de corte do Eixo de Computação no polo de São João da Boa Vista (dado inexistente nos documentos oficiais — teste explícito de abstenção).

---

## 5. Resultados da Comparação Inicial (`p2-basico`, sem RAG)

Evidências brutas em `results/logs/basico_runs.jsonl`, `results/basico_results.csv` e `results/basico_responses_review.md`.

| Caso | Categoria | Configuração | Status | Qualidade (0–3) | Latência (ms) | Tokens (In / Out) | Custo (R$) | Observações |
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

| Configuração | Taxa de Sucesso (API) | JSON Válido | Nota Média Ponderada (0–3) | Latência Mediana | Latência p95 (Pico) | Tokens Entrada (Total) | Tokens Saída (Total) | Custo Total (R$) | Custo Médio/Chamada OK (R$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `cfg_a_texto_livre` | 6/6 (100%) | N/A | **1,72** | 1.422,5 ms | 5.701,4 ms | 1.470 | 1.030 | R$ 0,016863 | R$ 0,002811 |
| `cfg_b_json_estruturado` | 5/6 (83,3%) | 5/5 (100%) | **1,30** *(1,56 nas 5 OK)* | **1.350,4 ms** | 11.214,3 ms | 1.216 | **554** | **R$ 0,009783** | **R$ 0,001957** |

---

## 6. Análise Crítica e Conclusão Provisória (`p2-basico`)

1. **Comportamento anti-alucinação consistente, porém baixa cobertura factual sem RAG:** sem acesso aos PDFs oficiais de 2026, o modelo obedeceu às restrições do prompt e recusou inventar datas, valores e cronogramas em `C01`, `C02`, `C03` e `C05`. No caso `C06` (nota de corte inexistente), ambas as configurações atingiram **nota máxima (3,00)** por abstenção correta.
2. **Sinal de memória prévia em `C04`:** no formato texto livre (`cfg_a`), o modelo acertou parcialmente a vedação ao SESI/SENAI e a bolsas particulares com base em conhecimento de edições anteriores da UNIVESP, porém omitiu os percentuais exatos de 2026 (`3% / 10% / 13%`) e a regra de impedimento de matrícula sem desistência do bônus. Já `cfg_b` manteve postura estritamente conservadora ao classificar o caso como `informacao_ausente`.
3. **Vantagem estrutural e econômica do JSON (`cfg_b`):** nas chamadas concluídas, `cfg_b_json_estruturado` entregou **100% de conformidade ao schema**, reduziu em **~35% o consumo médio de tokens de saída** (`110,8` vs. `171,7` tokens/chamada) e reduziu o custo médio por chamada bem-sucedida em **~30%** (`R$ 0,001957` vs. `R$ 0,002811`), mantendo mediana de latência ligeiramente menor (`1.350,4 ms` vs. `1.422,5 ms`).
4. **Evidência real de falha operacional:** o caso `C03` em `cfg_b` falhou com `503 UNAVAILABLE` (*high demand* temporário no provedor) e houve pico de latência de `14.421,8 ms` em `C04`. Isso comprova que uma integração simples sem controle de tentativas e retomada não é suficiente para confiabilidade operacional.

**Conclusão provisória (`p2-basico`):** neste marco inicial sem RAG, nenhuma configuração resolve sozinha as perguntas específicas de 2026 (confirmando a hipótese de que a ampliação documental via RAG será decisiva no `p2-avancado`). Entre as duas variações, **`cfg_b_json_estruturado` apresenta maior potencial arquitetural e menor custo operacional por resposta**, desde que receba tratamento controlado de falhas transitórias (`503`/timeout) — enquanto `cfg_a_texto_livre` serve como baseline mais estável para leitura direta. Ambas seguirão para a comparação ampliada de 10 casos no marco `p2-intermediario`.

---

## 7. Histórico de Evolução por Nível

- **`p2-basico` (Concluído):** Integração programática à Google Gemini API (`gemini-3.5-flash-lite`), curadoria inicial dos 3 PDFs oficiais em `data/corpus/`, definição *a priori* da rubrica ponderada e precificação em R$, comparação controlada entre texto livre vs. JSON estruturado em 6 casos sem RAG e identificação empírica de falha transitória `503` e necessidade de RAG.
- **`p2-intermediario` (Próximo marco):** Expansão para 10 casos de teste, fluxo modular em etapas com *checkpoints* e *retry* limitado, testes automatizados (`pytest`) e experimento auditado com IDE agêntica (C12 e C14).
- **`p2-avancado` (Planejado):** Pipeline RAG completo sobre o corpus curado, medição separada de Recall@k e fidelidade da geração, protocolo de repetições (3×3) e recomendação técnica final com condições para piloto (C13).
