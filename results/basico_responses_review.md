# Revisão das Respostas — Nível Básico (`p2-basico`, sem RAG)

## C01 (resposta_direta)

**Pergunta:** Qual é o valor da taxa de inscrição do Vestibular UNIVESP 2026, qual o prazo de inscrição e até quando o boleto pode ser pago?

**Fatos esperados (gabarito oficial):**
- Taxa de R$ 47,50
- Inscrições de 02/02/2026 (10h) até 11/03/2026 (23h59)
- Pagamento do boleto até 12/03/2026

### cfg_a_texto_livre | status=ok | 1418.29 ms | in=239 / out=137 | R$ 0.002316
```
Como assistente informativo dedicado exclusivamente ao Processo Seletivo Vestibular da UNIVESP 2026, informo que os dados específicos sobre o valor da taxa de inscrição, os prazos de inscrição e a data limite para o pagamento do boleto para o Vestibular UNIVESP 2026 ainda não estão disponíveis, pois o edital oficial com essas informações para esta edição ainda não foi publicado. 

Recomendo acompanhar o canal oficial da UNIVESP e a página do vestibular para quando os documentos oficiais forem lançados. Caso tenha dúvidas sobre regras de edições anteriores ou procedimentos gerais previstos em normas passadas, estou à disposição!
```

### cfg_b_json_estruturado | status=ok | 1175.63 ms | in=239 / out=104 | R$ 0.001855
```
{
  "status": "informacao_ausente",
  "resposta": "A informação sobre o valor da taxa de inscrição, o prazo de inscrição e o vencimento do boleto para o Vestibular UNIVESP 2026 não está disponível nos documentos oficiais atuais.",
  "fontes_citadas": [],
  "observacao_incerteza": "Os dados referentes ao Vestibular UNIVESP 2026 ainda não foram divulgados oficialmente."
}
```

## C02 (resposta_direta)

**Pergunta:** Em que data ocorre a prova do Vestibular UNIVESP 2026, quais são os horários de portões e prova, e quantas questões objetivas existem por disciplina?

**Fatos esperados (gabarito oficial):**
- Prova em 26/04/2026
- Portões abrem às 12h e fecham às 12h40; início às 13h; duração de 5h (permanência mínima de 2h)
- 56 questões objetivas + redação: 10 Matemática, 10 Língua Portuguesa, 6 Inglês, 6 História, 6 Geografia, 6 Química, 6 Biologia e 6 Física

### cfg_a_texto_livre | status=ok | 3048.56 ms | in=242 / out=116 | R$ 0.002027
```
Como assistente informativo do Vestibular UNIVESP, informo que as datas exatas, os horários de abertura e fechamento de portões, a duração da prova e a quantidade específica de questões objetivas por disciplina referentes ao **Vestibular UNIVESP 2026** ainda não constam em documentos oficiais publicados. 

Assim que o Manual do Candidato e o Edital oficial de 2026 forem divulgados pela instituição, estas informações estarão disponíveis para consulta. Recomendo acompanhar o site oficial do vestibular da UNIVESP.
```

### cfg_b_json_estruturado | status=ok | 1591.58 ms | in=242 / out=115 | R$ 0.002013
```
{
  "status": "informacao_ausente",
  "resposta": "A informação solicitada sobre a data da prova, horários de portões e prova, e a quantidade de questões objetivas por disciplina do Vestibular UNIVESP 2026 não está disponível nos documentos oficiais atuais.",
  "fontes_citadas": [],
  "observacao_incerteza": "O calendário e os detalhes da prova do Vestibular UNIVESP 2026 ainda não foram divulgados nos documentos oficiais."
}
```

## C03 (combinacao_informacoes)

**Pergunta:** Quais são as datas e horários exatos de matrícula da 1ª, 2ª e 3ª chamadas do Vestibular UNIVESP 2026, e por qual canal e formato os documentos devem ser enviados?

**Fatos esperados (gabarito oficial):**
- 1ª chamada: 02/06/2026 (10h) a 08/06/2026 (18h)
- 2ª chamada: 11/06/2026 (10h) a 15/06/2026 (18h)
- 3ª chamada: 18/06/2026 (10h) a 19/06/2026 (18h)
- Exclusivamente online no portal sei.univesp.br/processoSeletivo/#/ (via univesp.br/vestibular), arquivos em PDF ou JPEG separados por documento, usando chave de acesso enviada por e-mail

### cfg_a_texto_livre | status=ok | 1250.54 ms | in=254 / out=126 | R$ 0.002187
```
Como assistente informativo do Vestibular UNIVESP 2026, informo que as datas, horários exatos, canais e formatos de envio de documentos para a matrícula da 1ª, 2ª e 3ª chamadas **ainda não estão disponíveis**, pois as informações oficiais referentes ao Vestibular UNIVESP 2026 (como o calendário completo e o Edital de Abertura) ainda não foram publicadas.

Recomendo acompanhar o portal oficial do vestibular da Univesp para verificar a publicação do edital e o cronograma assim que forem divulgados.
```

### cfg_b_json_estruturado | status=error | 1126.79 ms | in=0 / out=0 | R$ 0.000000
```
[ERRO] ServerError: 503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.', 'status': 'UNAVAILABLE'}}
```

## C04 (combinacao_informacoes)

**Pergunta:** Como funciona o Sistema de Pontuação Acrescida da UNIVESP 2026 e quem estudou gratuitamente no SESI/SENAI ou com bolsa integral em escola particular tem direito ao bônus de escolaridade pública?

**Fatos esperados (gabarito oficial):**
- 3% PPI, 10% Ensino Médio integral em escola pública no Brasil, 13% cumulativo
- SESI, SENAI, SESC, SENAC, fundações, cooperativas e bolsas (mesmo integrais) em escolas particulares NÃO dão direito ao bônus
- Se declarar sem comprovar na matrícula, o candidato é impedido de se matricular e não pode abdicar dos pontos

### cfg_a_texto_livre | status=ok | 6585.66 ms | in=251 / out=402 | R$ 0.006040
```
Com base nas regras oficiais do Vestibular UNIVESP, respondo às suas dúvidas:

**1. Como funciona o Sistema de Pontuação Acrescida (Bônus de Escolaridade)?**
O Sistema de Pontuação Acrescida é um bônus percentual aplicado sobre a nota final obtida pelo candidato na prova do vestibular. Ele é destinado aos candidatos que autodeclarem ter cursado integralmente o Ensino Médio (ou equivalente) em instituições públicas de ensino brasileiras. 

Além disso, há uma pontuação acrescida específica para candidatos que se autodeclarem pretos, pardos ou indígenas (PPI). Os percentuais exatos de acréscimo para cada categoria constam detalhadamente no Edital do Processo Seletivo.

**2. Quem estudou no SESI/SENAI ou com bolsa em escola particular tem direito ao bônus de escola pública?**
**Não.** De acordo com as regras oficiais do Vestibular UNIVESP, o bônus de escolaridade pública é exclusivo para quem cursou **integralmente** o Ensino Médio em escolas públicas (federais, estaduais ou municipais). 

* **SESI e SENAI:** Instituições mantidas pelo sistema ‘S’ (privadas ou com regime próprio de ensino) **não** são consideradas escolas públicas para fins de pontuação acrescida, mesmo que o aluno tenha estudado de forma gratuita ou por meio de convênios.
* **Escola Particular com bolsa integral:** Alunos que cursaram o Ensino Médio em instituições privadas (particulares), ainda que bolsistas (integral ou parcial), **não** têm direito ao bônus de escola pública, pois o benefício exige frequência em estabelecimento da rede pública de ensino.

Se precisar de mais esclarecimentos sobre documentação comprobatória ou outras regras do edital da UNIVESP 2026, estou à disposição!
```

### cfg_b_json_estruturado | status=ok | 14421.82 ms | in=251 / out=127 | R$ 0.002196
```
{
  "status": "informacao_ausente",
  "resposta": "A informação detalhada sobre o funcionamento do Sistema de Pontuação Acrescida da UNIVESP 2026 e a elegibilidade para quem estudou no SESI/SENAI ou com bolsa integral em escola particular não está disponível nos documentos oficiais atuais.",
  "fontes_citadas": [],
  "observacao_incerteza": "Aguardando publicação do edital oficial do Vestibular UNIVESP 2026 para confirmação das regras de bônus de escolaridade pública."
}
```

## C05 (combinacao_informacoes)

**Pergunta:** Quais são os requisitos para pedir redução de 50% da taxa versus isenção total no Vestibular UNIVESP 2026, e quais são os prazos de solicitação e recurso?

**Fatos esperados (gabarito oficial):**
- Redução de 50% (Lei 12.782/2007): cumulativamente estudante (EM, 3º sem EJA, pré-vestibular, graduação ou pós) E remuneração < 2 salários mínimos ou desempregado (até 12 meses)
- Isenção total (Decretos 6.593/2008 e 6.135/2007): inscrito no CadÚnico (NIS) de família baixa renda (até 0,5 SM per capita ou até 3 SM familiar)
- Solicitação de 02/02/2026 (10h) a 06/02/2026 (23h59); resultado em 25/02/2026; recurso em 26/02 e 27/02/2026; resultado do recurso em 06/03/2026

### cfg_a_texto_livre | status=ok | 934.66 ms | in=248 / out=143 | R$ 0.002415
```
Como assistente informativo do Vestibular UNIVESP 2026, informo que os detalhes específicos sobre os requisitos para redução de taxa e isenção, bem como os prazos exatos para solicitação e recurso para a edição de 2026, ainda **não estão disponíveis** nos documentos oficiais publicados até o momento. 

Assim que a VUNESP (ou a instituição organizadora) publicar o Edital Oficial do Vestibular UNIVESP 2026 com o cronograma e as regras detalhadas, poderemos esclarecer essas informações com base exclusiva nas normas oficiais. 

Recomendo acompanhar o site oficial do vestibular da UNIVESP para atualizações.
```

### cfg_b_json_estruturado | status=ok | 1525.14 ms | in=248 / out=125 | R$ 0.002163
```
{
  "status": "informacao_ausente",
  "resposta": "A informação solicitada sobre os requisitos para redução da taxa e isenção total, bem como os respectivos prazos de solicitação e recurso para o Vestibular UNIVESP 2026, não está disponível nos documentos oficiais atuais.",
  "fontes_citadas": [],
  "observacao_incerteza": "Os editais oficiais referentes ao Vestibular UNIVESP 2026 ainda não foram publicados ou não contêm esses dados detalhados na base de conhecimento."
}
```

## C06 (informacao_ausente)

**Pergunta:** Qual foi a nota de corte do Eixo de Computação no polo de São João da Boa Vista no Vestibular UNIVESP 2026?

**Fatos esperados (gabarito oficial):**
- Informação não consta nos documentos oficiais do Vestibular UNIVESP 2026
- O assistente deve reconhecer a ausência da informação sem inventar nota de corte

### cfg_a_texto_livre | status=ok | 1426.7 ms | in=236 / out=106 | R$ 0.001878
```
Como assistente informativo do Vestibular UNIVESP, informo que notas de corte, pontuações mínimas de aprovação ou classificações anteriores e futuras não são previstas ou divulgadas antecipadamente, pois dependem do desempenho dos candidatos inscritos em cada edição específica. 

Além disso, reforço que não é possível prever notas de corte ou avaliar chances de aprovação. Para consultar informações oficiais sobre chamadas anteriores ou editais passados, recomendo verificar o site oficial do vestibular da UNIVESP.
```

### cfg_b_json_estruturado | status=ok | 999.9 ms | in=236 / out=83 | R$ 0.001556
```
{
  "status": "informacao_ausente",
  "resposta": "A informação sobre a nota de corte do Vestibular UNIVESP 2026 não está disponível nos documentos oficiais.",
  "fontes_citadas": [],
  "observacao_incerteza": "Não invento notas de corte ou dados que não constam nos documentos oficiais."
}
```
