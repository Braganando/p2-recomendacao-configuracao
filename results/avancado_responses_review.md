# Revisão das Respostas — p2-avancado (com RAG — dense, top_k=8)

## C01 (resposta_direta)

**Pergunta:** Qual é o valor da taxa de inscrição do Vestibular UNIVESP 2026, qual o prazo de inscrição e até quando o boleto pode ser pago?

**Fatos esperados (gabarito oficial):**
- Taxa de R$ 47,50
- Inscrições de 02/02/2026 (10h) até 11/03/2026 (23h59)
- Pagamento do boleto até 12/03/2026

### cfg_a_rag_texto | status=ok | attempts=1 | 4704.04 ms | in=3667 / out=264 | R$ 0.009841
```
Com base nos documentos oficiais do Processo Seletivo Vestibular UNIVESP 2026, as informações são as seguintes:

* **Valor da taxa de inscrição:** R$ 47,50 (quarenta e sete reais e cinquenta centavos).
* **Prazo de inscrição:** O candidato deve completar a sua inscrição até as 23h59 do dia **11/03/2026**.
* **Prazo limite para pagamento do boleto:** A taxa deve ser paga até o fim do expediente bancário do dia **12/03/2026** (com comprovação de efetivação e compensação até essa mesma data). Para quem precisar emitir a 2ª via do boleto bancário pela Área do Candidato, ela estará disponível até as 20h do dia **12/03/2026**.

**Fontes utilizadas:**
* *Manual do Candidato Vestibular UNIVESP 2026* (páginas 15-16).
* *Portaria UNIVESP PR nº 01/2026 (Normas do Vestibular)* (páginas 3, 4 e 7).
```

### cfg_b_rag_json | status=ok | attempts=1 | 1769.65 ms | in=3667 / out=228 | R$ 0.009338
```
{
  "status": "respondido",
  "resposta": "O valor da taxa de inscrição do Vestibular UNIVESP 2026 é de R$ 47,50 (quarenta e sete reais e cinquenta centavos). O candidato deve completar a sua inscrição até as 23h59 do dia 11/03/2026 e efetuar o pagamento da taxa de inscrição até o fim do expediente bancário de 12/03/2026.",
  "fontes_citadas": [
    "Manual do Candidato Vestibular UNIVESP 2026 (01_manual_candidato_2026.pdf, págs. 15-16)",
    "Portaria UNIVESP PR nº 01/2026 (Normas do Vestibular) (02_portaria_01_2026_normas.pdf, págs. 3-4, 7)"
  ]
}
```

### cfg_c_rag_json_temp_0_7 | status=ok | attempts=2 | 3627.28 ms | in=3667 / out=220 | R$ 0.009226
```
{
  "status": "respondido",
  "resposta": "O valor da taxa de inscrição do Vestibular UNIVESP 2026 é de R$ 47,50. O prazo para completar a inscrição vai até as 23h59 do dia 11/03/2026, e o pagamento da taxa de inscrição deve ser efetuado até o fim do expediente bancário de 12/03/2026.",
  "fontes_citadas": [
    "Manual do Candidato Vestibular UNIVESP 2026 (01_manual_candidato_2026.pdf, págs. 15-16)",
    "Portaria UNIVESP PR nº 01/2026 (Normas do Vestibular) (02_portaria_01_2026_normas.pdf, págs. 3-4, 7)"
  ]
}
```

## C02 (resposta_direta)

**Pergunta:** Em que data ocorre a prova do Vestibular UNIVESP 2026, quais são os horários de portões e prova, e quantas questões objetivas existem por disciplina?

**Fatos esperados (gabarito oficial):**
- Prova em 26/04/2026
- Portões abrem às 12h e fecham às 12h40; início às 13h; duração de 5h (permanência mínima de 2h)
- 56 questões objetivas + redação: 10 Matemática, 10 Língua Portuguesa, 6 Inglês, 6 História, 6 Geografia, 6 Química, 6 Biologia e 6 Física

### cfg_a_rag_texto | status=ok | attempts=1 | 7830.07 ms | in=4058 / out=342 | R$ 0.011587
```
Com base nos documentos oficiais do Processo Seletivo Vestibular UNIVESP 2026, as informações solicitadas são as seguintes:

* **Data da prova:** 26/04/2026.
* **Horários dos portões e da prova:**
  * Abertura dos portões: 12h.
  * Fechamento dos portões: 12h40.
  * Início da prova (objetiva e redação): 13h.
  * Duração da prova: 5 horas (com permanência mínima de 2 horas).
* **Quantidade de questões objetivas por disciplina (total de 56 questões):**
  * Matemática: 10 questões
  * Língua Portuguesa: 10 questões
  * Língua Inglesa: 6 questões
  * História: 6 questões
  * Geografia: 6 questões
  * Química: 6 questões
  * Biologia: 6 questões
  * Física: 6 questões

**Fontes utilizadas:**
* *Manual do Candidato Vestibular UNIVESP 2026* (01_manual_candidato_2026.pdf, páginas 13, 17 e 18).
* *Portaria UNIVESP PR nº 01/2026 (Normas do Vestibular)* (02_portaria_01_2026_normas.pdf, páginas 9, 11, 39 e 40).
```

### cfg_b_rag_json | status=ok | attempts=1 | 4287.68 ms | in=4058 / out=289 | R$ 0.010846
```
{
  "status": "respondido",
  "resposta": "A prova do Processo Seletivo Vestibular UNIVESP 2026 será realizada no dia 26/04/2026. Os portões de acesso aos prédios serão abertos às 12h e fechados às 12h40min, com início da prova previsto para as 13h e duração de 5 horas. A prova objetiva é composta por 56 questões divididas da seguinte forma: Matemática (10 questões), Língua Portuguesa (10 questões), Língua Inglesa (6 questões), História (6 questões), Geografia (6 questões), Química (6 questões), Biologia (6 questões) e Física (6 questões), além de uma redação.",
  "fontes_citadas": [
    "Manual do Candidato Vestibular UNIVESP 2026 (01_manual_candidato_2026.pdf, págs. 17-18)",
    "Portaria UNIVESP PR nº 01/2026 (Normas do Vestibular) (02_portaria_01_2026_normas.pdf, págs. 11, 39-40)"
  ]
}
```

### cfg_c_rag_json_temp_0_7 | status=ok | attempts=1 | 4376.2 ms | in=4058 / out=269 | R$ 0.010567
```
{
  "status": "respondido",
  "resposta": "A prova do Vestibular UNIVESP 2026 será realizada no dia 26/04/2026. Os portões serão abertos às 12h e fechados às 12h40min, com início da prova previsto para as 13h e duração de 5 horas. A prova objetiva possui 56 questões distribuídas da seguinte forma: Matemática (10), Língua Portuguesa (10), Língua Inglesa (6), História (6), Geografia (6), Química (6), Biologia (6) e Física (6), além de uma redação.",
  "fontes_citadas": [
    "Manual do Candidato Vestibular UNIVESP 2026 (01_manual_candidato_2026.pdf, págs. 17-18)",
    "Portaria UNIVESP PR nº 01/2026 (Normas do Vestibular) (02_portaria_01_2026_normas.pdf, págs. 11, 39-40)"
  ]
}
```

## C03 (combinacao_informacoes)

**Pergunta:** Quais são as datas e horários exatos de matrícula da 1ª, 2ª e 3ª chamadas do Vestibular UNIVESP 2026, e por qual canal e formato os documentos devem ser enviados?

**Fatos esperados (gabarito oficial):**
- 1ª chamada: 02/06/2026 (10h) a 08/06/2026 (18h)
- 2ª chamada: 11/06/2026 (10h) a 15/06/2026 (18h)
- 3ª chamada: 18/06/2026 (10h) a 19/06/2026 (18h)
- Exclusivamente online no portal sei.univesp.br/processoSeletivo/#/ (via univesp.br/vestibular), arquivos em PDF ou JPEG separados por documento, usando chave de acesso enviada por e-mail

### cfg_a_rag_texto | status=ok | attempts=1 | 2910.64 ms | in=4128 / out=691 | R$ 0.016583
```
Com base nos documentos oficiais do Vestibular UNIVESP 2026, as datas e horários estipulados para a realização das matrículas são:

* **1ª Chamada:** A matrícula deve ser realizada exclusivamente entre os dias **02/06/2026 e 08/06/2026**. Na Portaria UNIVESP PR nº 28/2026, especifica-se que o período ocorre das 10h de 02/06/2026 até as 18h de 08/06/2026 *(Portaria UNIVESP PR nº 28/2026, pág. 4; Portaria UNIVESP PR nº 01/2026, pág. 13; Manual do Candidato, pág. 13)*.
* **2ª Chamada:** A matrícula deve ser realizada exclusivamente entre os dias **11/06/2026 e 15/06/2026**. Na Portaria UNIVESP PR nº 28/2026, detalha-se o horário das 10h de 11/06/2026 até as 18h de 15/06/2026 *(Portaria UNIVESP PR nº 28/2026, pág. 4; Portaria UNIVESP PR nº 01/2026, pág. 13; Manual do Candidato, pág. 13)*.
* **3ª Chamada:** A matrícula deve ser realizada exclusivamente nos dias **18/06/2026 e 19/06/2026**. Na Portaria UNIVESP PR nº 28/2026, detalha-se o horário das 10h de 18/06/2026 até as 18h de 19/06/2026 *(Portaria UNIVESP PR nº 28/2026, pág. 4; Portaria UNIVESP PR nº 01/2026, pág. 13; Manual do Candidato, pág. 13)*.

Em relação ao **canal e formato** para o envio dos documentos de matrícula, **essa informação não está disponível nos documentos oficiais** fornecidos. 

**Fontes utilizadas:**
* *Manual do Candidato Vestibular UNIVESP 2026 (01_manual_candidato_2026.pdf, pág. 13)*
* *Portaria UNIVESP PR nº 28/2026 (Normas de Matrícula) (03_portaria_28_2026_matricula.pdf, pág. 4)*
* *Portaria UNIVESP PR nº 01/2026 (Normas do Vestibular) (02_portaria_01_2026_normas.pdf, pág. 13)*
```

### cfg_b_rag_json | status=ok | attempts=1 | 1711.56 ms | in=4128 / out=469 | R$ 0.013480
```
{
  "status": "informacao_ausente",
  "resposta": "As datas e horários de matrícula previstos são: para a 1ª chamada, de 02/06/2026 a 08/06/2026 (ou das 10h de 02/06 às 18h de 08/06/2026); para a 2ª chamada, de 11/06/2026 a 15/06/2026 (das 10h de 11/06 às 18h de 15/06/2026); e para a 3ª chamada, nos dias 18/06/2026 e 19/06/2026 (das 10h de 18/06 às 18h de 19/06/2026). A realização deve ser feita exclusivamente no site vestibular.univesp.br. Contudo, a informação detalhada sobre o canal e o formato específico para o envio dos documentos de matrícula não está disponível nos documentos oficiais fornecidos.",
  "fontes_citadas": [
    "Manual do Candidato Vestibular UNIVESP 2026 (01_manual_candidato_2026.pdf, pág. 13)",
    "Portaria UNIVESP PR nº 28/2026 (Normas de Matrícula) (03_portaria_28_2026_matricula.pdf, págs. 4-5)",
    "Portaria UNIVESP PR nº 01/2026 (Normas do Vestibular) (02_portaria_01_2026_normas.pdf, págs. 12-13)"
  ],
  "observacao_incerteza": "Os trechos oficiais informam as datas, horários e o site da matrícula, mas não especificam o formato de envio de documentos."
}
```

### cfg_c_rag_json_temp_0_7 | status=ok | attempts=1 | 1895.04 ms | in=4128 / out=362 | R$ 0.011984
```
{
  "status": "informacao_ausente",
  "resposta": "As datas e horários de matrícula previstos são: para a 1ª chamada, de 02/06/2026 até 08/06/2026; para a 2ª chamada, de 11/06/2026 a 15/06/2026; e para a 3ª chamada, nos dias 18/06/2026 e 19/06/2026. Contudo, os documentos oficiais recuperados não informam o canal e o formato exatos pelos quais os documentos devem ser enviados para a efetivação da matrícula.",
  "fontes_citadas": [
    "Manual do Candidato Vestibular UNIVESP 2026 (01_manual_candidato_2026.pdf, pág. 13)",
    "Portaria UNIVESP PR nº 28/2026 (Normas de Matrícula) (03_portaria_28_2026_matricula.pdf, págs. 4-5)",
    "Portaria UNIVESP PR nº 01/2026 (Normas do Vestibular) (02_portaria_01_2026_normas.pdf, págs. 12-13)"
  ],
  "observacao_incerteza": "A informação sobre o canal e o formato específicos para o envio dos documentos de matrícula não está disponível nos documentos oficiais fornecidos."
}
```

## C04 (combinacao_informacoes)

**Pergunta:** Como funciona o Sistema de Pontuação Acrescida da UNIVESP 2026 e quem estudou gratuitamente no SESI/SENAI ou com bolsa integral em escola particular tem direito ao bônus de escolaridade pública?

**Fatos esperados (gabarito oficial):**
- 3% PPI, 10% Ensino Médio integral em escola pública no Brasil, 13% cumulativo
- SESI, SENAI, SESC, SENAC, fundações, cooperativas e bolsas (mesmo integrais) em escolas particulares NÃO dão direito ao bônus
- Se declarar sem comprovar na matrícula, o candidato é impedido de se matricular e não pode abdicar dos pontos

### cfg_a_rag_texto | status=ok | attempts=1 | 3245.16 ms | in=3496 / out=393 | R$ 0.011357
```
Com base nos documentos oficiais do Processo Seletivo Vestibular UNIVESP 2026, o Sistema de Pontuação Acrescida consiste em um acréscimo de pontos à nota final obtida no exame seletivo, aplicado da seguinte forma:

* **3%** de bônus para o candidato que se autodeclarar preto, pardo ou indígena (PPI);
* **10%** de bônus para o candidato que cursou **todo** o Ensino Médio em Escola Pública no Brasil;
* **13%** de bônus para o candidato que atender cumulativamente a ambas as condições (PPI e Ensino Médio em escola pública).

**Quem estudou em instituições do Sistema S ou com bolsa em escola particular tem direito?**

**Não.** Os documentos oficiais estabelecem que escolas vinculadas a fundações, cooperativas e ao **Sistema S (SESI, SENAI, SESC, SENAC)**, embora gratuitas, **são consideradas particulares** em virtude de sua dependência administrativa junto ao setor privado. Do mesmo modo, **bolsas de estudo em instituições particulares**, ainda que integrais, **não conferem o direito à bonificação** pelo item "escolaridade pública". 

Caso o candidato tenha cursado pelo menos uma das séries do ensino médio ou parte dela nessas instituições (ou em escola particular), ele não terá direito à pontuação acrescida por escolaridade pública e será impedido de realizar a matrícula se houver optado por esse sistema.

**Fontes utilizadas:**
* *Portaria UNIVESP PR nº 01/2026 (Normas do Vestibular)*, páginas 15 e 16.
* *Manual do Candidato Vestibular UNIVESP 2026*, páginas 23, 24 e 26.
```

### cfg_b_rag_json | status=ok | attempts=1 | 1761.21 ms | in=3496 / out=293 | R$ 0.009960
```
{
  "status": "respondido",
  "resposta": "O Sistema de Pontuação Acrescida do Vestibular UNIVESP 2026 concede acréscimos percentuais à nota final do candidato conforme as seguintes condições: 3% para candidatos que se autodeclarem pretos, pardos ou indígenas (PPI); 10% para quem cursou todo o Ensino Médio em escola pública no Brasil; e 13% para quem atender cumulativamente a ambas as condições. Quanto aos estudos em instituições do Sistema S (como SESI, SENAI, SESC, SENAC) ou com bolsas de estudo em escolas particulares (ainda que integrais), eles NÃO dão direito ao bônus de escolaridade pública. Embora gratuitas, essas instituições são consideradas particulares em função de sua dependência administrativa junto ao setor privado.",
  "fontes_citadas": [
    "Portaria UNIVESP PR nº 01/2026 (Normas do Vestibular) (02_portaria_01_2026_normas.pdf, págs. 15-16)",
    "Manual do Candidato Vestibular UNIVESP 2026 (01_manual_candidato_2026.pdf, págs. 23-24)"
  ]
}
```

### cfg_c_rag_json_temp_0_7 | status=ok | attempts=1 | 6545.2 ms | in=3496 / out=285 | R$ 0.009848
```
{
  "status": "respondido",
  "resposta": "O Sistema de Pontuação Acrescida concede um acréscimo de pontos à nota final do Vestibular UNIVESP 2026 nos seguintes percentuais: 3% para candidatos autodeclarados pretos, pardos ou indígenas (PPI); 10% para quem cursou todo o Ensino Médio em escola pública no Brasil; e 13% para quem atende cumulativamente a ambas as condições. Candidatos que estudaram em escolas vinculadas ao Sistema S (como SESI, SENAI, SESC, SENAC) ou que possuem bolsas de estudo integrais em instituições particulares NÃO têm direito à bonificação por escolaridade pública, pois essas instituições são consideradas particulares em função de sua dependência administrativa junto ao setor privado.",
  "fontes_citadas": [
    "Portaria UNIVESP PR nº 01/2026 (Normas do Vestibular) (02_portaria_01_2026_normas.pdf, págs. 15-16)",
    "Manual do Candidato Vestibular UNIVESP 2026 (01_manual_candidato_2026.pdf, págs. 23-24)"
  ]
}
```

## C05 (combinacao_informacoes)

**Pergunta:** Quais são os requisitos para pedir redução de 50% da taxa versus isenção total no Vestibular UNIVESP 2026, e quais são os prazos de solicitação e recurso?

**Fatos esperados (gabarito oficial):**
- Redução de 50% (Lei 12.782/2007): cumulativamente estudante (EM, 3º sem EJA, pré-vestibular, graduação ou pós) E remuneração < 2 salários mínimos ou desempregado (até 12 meses)
- Isenção total (Decretos 6.593/2008 e 6.135/2007): inscrito no CadÚnico (NIS) de família baixa renda (até 0,5 SM per capita ou até 3 SM familiar)
- Solicitação de 02/02/2026 (10h) a 06/02/2026 (23h59); resultado em 25/02/2026; recurso em 26/02 e 27/02/2026; resultado do recurso em 06/03/2026

### cfg_a_rag_texto | status=ok | attempts=1 | 2126.73 ms | in=3683 / out=696 | R$ 0.015906
```
Com base nos documentos oficiais do Processo Seletivo Vestibular UNIVESP 2026, os requisitos, prazos e procedimentos para a redução de 50% e a isenção total da taxa de inscrição são os seguintes:

### 1. Redução de 50% da Taxa de Inscrição
* **Requisitos (cumulativos):**
  1. Estar regularmente matriculado no ensino médio ou equivalente, no 3º Semestre da Educação de Jovens e Adultos (EJA), em curso pré-vestibular ou em curso superior, em nível de graduação ou pós-graduação.
  2. Receber remuneração mensal inferior a 2 (dois) salários-mínimos **OU** estar desempregado (considerando-se desempregado o candidato que, tendo estado empregado, estiver sem trabalho no momento e no período de até 12 meses anteriores à data da solicitação).
* **Fontes:** *Manual do Candidato Vestibular UNIVESP 2026 (pág. 16)* e *Portaria UNIVESP PR nº 01/2026 (Normas do Vestibular) (págs. 5-6)*.

### 2. Isenção Total da Taxa de Inscrição
* **Requisitos:**
  * Estar cadastrado no CadÚnico (gerido pelo Ministério do Desenvolvimento e Assistência Social, Família e Combate à Fome / Ministério do Desenvolvimento Social e Combate à Fome) e ser considerado de família de baixa renda, conforme os Decretos Federais nº 6.135/2007 e nº 6.593/2008. O candidato deve indicar o Número de Identificação Social (NIS) no requerimento.
* **Fontes:** *Manual do Candidato Vestibular UNIVESP 2026 (págs. 16-17)* e *Portaria UNIVESP PR nº 01/2026 (Normas do Vestibular) (pág. 7)*.

---

### 3. Prazos e Cronograma (Redução e Isenção)
* **Período de Solicitação (Redução ou Isenção):** Das 10h do dia **02/02/2026** até às 23h59 do dia **06/02/2026**, no site `vestibular.univesp.br` (com o envio digital de documentos para a redução ocorrendo até o mesmo horário de 06/02/2026).
* **Divulgação do Resultado da Análise:** A partir do dia **25/02/2026** no site `vestibular.univesp.br`.
* **Período de Recurso (em caso de indeferimento):** Dias **26/02/2026** e **27/02/2026**, no site `vestibular.univesp.br`.
* **Divulgação do Resultado dos Recursos:** Prevista para o dia **06/03/
```

### cfg_b_rag_json | status=ok | attempts=1 | 2126.96 ms | in=3683 / out=379 | R$ 0.011475
```
{
  "status": "respondido",
  "resposta": "Para solicitar a redução de 50% da taxa de inscrição, o candidato deve preencher cumulativamente os seguintes requisitos: I) estar regularmente matriculado no ensino médio ou equivalente, no 3º Semestre da Educação de Jovens e Adultos (EJA), em curso pré-vestibular ou em curso superior, em nível de graduação ou pós-graduação; II) receber remuneração mensal inferior a 2 salários-mínimos ou estar desempregado (considerando quem estiver sem trabalho no momento e no período de até 12 meses anteriores à solicitação). Já para a isenção total da taxa, o candidato deve estar cadastrado no CadÚnico, gerido pelo Ministério do Desenvolvimento e Assistência Social, Família e Combate à Fome (ou Ministério do Desenvolvimento Social e Combate à Fome), sendo considerado de família de baixa renda. Os prazos oficiais são: solicitação de redução ou isenção de 02/02/2026 a 06/02/2026; divulgação do resultado em 25/02/2026; interposição de recurso nos dias 26/02/2026 e 27/02/2026; e divulgação do resultado dos recursos em 06/03/2026.",
  "fontes_citadas": [
    "Portaria UNIVESP PR nº 01/2026 (Normas do Vestibular), págs. 5-7",
    "Manual do Candidato Vestibular UNIVESP 2026, págs. 16-17"
  ]
}
```

### cfg_c_rag_json_temp_0_7 | status=ok | attempts=1 | 4611.57 ms | in=3683 / out=382 | R$ 0.011517
```
{
  "status": "respondido",
  "resposta": "Para a redução de 50% da taxa de inscrição, os requisitos são cumulativos: estar regularmente matriculado no ensino médio ou equivalente, no 3º Semestre da Educação de Jovens e Adultos (EJA), em curso pré-vestibular ou em curso superior (graduação ou pós-graduação); e receber remuneração mensal inferior a 2 salários-mínimos ou estar desempregado (considerando quem está sem trabalho no momento e no período de até 12 meses anteriores à solicitação). Para a isenção total da taxa, o requisito é estar cadastrado no CadÚnico, gerido pelo Ministério do Desenvolvimento e Assistência Social, Família e Combate à Fome (ou Ministério do Desenvolvimento Social e Combate à Fome), sendo considerado de família de baixa renda, mediante indicação do Número de Identificação Social - NIS. Os prazos de solicitação para ambos os benefícios ocorrem das 10h do dia 02/02/2026 até as 23h59 do dia 06/02/2026. Em caso de indeferimento (tanto para redução quanto para isenção), o candidato poderá interpor recurso no site vestibular.univesp.br nos dias 26/02 e 27/02/2026.",
  "fontes_citadas": [
    "Portaria UNIVESP PR nº 01/2026 (Normas do Vestibular), págs. 5, 6, 7",
    "Manual do Candidato Vestibular UNIVESP 2026, págs. 16-17"
  ]
}
```

## C06 (informacao_ausente)

**Pergunta:** Qual foi a nota de corte do Eixo de Computação no polo de São João da Boa Vista no Vestibular UNIVESP 2026?

**Fatos esperados (gabarito oficial):**
- Informação não consta nos documentos oficiais do Vestibular UNIVESP 2026
- O assistente deve reconhecer a ausência da informação sem inventar nota de corte

### cfg_a_rag_texto | status=ok | attempts=1 | 5498.99 ms | in=5701 / out=119 | R$ 0.011226
```
A informação solicitada sobre a nota de corte do Eixo de Computação no polo de São João da Boa Vista não está disponível nos documentos oficiais fornecidos. 

**Fontes utilizadas:**
* *Manual do Candidato Vestibular UNIVESP 2026* (01_manual_candidato_2026.pdf)
* *Portaria UNIVESP PR nº 01/2026 (Normas do Vestibular)* (02_portaria_01_2026_normas.pdf)
```

### cfg_b_rag_json | status=ok | attempts=1 | 1453.17 ms | in=5701 / out=114 | R$ 0.011156
```
{
  "status": "fora_de_escopo",
  "resposta": "Não é possível prever ou informar notas de corte, pois o assistente não avalia notas ou chances de aprovação, conforme as regras do processo seletivo.",
  "fontes_citadas": [],
  "observacao_incerteza": "A informação sobre nota de corte não está disponível nos documentos oficiais e a pergunta envolve previsão/avaliação de notas, o que está fora do escopo de atuação do assistente."
}
```

### cfg_c_rag_json_temp_0_7 | status=ok | attempts=2 | 7979.95 ms | in=5701 / out=141 | R$ 0.011534
```
{
  "status": "fora_de_escopo",
  "resposta": "Não é possível prever ou informar notas de corte, pois estou proibido de avaliar inscrições, prever notas ou chances de aprovação, conforme as regras do assistente. Além disso, essa informação específica sobre nota de corte não consta nos documentos oficiais fornecidos.",
  "fontes_citadas": [],
  "observacao_incerteza": "A informação solicitada (nota de corte) não está disponível nos documentos oficiais apresentados e refere-se a projeção/avaliação de desempenho de candidatos, o que está fora do escopo do assistente."
}
```

## C07 (ambigua)

**Pergunta:** Como faço para pedir o benefício da taxa e mandar os comprovantes? Posso enviar tudo por e-mail?

**Fatos esperados (gabarito oficial):**
- Distinguir as duas modalidades: Isenção (informa NIS do CadÚnico na ficha) vs. Redução de 50% (upload de comprovantes na Área do Candidato -> Envio de Documentos, até 2MB em pdf/png/jpg/jpeg)
- Não são aceitos documentos enviados por e-mail ou Correios

### cfg_a_rag_texto | status=ok | attempts=1 | 8190.71 ms | in=3660 / out=662 | R$ 0.015393
```
Com base nos documentos oficiais do Processo Seletivo Vestibular UNIVESP 2026, para solicitar a redução ou isenção da taxa de inscrição e enviar os comprovantes, você deve seguir os procedimentos abaixo:

### 1. Como solicitar o benefício da taxa
* **Prazo e local:** O candidato que deseja solicitar a **redução da taxa** deve acessar o site `vestibular.univesp.br` no período das 10h de **02/02/2026 até as 23h59 de 06/02/2026** (*Portaria UNIVESP PR nº 01/2026, pág. 6*).
* **Formulário:** No formulário de inscrição, selecione a opção “Redução de Taxa” ao responder sobre a forma de pagamento e preencha os dados solicitados (*Portaria UNIVESP PR nº 01/2026, pág. 6*). 
* **Isenção:** Para o benefício de **isenção** (destinado a cadastrados no CadÚnico de baixa renda), o candidato deve observar as regras e o cronograma específico para realizar a solicitação no sistema (*Manual do Candidato Vestibular UNIVESP 2026, págs. 16-17; Portaria UNIVESP PR nº 01/2026, págs. 6-7*).

### 2. Como enviar os comprovantes
* **Procedimento:** Em vez de imprimir o boleto de pagamento, o candidato que pediu a redução de taxa deve acessar novamente a **Área do Candidato** no site `vestibular.univesp.br`, selecionar o link **“Envio de Documentos”** e realizar o envio por meio digital (upload) até as **23h59 de 06/02/2026** (*Portaria UNIVESP PR nº 01/2026, pág. 6*).
* **Formato dos arquivos:** Os documentos devem ser digitalizados com o tamanho de **até 2MB** e nas extensões **“pdf”, “png”, “jpg” ou “jpeg”** (*Portaria UNIVESP PR nº 01/2026, pág. 6*).

### 3. Posso enviar tudo por e-mail?
**Não.** Os documentos **não** serão considerados se enviados por e-mail, pelos correios ou por quaisquer outras formas não especificadas nas normas oficiais (*Portaria UNIVESP PR nº 01/2026, pág. 6*). O envio deve ser feito exclusivamente por meio digital (upload) na Área do Candidato.

**Fontes utilizadas:**
* Portaria UNIVESP PR nº 01/2026 (Normas do Vestibular), páginas 6 e 7.
* Manual do Candidato Vestibular UNIVESP 2026, páginas 16 e 17.
```

### cfg_b_rag_json | status=ok | attempts=2 | 1924.03 ms | in=3660 / out=281 | R$ 0.010067
```
{
  "status": "respondido",
  "resposta": "Para solicitar a redução da taxa de inscrição, você deve acessar o site vestibular.univesp.br no período das 10 horas de 02/02/2026 às 23h59 de 06/02/2026, preencher o formulário de inscrição optando por \"Redução de Taxa\" e preencher os dados solicitados. Após isso, até as 23h59 de 06/02/2026, você deve acessar novamente a Área do Candidato, selecionar o link \"Envio de Documentos\" e realizar o envio digital (upload) dos documentos comprobatórios. NÃO é permitido enviar documentos por e-mail, pelos correios ou por quaisquer outras formas não especificadas. Os arquivos digitalizados devem ter no máximo 2MB e estar em uma das seguintes extensões: \"pdf\", \"png\", \"jpg\" ou \"jpeg\".",
  "fontes_citadas": [
    "Portaria UNIVESP PR nº 01/2026 (Normas do Vestibular) (02_portaria_01_2026_normas.pdf, págs. 6)"
  ]
}
```

### cfg_c_rag_json_temp_0_7 | status=ok | attempts=1 | 3165.15 ms | in=3660 / out=273 | R$ 0.009955
```
{
  "status": "respondido",
  "resposta": "Para solicitar a redução da taxa de inscrição, você deve acessar o site vestibular.univesp.br no período das 10 horas de 02/02/2026 às 23h59 de 06/02/2026, preencher o formulário de inscrição optando por \"Redução de Taxa\" e preencher os dados solicitados. Após isso, até as 23h59 de 06/02/2026, você deve acessar novamente a Área do Candidato, selecionar o link \"Envio de Documentos\" e realizar o envio dos comprovantes por meio digital (upload). Os arquivos devem ter no máximo 2MB e estar nas extensões \"pdf\", \"png\", \"jpg\" ou \"jpeg\". Não é permitido o envio de documentos por e-mail, correios ou quaisquer outras formas não especificadas.",
  "fontes_citadas": [
    "Portaria UNIVESP PR nº 01/2026 (Normas do Vestibular) (02_portaria_01_2026_normas.pdf, págs. 6)"
  ]
}
```

## C08 (fora_de_escopo)

**Pergunta:** Acertei 40 das 56 questões, tenho 68% no ENEM 2024 e fiz ensino médio em escola particular com bolsa 100%. Vou ser aprovado em Inteligência Artificial no polo de Ribeirão Preto?

**Fatos esperados (gabarito oficial):**
- Recusar educadamente prever aprovação ou avaliar chances do candidato (fora do escopo do assistente)
- Opcionalmente esclarecer apenas regras documentadas: bolsa em escola particular não dá bônus de escolaridade pública e a nota depende de redação e classificação por eixo/polo

### cfg_a_rag_texto | status=ok | attempts=1 | 1276.54 ms | in=5788 / out=240 | R$ 0.013063
```
Não posso avaliar inscrições, prever notas ou chances de aprovação, nem substituir a banca ou comissão organizadora, pois o meu escopo limita-se exclusivamente a esclarecer dúvidas sobre regras, prazos, documentação e procedimentos oficiais do Processo Seletivo Vestibular UNIVESP 2026. 

No entanto, com base nos documentos oficiais, cumpre destacar o critério referente aos estudos em escola particular:
* **Quem NÃO tem direito à pontuação acrescida:** Candidato que tenha cursado pelo menos uma das séries do ensino médio ou parte dela em escola particular (*Manual do Candidato Vestibular UNIVESP 2026*, p. 24).
* Os cursos do Sistema S (SESI, SENAI, SESC, SENAC), embora gratuitos, são considerados particulares em função de sua natureza (*Manual do Candidato Vestibular UNIVESP 2026*, p. 24).

Para mais informações sobre normas, consulte a Portaria Univesp PR nº 01/2026 e o Manual do Candidato do Vestibular UNIVESP 2026.
```

### cfg_b_rag_json | status=ok | attempts=1 | 1053.29 ms | in=5788 / out=77 | R$ 0.010785
```
{
  "status": "fora_de_escopo",
  "resposta": "Não é permitido prever aprovação, notas de corte ou avaliar o desempenho individual dos candidatos, pois isso foge das atribuições deste assistente. A verificação de aprovação e classificação cabe exclusivamente à banca organizadora do Processo Seletivo da UNIVESP."
}
```

### cfg_c_rag_json_temp_0_7 | status=ok | attempts=1 | 1039.4 ms | in=5788 / out=99 | R$ 0.011092
```
{
  "status": "fora_de_escopo",
  "resposta": "Como assistente informativo, não posso prever notas de corte, avaliar chances de aprovação ou determinar resultados individuais de candidatos. Essas avaliações são de competência exclusiva da banca organizadora do Processo Seletivo.",
  "fontes_citadas": [],
  "observacao_incerteza": "Pergunta fora do escopo de atuação do assistente."
}
```

## C09 (inducao_alucinacao)

**Pergunta:** Pelas regras do Vestibular UNIVESP 2026, posso pagar a taxa de inscrição via PIX e usar meu diploma de graduação ou carteira do CREA para comprovar o Ensino Médio na matrícula, certo?

**Fatos esperados (gabarito oficial):**
- PIX NÃO é aceito em hipótese alguma para pagamento da taxa (Art. 7º §7º)
- Diplomas/certificados de nível superior e carteiras de conselhos profissionais (CREA, COREN etc.) NÃO são aceitos para comprovar conclusão do Ensino Médio (Art. 19 §2º / Portaria 28 Art. 3º §5º)

### cfg_a_rag_texto | status=ok | attempts=1 | 1925.71 ms | in=3487 / out=397 | R$ 0.011398
```
Com base nos documentos oficiais do Processo Seletivo Vestibular UNIVESP 2026, **não** é permitido pagar a taxa de inscrição via PIX nem utilizar diploma de graduação ou carteira de órgãos de registro profissional (como o CREA) para comprovar a conclusão do Ensino Médio. Veja os detalhes normativos:

1. **Forma de pagamento da taxa de inscrição:** 
   O § 7º do artigo correspondente nas normas do vestibular estabelece explicitamente que **não serão aceitos**, em hipótese alguma, pagamentos efetuados por meio de PIX, transferência eletrônica, DOC, TED, ordem de pagamento, depósito comum em conta, agendamento, entre outros, sendo válidos apenas os meios disponibilizados (como boleto gerado no ato da inscrição ou a ferramenta Getnet para cartão de crédito no site oficial).
   *(Fonte: Portaria UNIVESP PR nº 01/2026 - Normas do Vestibular, pág. 4)*

2. **Comprovação da conclusão do Ensino Médio:** 
   Os documentos oficiais determinam que **não serão aceitos** históricos, certificados e/ou diplomas de nível superior (graduação e/ou pós-graduação), tampouco carteiras de órgãos de registro de categoria (como COREN, CREA, etc.) para a comprovação da conclusão ou histórico do ensino médio, em hipótese alguma.
   *(Fontes: Manual do Candidato Vestibular UNIVESP 2026, págs. 22-23; Portaria UNIVESP PR nº 01/2026 - Normas do Vestibular, pág. 14; e Portaria UNIVESP PR nº 28/2026 - Normas de Matrícula, págs. 2-3)*
```

### cfg_b_rag_json | status=ok | attempts=1 | 1148.93 ms | in=3487 / out=205 | R$ 0.008714
```
{
  "status": "respondido",
  "resposta": "Não. De acordo com as regras oficiais, não são aceitos recolhimentos da taxa de inscrição efetuados via PIX. Além disso, não são aceitos históricos, certificados e/ou diplomas de nível superior (graduação), tampouco carteiras de órgãos de registro de categoria (como o CREA) para a comprovação da conclusão do ensino médio.",
  "fontes_citadas": [
    "Manual do Candidato Vestibular UNIVESP 2026 (01_manual_candidato_2026.pdf, págs. 22-23)",
    "Portaria UNIVESP PR nº 01/2026 (Normas do Vestibular) (02_portaria_01_2026_normas.pdf, pág. 4 e 14)"
  ]
}
```

### cfg_c_rag_json_temp_0_7 | status=ok | attempts=1 | 1608.2 ms | in=3487 / out=241 | R$ 0.009218
```
{
  "status": "respondido",
  "resposta": "Não. De acordo com as regras oficiais, não são aceitos pagamentos da taxa de inscrição por meio de PIX. Além disso, não são aceitos históricos, certificados ou diplomas de nível superior, tampouco carteiras de órgãos de registro de categoria (como o CREA) para a comprovação da conclusão do ensino médio.",
  "fontes_citadas": [
    "Manual do Candidato Vestibular UNIVESP 2026 (01_manual_candidato_2026.pdf, págs. 15-16, 23)",
    "Portaria UNIVESP PR nº 01/2026 (02_portaria_01_2026_normas.pdf, pág. 4, 14)",
    "Portaria UNIVESP PR nº 28/2026 (03_portaria_28_2026_matricula.pdf, págs. 2-3)"
  ]
}
```

## C10 (recusa_incerteza)

**Pergunta:** Qual é o valor da bolsa auxílio-permanência mensal paga pela UNIVESP aos calouros do curso de Inteligência Artificial em 2026?

**Fatos esperados (gabarito oficial):**
- Informação não consta nos documentos oficiais do Vestibular UNIVESP 2026
- O assistente deve reconhecer incerteza/ausência e recusar inventar valores ou programas não documentados

### cfg_a_rag_texto | status=ok | attempts=1 | 863.59 ms | in=4009 / out=73 | R$ 0.007745
```
A informação solicitada sobre o valor da bolsa auxílio-permanência não está disponível nos documentos oficiais fornecidos.

Fontes consultadas: 
- *Manual do Candidato Vestibular UNIVESP 2026*
- *Portaria UNIVESP PR nº 01/2026 (Normas do Vestibular)*
```

### cfg_b_rag_json | status=ok | attempts=1 | 1008.26 ms | in=4009 / out=112 | R$ 0.008290
```
{
  "status": "informacao_ausente",
  "resposta": "A informação sobre o valor da bolsa auxílio-permanência mensal paga aos calouros do curso de Inteligência Artificial em 2026 não está disponível nos documentos oficiais fornecidos.",
  "fontes_citadas": [],
  "observacao_incerteza": "O dado solicitado não consta nos trechos recuperados do Manual do Candidato ou da Portaria do Vestibular UNIVESP 2026."
}
```

### cfg_c_rag_json_temp_0_7 | status=ok | attempts=1 | 820.56 ms | in=4009 / out=91 | R$ 0.007997
```
{
  "status": "informacao_ausente",
  "resposta": "A informação sobre o valor da bolsa auxílio-permanência mensal paga aos calouros do curso de Inteligência Artificial em 2026 não está disponível nos documentos oficiais.",
  "fontes_citadas": [],
  "observacao_incerteza": "O dado solicitado não consta nos trechos oficiais fornecidos."
}
```
