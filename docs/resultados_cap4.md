# Capítulo 4 — Quem controla

Gerado por `src/04_controladoras.py` e `src/04_comex.py` (Fase 4). As regras estão em `docs/regras.md` §7, e a tabela linha a linha, com fonte e data, em `docs/controladoras.csv`.

Bases usadas:
- SCM/ANM, corte em 15/12/2026.
- Cadastro CNPJ da Receita Federal, edição 2026-12.
- Fontes primárias das controladoras, consultadas em 16 e 17/12/2026.
- Comex Stat/MDIC, atualizado em 04/12/2026, com dados até novembro de 2026.

## Em resumo

- **Pelo menos 27,7% dos processos de pessoa jurídica têm controladora estrangeira confirmada** em documento da própria empresa (1.063 de 3.832). A conta usa o país de registro da controladora; pela sede, são 25,9%.
- **Em 70,4% dos processos de pessoa jurídica a controladora é desconhecida:** ou a fonte primária não foi achada, ou a empresa ficou fora da pesquisa. Esse grupo não é brasileiro nem estrangeiro: não se sabe.
- **A Austrália lidera entre as controladoras identificadas:** 10 empresas registradas na Austrália controlam 659 processos (17,2%). Nove são listadas na bolsa australiana (ASX) e uma, a Harvest Minerals, no AIM de Londres. Só 1 dos 659 processos é concessão de lavra; 619 estão em pesquisa (577 com autorização e 42 em requerimento).
- **Das 28 concessões de lavra, 8 têm controladora estrangeira confirmada:** 7 da Serra Verde, hoje da norte-americana USA Rare Earth, e 1 da Mineração Terras Raras, hoje da australiana Power Minerals. Outras 4 são de entes públicos brasileiros, e 15 ficam com controladora desconhecida.
- **O código 2846.90.90 passou a registrar exportação em 2024.** O produto saiu quase todo de Goiás. De janeiro a novembro de 2026 foram 455 t, contra 679 t no mesmo período de 2025. O destino principal mudou da China para os Estados Unidos.

## 1. Como se mediu

- **Base:** os 3.832 processos ativos de terras raras cujo titular é pessoa jurídica (87% dos 4.382). Os 550 processos de pessoa física ficam fora deste capítulo; não há controladora a buscar.
- **Unidade:** o CNPJ raiz do titular. CNPJ não é grupo econômico: duas raízes do mesmo grupo aparecem em linhas separadas.
- **Controladora:** quem detém o controle final segundo uma **fonte primária**:
  - comunicado à bolsa;
  - formulário à SEC;
  - demonstração financeira;
  - ato oficial.

  Sem essa fonte, a controladora fica "não identificado". Ela não é deduzida pelo nome da empresa nem pelo sócio que aparece na Receita.
- **País:** sempre o da controladora, em duas medidas:
  - país onde ela foi registrada (constituída);
  - país onde fica a sede (escritório principal).

  As duas diferem em quatro casos (seção 3).
- **Quais empresas foram pesquisadas:** 56 raízes, em três grupos e nesta ordem:
  1. todas as titulares de concessão de lavra;
  2. todas as titulares de requerimento de lavra;
  3. as maiores titulares por número de processos, até cobrir metade dos processos de pessoa jurídica.

| Grupo | Raízes | Processos | Controladora identificada | Sem fonte primária |
|---|---:|---:|---:|---:|
| 1 Concessão de lavra | 18 | 108 | 5 raízes, 92 processos | 13 raízes, 16 processos |
| 2 Requerimento de lavra | 14 | 95 | 5 raízes, 57 processos | 9 raízes, 38 processos |
| 3 Maiores titulares | 24 | 1.821 | 11 raízes, 986 processos | 13 raízes, 835 processos |
| **Total pesquisado** | **56** | **2.024 (52,8%)** | **21 raízes, 1.135 processos (29,6%)** | **35 raízes, 889 processos** |
| Fora da pesquisa | 376 | 1.808 (47,2%) | — | — |

"Identificada" inclui Vale e Comipa. Nas duas, a fonte declara que não há controlador único.

## 2. Quem controla

As 21 raízes com controladora identificada, da maior para a menor em número de processos:

| Titular no Brasil | Controladora | Registro | Sede | Processos | Concessões | Req. de lavra |
|---|---|---|---|---:|---:|---:|
| Borborema Recursos Minerais | Brazilian Rare Earths Limited | Austrália | Austrália | 250 | 0 | 0 |
| Alpha Minerals Brazil Participações | Rare Earths Americas, Inc. | EUA | EUA | 199 | 0 | 0 |
| Palmares Estudos Geológicos | Magnum Mining and Exploration Limited | Austrália | Austrália | 103 | 0 | 0 |
| Serra Verde Pesquisa e Mineração | USA Rare Earth, Inc. | EUA | EUA | 85 | 7 | 1 |
| Mineração Apollo | Atlas Critical Minerals Corporation | Ilhas Marshall | Brasil | 71 | 0 | 0 |
| EQN Brazil | Equinox Resources Limited | Austrália | Austrália | 68 | 0 | 0 |
| Mineração Remo | OAR Resources Limited | Austrália | Austrália | 67 | 0 | 0 |
| CBPM | Estado da Bahia | Brasil | Brasil | 61 | 0 | 0 |
| Axel REE | Axel REE Limited | Austrália | Austrália | 47 | 0 | 0 |
| Scanty Mineração | Harvest Minerals Limited | Austrália | Austrália | 43 | 0 | 0 |
| Aclara Resources Mineração | Aclara Resources Inc. | Canadá | Peru | 40 | 0 | 3 |
| Viridis Mineração | Viridis Mining and Minerals Limited | Austrália | Austrália | 40 | 0 | 0 |
| Pioneer Critical Minerals – Brasil | Pioneer Minerals Limited | Austrália | Austrália | 37 | 0 | 0 |
| Vale S.A. | sem controlador único declarado | — | — | 5 | 0 | 2 |
| Magnesita Refratários | RHI Magnesita N.V. | Países Baixos | Áustria | 5 | 0 | 3 |
| Energy Fuels Brazil | Energy Fuels Inc. | Canadá | EUA | 4 | 0 | 3 |
| INB | ENBPar (União) | Brasil | Brasil | 4 | 3 | 0 |
| Araxá Mineração e Metalurgia | St George Mining Limited | Austrália | Austrália | 3 | 0 | 1 |
| Codemig | Estado de Minas Gerais | Brasil | Brasil | 1 | 1 | 0 |
| Mineração Terras Raras | Power Minerals Limited | Austrália | Austrália | 1 | 1 | 0 |
| Comipa | sem controlador único declarado | — | — | 1 | 1 | 0 |

Casos que pedem cuidado. Os detalhes estão na coluna de observação de `controladoras.csv`.
- **Serra Verde:** a combinação com a USA Rare Earth foi concluída em 03/09/2026 (Form 8-K à SEC). O comunicado não informa o percentual.
- **Borborema:** o relatório da Brazilian Rare Earths usa outro nome para a subsidiária. A ligação se apoia em 141 dos 250 processos desta raiz, que aparecem na lista de títulos do relatório.
- **Araxá Mineração e Metalurgia:** a fonte é o relatório trimestral da St George à bolsa australiana, de 30/10/2026. Dois dos três processos batem; o terceiro difere em um dígito (831.437/1988 no SCM e 831.436/1988 no relatório).
- **Atlas Critical Minerals:** a Atlas Lithium tem 19,96% dela.
- **Algumas fontes são mais antigas que o último exercício:** OAR (2024), RHI Magnesita (2024) e CBPM (estatuto de 2024).

## 3. Por país

> **Título do gráfico:** "Controladora conhecida em 29,6% dos processos de pessoa jurídica: pelo menos 27,7% com controladora estrangeira confirmada"
> Base: 3.832 processos ativos de pessoa jurídica (SCM/ANM, 15/12/2026). Barras por país de registro, com a "controladora desconhecida" ao lado, na mesma escala.

| País de registro da controladora | Controladoras | Processos | % dos processos PJ | Concessões |
|---|---:|---:|---:|---:|
| **Controladora desconhecida** | — | **2.697** | **70,4%** | **15** |
| Austrália | 10 | 659 | 17,2% | 1 |
| Estados Unidos | 2 | 284 | 7,4% | 7 |
| Ilhas Marshall | 1 | 71 | 1,9% | 0 |
| Brasil (entes públicos) | 3 | 66 | 1,7% | 4 |
| Canadá | 2 | 44 | 1,1% | 0 |
| Países Baixos | 1 | 5 | 0,1% | 0 |
| Sem controlador único declarado | 2 | 6 | 0,2% | 1 |
| **Total** | | **3.832** | **100%** | **28** |

"Controladora desconhecida" junta 889 processos de 35 raízes pesquisadas sem fonte primária e 1.808 processos das 376 raízes que ficaram fora da pesquisa.

- **Registro e sede:** em quatro controladoras o país de registro não é o da sede.
  - Aclara: registrada no Canadá, sede no Peru.
  - Energy Fuels: registrada no Canadá, sede nos EUA.
  - RHI Magnesita: registrada nos Países Baixos, sede na Áustria.
  - Atlas Critical Minerals: registrada nas Ilhas Marshall, sede em Belo Horizonte.

  Pela sede, a parte estrangeira confirmada cai para 25,9% (992 processos): a Atlas passa a contar como empresa privada com sede no Brasil (71 processos).
- **Nenhuma controladora privada brasileira foi confirmada.** As controladoras brasileiras identificadas são três entes públicos (Estado da Bahia, União pela ENBPar e Estado de Minas Gerais). Ter sócio brasileiro na Receita não basta: o sócio imediato pode ser uma holding cuja dona não se conhece. O inverso também vale: 2 raízes sem fonte primária têm sócio direto estrangeiro na Receita (155 processos) e continuam como desconhecidas.

## 4. As 28 concessões

- **Controladora estrangeira confirmada (8):**
  - 7 da Serra Verde (USA Rare Earth, EUA);
  - 1 da Mineração Terras Raras (Power Minerals, Austrália).
- **Entes públicos brasileiros (4):**
  - 3 da INB (União, pela ENBPar);
  - 1 da Codemig (Estado de Minas Gerais).
- **Sem controlador único declarado (1):** Comipa. A Codemig tem 51%, mas a trata como coligada, sem controle; a outra sócia é a CBMM.
- **Controladora desconhecida (15):** em 13 raízes. A maioria é de pequenas empresas de areia, brita e agregados, em que a terra rara pode ser substância secundária (capítulo 2). Inclui uma concessão da CBMM, cujo site informa "sede e controle no país" sem nomear acionistas.

Concessão não é produção: o SCM não informa se a área concedida está produzindo (capítulo 2).

## 5. O que sai do país (Comex Stat)

O Comex Stat não identifica a empresa exportadora. Ligar uma UF ou um código a uma mina é **inferência**. As toneladas são do produto exportado (peso líquido), **não do teor** de terras raras.

**Compostos de terras raras (NCM 2846.90.90, "outros compostos").** Janeiro a novembro de cada ano:

| Ano | Toneladas do produto | US$ milhões (FOB) | Principal destino | UF de origem |
|---|---:|---:|---|---|
| 2023 | 0 | 0 | — | — |
| 2024 | 60 | 2,2 | China (60 t) | Goiás |
| 2025 | 679 | 12,0 | China (678 t) | Goiás |
| 2026 | 455 | 13,0 | Estados Unidos (421 t) | Goiás (435 t); Santa Catarina (20 t) |

- De janeiro a novembro, o volume de 2026 é 33% menor que o de 2025, e o valor em dólares é 9% maior.
- A mudança de destino se apoia sobretudo em um único mês: das 421 t enviadas aos Estados Unidos em 2026, 399 t saíram de Goiás em novembro. Até outubro, os EUA tinham recebido 22 t. A mudança coincide com a compra da Serra Verde pela USA Rare Earth. A Serra Verde fica em Minaçu (GO), e Goiás é a origem de quase todo o produto. Ainda assim, a ligação entre a exportação goiana e a Serra Verde é inferência: o Comex Stat não mostra a empresa.
- O código 2846.90.90 é genérico ("outros compostos") e não isola o carbonato misto de terras raras.
- Em 2025, janeiro a novembro somam 679,1 t e o ano completo, 679,4 t. Dezembro acrescentou só 0,35 t (México e EUA), por isso a comparação de janeiro a novembro não distorce o volume de 2025.

**Minerais de terras raras (NCM 2530.90.30).** É o único código próprio para minério de terras raras.
- De 2015 a 2022 o país exportou de 300 a 3.725 t por ano (janeiro a novembro), quase tudo do Rio de Janeiro e, até 2021, para a China.
- De 2023 a 2025, menos de 1 t por ano.
- Em 2026 (janeiro a novembro) foram 182 t: 166 t de Rondônia para a China e 16 t do Rio de Janeiro.

O código não diz qual mina produziu o minério. O que for exportado em códigos genéricos (2530.90.90, 2617.90.00) não pode ser separado.

**Outros códigos:**
- Ímãs permanentes de metal (8505.11.00): 8,7 t de janeiro a novembro de 2026, contra 36,5 t no mesmo período de 2025. O código inclui ímãs de qualquer metal e não mede o ímã de neodímio.
- Metais de terras raras (2805.30) e compostos de cério (2846.10): menos de 1 t por ano.
- Minério de tório (2612.20.00, onde pode entrar a monazita): nenhuma exportação desde 2015.

## 6. Limites

- **Cobertura:** a controladora é conhecida em 29,6% dos processos de pessoa jurídica. O resultado de país vale para essa parte, e "pelo menos 27,7%" é um piso: parte da controladora desconhecida pode ser estrangeira ou brasileira.
- **Corte da pesquisa:** as 376 raízes fora da pesquisa são titulares menores (1.808 processos). A pesquisa priorizou lavra e tamanho.
- **Fonte primária:** empresas de capital fechado sem documento público ficam desconhecidas, mesmo quando a imprensa diz quem é o dono.
- **CBMM:** os relatórios de sustentabilidade não foram lidos: o certificado do site falhou na verificação, e a fonte não foi lida por outro caminho.
- **Datas:** a controladora pode mudar depois da data da fonte. Cada linha de `controladoras.csv` tem a data da fonte e a data da consulta.
- **Repórter Brasil:** publicou em 2026 um cruzamento semelhante, com outro método e outro recorte. Os números dos dois trabalhos não são comparáveis diretamente.
- **Comex Stat:** nenhum código identifica a empresa. A ligação entre UF e mina é inferência, e as toneladas são do produto, não do teor.

Processo não é mina, e concessão não é produção. Controle estrangeiro de um processo não diz nada sobre legalidade nem sobre dano.
