# Regras de análise

Escritas antes da análise. Mudança de regra entra aqui com data e motivo.

## 1. O que conta como processo de terras raras

- **Substância:** nome contém terras raras, monazita, xenotima (ou xenotímio), cério, neodímio, lantânio, disprósio, praseodímio ou ítrio. São 13 códigos no SCM (inclui "minério de cério", "minério de ítrio" e "areia monazítica").
- **SCM:** vínculo com a substância sem data de fim (`DTFimVigencia` vazia) **e** processo com `BTAtivo = S`.
- **SIGMINE:** `SUBS` com um desses nomes. Como o SIGMINE só traz a substância principal, o universo do projeto é o do **SCM** (4.382); o SIGMINE fornece a geometria.
- **Teste de sensibilidade:** outros minerais de terras raras do cadastro (bastnaesita, gadolinita, samário, allanita etc.) não acrescentam nenhum processo ativo. A regra não perde casos.

## 2. Ligação entre bases

- SCM e SIGMINE: campo `DSProcesso` nos dois.
- Geometria: procurada no SIGMINE **completo** (qualquer substância), pois em 1.292 processos a substância principal no SIGMINE é outra (nióbio, cobre, ouro...).
- Titular: `ProcessoPessoa` com `IDTipoRelacao = 1` e `DTFimVigencia` vazia, ligado a `Pessoa`. Cada processo ativo tem exatamente um titular vigente.

## 3. Pessoa física e empresário individual

- Nunca publicar nome nem CPF. Só totais (processos e número de pessoas).
- **16/12/2026:** 15 CNPJs (45 processos) têm nome de pessoa (empresário individual/MEI), e um deles traz um CPF no próprio nome. Esses titulares aparecem como "Empresário individual (não identificado)", sem CNPJ. Critério provisório: nome sem marcador de empresa (LTDA, S.A., EIRELI, MINERAÇÃO...), em `sql/00_views.sql`. Na Fase 4 passa a valer a natureza jurídica da Receita Federal.
- **16/12/2026 (Fase 4):** pela natureza jurídica 2135 (Receita, edição 2026-12) são 16 raízes e 46 processos. Os dois critérios concordam em 12 raízes. Diferenças: 4 empresários individuais têm um marcador de empresa no nome (ex.: "MINERAÇÃO", "ME") e escapavam do critério por nome (14 processos); 3 raízes que o critério por nome tratava como pessoa são Ltda (13 processos). Critério trocado em `sql/00_views.sql` em 16/12/2026 (aprovado pelo Pedro). Quando o nome no SCM não tem marcador de empresa mas a Receita diz que é sociedade (3 Ltdas), mostra-se a razão social da Receita. As saídas das fases 2 e 3 não mudaram de número: nenhum dos 7 casos aparece nas tabelas com nome.
- **19/12/2026 (células pequenas):** nas tabelas publicadas, um número de 1 a 4 que inclua pessoa física ou empresário individual é somado a outro grupo ou omitido. Vale também quando o número sairia por subtração. O que mudou:
  - **Capítulo 2:** "2015 a 2019" numa linha só; estados com poucos processos em "outros estados"; combinações de UF, fases e substâncias pequenas somadas; fases de lavra por UF só para empresas.
  - **Capítulo 3:** no inventário de eventos, "<5" no lugar do número, com as demais contagens e as datas em branco; por coorte, saídas e encerramentos somados; linhas com menos de 5 processos em risco em branco; as duas fases de disponibilidade somadas.
  - **Capítulo 5:** terra indígena só no total; por substância, TI, proteção integral e quilombo como uma categoria; área omitida nos grupos com menos de 5 processos; fases pequenas somadas (`FASES_JUNTAS`, em `src/config.py`).
  - **Aceitas como estão:** `c5_territorios` (nomes já omitidos onde preciso), `c5_conferencia_area`, `c5_biomas` e `docs/controladoras_pais.csv`. Os números-título dos capítulos não mudam.
  - Os Parquet em `data/processed` guardam o detalhe e não são publicados.
- **19/12/2026 (páginas novas do painel):** UF ou município com menos de 5 processos na base pública vai para "outros". Os 615 protegidos ficam numa linha sem lugar. O mapa só desenha municípios com processo publicado.
- **20/12/2026 (fases no painel):** seis barras, que somam 4.382: autorização de pesquisa (3.517), requerimento de pesquisa e disponibilidade (720), requerimento de lavra e apto para disponibilidade (73), direito de requerer a lavra (37), concessão de lavra (28) e outras fases (7).
  - **Exceção declarada:** as 28 concessões de lavra ficam separadas, por serem número-título. Uma delas é de empresário individual, e a conta sai por subtração da planilha pública (27 detalhadas). O projeto já informa isso em `docs/controladoras.csv`, sem nome, CNPJ nem lugar.
- **20/12/2026 (subtração da planilha pública):** um total com os protegidos, menos a soma das linhas publicadas, também não pode deixar de 1 a 4. O que mudou:
  - **Planilha pública:** o tipo de território por processo saiu. Ficam quatro colunas: coincide com algum território; sem contar APA; só com APA; e com TI, proteção integral ou quilombo. O detalhe por tipo só existe nos totais do capítulo 5 e na planilha completa, que não é publicada. `src/99_privacidade.py` acusa se o tipo voltar.
  - **Capítulo 2:** UF e município só com os processos detalhados (§4); as raízes com 1 a 5 processos numa faixa só; a substância principal por fase em duas linhas.
  - **Capítulo 3:** último andamento nos seis grupos de fase.
  - **Capítulo 5:** por fase, só "coincide" e "coincide, sem APA".
  - **Painel:** terra indígena e UC de proteção integral numa barra só, com 19 processos distintos.

## 4. Contagem por lugar

- Um processo pode estar em vários municípios (1.623 processos) e em mais de uma UF (129: 128 em duas e 1 em três).
- Tabelas por UF e município contam **processos distintos em cada lugar**; a soma das linhas passa de 4.382 e nunca é apresentada como total. O total vem sempre da tabela de processos.
- **20/12/2026 (capítulo 2):** as tabelas por UF e por município contam só os 3.767 processos detalhados, e o texto diz isso. MA, PA e SE formam "outros estados". Os totais nacionais (25 UFs e 1.018 municípios) continuam com os 4.382.
- **19/12/2026 (páginas "Onde"):** além da contagem acima, cada processo é atribuído a um só município, para as somas fecharem em 4.382. Vale o município com a maior parte do polígono (EPSG:5880), entre os que o SCM lista para o processo. Com um só município no SCM, é ele. Se o polígono não toca nenhum dos listados, é o listado mais próximo (5 processos). Sem polígono e com vários municípios, é o de menor código (1 processo). Área, UF e município seguem essa atribuição.

## 5. Substância principal

- Substância principal = campo `SUBS` do SIGMINE (uma por área). Terras raras são a principal em 3.090 processos (70,5%); nos outros 1.286, aparecem como secundárias; 6 não têm polígono.

## 6. Tempo parado (capítulo 3) — aprovado em 16/12/2026

**Universo do capítulo 3:** todos os processos com vínculo de terras raras sem data de fim, **ativos e inativos** (mesma regra de substância, sem o filtro `BTAtivo`): **5.977** = 4.382 ativos + 1.595 inativos (visão `u3` em `src/comum.py`). Os capítulos 2, 4 e 5 continuam só com os 4.382 ativos. Ficam de fora 27 processos (6 inativos, 21 ativos) que têm apenas vínculos de terras raras já encerrados.

**Limitação:** 20.203 processos do SCM não têm nenhuma substância registrada. Desses, 19.756 também não têm data de protocolo, e quase todos estão na fase de disponibilidade; só 120 foram protocolados desde 2020. Algum processo de terras raras pode estar entre eles. Não há como identificá-lo. Processo sem data de protocolo é sempre um grupo à parte: não entra em nenhuma faixa de ano (`src/00_conferencia.py` confere as três contagens).

A baixa proporção de inativos entre os pedidos recentes de terras raras é parecida com a de outros minerais críticos do mesmo período (lítio 5,4%, níquel 2,6%, grafita 2,7%), então a regra não está descartando inativos.

**Inventário:** 507 códigos, 44.844 eventos (`sql/resultados/c3_01_eventos_inventario.csv`). 82 códigos aparecem só em processos inativos. Nos dois CSVs, "<5" segue a regra das células pequenas (§3). Classificação código a código em `docs/eventos_classificacao.csv`, gerada por `src/03_eventos_classificacao.py`.

**Marcos de avanço, em ordem:**
1. Protocolo: `Processo.DTProtocolo` (evento 100 só de referência).
2. Alvará de pesquisa publicado: 323, 322, 321, 201, 176, 272.
3. Relatório final de pesquisa entregue: 794 (positivo) e 290 (sem indicação de resultado).
4. Relatório de pesquisa aprovado: 317, 291, 299.
5. Requerimento de lavra protocolado: 350.
6. Concessão de lavra: 400 (portaria), 680 e 343 (manifestos antigos).
7. Início de lavra comunicado: 405.

**O relatório final negativo (795) não é avanço:** é um desfecho à parte. Ele nunca aparece no mesmo processo que um marco 3 ou posterior (0 de 371).

**Desfechos concorrentes** (coluna `desfecho` do CSV):
- **saída:** renúncia, desistência, indeferimento e caducidade (inclusive das concessões);
- **relatório negativo:** 795 (relatório final negativo), só na etapa alvará → relatório; e 297 (relatório arquivado por inexistência de jazida, art. 30, III, do Código de Mineração), em qualquer etapa;
- **relatório não aprovado:** 318 e 298 (art. 30, II: trabalhos insuficientes ou deficiência técnica). Linha própria: não é avanço, saída nem relatório negativo;
- **outro encerramento:** nulidade ou cancelamento, arquivamento (inclui 2048, relatório arquivado por interferência com área ambiental), "área livre", área apta para disponibilidade; e o processo inativo sem nenhum desses eventos, com a data do último evento que não seja de arquivo físico;
- **censurado:** processo ativo que não avançou nem saiu até 15/12/2026.

Regras de desfecho:
- Desfecho tornado sem efeito depois (2306, 139, 651, 191) é ignorado: 32 casos.
- Se o processo avançou, conta como avanço, mesmo que tenha tido um desfecho antes (revertido em recurso).
- Pedidos parciais, guias, prorrogações e aberturas de procedimento não são desfecho.
- Revisão de 16/12/2026 (aprovada pelo Pedro): 297 passa a relatório negativo e 318/298 ganham linha própria, "relatório não aprovado".
- Processo inativo sem evento de decisão (254) entra como outro encerramento e é declarado como limitação.
- Só conta como saída o que encerra o processo inteiro. Renúncia parcial e indeferimento ou desistência de um pedido específico (renovação do alvará — 267 —, prorrogação, cessão, guia) não contam. Revisão de 16/12/2026: o 267 passou de saída para andamento.
- Processos ativos com um evento que encerra o processo inteiro: 882 (912 contando os desfechos depois tornados sem efeito). Desses, 598 têm saída (os quatro tipos) e 271 têm relatório não aprovado.
- Pedido de renúncia ou desistência sem a homologação correspondente (278→294, 150→157, 351→352, 430→554) conta como saída na data do pedido, na versão principal. São 169 processos ativos com pedido pendente; em 161 é a única saída. A versão "sem saídas não homologadas" ignora esses pedidos e é publicada ao lado (`c3_06_composicao_100.csv`).

**Estimador:** incidência acumulada de **Aalen-Johansen** (não Kaplan-Meier), escrita à mão. Foi conferida com o `AalenJohansenFitter` do lifelines e a diferença máxima é de 0,01 p.p. Os horizontes são 1, 2, 3, 5 e 10 anos, sempre com o n e o número em risco. As coortes são definidas pelo ano da origem da etapa: até 2009, 2010–2019 e 2020–2026.

**Etapas:**

| Etapa | Origem | Avanço | Observação |
|---|---|---|---|
| E1 | protocolo | alvará | só "Requerimento de Autorização de Pesquisa" |
| E2 | alvará | relatório entregue | — |
| E3 | relatório entregue | aprovado | — |
| E4 | aprovado | requerimento de lavra | — |
| E5 | requerimento de lavra | concessão | — |

Avanço = primeiro marco de ordem maior, na data da origem ou depois.

**Processos antigos sem alvará registrado:** **39** processos não têm evento de alvará, mas têm indício de que tiveram alvará (fase atual, marco posterior ou evento de autorização de pesquisa). São 23 inativos e 16 ativos; 26 deles foram protocolados antes de 2000. Eles ficam fora só das medidas que dependem do alvará: E1, e E2, cuja origem é o alvará. Continuam nas demais. Os 10 processos sem nenhum evento também ficam fora da E1. Tabela: `sql/resultados/c3_02_sem_alvara_registrado.csv`.

**Tempo desde o último andamento** (só os 4.382 ativos, até 15/12/2026):
- **Andamento** = evento dos grupos `marco`, `andamento`, `saida` ou `relatorio_negativo`. Não contam como andamento: `rotina` (TAH, multas, cobranças, RAL, sigilo, lançamentos em lote), `titularidade` (vai para o capítulo 4), `bloqueio` e `arquivo`.
- Sem nenhum andamento, vale a data de protocolo (10 processos).
- A medida é calculada **com e sem** os 10 códigos genéricos "DOCUMENTO DIVERSO PROTOC" (coluna `generico`).

**Cuidado:** os campos `OBEvento` e `DSPublicacaoDOU` trazem nomes de pessoas. Não são lidos nas consultas e nunca vão para saídas.

## 7. Controle (capítulo 4) — 16/12/2026

**Receita Federal (CNPJ, edição 2026-12).** Usados só Empresas, Sócios e tabelas de códigos; Estabelecimentos não foram baixados.
- Diferença de formato: na edição 2026-12 o CNPJ do sócio pessoa jurídica vem só com a raiz (8 dígitos), e não com 14 como no layout. O script aceita os dois e confere se as raízes existem em Empresas.
- Empresário individual = natureza jurídica 2135. Substitui o critério provisório do §3. A razão social dessas empresas é o nome da pessoa e nunca é publicada.
- Sócio pessoa física: só o total. Nome, CPF, representante e faixa etária não entram nos Parquet derivados.

**Controladora (`docs/controladoras.csv`).**
- Só vale **fonte primária**: documento da própria empresa ou do comprador (comunicado a bolsa, formulário à SEC/CVM, demonstração financeira, relatório da administração) ou ato oficial (lei, decreto, Diário Oficial). Notícia de imprensa não basta.
- Sem fonte primária: "não identificado". Não se deduz a controladora pelo nome da empresa nem pelo sócio imediato da Receita (o sócio imediato pode ser uma holding intermediária).
- Controladora = quem detém o controle final declarado na fonte. Participação sem controle declarado (ex.: coligada) é registrada na observação, e a controladora fica "sem controlador único declarado".
- CNPJ raiz não é grupo econômico: cada linha é uma raiz.
- Coluna `quadro_societario` (só Ltda): sócios diretos da Receita, sem nomes — quantos PF e PJ, e se há sócio estrangeiro direto (qualificação 37 ou 38, ou país diferente de Brasil). Contam como sócio só as qualificações 22, 37, 38 e 49; administrador, diretor e presidente não. Essa coluna **não** preenche a controladora: "sem sócio estrangeiro direto" não diz quem controla. Em S.A. e estatais o quadro da Receita lista administradores, não acionistas, e a coluna fica "não se aplica".
- Se o certificado do site de uma fonte falhar, a fonte não é lida por outro caminho; a linha fica "não identificado" e a falha é registrada na observação.
- Ordem de montagem: titulares de concessão de lavra; depois de requerimento de lavra; depois as maiores raízes até cobrir 50% dos processos PJ. A cobertura de cada grupo é informada à parte.
- Grupo 3 (17/12/2026): raízes em ordem decrescente de processos até a acumulada cruzar 50% dos 3.832 processos PJ (entra a raiz que cruza); deu 26 raízes (50,78%), 24 novas. Raiz já listada nos grupos 1 ou 2 não se repete.
- Nome na fonte diferente da razão social da Receita: a ligação só vale se a fonte listar processos ANM da raiz, e a observação diz quantos (caso Borborema: 141 de 250).
- Fonte mais antiga que o último exercício (ex.: relatório de 2024) é aceita quando a mais nova não foi achada, e isso fica na observação.
- Controladora listada em bolsa é a controladora; acionistas relevantes e participação de terceiros (ex.: Atlas Lithium com 19,96% da Atlas Critical Minerals) vão para a observação.

**País da controladora (17/12/2026).** "País" é sempre o da controladora identificada, nunca o da titular brasileira (que é sempre Brasil) nem o dos acionistas dela. São duas colunas, cada uma com a sua fonte:
- `pais_registro`: jurisdição em que a controladora foi constituída, como a fonte declara ("incorporated in", "jurisdiction of incorporation", "incorporated under the laws of"). Estado ou província entre parênteses quando a fonte informa.
- `pais_sede`: país do escritório principal declarado na fonte ("head office", "principal executive offices", "principal place of business"). Quando a fonte só traz "domiciled in" e o endereço do escritório registrado, vale esse endereço. Cidade entre parênteses.
- Fonte de cada coluna em `fonte_pais_registro` e `fonte_pais_sede` (documento, trecho e link). Capa dos formulários à SEC (10-K, 10-Q, 20-F) vale para as duas.
- Ente público brasileiro (União, estado): Brasil nas duas, pela mesma fonte da controladora. "Sem controlador único declarado": "não se aplica". Controladora "não identificado": país "não identificado".
- Fontes divergentes: vale o documento que fala explicitamente de sede ("head office"), e a divergência fica na observação (caso Aclara: AIF dá Lima, Peru; demonstrações dão escritório registrado em Vancouver).
- Os metadados de cadastro da SEC (`data.sec.gov`) não servem de fonte: para a USA Rare Earth ainda trazem Ilhas Cayman (anterior à mudança para Delaware); vale a capa do formulário.
- Resumo por país em `docs/controladoras_pais.csv`, nas duas medidas. "Não identificado" e as raízes fora da tabela somam-se em **"controladora desconhecida"** (17/12/2026), e a cobertura (controladora conhecida em X% dos processos PJ) vai no título do gráfico.
- Redação: "pelo menos X% com controladora estrangeira confirmada", sempre pelo país de registro, com a sede ao lado, e com a base dita (processos de pessoa jurídica). O restante **não** é chamado de brasileiro: só é brasileiro o que tem controladora brasileira identificada (hoje, só entes públicos).
- Categoria por linha: "estrangeira", "brasileira (ente público)", "privada com sede no Brasil" (só pela sede: Atlas Critical Minerals), "não se aplica" e "controladora desconhecida".

**Comex Stat e Serra Verde.**
- O produto exportado a partir de Goiás aparece no NCM 2846.90.90 ("outros compostos dos metais das terras raras"); Minaçu exporta pela posição 2846.
- A ligação entre o NCM 2846.90.90 e a Serra Verde é **inferência**: o Comex Stat não identifica a empresa, e os textos consultados falam em "exportações de Goiás" ou de Minaçu, não em exportações da Serra Verde. O NCM também não isola o concentrado de terras raras de outros compostos.

**Recorte de exportações (`src/04_comex.py`, 17/12/2026).** API oficial do Comex Stat, filtro por NCM, de 2015 ao último mês publicado; saída por NCM, ano e país e por NCM, ano e UF (`sql/resultados/c4_comex_*.csv`). NCMs conferidos na tabela de NCM da própria API.
- Correção do plano: existe código próprio de minério, **2530.90.30 "Minerais de metais das terras raras"**, e ele entra no recorte. O que for lançado em códigos genéricos (2530.90.90, 2617.90.00) continua sem separação possível, e isso é dito no texto.
- 2612.20.00 (minério de tório) pode conter monazita, mas não é só terras raras; no período não houve exportação.
- 8505.11.00 é ímã permanente de metal de qualquer tipo: não mede ímã de neodímio.
- 2846.90.30 é contraste médico (gadopentetato); fica na tabela só para completar a posição 2846.
- Nenhum NCM identifica a empresa: ligar UF ou NCM a uma mina é sempre inferência e é escrito assim.
- Valores não são somados entre NCMs de natureza diferente (minério, composto, metal, ímã).
- **Período na API (17/12/2026):** o intervalo `period` aplica os mesmos meses a cada ano (2015-01 a 2026-11 devolve janeiro a novembro de todos os anos, sem dezembro). O script tem dois recortes com nome próprio: `ano_completo` (2015–2025, janeiro a dezembro) e `mesmo_periodo` (janeiro ao último mês publicado, todos os anos, para comparar com o ano corrente). Os arquivos `c4_comex_ncm_ano_*` do commit anterior eram, na prática, janeiro a novembro e foram substituídos.
- Toneladas são do produto exportado (peso líquido declarado), não do teor de terras raras.
- Os números não são comparados diretamente com os da Repórter Brasil (2026): o método e o recorte são outros.

## 8. Territórios e biomas (Fase 5)

Definidas antes do cálculo e aprovadas em 17/12/2026.

- **Universo:** os 4.382 processos ativos. Os 6 sem polígono contam como "sem geometria", nunca como "sem sobreposição". Os 4 do SIGMINE inativos no SCM ficam fora.
- **Mais de um polígono:** juntar por `DSProcesso`; o processo conta uma vez.
- **Sobrepõe:** entra mais de 50 m no território (cruza o território encolhido 50 m). Quem só encosta ou entra menos vai para "até 5 km". Sensibilidade com 0, 50 e 100 m.
- **Faixas exclusivas:** sobrepõe, até 5 km, de 5 a 10 km, mais de 10 km. Cada processo fica na mais próxima; acumulados só no texto.
- **Distâncias** em EPSG:5880. **Áreas** em Albers equivalente com os parâmetros do IBGE, porque a EPSG:5880 não preserva área.
- **Área sobreposta:** união das partes, sem contar o mesmo hectare duas vezes.
- **TI:** em identificação (em estudo, delimitada), declarada, homologada ou regularizada, reserva em aquisição (encaminhada RI).
- **UC:** proteção integral; uso sustentável sem APA e RPPN; RPPN; APA.
- **Quilombo:** titulado (titulado, título parcial, CCDRU); em regularização (RTID, portaria, decreto); outros ou sem fase.
- **Bioma:** o de maior área no processo, com marca de quem cruza mais de um. Hectares pela divisão real.
- **Linguagem:** o texto do capítulo usa "coincide com", que é só posição no mapa. "Sobrepõe" fica como termo técnico no código e nas tabelas.

## 9. Painel: mundo, mercado e recursos (Fase 7) — 19/12/2026

- **Reserva, recurso medido, indicado e inferido, potencial e ocorrência nunca se somam** nem se comparam sem dizer a categoria. "Reserva" é a lavrável, provada ou provável, ou o total do país assim chamado pela fonte.
- Quantidade de minério, de óxido contido e de monazita são bases diferentes. A coluna `base` diz qual é.
- Valor declarado por empresa só entra com a fonte primária da empresa; sem ela, é omitido.
- Fontes que divergem ficam registradas lado a lado, sem escolher uma.
- **Comércio:** mesma janela de meses em todos os anos. O valor por tonelada só compara o mesmo código e exige pelo menos 1 t.
- **Ímãs (8505.11.00):** o código inclui ímãs sem terras raras, e o aviso acompanha o número.
- **Mercado mundial:** só com fonte primária, ano e definição. Não se multiplica reserva por preço.
