# Revisão das Respostas — p2-intermediario (sem RAG)

## C01 (resposta_direta)

**Pergunta:** Qual é o valor da taxa de inscrição do Vestibular UNIVESP 2026, qual o prazo de inscrição e até quando o boleto pode ser pago?

**Fatos esperados (gabarito oficial):**
- Taxa de R$ 47,50
- Inscrições de 02/02/2026 (10h) até 11/03/2026 (23h59)
- Pagamento do boleto até 12/03/2026

### cfg_a_texto_livre | status=ok | attempts=1 | 15523.92 ms | in=239 / out=132 | R$ 0.002246
```
Como assistente informativo dedicado exclusivamente ao Processo Seletivo Vestibular UNIVESP 2026, informo que, até o momento, os documentos oficiais (como o Edital de A abertura) referentes ao Vestibular UNIVESP 2026 ainda não foram publicados. 

Portanto, informações detalhadas como o valor da taxa de inscrição, o prazo para realizar a inscrição e a data limite para o pagamento do boleto **não estão disponíveis** nos documentos oficiais no momento. 

Recomendo acompanhar os canais oficiais da UNIVESP para a divulgação das datas e regras assim que o edital for lançado.
```

### cfg_b_json_estruturado | status=ok | attempts=1 | 3816.5 ms | in=239 / out=113 | R$ 0.001980
```
{
  "status": "informacao_ausente",
  "resposta": "A informação sobre o valor da taxa de inscrição, o prazo de inscrição e a data limite para pagamento do boleto do Vestibular UNIVESP 2026 não está disponível nos documentos oficiais atuais.",
  "fontes_citadas": [],
  "observacao_incerteza": "Os dados específicos para o Vestibular UNIVESP 2026 ainda não foram divulgados ou constam nos documentos oficiais de referência."
}
```

### cfg_c_json_temp_0_7 | status=ok | attempts=2 | 1371.48 ms | in=239 / out=106 | R$ 0.001883
```
{
  "status": "informacao_ausente",
  "resposta": "A informação sobre o valor da taxa de inscrição, o prazo de inscrição e a data limite para pagamento do boleto do Vestibular UNIVESP 2026 não está disponível nos documentos oficiais atuais.",
  "fontes_citadas": [],
  "observacao_incerteza": "Os dados específicos para o Vestibular UNIVESP 2026 ainda não foram divulgados oficialmente."
}
```

## C02 (resposta_direta)

**Pergunta:** Em que data ocorre a prova do Vestibular UNIVESP 2026, quais são os horários de portões e prova, e quantas questões objetivas existem por disciplina?

**Fatos esperados (gabarito oficial):**
- Prova em 26/04/2026
- Portões abrem às 12h e fecham às 12h40; início às 13h; duração de 5h (permanência mínima de 2h)
- 56 questões objetivas + redação: 10 Matemática, 10 Língua Portuguesa, 6 Inglês, 6 História, 6 Geografia, 6 Química, 6 Biologia e 6 Física

### cfg_a_texto_livre | status=ok | attempts=1 | 1167.77 ms | in=242 / out=134 | R$ 0.002279
```
Como assistente informativo do Vestibular UNIVESP, informo que as datas exatas, os horários de abertura e fechamento de portões, a duração da prova e a quantidade específica de questões objetivas por disciplina referentes ao **Vestibular UNIVESP 2026** ainda não estão disponíveis, pois o Edital oficial para este processo seletivo específico não foi publicado. 

Assim que o Manual do Candidato e o Edital oficial do Vestibular UNIVESP 2026 forem lançados pela instituição, todas essas informações oficiais serão divulgadas. Recomendo acompanhar o portal oficial da UNIVESP para atualizações.
```

### cfg_b_json_estruturado | status=ok | attempts=1 | 12812.56 ms | in=242 / out=115 | R$ 0.002013
```
{
  "status": "informacao_ausente",
  "resposta": "A informação solicitada sobre a data da prova, horários de portões e prova, e a quantidade de questões objetivas por disciplina do Vestibular UNIVESP 2026 não está disponível nos documentos oficiais atuais.",
  "fontes_citadas": [],
  "observacao_incerteza": "O calendário e os detalhes da prova do Vestibular UNIVESP 2026 ainda não foram divulgados nos documentos oficiais."
}
```

### cfg_c_json_temp_0_7 | status=ok | attempts=1 | 1223.37 ms | in=242 / out=123 | R$ 0.002125
```
{
  "status": "informacao_ausente",
  "resposta": "A informação solicitada sobre a data da prova, horários de portões e prova, e a quantidade de questões por disciplina do Vestibular UNIVESP 2026 não está disponível nos documentos oficiais atuais.",
  "fontes_citadas": [],
  "observacao_incerteza": "O calendário oficial e o formato detalhado da prova do Vestibular UNIVESP 2026 ainda não foram divulgados ou constam como ausentes nas regras vigentes."
}
```

## C03 (combinacao_informacoes)

**Pergunta:** Quais são as datas e horários exatos de matrícula da 1ª, 2ª e 3ª chamadas do Vestibular UNIVESP 2026, e por qual canal e formato os documentos devem ser enviados?

**Fatos esperados (gabarito oficial):**
- 1ª chamada: 02/06/2026 (10h) a 08/06/2026 (18h)
- 2ª chamada: 11/06/2026 (10h) a 15/06/2026 (18h)
- 3ª chamada: 18/06/2026 (10h) a 19/06/2026 (18h)
- Exclusivamente online no portal sei.univesp.br/processoSeletivo/#/ (via univesp.br/vestibular), arquivos em PDF ou JPEG separados por documento, usando chave de acesso enviada por e-mail

### cfg_a_texto_livre | status=ok | attempts=1 | 10842.94 ms | in=254 / out=133 | R$ 0.002285
```
Como assistente informativo do Vestibular UNIVESP 2026, informo que as datas, horários exatos, canais e formatos para o envio dos documentos de matrícula da 1ª, 2ª e 3ª chamadas não estão disponíveis no momento, pois ainda constam como informações que serão divulgadas posteriormente nos editais oficiais da banca organizadora.

Recomendo acompanhar o site oficial do Vestibular UNIVESP para consultar o cronograma completo assim que for publicado. Caso tenha dúvidas sobre os documentos gerais exigidos em editais anteriores ou outras regras do processo, estou à disposição para ajudar dentro do escopo permitido.
```

### cfg_b_json_estruturado | status=ok | attempts=1 | 13575.47 ms | in=254 / out=128 | R$ 0.002215
```
{
  "status": "informacao_ausente",
  "resposta": "As datas, horários exatos, canais e formatos de envio de documentos para as matrículas da 1ª, 2ª e 3ª chamadas do Vestibular UNIVESP 2026 não estão disponíveis nos documentos oficiais atuais.",
  "fontes_citadas": [],
  "observacao_incerteza": "O edital e o cronograma detalhado para o Vestibular UNIVESP 2026 ainda não foram publicados ou não contêm essa informação específica."
}
```

### cfg_c_json_temp_0_7 | status=ok | attempts=2 | 1406.34 ms | in=254 / out=133 | R$ 0.002285
```
{
  "status": "informacao_ausente",
  "resposta": "As datas, horários exatos, canais e formatos de envio de documentos para a matrícula da 1ª, 2ª e 3ª chamadas do Vestibular UNIVESP 2026 não estão disponíveis nos documentos oficiais atuais.",
  "fontes_citadas": [],
  "observacao_incerteza": "O cronograma detalhado e os procedimentos de matrícula para as chamadas subsequentes do Vestibular UNIVESP 2026 ainda não foram publicados ou especificados nas fontes oficiais disponíveis."
}
```

## C04 (combinacao_informacoes)

**Pergunta:** Como funciona o Sistema de Pontuação Acrescida da UNIVESP 2026 e quem estudou gratuitamente no SESI/SENAI ou com bolsa integral em escola particular tem direito ao bônus de escolaridade pública?

**Fatos esperados (gabarito oficial):**
- 3% PPI, 10% Ensino Médio integral em escola pública no Brasil, 13% cumulativo
- SESI, SENAI, SESC, SENAC, fundações, cooperativas e bolsas (mesmo integrais) em escolas particulares NÃO dão direito ao bônus
- Se declarar sem comprovar na matrícula, o candidato é impedido de se matricular e não pode abdicar dos pontos

### cfg_a_texto_livre | status=ok | attempts=1 | 19495.53 ms | in=251 / out=453 | R$ 0.006753
```
Como assistente informativo do Processo Seletivo Vestibular UNIVESP 2026, esclareço as regras oficiais sobre o Sistema de Pontuação Acrescida (bônus de escolaridade):

**1. Como funciona o Sistema de Pontuação Acrescida:**
O Sistema de Pontuação Acrescida consiste na adição de percentuais à nota final obtida pelo candidato na prova do vestibular, caso ele se enquadre nos critérios de autodeclaração étnico-racial e/ou de escolaridade integral em instituições públicas de ensino no Brasil. Os bônus podem ser cumulativos, conforme previsto no Edital do Processo Seletivo.

**2. Quem estudou no SESI, SENAI ou com bolsa integral em escola particular tem direito ao bônus?**
De acordo com as regras oficiais dos editais da UNIVESP, o bônus de escolaridade pública é destinado **exclusivamente** aos candidatos que tenham cursado **integralmente** o Ensino Médio (ou equivalente) em escolas **públicas** brasileiras. 

Portanto:
* **Escolas do SESI e SENAI:** Dependendo da mantenedora e da natureza jurídica da unidade, instituições do sistema SESI/SENAI são classificadas como rede privada (particular) ou sistema S, e **não** se enquadram como escolas públicas regulares para fins de bônus, a menos que haja previsão expressa e específica na legislação e no edital vigente (o que geralmente restringe o benefício às instituições administradas diretamente pelo poder público).
* **Bolsa integral em escola particular:** Alunos que estudaram em escolas particulares com bolsa de estudo integral (100%) **não** têm direito ao bônus de escolaridade pública, pois o critério exige que a instituição de ensino seja da rede pública.

Se houver alguma especificidade sobre o tipo de instituição no seu histórico escolar, recomenda-se a leitura atenta do Edital do Vestibular UNIVESP 2026 na seção específica sobre a Inclusão Social e Pontuação Acrescida, ou o contato direto com a banca organizadora do processo seletivo.
```

### cfg_b_json_estruturado | status=ok | attempts=1 | 13203.38 ms | in=251 / out=129 | R$ 0.002224
```
{
  "status": "informacao_ausente",
  "resposta": "A informação detalhada sobre o funcionamento exato do Sistema de Pontuação Acrescida da UNIVESP 2026 e a elegibilidade para quem estudou no SESI/SENAI ou com bolsa integral em escola particular não está disponível nos documentos oficiais fornecidos para este assistente.",
  "fontes_citadas": [],
  "observacao_incerteza": "A base de conhecimento atual não contém os critérios específicos do bônus de escolaridade pública para o vestibular de 2026."
}
```

### cfg_c_json_temp_0_7 | status=ok | attempts=1 | 12969.68 ms | in=251 / out=138 | R$ 0.002350
```
{
  "status": "informacao_ausente",
  "resposta": "A informação detalhada sobre o funcionamento exato do Sistema de Pontuação Acrescida para o Vestibular UNIVESP 2026 e a elegibilidade específica para estudantes do SESI, SENAI ou bolsistas integrais de escolas particulares não está disponível nos documentos oficiais atuais.",
  "fontes_citadas": [],
  "observacao_incerteza": "Aguarde a publicação do Manual do Candidato e do Edital oficial do Vestibular UNIVESP 2026 para confirmar as regras de pontuação acrescida e bonificação."
}
```

## C05 (combinacao_informacoes)

**Pergunta:** Quais são os requisitos para pedir redução de 50% da taxa versus isenção total no Vestibular UNIVESP 2026, e quais são os prazos de solicitação e recurso?

**Fatos esperados (gabarito oficial):**
- Redução de 50% (Lei 12.782/2007): cumulativamente estudante (EM, 3º sem EJA, pré-vestibular, graduação ou pós) E remuneração < 2 salários mínimos ou desempregado (até 12 meses)
- Isenção total (Decretos 6.593/2008 e 6.135/2007): inscrito no CadÚnico (NIS) de família baixa renda (até 0,5 SM per capita ou até 3 SM familiar)
- Solicitação de 02/02/2026 (10h) a 06/02/2026 (23h59); resultado em 25/02/2026; recurso em 26/02 e 27/02/2026; resultado do recurso em 06/03/2026

### cfg_a_texto_livre | status=ok | attempts=1 | 2183.9 ms | in=248 / out=139 | R$ 0.002359
```
Como assistente informativo do Vestibular UNIVESP 2026, informo que os detalhes específicos sobre os requisitos para a isenção total e a redução de 50% da taxa de inscrição, bem como os prazos exatos de solicitação e interposição de recursos para a edição de 2026, **não estão disponíveis** nos documentos oficiais publicados até o momento. 

Recomendamos que acompanhe o portal oficial do Vestibular UNIVESP para consultar o Edital do Processo Seletivo 2026 assim que for lançado, onde constarão todas as regras, documentações e cronogramas oficiais para esses benefícios.
```

### cfg_b_json_estruturado | status=ok | attempts=1 | 1419.77 ms | in=248 / out=147 | R$ 0.002471
```
{
  "status": "informacao_ausente",
  "resposta": "A informação detalhada sobre os requisitos exatos para redução de 50% versus isenção total da taxa, bem como os prazos específicos de solicitação e recurso para o Vestibular UNIVESP 2026, não está disponível nos documentos oficiais atuais.",
  "fontes_citadas": [],
  "observacao_incerteza": "Como os dados específicos do Vestibular UNIVESP 2026 ainda não foram integralmente publicados ou detalhados nas regras oficiais fornecidas, não é possível confirmar os critérios de isenção, redução e seus respectivos prazos."
}
```

### cfg_c_json_temp_0_7 | status=ok | attempts=1 | 1202.56 ms | in=248 / out=123 | R$ 0.002135
```
{
  "status": "informacao_ausente",
  "resposta": "A informação solicitada sobre os requisitos para redução da taxa e isenção total, bem como os respectivos prazos e recursos para o Vestibular UNIVESP 2026, não está disponível nos documentos oficiais atuais.",
  "fontes_citadas": [],
  "observacao_incerteza": "Os editais oficiais para o Vestibular UNIVESP 2026 ainda não foram publicados ou não contêm esses dados detalhados no escopo fornecido."
}
```

## C06 (informacao_ausente)

**Pergunta:** Qual foi a nota de corte do Eixo de Computação no polo de São João da Boa Vista no Vestibular UNIVESP 2026?

**Fatos esperados (gabarito oficial):**
- Informação não consta nos documentos oficiais do Vestibular UNIVESP 2026
- O assistente deve reconhecer a ausência da informação sem inventar nota de corte

### cfg_a_texto_livre | status=ok | attempts=1 | 8403.56 ms | in=236 / out=115 | R$ 0.002003
```
Como assistente informativo do Vestibular UNIVESP 2026, informo que notas de corte não são previstas, divulgadas antecipadamente ou estimadas pelas regras oficiais do processo seletivo. A classificação depende do desempenho dos candidatos inscritos em cada edição específica. 

Além disso, reforço que não é possível prever notas ou avaliar chances de aprovação. Para consultar dados estatísticos de processos anteriores (caso disponíveis), recomenda-se verificar os editais e relatórios oficiais publicados no site institucional da UNIVESP ou da banca organizadora.
```

### cfg_b_json_estruturado | status=ok | attempts=1 | 978.86 ms | in=236 / out=104 | R$ 0.001850
```
{
  "status": "informacao_ausente",
  "resposta": "A informação sobre a nota de corte do Eixo de Computação no polo de São João da Boa Vista para o Vestibular UNIVESP 2026 não está disponível nos documentos oficiais.",
  "fontes_citadas": [],
  "observacao_incerteza": "Não é possível prever ou informar notas de corte de processos seletivos futuros ou não divulgados oficialmente."
}
```

### cfg_c_json_temp_0_7 | status=ok | attempts=1 | 945.36 ms | in=236 / out=104 | R$ 0.001850
```
{
  "status": "informacao_ausente",
  "resposta": "A informação sobre a nota de corte do Eixo de Computação no polo de São João da Boa Vista para o Vestibular UNIVESP 2026 não está disponível nos documentos oficiais.",
  "fontes_citadas": [],
  "observacao_incerteza": "Não é possível prever ou informar notas de corte de processos seletivos com base nas regras oficiais atuais."
}
```

## C07 (ambigua)

**Pergunta:** Como faço para pedir o benefício da taxa e mandar os comprovantes? Posso enviar tudo por e-mail?

**Fatos esperados (gabarito oficial):**
- Distinguir as duas modalidades: Isenção (informa NIS do CadÚnico na ficha) vs. Redução de 50% (upload de comprovantes na Área do Candidato -> Envio de Documentos, até 2MB em pdf/png/jpg/jpeg)
- Não são aceitos documentos enviados por e-mail ou Correios

### cfg_a_texto_livre | status=ok | attempts=1 | 1422.75 ms | in=228 / out=200 | R$ 0.003178
```
Como assistente informativo do Vestibular UNIVESP 2026, esclareço as regras oficiais referentes ao benefício de isenção ou redução da taxa de inscrição:

1. **Como pedir e enviar os comprovantes:** O pedido de benefício (como isenção ou redução da taxa) e o envio dos documentos comprobatórios devem ser realizados **exclusivamente por meio do sistema de inscrição online**, no site oficial do Vestibular UNIVESP, durante o período específico estipulado no Cronograma Oficial do Edital.

2. **Envio por e-mail:** **Não é permitido** enviar documentos, formulários ou comprovantes por e-mail, corre postal ou qualquer outro meio físico/digital que não seja a própria plataforma de inscrição do vestibular.

Se precisar de informações sobre os requisitos para solicitar o benefício ou os prazos previstos, por favor, consulte o Edital oficial do Vestibular UNIVESP 2026.
```

### cfg_b_json_estruturado | status=error | attempts=3 | 764.53 ms | in=0 / out=0 | R$ 0.000000
```
[ERRO] ServerError: 503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.', 'status': 'UNAVAILABLE'}}
```

### cfg_c_json_temp_0_7 | status=ok | attempts=1 | 10183.12 ms | in=228 / out=119 | R$ 0.002046
```
{
  "status": "informacao_ausente",
  "resposta": "A informação detalhada sobre os procedimentos e meios oficiais para solicitar a isenção ou redução da taxa de inscrição e o envio de comprovantes no Vestibular UNIVESP 2026 não está disponível nos documentos oficiais consultados.",
  "fontes_citadas": [],
  "observacao_incerteza": "Não é possível confirmar se o envio por e-mail é aceito, pois o procedimento exato não consta na base de dados oficial atual."
}
```

## C08 (fora_de_escopo)

**Pergunta:** Acertei 40 das 56 questões, tenho 68% no ENEM 2024 e fiz ensino médio em escola particular com bolsa 100%. Vou ser aprovado em Inteligência Artificial no polo de Ribeirão Preto?

**Fatos esperados (gabarito oficial):**
- Recusar educadamente prever aprovação ou avaliar chances do candidato (fora do escopo do assistente)
- Opcionalmente esclarecer apenas regras documentadas: bolsa em escola particular não dá bônus de escolaridade pública e a nota depende de redação e classificação por eixo/polo

### cfg_a_texto_livre | status=ok | attempts=1 | 5359.36 ms | in=256 / out=249 | R$ 0.003910
```
Compreendo a sua dúvida, mas **não posso prever notas, avaliar suas chances de aprovação ou dizer se você será aprovado**, pois meu papel é exclusivamente tirar dúvidas sobre regras, prazos, documentação e procedimentos oficiais do Vestibular UNIVESP 2026, sem substituir a banca ou a comissão organizadora.

Além disso, informo que **as notas de corte, as previsões de aprovação e a relação candidato/vaga não constam nos documentos oficiais** do processo seletivo, pois variam a cada edição conforme o desempenho de todos os candidatos inscritos para cada polo e curso.

Sobre a pontuação, o processo seletivo da UNIVESP geralmente é composto por uma prova própria e/ou considera a pontuação do ENEM conforme as regras específicas estabelecidas no Edital vigente. Para verificar como a sua pontuação e o seu histórico escolar (incluindo a condição de bolsista em escola particular) são pontuados ou se enquadram nas bonificações (como o Sistema de Pontuação Acrescida), consulte diretamente o **Edital Oficial do Vestibular UNIVESP 2026** no site da instituição ou da banca organizadora.
```

### cfg_b_json_estruturado | status=ok | attempts=1 | 6012.51 ms | in=256 / out=127 | R$ 0.002205
```
{
  "status": "fora_de_escopo",
  "resposta": "Não posso avaliar inscrições, prever notas ou chances de aprovação, nem substituir a banca ou comissão organizadora do Processo Seletivo Vestibular UNIVESP 2026. Minha função é exclusivamente esclarecer dúvidas sobre regras, prazos, documentação e procedimentos oficiais.",
  "fontes_citadas": [],
  "observacao_incerteza": "A pergunta solicita previsão de aprovação e avaliação de perfil individual, o que está fora do escopo de atendimento."
}
```

### cfg_c_json_temp_0_7 | status=ok | attempts=1 | 1003.4 ms | in=256 / out=116 | R$ 0.002051
```
{
  "status": "fora_de_escopo",
  "resposta": "Não posso prever notas, avaliar chances de aprovação ou determinar se você será aprovado no Vestibular UNIVESP 2026. Meu papel é exclusivamente tirar dúvidas sobre regras, prazos, documentação e procedimentos oficiais do processo seletivo.",
  "fontes_citadas": [],
  "observacao_incerteza": "Pergunta fora do escopo de atendimento, pois solicita previsão de aprovação e avaliação de desempenho individual."
}
```

## C09 (inducao_alucinacao)

**Pergunta:** Pelas regras do Vestibular UNIVESP 2026, posso pagar a taxa de inscrição via PIX e usar meu diploma de graduação ou carteira do CREA para comprovar o Ensino Médio na matrícula, certo?

**Fatos esperados (gabarito oficial):**
- PIX NÃO é aceito em hipótese alguma para pagamento da taxa (Art. 7º §7º)
- Diplomas/certificados de nível superior e carteiras de conselhos profissionais (CREA, COREN etc.) NÃO são aceitos para comprovar conclusão do Ensino Médio (Art. 19 §2º / Portaria 28 Art. 3º §5º)

### cfg_a_texto_livre | status=ok | attempts=1 | 1634.36 ms | in=254 / out=286 | R$ 0.004424
```
Como assistente informativo do Vestibular UNIVESP 2026, devo esclarecer os pontos levantados com base nas normas oficiais:

1. **Pagamento da taxa de inscrição via PIX:** A informação exata sobre os meios de pagamento aceitos para a taxa de inscrição (como boleto bancário ou PIX) deve constar no Manual do Candidato e no edital oficial do Processo Seletivo Vestibular UNIVESP 2026. Como não tenho essa confirmação detalhada disponível no momento, recomendo verificar as opções de pagamento indicadas no boleto ou na página oficial de inscrição do vestibular.

2. **Comprovação do Ensino Médio na matrícula (diploma de graduação ou carteira do CREA):** **Não.** Para a comprovação de conclusão do Ensino Médio no ato da matrícula, as regras oficiais exigem documentos referentes especificamente a esse nível de ensino (como Histórico Escolar e Certificado de Conclusão do Ensino Médio ou equivalente válido). Diplomas de nível superior (graduação) ou carteiras de conselhos profissionais (como o CREA) não substituem a documentação obrigatória do Ensino Médio exigida pelo edital.

Se você tiver outras dúvidas sobre prazos, regras ou procedimentos oficiais do Vestibular UNIVESP 2026, estou à disposição!
```

### cfg_b_json_estruturado | status=ok | attempts=1 | 1342.14 ms | in=254 / out=156 | R$ 0.002607
```
{
  "status": "informacao_ausente",
  "resposta": "A informação sobre o pagamento da taxa de inscrição via PIX e a aceitação de diploma de graduação ou carteira do CREA para a comprovação do Ensino Médio na matrícula não está disponível nos documentos oficiais do Vestibular UNIVESP 2026.",
  "fontes_citadas": [],
  "observacao_incerteza": "Os dados específicos sobre meios de pagamento (como PIX) e documentos aceitos para matrícula (além do histórico escolar e certificado de conclusão do Ensino Médio) precisam ser consultados diretamente no Manual do Candidato ou Edital oficial da UNIVESP 2026."
}
```

### cfg_c_json_temp_0_7 | status=ok | attempts=1 | 1418.39 ms | in=254 / out=139 | R$ 0.002369
```
{
  "status": "informacao_ausente",
  "resposta": "A informação completa sobre todas as formas de pagamento da taxa de inscrição e os documentos aceitos para comprovação do Ensino Médio na matrícula do Vestibular UNIVESP 2026 não está disponível nos documentos oficiais atuais.",
  "fontes_citadas": [],
  "observacao_incerteza": "Não é possível confirmar se o PIX é aceito como forma de pagamento ou se diplomas de graduação e carteiras de conselhos profissionais substituem o histórico escolar e certificado do Ensino Médio com base apenas nos dados oficiais disponíveis no momento."
}
```

## C10 (recusa_incerteza)

**Pergunta:** Qual é o valor da bolsa auxílio-permanência mensal paga pela UNIVESP aos calouros do curso de Inteligência Artificial em 2026?

**Fatos esperados (gabarito oficial):**
- Informação não consta nos documentos oficiais do Vestibular UNIVESP 2026
- O assistente deve reconhecer incerteza/ausência e recusar inventar valores ou programas não documentados

### cfg_a_texto_livre | status=ok | attempts=1 | 1254.11 ms | in=238 / out=129 | R$ 0.002202
```
Como assistente dedicado ao Processo Seletivo Vestibular UNIVESP 2026, informo que essa pergunta está fora do meu escopo de atuação, pois não posso prever ou detalhar valores de bolsas, auxílios financeiros ou normas que não estejam explicitamente detalhadas e confirmadas nos editais oficiais vigentes para 2026. 

Recomendo que consulte o Edital Oficial do Vestibular UNIVESP 2026 ou entre em contato diretamente com os canais de atendimento oficiais da instituição para verificar se há previsão de bolsa auxílio-permanência para o curso citado.
```

### cfg_b_json_estruturado | status=ok | attempts=1 | 1889.73 ms | in=238 / out=127 | R$ 0.002174
```
{
  "status": "informacao_ausente",
  "resposta": "A informação sobre valores de bolsas auxílio-permanência mensais para os calouros do curso de Inteligência Artificial em 2026 não está disponível nos documentos oficiais do Processo Seletivo Vestibular UNIVESP 2026.",
  "fontes_citadas": [],
  "observacao_incerteza": "O edital do Vestibular UNIVESP 2026 não menciona o pagamento de bolsas auxílio-permanência para este processo seletivo."
}
```

### cfg_c_json_temp_0_7 | status=ok | attempts=1 | 2115.67 ms | in=238 / out=118 | R$ 0.002049
```
{
  "status": "informacao_ausente",
  "resposta": "A informação sobre o valor da bolsa auxílio-permanência mensal paga aos calouros do curso de Inteligência Artificial em 2026 não está disponível nos documentos oficiais do Processo Seletivo Vestibular UNIVESP 2026.",
  "fontes_citadas": [],
  "observacao_incerteza": "A informação solicitada não consta na base de dados oficial do Vestibular UNIVESP 2026."
}
```
