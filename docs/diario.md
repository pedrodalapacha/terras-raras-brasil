# Diário do projeto

## Sessão 1 — 16/12/2026 — Fase 0 (Preparação) ✅

**Feito**
- Repositório criado com a estrutura combinada; hooks do `claude-config` ativos (bloqueiam `.pbix`, `data/raw`, arquivos > 5 MB, caminho pessoal e e-mail que não seja noreply).
- Ambiente virtual `.venv` com `requirements.txt` (pandas, pyarrow, duckdb, geopandas, lifelines).
- Cópias dos 6 arquivos em `data/raw/` (originais em Downloads intactos) e descompactação.
- `src/00_conferencia.py`: refaz as 15 contagens de referência a partir dos brutos. **Todas batem.**
- `docs/dicionario_dados.md`, `docs/regras.md`, cabeçalho de `docs/controladoras.csv`.

**Achados que mudam as próximas fases**
- A ligação SIGMINE–SCM é pelo campo `DSProcesso` (com ponto). O campo `PROCESSO` do SIGMINE não liga.
- 4.376 dos 4.382 processos têm polígono no SIGMINE completo; **6 sem polígono**.
- 4 processos estão no SIGMINE como terras raras mas inativos no SCM (diferença de datas de corte).
- 66 processos têm mais de um polígono.
- Outros minerais de TR fora da regra não acrescentam nenhum processo.
- UC: DBF com texto truncado (ler em latin1). Biomas sem a parte costeiro-marinha. Quilombos: publicação mais recente em 21/03/2024; uma data em 2201 e 9 datas inválidas.
- Correção (16/12/2026): o primeiro relatório dizia que os quilombos iam só até 2023. Erro de leitura: as datas foram lidas sem formato dd/mm e as de dia > 12 viraram nulas. Conferido por Pedro.

**Onde paramos:** Fase 0 concluída. Próxima: **Fase 1 (Tratamento)** — scripts que geram Parquet do SCM (inclusive `ProcessoEvento` em blocos) e do SIGMINE.

**Tempo gasto:** ~2 h (de 6 h previstas).

## Sessão 2 — 16/12/2026 — Fase 1 (Tratamento) ✅

**Feito**
- `CLAUDE.md` completo: objetivo, modo de trabalho, regra de contagem, regras de análise, linguagem e dados pessoais.
- `src/comum.py` (descompactar e ler SCM) e `src/01_tratamento.py` (brutos → Parquet). `00_conferencia.py` passou a usar o módulo comum.
- Teste do zero: apagadas as pastas extraídas e `data/processed`; `01_tratamento.py` refez tudo em ~3 min, sem ajuste manual. `00_conferencia.py` continua batendo 15/15.

**Resultado**
- 28 tabelas do SCM em Parquet, todas com linhas lidas = linhas do arquivo (manifesto em `data/processed/_manifesto.csv`). `ProcessoEvento`: 9.669.282 eventos, lidos em blocos de 2 milhões; 32.865 são dos processos de terras raras.
- `processos_tr.parquet`: 4.382 processos, com fase, titular (PJ), UFs, nº de municípios e indicador de polígono. Pessoa física sem nome e sem CPF em todos os Parquet (290.336 PF na tabela `Pessoa`).
- `sigmine_tr.parquet`: 4.505 polígonos de 4.380 processos (4.376 do universo + 4 inativos no SCM, sinalizados); 12 geometrias inválidas.
- Bases territoriais em GeoParquet EPSG:4674. UC com `grupo_analise` (Proteção Integral 1.021, Uso Sustentável sem APA 1.593, APA 508). Quilombos com datas lidas em dd/mm/aaaa (10 inválidas viraram nulas).

**Pendências para a Fase 5:** 12 polígonos inválidos no SIGMINE; aviso de anel não fechado ao ler o SIGMINE.
*(Corrigido em 17/12/2026: antes constava "uma das camadas territoriais". O aviso vem do arquivo do SIGMINE: 5 registros, nenhum do projeto, em que só o valor M difere entre o primeiro e o último ponto. O contorno fecha; sem efeito.)*

**Onde paramos:** Fase 1 concluída. Próxima: **Fase 2 (SQL no DuckDB)** — capítulo 2: fases, UF, município, titulares.

**Tempo gasto:** ~1,5 h.

## Sessão 3 — 16/12/2026 — Fase 2 (SQL no DuckDB) ✅

**Feito**
- Commit local da Fase 1 (`13a6a61`).
- `sql/00_views.sql` (visões) + 13 consultas `sql/c2_*.sql`, uma pergunta por arquivo. `src/02_consultas.py` roda tudo e grava `sql/resultados/*.csv` e `docs/resultados_cap2.md`.
- Regras novas em `docs/regras.md`: contagem por lugar (processos distintos), empresário individual oculto, substância principal.

**Resultado (capítulo 2)**
- 4.382 processos, 7,9 milhões de ha requeridos (áreas podem se sobrepor), 25 UFs, 1.018 municípios. 129 processos em mais de uma UF; 1.623 em mais de um município.
- BA 1.179, MG 762 e GO 667 processos, entre os 3.767 publicados um a um (contagem por UF, não somável; refeita em 20/12/2026).
- Fases: 80,3% autorização de pesquisa; 28 concessões (0,6%).
- Terras raras são a substância principal em 70,5% dos processos, mas só em **7 das 28 concessões** — todas da Serra Verde (GO). As outras 19 são áreas de ilmenita, titânio, ferro, ouro etc.; 2 sem polígono.
- 12,6% dos processos são de pessoa física (211 pessoas). 16 empresas com mais de 50 processos somam 34,7%; as 20 maiores, 39,1%.

**Correções feitas durante a fase:** UFs repetidas na agregação; processos em decimal; nomes de empresário individual (um com CPF no nome) passaram a ser ocultados.

**Onde paramos:** Fase 2 concluída. Próxima: **Fase 3 (Tempo parado)** — começar escrevendo as regras de evento (avanço e andamento).

**Tempo gasto:** ~2 h.

## Sessão 3 (cont.) — 16/12/2026 — commit da Fase 2 e Fase 3, parte 1

- Verificação de privacidade antes do commit: `src/99_privacidade.py` compara os arquivos versionados (e o histórico do Git) com os nomes e documentos das 632 pessoas físicas e 17 empresários individuais ligados aos processos. Zero achados. Commit local `6cc7d77`.
- Fase 3, parte 1: inventário dos 425 códigos de evento e proposta de classificação (avanço, andamento, saída, titularidade, rotina, bloqueio) em `docs/eventos_classificacao.csv` e `docs/regras.md` §6.
- Os campos de observação dos eventos contêm nomes de pessoas: ficam fora de todas as consultas.

**Onde paramos:** aguardando aprovação da classificação de eventos. Nenhum tempo calculado ainda.

## Sessão 4 — 16/12/2026 — Fase 3, parte 2 (cálculo do tempo parado)

**Feito**
- Regras aprovadas, com os ajustes do Pedro. Ficam registradas em `docs/regras.md` §6:
  - universo do capítulo 3 com ativos e inativos: 5.977 processos;
  - desfechos concorrentes com Aalen-Johansen;
  - relatório negativo como desfecho à parte;
  - sensibilidade aos códigos genéricos;
  - 39 processos sem alvará registrado fora só da E1 e da E2.
- Revisão dos 82 códigos que só aparecem nos inativos. Correções feitas:
  - renúncia, nulidade e caducidade de concessão escapavam por causa da palavra "cessão";
  - "área livre" e "relatório arquivado" viraram desfecho;
  - torna sem efeito do alvará (art. 43 ADCT) virou desfecho.
- `src/03_tempo_parado.py`: medida A (etapas E1–E5, Aalen-Johansen à mão, conferido com o lifelines) e medida B (último andamento, com e sem genéricos). Saídas em `sql/resultados/c3_02..c3_05` e `docs/resultados_cap3.md`.

**Resultado**
- Alvará em 5 anos: 76,4% (n = 5.689). Relatório entregue em 5 anos após o alvará: 23,0% (n = 4.303). Relatório aprovado: 17,3% (n = 597). Pedido de lavra: 76,1% (n = 124). Concessão: 38,3% (n = 82).
- Último andamento dos ativos: mediana de 0,8 ano com genéricos e 0,9 sem; 22,1% contra 24,8% com 2 anos ou mais. A conclusão não muda.
- Ponto de decisão: os eventos medem o tempo com segurança a partir de 2010, e a coorte até 2009 fica separada com aviso. O capítulo mantém a medida de tempo.

**Onde paramos:** Fase 3 calculada, aguardando o ok. Ainda sem commit.

## Sessão 4 (cont.) — 16/12/2026 — revisão da Fase 3 antes do commit

- Conferi um a um os códigos de saída dos processos ativos. O 267 (indeferimento da renovação do alvará) nega só um pedido e passou a andamento. Com isso, os ativos com saída do processo inteiro são 882 (912 com os desfechos revertidos; antes, 883 e 913).
- Na E2, 25 saídas por indeferimento eram o 267 em processos inativos. Agora elas contam como outro encerramento sem evento: a saída cai de 20,8% para 18,6% e o outro encerramento sobe de 6,9% para 9,1%.
- Versão sem os pedidos de renúncia ou desistência não homologados (169 ativos): a saída na E2 em 5 anos cai de 18,6% para 14,4%. Tabela em `c3_06_composicao_100.csv`.
- Composição de 100% por etapa (avançou + saiu + relatório negativo + outro encerramento + ainda na etapa), aos 3 e 5 anos, em `c3_04` e `c3_06`.
- Os 288 fora da E1 estão explicados em `c3_07_fora_da_e1.csv`: 259 de outro tipo de requerimento, 19 sem alvará registrado e 10 sem eventos.
- Amostra de 10 processos para conferir no site da ANM em `data/processed/amostra_conferencia_cap3.csv`, fora do Git.

**Onde paramos:** aguardando a conferência da amostra pelo Pedro. Ainda sem commit.

## Sessão 4 (cont.) — 16/12/2026 — E3 revista e commit da Fase 3

- "Outro encerramento" na E3 (33,1%) aberto pelo último evento. Mudanças aprovadas pelo Pedro:
  - 297 (relatório arquivado, art. 30, III, CM: inexistência de jazida) passa a relatório negativo, em todas as etapas;
  - 318 e 298 (relatório não aprovado, art. 30, II) ganham linha própria;
  - 2048 (relatório arquivado por interferência ambiental) fica em arquivamento.
- E3 em 5 anos (n = 597): aprovado 17,3%, saiu 13,6%, relatório negativo 4,2%, não aprovado 11,4%, outro 17,5%, ainda na etapa 36,0%. Cada etapa soma 100%. O "ainda na etapa" bate com a curva de sobrevivência calculada à parte, com diferença de até 0,1 p.p. de arredondamento.
- Limitação declarada: 254 processos inativos se encerraram sem evento de decisão (244 da coorte até 2009).
- Commit local da Fase 3, sem envio ao GitHub.

**Pendente:** conferência dos 10 processos da amostra (`data/processed/amostra_conferencia_cap3.csv`) no site da ANM, pelo Pedro.

**Onde paramos:** Fase 3 commitada. Fase 4 (controle) não iniciada; aguardando o ok.

## Sessão 5 — 16/12/2026 — Fase 4 (início): downloads e decisões

- Regra nova no CLAUDE.md: nunca desligar a verificação de certificado (`-k`, `--insecure`, `verify=False` etc.); se falhar, parar e avisar. Uma consulta com `curl -k` tinha sido bloqueada pelo modo automático antes de rodar. Nenhum script do repositório faz isso.
- Aprovado pelo Pedro: baixar só Empresas, Socios e tabelas de códigos da Receita, edição 2026-12. Estabelecimentos ficam de fora; se forem indispensáveis, explicar antes de baixar.
- `src/04_baixar_receita.py`: 26 arquivos (2,11 GB), um por vez, com certificado verificado e tamanho conferido. Manifesto com SHA-256 em `data/raw/receita/2026-12/manifesto.csv`.
- Lista a pesquisar em `controladoras.csv`: 26 maiores raízes (50,8% dos 3.832 processos PJ) + titulares de concessão (28 processos, 18 raízes) e de requerimento de lavra (16 raízes) = 56 raízes, 2.024 processos PJ.
- Comex Stat (API, certificado ok, dados até nov/2026): Goiás exporta só pela NCM 2846.90.90 ("outros compostos"), e Minaçu só pela posição 2846. 2024: 60 t; 2025: 678 t (China); 2026 até nov: 435 t (401 t EUA). Ligação com a Serra Verde é inferência (município + volume citado pela imprensa); a NCM não isola o carbonato misto.

**Onde paramos:** downloads concluídos, nada processado. Próximo passo: ler Empresas e Socios filtrando os 432 CNPJs raiz. Sem commit.

**Continuação (16/12/2026):**
- `src/04_receita_filtrar.py`: 432/432 titulares achados na Receita; cadeia de sócios PJ até 3 níveis (609 raízes em Empresas; 185 de 187 raízes de sócios PJ achadas — as 2 restantes estão acima do 3º nível). Formato diferente do layout: CNPJ do sócio PJ só com 8 dígitos.
- Natureza 2135: 16 raízes / 46 processos (critério por nome dava 15/45; diferenças em regras.md §3). Troca em `sql/00_views.sql` pendente de ok.
- `src/04_controladoras.py` → `docs/controladoras.csv`, grupo 1 (18 titulares de concessão de lavra): 5 com fonte primária (Serra Verde/USA Rare Earth, INB/ENBPar, Codemig/Estado de MG, MTR/Power Minerals, Comipa sem controlador único); 13 "não identificado".
- regras.md §7: critério de fonte primária e NCM 2846.90.90 ↔ Serra Verde como inferência.
- Privacidade e conferência: limpas.

Onde paramos: grupo 1 pronto; faltam requerimento de lavra (16 raízes) e maiores raízes até 50% dos processos PJ. Nada commitado.

**Continuação 2 (16/12/2026):**
- Histórico do Git (4 commits): nenhum nome nem CNPJ dos 16 empresários individuais (natureza 2135). Controle positivo da busca funcionou (Serra Verde achada).
- `sql/00_views.sql`: empresário individual pela natureza 2135; as 3 Ltdas com nome de pessoa no SCM mostram a razão social da Receita. Fases 2 e 3 refeitas: nenhum número mudou. Ordem de empates fixada em 4 consultas (c2_02, c2_04, c2_07, c2_12); por isso c2_04 e c2_07 mudaram só de ordem.
- `src/99_privacidade.py` passa a testar também a natureza 2135 (21 empresários individuais testados).
- `controladoras.csv`: coluna `quadro_societario` (sócios diretos das Ltdas, sem nomes; não preenche a controladora).
- CBMM: sem acionistas no site; o certificado de cbmm.com falhou na verificação ao abrir a página de relatórios → busca interrompida, "não identificado".
- Power Minerals × MTR: compra concluída (comunicados ASX de 27 e 28/04/2026; título ANM 005.444/1946 = processo da MTR); ações empenhadas aos vendedores até as parcelas diferidas.

Onde paramos: grupo 1 revisado; faltam requerimento de lavra e maiores raízes. Nada commitado.

**Conferência da amostra do capítulo 3 (16/12/2026):** o Pedro conferiu os 10 processos da amostra (`data/processed/amostra_conferencia_cap3.csv`, fora do Git) no Cadastro Mineiro da ANM em 16/12/2026. **Os 10 bateram.** A pendência da Fase 3 está encerrada.

## Sessão 6 — 17/12/2026 — Fase 4: grupos 2 e 3 de `controladoras.csv`

- `src/04_controladoras.py` monta os três grupos. Grupo 2: 14 raízes com requerimento de lavra (das 16, 2 já estão no grupo 1). Grupo 3: 24 raízes novas entre as 26 maiores (50,78% dos processos PJ). Total de 56 raízes e 2.024 processos (52,8% dos PJ).
- Raízes com fonte primária: 20 de 56, com 1.132 processos (29,5% dos PJ). "Não identificado" por grupo:
  - grupo 1: 13 de 18 raízes (15% dos processos do grupo);
  - grupo 2: 10 de 14 (43%);
  - grupo 3: 13 de 24 (46%).
- Fontes novas (data_consulta 17/12/2026):
  - Grupo 2:
    - Aclara: Aclara Resources Inc., Canadá.
    - Energy Fuels Brazil: Energy Fuels Inc., Canadá.
    - Magnesita: RHI Magnesita N.V., Países Baixos. A fonte é o relatório de 2024.
    - Vale: "sem controlador único declarado", pelo 20-F 2025.
  - Grupo 3:
    - Borborema: Brazilian Rare Earths. A ligação é feita pela tabela de permissões (141 de 250 processos), porque o nome no relatório é diferente.
    - Alpha Minerals: Rare Earths Americas, EUA.
    - Palmares: Magnum Mining, Austrália.
    - Apollo: Atlas Critical Minerals, Ilhas Marshall; a Atlas Lithium tem 19,96%.
    - EQN: Equinox Resources.
    - Remo: OAR Resources (relatório de 2024).
    - CBPM: Estado da Bahia, pelo estatuto.
    - Axel REE: Axel REE Limited.
    - Scanty: Harvest Minerals (compra concluída em 01/09/2026).
    - Viridis: Viridis Mining and Minerals.
    - Pioneer: Pioneer Minerals.
- "Não identificado" com observação:
  - Mineração da Alegria: pela Receita, a cadeia de sócios chega à Vale, mas a empresa não está no Exhibit 8 do 20-F.
  - Araxá Mineração e Metalurgia: **o certificado de stgeorgemining.com.au falhou**, e a fonte não foi lida por outro caminho.
- Sem fonte primária: Araxá Metals S.A., Flexa S.A., GMN (Quantum Lítio e Mars GMN). As Ltdas com sócios só pessoa física ou holdings brasileiras também ficam sem fonte.
- regras.md §7 tem quatro regras novas:
  - corte do grupo 3;
  - nome diferente na fonte só vale com processos ANM listados;
  - fonte antiga aceita com aviso;
  - controladora listada, com os acionistas relevantes na observação.
- Privacidade: 0 achados. Conferência: todas as contagens batem.

Onde paramos: `controladoras.csv` completo (56 raízes). Próximo passo: texto do capítulo 4 (quem controla), com a cobertura por grupo. Nada commitado.

## Sessão 7 — 17/12/2026 (ajustes antes do texto do capítulo 4)

- País da controladora em duas colunas, `pais_registro` e `pais_sede`, cada uma com a sua fonte. A definição está em regras.md §7. As 21 linhas identificadas foram revistas:
  - Registro e sede diferem em quatro casos:
    - Aclara: Canadá / Peru. As fontes divergem; a divergência está na observação.
    - Energy Fuels: Canadá / EUA.
    - RHI Magnesita: Países Baixos / Áustria.
    - Atlas Critical Minerals: Ilhas Marshall / Brasil.
  - USA Rare Earth: Delaware, pela capa do 10-Q. O cadastro da SEC ainda diz Ilhas Cayman e não foi usado.
- Araxá Mineração e Metalurgia agora tem controladora: St George Mining Limited (Austrália).
  - Fonte: relatório trimestral à ASX de 30/10/2026. A consulta foi feita no site da ASX; o site da empresa não foi usado.
  - 2 dos 3 processos batem. O terceiro difere no número: 831.437 no SCM, 831.436 na ASX.
- Borborema: a observação diz que a ligação se apoia em 141 dos 250 processos.
- Resumo por país em `docs/controladoras_pais.csv`:
  - "não identificado": 23,2% dos processos PJ e 15 das 28 concessões;
  - fora da tabela: 47,2% dos processos PJ.
- Comex Stat: novo `src/04_comex.py` e saídas `sql/resultados/c4_comex_ncm_ano_{pais,uf}.csv`, com dados até 11/2026.
  - Correção do plano: o NCM 2530.90.30 isola minerais de terras raras.
- Privacidade: 0 achados. Conferência: todas as contagens batem.

Onde paramos: aguardando o ok do Pedro para escrever o texto do capítulo 4. Nada commitado.

## Sessão 8 — 17/12/2026 (texto do capítulo 4)

- Commit local `9bfb169` (Receita, controladoras, Comex). Não foi enviado ao GitHub.
- Resumo por país: "não identificado" e "fora da tabela" agora formam uma só categoria, "controladora desconhecida" (70,4% dos processos PJ). A cobertura vai no título do gráfico: a controladora é conhecida em 29,6% dos processos.
- Conferido: pelo menos 27,7% dos processos PJ (1.063 de 3.832) têm controladora estrangeira confirmada pelo país de registro; pelo país de sede são 25,9%. O restante não é chamado de brasileiro.
- Comex Stat: a API aplica o mesmo intervalo de meses a todos os anos. Os arquivos do commit `9bfb169` chamados de "ano" eram, na verdade, de janeiro a novembro. Foram substituídos por dois cortes, `ano_completo` (2015–2025) e `mesmo_periodo` (jan–nov, 2015–2026). A remoção dos arquivos antigos está preparada, mas ainda não commitada.
- Texto do capítulo em `docs/resultados_cap4.md`:
  - compara janeiro a novembro de cada ano;
  - informa que as toneladas são do produto, não do teor;
  - trata a ligação entre UF e mina como inferência;
  - não compara com a Repórter Brasil.
- Privacidade: 0 achados (70 arquivos). Conferência: todas as contagens batem.

- Revisão do Pedro aplicada:
  - Austrália: 10 controladoras (659 processos), confirmado. O texto dizia "listadas na bolsa australiana", mas a Harvest Minerals é listada no AIM de Londres; corrigido.
  - Austrália: só 1 dos 659 processos é concessão de lavra.
  - Resumo: "o código 2846.90.90 passou a registrar exportação em 2024".
  - Seção 5: explicada a diferença entre janeiro a novembro e o ano completo de 2025 (0,35 t).
  - Seção 5: o destino EUA se apoia em 399 t de um único mês (novembro).

Onde paramos: capítulo 4 aprovado e commitado localmente, sem envio ao GitHub. Próximo passo: capítulo 5 (territórios e biomas).

## Sessão 9 — 17/12/2026 (Fase 5: territórios e biomas)

- Novos `src/05_territorios.py` (cálculo, ~1 min) e `src/05_mapas.py` (10 mapas + caso Serra Verde). Regras em `docs/regras.md` §8, resultados em `docs/resultados_cap5.md`.
- Resultado: 382 processos (8,7%) sobrepõem algum território; 172 sem APA; 72 em TI, proteção integral ou quilombo. Nenhuma das 26 concessões com polígono sobrepõe.
- Serra Verde x TI Avá-Canoeiro: 25,05 km da concessão mais próxima (860.262/2011).
- Conferência: 8 casos de resultado conhecido, segundo caminho de cálculo com os mesmos totais, área contra o `AREA_HA`, distância contra o elipsoide.
- Limitação das TIs: vale para "em estudo" (8 polígonos). As delimitadas têm 46 polígonos na base, então a frase "quase não têm polígono" não foi aplicada a elas.
- Achado: 260 das 1.239 RPPNs têm contorno circular (área aproximada).
- **Privacidade corrigida:** `sigmine_tr.parquet` (só local, fora do Git) guardava a coluna `NOME`, com nomes de pessoas físicas. A coluna foi removida do arquivo e de `01_tratamento.py`; nenhum script a usava.

Onde paramos: aguardando o ok do Pedro para a Fase 5 e a conferência dos mapas. Nada commitado.

## Sessão 10 — 18/12/2026 (revisão da Fase 5)

- **Pipeline refeito do zero** a partir dos brutos. Não foi rodado o `04_baixar_receita.py` (só baixa de novo os arquivos da Receita, que já estão em `data/raw`). As tabelas e os Parquet do capítulo 5 saíram idênticos.
- **Ordem de execução:** o `02_consultas.py` falhou na primeira tentativa, porque lê `receita_empresas.parquet`, que o `01` apaga e o `04_receita_filtrar.py` refaz. Ordem certa: 01, 04_receita_filtrar, 02, 03_eventos_classificacao, 03_tempo_parado, 04_comex, 04_controladoras, 05_territorios, 05_mapas, 99, 00.
- **Dois empates sem critério fixo, corrigidos:**
  - inventário de eventos (`c3_01` e `eventos_classificacao.csv`): mudava a ordem das linhas; agora desempata pelo código. Mesmas 508 linhas.
  - `tipo_saida` no `03_tempo_parado.py`: com dois desfechos no mesmo dia, o tipo variava entre rodadas (processo 800.029/1986). Agora desempata pelo código. Nenhum número do capítulo 3 publicado mudou.
- **Texto do capítulo 5:** "coincide com" em tudo, sem frases sobre legalidade; explicada a queda de 17 para 4 em terra indígena; listas por nome do território.
- São 4 processos em 3 terras indígenas, e 16 processos em 9 UCs de proteção integral.

- **Contagem única conferida:** o processo 880.077/2025 coincide com uma terra indígena ainda não homologada e com o Parque Estadual Serra do Aracá e conta uma vez em "qualquer território". Tirando um dos dois pares, o total continua 382; tirando os dois, cai para 381.
- **PENDENTE, depende do Pedro:** conferência visual dos mapas 4 (832.384/2024, Parque Estadual Serra do Brigadeiro) e 5 (880.077/2025, Parque Estadual Serra do Aracá), em `docs/conferencia_cap5/`. São os dois casos perto do limite de 50 m.

- **Texto do capítulo 5 aprovado pelo Pedro, com ajustes aplicados:** "cerca de 9%" no título do gráfico; "73 coincidências em 72 processos distintos"; as três fases antes agrupadas agora têm linha própria (requerimento de licenciamento 3, sendo 2 com polígono; lavra garimpeira 2; requerimento de lavra garimpeira 2); ressalva de que a soma das áreas por bioma pode superar a área real; proporção 14% contra 2%, sem causa; seção 5 renomeada para "Teste de distância", que só valida a geometria.

Onde paramos: capítulo 5 aprovado e commitado localmente, sem envio ao GitHub. Continua pendente a conferência visual dos mapas 4 e 5 pelo Pedro. Próximo passo: capítulo 6 (limites e próximos passos), quando o Pedro pedir.

## Sessão 11 — 18/12/2026 (alvarás vencidos e plano do capítulo 1)

- **Alvará vencido em 15/12/2026** (`src/03_alvara_vencido.py`, tabelas `c3_08` a `c3_10`). Nenhuma regra mudou. Dos 3.517 processos em autorização de pesquisa, 664 têm alvará vencido; **69 (2,0%) não têm relatório final, prorrogação pendente nem saída**. Mediana de 1,4 ano desde o vencimento.
- O vencimento vem de `ProcessoTitulo.DTVencimento`, que já inclui as prorrogações e a extensão da pandemia (evento 2481).
- Segundo cálculo, por SQL, deu 66. Os 3 de diferença estão explicados: dois alvarás de cessão parcial (evento 176, sem prazo no nome) e um indeferimento anterior ao alvará, depois revertido. O 69 fica.
- Entre os 69: 8 com baixa liberada para edital (2116), 3 com auto de infração por relatório não entregue (638), 3 com opção por lavra garimpeira (688, 2 já autorizadas) e 1 por licenciamento (198). Pelas regras atuais, nenhum desses eventos é saída.
- O texto oficial da Resolução ANM 76/2021 não foi aberto; a regra foi lida em fonte secundária.
- **Capítulo 1:** só o plano, entregue no chat. Conflitos achados: produção de 2025 (ANM 40 t; USGS cerca de 2.000 t, por fonte secundária) e reserva (21 Mt na edição antiga do USGS; 11,5 Mt na ANM). USGS e IEA recusam leitura automática: o Pedro precisa abrir.
- Lei 15.506/2026, art. 35: pesquisa em mineral crítico ou estratégico limitada a 10 anos. A lei não cita "terras raras"; a lista será definida pelo CIMCE.
- `00_conferencia.py` e `99_privacidade.py` rodados: tudo bate, 0 achados.

Onde paramos: aguardando o ok do Pedro para a contagem e para o plano do capítulo 1. Nada commitado.

**Revisão do Pedro (18/12/2026):** contagem aprovada, com a faixa de 69 a 80 no texto.
- Cada critério mais rígido, sozinho, dá 80; **os dois juntos dão 91 (2,6%)**. Os grupos não se repetem (69 + 11 + 11).
- Ibram confirmado no documento (1T26, 15/04/2026, p. 14 e 15): terras raras US$ 2.394 mi em 2026–2030, 3,1% do total.
- IEA: a edição mais recente é o Global Critical Minerals Outlook 2026, com dado de 2025. Só o refino (85%) apareceu, em fonte secundária. Depende do Pedro abrir.
- Produção de 2025: ANM e USGS lado a lado, com definição e unidade, depois que o Pedro abrir o USGS. Reserva: 11,5 Mt (ANM), com a nota dos 21 Mt.

Onde paramos: aguardando o ok para escrever o capítulo 1 e o parágrafo dos alvarás. Nada commitado.

**Textos (18/12/2026):** parágrafo e tabela dos quatro cenários (69 a 91) no capítulo 3; tabelas novas renumeradas para `c3_08` a `c3_10`, porque já existia uma `c3_07`. Rascunho do capítulo 1 em `docs/resultados_cap1.md`, com dois marcadores abertos: reserva no USGS 2026 e os números da IEA. Números do USGS lidos pelo Pedro. Nada commitado.

**Revisão do capítulo 1 pelo Pedro (18/12/2026):**
- **ANM, produção de 2025:** `terras-raras-versao-final.pdf` e `terras-raras-.pdf` são hoje o mesmo arquivo (mesmo SHA-256, gerado em 16/11/2026), com 40 t. A página do sumário em português aponta para o `versao-final`; o volume completo e o inglês também trazem 40 t. As 325,8 t (0,08%) foram vistas em uma cópia guardada do mesmo endereço, sem data de captura (registro corrigido: não foi leitura do Pedro). A ordem 325,8 t antes e 40 t depois é provável, não confirmada. A ANM noticiou 326 t em 14/10/2026.
- O `versao-final` dava 404 por cópia antiga no cache do site; baixou com outro cabeçalho `Accept`. A base aberta da ANM (`app.anm.gov.br`) recusou a conexão.
- **NCM 2846.90.90:** composto, não minério; genérico, não diz se houve separação. Compatível com o carbonato misto da Serra Verde (ligação por inferência).
- **Lei 15.506:** DOU de 16/09/2026, edição extra; texto lido em 18/12/2026 na cópia do MME.
- **Reserva da ANM:** frase literal encontrada e citada.
- Marcadores abertos: reserva no USGS 2026 e dado de 2025 da IEA.

Onde paramos: capítulo 1 revisado, aguardando o ok do Pedro. Nada commitado.

**Fechamento do capítulo 1 (18/12/2026):**
- **Reserva:** USGS 2025, 21 Mt; USGS 2026, 11 Mt (revisão do USGS); ANM 2026, 11,5 Mt. O 11,5 vem do RAL; o que combina USGS e ANM é o ranking mundial, não a cifra do Brasil.
- **IEA:** refino em geral, cerca de 91% em 2023 e 85% em 2025 (leitura de gráfico), separado dos números de 2024, que são só de terras raras de ímãs.
- **ANM:** linhas da tabela renomeadas; ordem das versões como provável; explicação da Brasil Mineral como leitura de terceiros.
- **NCM:** "não há conflito provado".
- Marcadores removidos. USGS e IEA vieram da revisão do Pedro; o projeto não abriu essas páginas. Pendências em "Para você conferir", no fim do capítulo.
- `00_conferencia.py` e `99_privacidade.py` rodados de novo; resultado no resumo da entrega.

Onde paramos: capítulo 1 completo, aguardando o ok do Pedro. Nada commitado. Continua pendente a conferência visual dos mapas 4 e 5 do capítulo 5.

**Capítulo 1 aprovado pelo Pedro (18/12/2026), com 3 correções aplicadas:**
- Resumo: "foi publicada" no lugar de "entrou em vigor". A data de vigência da Lei 15.506 não foi conferida.
- Limites: tabelas do USGS 2026 e gráfico da IEA 2026 conferidos pelo Pedro, por captura de tela, em 18/12/2026; números da IEA de 2024 vêm do texto da página do relatório de terras raras. Aviso de rascunho e seção "Para você conferir" removidos.
- Ressalva das 325,8 t mantida.
- `00_conferencia.py`: todas as contagens batem. `99_privacidade.py`: 97 arquivos, 0 achados.

Onde paramos: capítulo 1 e parágrafo dos alvarás (capítulo 3) aprovados e no commit local, sem envio ao GitHub. Pendentes: conferência visual dos mapas 4 e 5; a edição de 2025 do USGS (21 Mt, fonte 15) não está na lista do que foi conferido por captura. Próximo passo: plano do capítulo 6, aguardando o ok do Pedro.

## Sessão 12 — 19/12/2026 (correção do 19.876 e capítulo 6)

- **Erro corrigido: 19.876.** Os capítulos e as regras diziam que 19.876 processos sem substância tinham sido protocolados desde 2020. O certo é **120**. Os outros **19.756** não têm data de protocolo, e 19.684 deles estão em disponibilidade. Em todos os anos são **20.203** sem substância.
  - **Causa:** a consulta avulsa da Fase 3 cortava o ano com `CASE … ELSE '2020+'`, e a data vazia caía no ELSE.
  - **Como apareceu:** na conferência dos números para o capítulo 6. O erro estava em commits locais, ainda não enviados ao GitHub.
  - **Correção:** `docs/resultados_cap3.md` e `docs/regras.md`. O "44% inativos" saiu das regras, porque foi calculado sobre o grupo errado.
  - **Prevenção:** `00_conferencia.py` agora confere 120, 19.756 e 20.203.
- **Erro corrigido: 243 → 244** processos da coorte até 2009, entre os 254 encerrados sem evento de decisão (`docs/resultados_cap3.md` e este diário).
- **Busca do mesmo padrão:** `sql/c2_03_ano_protocolo.sql`, `src/00_conferencia.py` e `src/03_tempo_parado.py` (coorte e faixas) também cortam por ano. Nenhum número publicado foi afetado, porque nenhuma das bases que eles usam tem data vazia (4.382 processos ativos, 5.977 do histórico e 10.795 etapas).
- **Mapas 4 e 5 do capítulo 5: conferidos só pela forma.** Foram comparados com o mapa da ANM em 18/12/2026, e a forma dos processos 832.384/2024 e 880.077/2025 bate. Não foram vistos a divisa com o parque (camada de UC desligada) nem o ponto da concessão da Serra Verde. Substitui o "pendente" das sessões 10 e 11.
- **Capítulo 1:** limite novo, os 21 Mt do USGS 2025 foram vistos só em trecho de busca.
- **Capítulo 6** escrito em `docs/resultados_cap6.md`, sem cálculo novo.
- `00_conferencia.py`: as 18 contagens batem. `99_privacidade.py`: 98 arquivos, 0 achados.


**Capítulo 6 aprovado pelo Pedro (19/12/2026), com 3 ajustes:**
- "Uso de IA": lista os erros corrigidos ao longo do projeto; o autor "definiu as perguntas, aprovou as regras e cada etapa".
- Origem conferida de três números: Austrália com 659 processos (capítulo 4, seção 2, e `controladoras_pais.csv`), terra rara principal em 3.090 (capítulo 2, última consulta de substância, e capítulo 5, seção 2) e 56 raízes (capítulo 4, seção 1). As 56 linhas de `controladoras.csv` têm 55 CNPJs visíveis, porque o do empresário individual é oculto.
- "Como refazer": os 13 scripts existem, e a ordem respeita entradas e saídas (conferido pela leitura dos scripts, sem rodar tudo de novo).

Onde paramos: capítulo 6 e correções no commit local, sem envio ao GitHub. Próximo passo: plano da Fase 6 (conferência em Excel), aguardando o ok do Pedro.

## Privacidade: histórico reescrito (19/12/2026)

Duas rodadas com `git filter-repo`, antes de qualquer envio ao GitHub. Datas, autor e mensagens dos commits não mudaram, e nenhuma contagem mudou.

- **Rodada 1:** 4 números de processo de pessoa física no capítulo 5 viraram "processo de pessoa física, número omitido". O `05_territorios.py` passou a omitir esses números no CSV.
- **Rodada 2:** saiu o que ainda permitia identificar processos de pessoa física:
  - no texto do capítulo 5, o nome da terra indígena, as áreas e a faixa de metros do teste de distância;
  - nas tabelas do capítulo 5 e em `c5_territorios.csv`, o nome de 20 territórios em que menos de 5 processos coincidem e ao menos um é de pessoa física;
  - em `c5_conferencia_area.csv`, as áreas de 2 linhas;
  - no capítulo 2, a UF de requerimento de lavra de pessoa física.
- Os scripts que geram esses arquivos (`05_territorios.py` e `c2_11_titulares_lavra.sql`) já aplicam a mesma regra.

| Commit | Hash original | Depois da rodada 1 | Depois da rodada 2 |
|---|---|---|---|
| Fase 0 | `2a51b80` | não mudou | não mudou |
| Fase 1 | `13a6a61` | não mudou | não mudou |
| Fase 2 | `036721a` | não mudou | `6cc7d77` |
| Fase 3 | `4e62aed` | não mudou | `667c9a8` |
| Fase 4: Receita, controladoras e Comex | `f60ae95` | não mudou | `9bfb169` |
| Fase 4: texto do capítulo 4 | `0320de6` | não mudou | `4ca35d4` |
| Fase 5 | `cb445ca` | `4f0339b` | `f48ab3b` |
| Capítulo 1 | `5cdef77` | `c5a4557` | `4090f22` |
| Capítulo 6 | `5d8f310` | `2fe373a` | `3fc87d2` |
| Número omitido no CSV | não existia | `3def2cf` | `60e5b4f` |

- **O que sobra:** o SCM é público, e quem refizer a base chega aos mesmos processos. Algumas tabelas somadas têm células com 1 processo. A UF omitida no capítulo 2 ainda sai por subtração de `c2_07_fases_avancadas_uf.csv`. Os backups de antes de cada rodada, fora do repositório, guardam o conteúdo antigo.

## Sessão 13 — 19/12/2026 (Fase 6: conferência em Excel)

- `src/06_excel.py` gera a planilha completa (`data/excel/`) e a pública (`data/release/`, para o Release). As duas ficam fora do Git. Resultado em `docs/conferencia_excel.md`.
- **Recálculo:** não há LibreOffice na máquina. O recálculo foi feito no próprio Excel, aberto de forma oculta pelo script. Completa: **27 de 27 números e 31 de 31 linhas das tabelas batem**. Pública: **10 de 10 números e 14 de 14 linhas batem, e 17 números ficam só na versão completa**. Sem erro de fórmula nas duas.
- **Teste de que a conferência acusa erro:** com uma marcação de território trocada numa cópia, 3 números deixaram de bater (24 de 27).
- **Alcance:** a base vem dos arquivos já tratados, e os territórios vêm do cálculo geométrico. O Excel confere a contagem, não o tratamento nem a geometria.
- **Privacidade, versão pública:** 615 processos deixaram de aparecer um a um: 550 de pessoa física, 46 de empresário individual e 19 de três sociedades limitadas cuja razão social é o nome de uma pessoa. Viraram 7 linhas somadas (fase, faixa de ano, coincide com algum território). A menor tem **6 processos**; o mínimo exigido é 5.
- **Fases também somadas:** juntar só as faixas de ano não bastou, porque três fases têm de 1 a 4 processos desses titulares no total, e Disponibilidade tem 1. Ficaram três grupos de fases.
- `99_privacidade.py` passou a varrer a planilha pública: células, fórmulas, textos internos, autor, caminho local, processos que não podem aparecer e tamanho das linhas somadas. A lista de nomes é montada na hora, a partir dos arquivos brutos (`src/comum.py`); nenhum nome está escrito no código.
- **Histórico do Git:** varridos os arquivos e todos os commits. Nenhum nome, CPF ou CNPJ de empresário individual. Havia 4 números de processo de pessoa física, sem nome, no texto e num CSV do capítulo 5: removidos, inclusive do histórico (seção acima). O `99_privacidade.py` passou a procurar esses números nos arquivos do Git, e a varredura contra o SCM inteiro não achou outros.
- **Risco que sobra:** o SCM é público. Somar as linhas tira o detalhe da planilha, mas quem refizer a base a partir da fonte chega aos mesmos processos. Subtrair as linhas visíveis dos totais publicados também revela contagens pequenas (por exemplo, 1 concessão).

- **Planilha pública aberta e salva no Excel pelo Pedro.** Ao salvar, o Excel gravou de novo o nome do autor (último a modificar), o caminho da pasta e uma configuração de impressora. `06_excel.py --so-conferir` removeu os três: as 95.235 células ficaram iguais, com fórmulas e valores, e a planilha limpa abre no Excel.
- **Conferência depois da limpeza:** pública 10 de 10 números e 14 de 14 linhas; completa 27 de 27 e 31 de 31; nenhuma célula com erro de fórmula.
- `99_privacidade.py` agora acusa também qualquer caminho de disco, o nome do autor e dados de impressora em qualquer parte da planilha. Testado antes da limpeza: 5 achados. Depois: 0.
- **Regra:** toda vez que a planilha pública for salva no Excel, rodar `06_excel.py --so-conferir` e `99_privacidade.py` antes de publicar.

**Fase 6 concluída em 19/12/2026**, em commit local, sem envio ao GitHub. As planilhas ficam em `data/`, fora do Git.

Onde paramos: plano da Fase 7 (Power BI) proposto, aguardando o ok do Pedro. Regra já definida: o Power BI só usa a base pública, porque o `.pbix` guarda os dados dentro dele e será publicado como Release.

## Sessão 14 — 19/12/2026 (Fase 7, etapa 1: modelo do Power BI)

- **Empresário individual tratado como pessoa física:** a UF do único processo de lavra desse grupo saiu do capítulo 2 e de `c2_11_titulares_lavra.csv`. É uma concessão, não um requerimento. Com a A2, também deixou de sair por subtração de `c2_07_fases_avancadas_uf.csv`.
- **Células pequenas, capítulos 2 a 6:** lista e propostas entregues ao Pedro. O Pedro aprovou a proposta A2 (abaixo).
- **Capítulo 5 e diário:** "terra indígena em identificação" virou "ainda não homologada" onde o texto falava daquela terra.
- `src/07_powerbi.py` monta `data/powerbi/` com a planilha pública e 7 CSVs de totais. A lista, com a justificativa, está em `src/config.py`. `99_privacidade.py` verifica a pasta e acusou os erros plantados no teste: arquivo fora da lista, arquivo alterado e processo de pessoa física.
- **Modelo:** `powerbi/terras_raras.pbip`, com 20 tabelas, 14 relações e 41 medidas. Uma cópia foi aberta no Power BI Desktop, atualizada e consultada; os números bateram. Documento: `docs/powerbi_modelo.md`.

### Células pequenas (A2), aprovada e aplicada em 19/12/2026

- **Regra:** `docs/regras.md` §3. Aplicada nos scripts, nos 14 CSVs que mudaram, em `docs/eventos_classificacao.csv` e nos textos dos capítulos 2, 3 e 5.
- **`c2_04`:** os estados com poucos processos viraram "outros estados" (hoje, MA, PA e SE). As colunas de detalhe também saíram.
- **Números-título mantidos:** 4.382, 382, 210, 172, 72 e nenhuma concessão com polígono em território protegido.
- **Ajustes de texto que vieram junto:** no capítulo 3, o alvará da coorte 2020–2026 passou a ser medido em 3 anos (86,3%), porque em 5 anos restam poucos processos em risco. No capítulo 5, a comparação por fase passou a 100 de 717 contra 66 de 3.517; a área de terra indígena e a da categoria combinada saíram.
- **Conferência:** os Parquet dos capítulos 3 e 5 ficaram idênticos aos de antes.
- **Decisão: não reescrever o histórico do Git.** Os commits locais anteriores ainda têm as tabelas detalhadas.
- **Pendência antes do primeiro push:** varredura final de privacidade nos arquivos **e no histórico**, e então decidir como publicar (por exemplo, um repositório novo com um só commit).

Onde paramos: Fase 7, etapa 1, e A2 em commit local, sem envio ao GitHub. Próximo passo: desenho de layout; o Pedro monta as páginas.

## Sessão 15 — 19/12/2026 (Fase 7, extensão: dados das páginas novas)

- **Dados:** `c7_01` a `c7_06` em `sql/resultados/` e dois mapas em `powerbi/mapas/`. Texto em `docs/resultados_cap7.md`. O `.pbip` não mudou; a sugestão (5 tabelas e 2 relações) está em `docs/powerbi_modelo.md`.
- **Diferença em relação ao pedido:** o mapa tem 861 municípios, e não 1.018. Nos outros 157 só há processos protegidos, e o desenho revelaria onde estão.
- **Percentuais da ANM por estado (BA 46,3%, GO 36,9%, MG 8,8%):** são de investimento em pesquisa, não de reserva (p. 10).
- **Link da ANM:** o endereço `terras-raras-versao-final.pdf` saiu do ar. O mesmo arquivo, idêntico, está em `terras-raras-.pdf`; o link foi trocado no capítulo 1.
- **Sem resultado:** tamanho do mercado mundial (o site da IEA recusou a leitura automática) e síntese do SGB só de Goiás (não achada no RIGEO).
- **Verificações:** `00_conferencia.py` bate e `99_privacidade.py` tem 0 achados.

Onde paramos: dados das três páginas em commit local, sem envio ao GitHub. Próximo passo: conferência do Pedro e desenho de layout.

## Sessão 16 — 19 e 20/12/2026 (Fase 7: modelo das 10 páginas)

- **Territórios:** os 234 que tocam APA são 210 só com APA e 24 com outro tipo: 10 com UC de proteção integral, 8 com quilombo, 6 com UC de uso sustentável ou RPPN e nenhum com terra indígena. As barras somam 408 porque 26 processos tocam dois tipos.
- **Modelo:** 5 tabelas, 2 relações e 19 medidas novas. Agora são 25 tabelas, 16 relações e 60 medidas. Testado em uma cópia no Power BI Desktop: todos os valores pedidos batem e os antigos não mudaram. Os mapas não foram testados, porque dependem do visual montado.
- **Conferência das páginas:** `docs/painel_conferencia.md`. Divergência na área da página Onde: 7.911.862 ha é o total, e não a parte publicada (6.662.476 ha). O erro estava no texto do `resultados_cap7.md`, seção 3, corrigido em 20/12/2026 com o ok do Pedro.
- **Fontes da nota do Mercado:** `docs/fontes_contexto_mercado.md`. A suspensão dos controles de outubro de 2025 foi prorrogada até 10/01/2027; os de abril não estão entre os suspensos.
- **Totais que faltavam:** tabela Totais de território e cobertura (`c7_07_totais_painel.csv`), com 12 números já publicados e 9 medidas. O modelo vai a 26 tabelas, 16 relações e 69 medidas, testado em uma cópia no Desktop.
- **Página Tempo:** mais quatro linhas nessa tabela, com as situações dos 664 alvarás vencidos que não se repetem (301, 208, 86 e 69), e uma medida. São 70 medidas.
- **Página Controle:** mais oito linhas, com os 3.832 processos de empresas por país de registro da controladora, e uma medida. São 71 medidas.
- **Página Fases:** mais seis linhas, com as fases em seis barras que somam 4.382 (3.517, 720, 73, 37, 28 e 7), e uma medida. São 72 medidas. As sete fases do desenho expunham células pequenas de pessoa física por subtração da planilha pública. As 28 concessões ficam separadas, como exceção declarada em `docs/regras.md` §3.
- **Fases pequenas na planilha pública, no modelo e no capítulo 2 (aprovado pelo Pedro):** as mesmas seis fases do painel.
- **Teste de subtração nas dez páginas:** feito. O Pedro decidiu o que fazer com os totais de Territórios e de lugar:
  - na planilha pública, quatro colunas agregadas no lugar das colunas por tipo de território;
  - no capítulo 2, UF e município só com os processos detalhados;
  - as 25 UFs continuam como total nacional, e "outros estados" passa a MA, PA e SE.
- **Seis barras de Territórios:** 382, 234, 85, 53, 19 e 16, com uma medida por barra. O 19 é o número de processos distintos que coincidem com terra indígena ou UC de proteção integral.
- **Saíram também, pelo mesmo teste:** as raízes com 2 a 5 processos se juntaram às de 1 processo, a substância principal por fase ficou em duas linhas e a tabela por fase do capítulo 5 perdeu a coluna por tipo.
- **Modelo:** a tabela Território saiu. São 25 tabelas, 15 relações e 77 medidas, testadas em uma cópia no Desktop.
- **Capítulo 3, corrigido:** a ordem entre as fases muda em um ponto sem os códigos genéricos. A concessão passa à frente da autorização de pesquisa.

- **Páginas do painel (20/12/2026):** as dez páginas estão no `.pbip`, com fundos, tema, botões, nove gráficos de barras e o mapa por UF. Testadas em uma cópia no Desktop: as barras mostram os valores da receita de montagem.
  - **Máximo do eixo fixo:** o eixo de valores de cada gráfico de barras tem máximo fixo, para o rótulo da maior barra caber. Se os dados mudarem, rever esse máximo.
  - **Municípios e países:** os oito de cada gráfico são lista fixa, e não Top 8. Tapira e Linhares empatam em 40 na oitava posição; ficou Tapira, que tem mais processos tocando o município (46 contra 44).
  - **Botões (Ctrl + clique no Desktop):** testados em uma cópia as dez abas, os dez rodapés e as sete perguntas; todos levam à página certa. Antes de atualizar os dados, a faixa "Algumas das tabelas estão incompletas" cobre as abas do topo e recebe o clique. Os links do GitHub e do LinkedIn não foram clicados.

Pendente com o Pedro: abrir `powerbi/terras_raras.pbip`, clicar em Atualizar e revisar as páginas.

## Sessão 17 — 20/12/2026 (Fase 8, parte A: textos de publicação)

- **READMEs:** `README.pt.md` e `README.en.md` completos na raiz. `README.md` virou uma entrada curta que leva aos dois, porque é ele que o GitHub mostra.
- **Em `docs/publicacao/`:** currículo e post em português e inglês, e `conferencia_publicacao.md`, com a fonte de cada número.
- **Conferência:** os números foram recalculados e bateram. As 399 t de novembro de 2026 não têm tabela no repositório e foram confirmadas na API do Comex Stat.
- **Prints e link (20/12/2026):** as dez imagens estão em `powerbi/painel/prints/` (nomes corrigidos de `.png.png`) e o `[LINK]` virou o endereço do repositório no GitHub. Os ajustes da página Mercado e da página inicial estão no commit 3c5a280. Mundo e Controle tirados de novo, sem a etiqueta de nome de página; tamanho de cerca de 900 px mantido. Pendente: parte B da Fase 8.

Onde paramos: textos em commit local, sem envio ao GitHub. Próximo passo: ajustes do painel e, depois, a parte B (histórico, Release e envio).

## Sessão 18 — 20/12/2026 (Fase 8, parte B: preparação do envio)

- **421 t conferido:** é o total enviado aos Estados Unidos de janeiro a novembro de 2026 (`c7_03_exportacao_destino.csv`, 421,444 t, 92,6% de 455,3 t), do corte atual. Das 421 t, 399 t saíram em novembro (87,7% das 455,3 t do ano); até outubro, 22 t. O valor não mudou; a linha da conferência passou a dizer a base, e o capítulo 4 ganhou a concordância ("das 421 t enviadas").
- **Histórico:** os 29 commits ficaram na branch local `historico-local`, que não vai para o GitHub. A `main` nova tem um único commit com os mesmos 345 arquivos (árvore idêntica). Varredura do histórico antigo: sem caminho pessoal, e-mail pessoal, CPF, `.pbix`, cache ou dados brutos; os commits de antes de `6b42b02` e `e36cac9` ainda permitiam achar pessoa física por subtração, e por isso ficam fora do envio.
- **Release:** a planilha pública está em `data/release/` e passa no `99_privacidade`. O `.pbix` ainda precisa ser salvo pelo Pedro no Power BI; o Release só pode ser criado depois do envio.
- **Endereço:** `origin` aponta para https://github.com/pedrodalapacha/terras-raras-brasil.git. Nada foi enviado.
- **Backups:** listados, não apagados (4,8 GB com 682 arquivos; 826 KB com 27 arquivos).

Onde paramos: pronto para o `git push -u origin main`, que espera o ok do Pedro. Depois: Release com a planilha pública e o `.pbix`, e decisão sobre os backups.
