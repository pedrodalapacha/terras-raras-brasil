# Capítulo 2 — Muita área, pouca mina: resultados das consultas

Gerado por `src/02_consultas.py` a partir de `sql/c2_*.sql`. Corte: SCM 15/12/2026.

> Nas tabelas por UF e município, um processo em mais de um lugar conta em cada um. A soma dessas colunas **não** é o total de processos.
>
> Essas tabelas (`c2_04`, `c2_05` e `c2_06`) contam só os 3.767 processos publicados um a um, e o percentual é sobre eles. Os outros 615, de pessoas físicas, empresários individuais e empresas com nome de pessoa, entram nos totais do país (4.382), sem o lugar.

## c2_01_visao_geral

**quantos processos ativos de terras raras existem, quanta área requerem e quantos se espalham por mais de uma UF ou município?**

Consulta: [`sql/c2_01_visao_geral.sql`](../sql/c2_01_visao_geral.sql) · 1 linhas

| processos | area_requerida_milhoes_ha | processos_em_mais_de_uma_uf | processos_em_mais_de_um_municipio | ufs_com_processo | municipios_com_processo |
|---|---|---|---|---|---|
| 4.382 | 7,9 | 129 | 1.623 | 25 | 1.018 |

## c2_02_fases

**em que fase estão os processos? (quantidade sempre junto do percentual)**

Consulta: [`sql/c2_02_fases.sql`](../sql/c2_02_fases.sql) · 6 linhas

| fase | processos | pct_processos | area_requerida_mil_ha |
|---|---|---|---|
| Autorização de Pesquisa | 3.517 | 80,3 | 5.667,0 |
| Requerimento de Pesquisa e Disponibilidade | 720 | 16,4 | 2.031,0 |
| Requerimento de Lavra e Apto para Disponibilidade | 73 | 1,7 | 91,0 |
| Direito de Requerer a Lavra | 37 | 0,8 | 77,0 |
| Concessão de Lavra | 28 | 0,6 | 28,0 |
| Outras fases | 7 | 0,2 | 18,0 |

## c2_03_ano_protocolo

**quando os processos foram abertos? (ano de protocolo; anos antes de 2020 agrupados)**

Consulta: [`sql/c2_03_ano_protocolo.sql`](../sql/c2_03_ano_protocolo.sql) · 9 linhas

| ano | processos | pct | pct_acumulado |
|---|---|---|---|
| até 2014 | 231 | 5,3 | 5,3 |
| 2015 a 2019 | 182 | 4,2 | 9,4 |
| 2020 | 90 | 2,1 | 11,5 |
| 2021 | 108 | 2,5 | 13,9 |
| 2022 | 176 | 4,0 | 18,0 |
| 2023 | 907 | 20,7 | 38,7 |
| 2024 | 1.082 | 24,7 | 63,4 |
| 2025 | 655 | 14,9 | 78,3 |
| 2026 | 951 | 21,7 | 100,0 |

## c2_04_uf

**em quais UFs estão os processos publicados um a um? Conta processos DISTINTOS que tocam cada UF.**

Consulta: [`sql/c2_04_uf.sql`](../sql/c2_04_uf.sql) · 22 linhas

| uf | processos_na_uf | pct_dos_processos |
|---|---|---|
| BA | 1.179 | 31,3 |
| MG | 762 | 20,2 |
| GO | 667 | 17,7 |
| PE | 160 | 4,2 |
| ES | 125 | 3,3 |
| SP | 99 | 2,6 |
| PR | 92 | 2,4 |
| PI | 84 | 2,2 |
| RS | 75 | 2,0 |
| TO | 72 | 1,9 |
| AL | 68 | 1,8 |
| CE | 67 | 1,8 |
| RN | 64 | 1,7 |
| PB | 58 | 1,5 |
| RO | 57 | 1,5 |
| AP | 52 | 1,4 |
| RJ | 48 | 1,3 |
| MT | 39 | 1,0 |
| SC | 38 | 1,0 |
| RR | 25 | 0,7 |
| AM | 23 | 0,6 |
| outros estados (MA, PA, SE) | 28 | 0,7 |

## c2_05_multi_uf

**quais combinações de UFs aparecem nos processos que cruzam divisa, entre os publicados um a um?**

Consulta: [`sql/c2_05_multi_uf.sql`](../sql/c2_05_multi_uf.sql) · 9 linhas

| ufs | processos |
|---|---|
| GO | TO | 29 |
| AL | PE | 17 |
| MG | SP | 14 |
| PR | SC | 11 |
| BA | MG | 9 |
| BA | PI | 6 |
| PB | RN | 5 |
| PR | SP | 5 |
| outras combinações (menos de 5 cada) | 19 |

## c2_06_municipios

**quais municípios concentram mais processos? (processos distintos, entre os publicados um a um; top 20)**

Consulta: [`sql/c2_06_municipios.sql`](../sql/c2_06_municipios.sql) · 20 linhas

| municipio | uf | processos | pct_dos_processos |
|---|---|---|---|
| JEQUIÉ | BA | 127 | 3,4 |
| MINAÇU | GO | 78 | 2,1 |
| JAGUAQUARA | BA | 69 | 1,8 |
| PRESIDENTE OLEGÁRIO | MG | 67 | 1,8 |
| CALDAS | MG | 63 | 1,7 |
| POÇOS DE CALDAS | MG | 56 | 1,5 |
| ITARANTIM | BA | 52 | 1,4 |
| RIO VERDE | GO | 52 | 1,4 |
| UBAÍRA | BA | 49 | 1,3 |
| MARACÁS | BA | 46 | 1,2 |
| POÇÕES | BA | 46 | 1,2 |
| TAPIRA | MG | 46 | 1,2 |
| LINHARES | ES | 44 | 1,2 |
| JUSSARA | GO | 42 | 1,1 |
| CAVALCANTE | GO | 41 | 1,1 |
| ENCRUZILHADA DO SUL | RS | 41 | 1,1 |
| MANOEL VITORINO | BA | 41 | 1,1 |
| WENCESLAU GUIMARÃES | BA | 40 | 1,1 |
| MONTES CLAROS DE GOIÁS | GO | 39 | 1,0 |
| SÃO MATEUS | ES | 38 | 1,0 |

## c2_07_fases_avancadas_uf

**onde estão os processos de empresas que passaram da pesquisa (requerimento de lavra, direito de requerer a lavra e concessão)?**

Consulta: [`sql/c2_07_fases_avancadas_uf.sql`](../sql/c2_07_fases_avancadas_uf.sql) · 11 linhas

| uf | direito_requerer_lavra | requerimento_lavra | concessao_lavra | total |
|---|---|---|---|---|
| BA | 23 | 11 | 0 | 34 |
| MG | 4 | 9 | 16 | 29 |
| ES | 0 | 14 | 2 | 16 |
| GO | 0 | 4 | 7 | 11 |
| RN | 6 | 0 | 0 | 6 |
| AM | 2 | 0 | 0 | 2 |
| RJ | 0 | 0 | 2 | 2 |
| PA | 1 | 0 | 0 | 1 |
| PB | 0 | 0 | 1 | 1 |
| PR | 1 | 0 | 0 | 1 |
| SP | 1 | 0 | 0 | 1 |

## c2_08_tipo_titular

**os processos estão com empresas ou com pessoas físicas? (processos e número de titulares distintos)**

Consulta: [`sql/c2_08_tipo_titular.sql`](../sql/c2_08_tipo_titular.sql) · 2 linhas

| tipo | processos | pct_processos | titulares_distintos |
|---|---|---|---|
| Pessoa jurídica | 3.832 | 87,4 | 432 |
| Pessoa física | 550 | 12,6 | 211 |

## c2_09_maiores_titulares

**quais empresas (CNPJ) detêm mais processos e que parte do total somam? (top 20)**

Consulta: [`sql/c2_09_maiores_titulares.sql`](../sql/c2_09_maiores_titulares.sql) · 20 linhas

| posicao | titular | cnpj | processos | pct_do_total | pct_acumulado | ufs |
|---|---|---|---|---|---|---|
| 1 | BORBOREMA RECURSOS MINERAIS LTDA | 41981870000176 | 250 | 5,7 | 5,7 | BA | MG | SP |
| 2 | ALPHA MINERALS BRAZIL PARTICIPACOES LTDA. | 43093229000120 | 199 | 4,5 | 10,2 | AL | BA | GO | MG | PE | SP | TO |
| 3 | GR8 ENERGETIC AND MAGNETIC MINERALS LTDA | 56990970000136 | 119 | 2,7 | 13,0 | AL | PE |
| 4 | PALMARES ESTUDOS GEOLOGICOS LTDA | 44557880000177 | 103 | 2,4 | 15,3 | BA | GO | MG |
| 5 | NAZCA GOLD MINERACAO - LTDA | 47358300000100 | 95 | 2,2 | 17,5 | BA | MG |
| 6 | SERRA VERDE PESQUISA E MINERACAO LTDA | 08842895000385 | 85 | 1,9 | 19,4 | AM | GO | TO |
| 7 | QUANTUM LITIO BRASIL LTDA | 53007850000188 | 78 | 1,8 | 21,2 | BA | MG |
| 8 | MARS GMN BRAZIL LTDA | 49071642000170 | 77 | 1,8 | 23,0 | BA | MG |
| 9 | I.R.S Minerals Extração de Minerais EIRELI | 31410873000104 | 73 | 1,7 | 24,6 | GO | MG | PR | RJ | SP |
| 10 | MINERACAO APOLLO LTDA | 24359727000128 | 71 | 1,6 | 26,2 | BA | CE | GO | MG | PI | TO |
| 11 | EQUINOX BRAZIL LTDA | 53566594000169 | 68 | 1,6 | 27,8 | BA | MG |
| 12 | MINERACAO REMO LTDA. | 52660642000110 | 67 | 1,5 | 29,3 | GO | PB | PI | PR | RN | RS |
| 13 | RCO MINERACAO LTDA | 32595198000190 | 64 | 1,5 | 30,8 | BA | GO | MG | PB | PE | SP | TO |
| 14 | COMPANHIA BAIANA DE PESQUISA MINERAL CBPM | 13554910000168 | 61 | 1,4 | 32,2 | BA |
| 15 | RTB GEOLOGIA E MINERACAO LTDA. | 01997783000192 | 57 | 1,3 | 33,5 | BA | GO | MG | PI | RJ | RN | RS | SC | SP |
| 16 | FLEXA MINERACAO LTDA. | 55437761000105 | 55 | 1,3 | 34,7 | BA | CE | GO | MG | RJ |
| 17 | QUIUQUI MINERACAO LTDA | 03787854000158 | 50 | 1,1 | 35,9 | BA | ES |
| 18 | TITAN MINERALS LTDA | 65582144000149 | 50 | 1,1 | 37,0 | MG | RJ | SP |
| 19 | AXEL REE LTDA | 52046707000132 | 47 | 1,1 | 38,1 | MG | MT | PI | SP |
| 20 | SCANTY MINERACAO LTDA | 52491133000101 | 43 | 1,0 | 39,1 | BA | CE | GO | MG | MT | PR | SP |

## c2_10_concentracao

**quão concentrada é a titularidade? (empresas por faixa de quantidade de processos)**

Consulta: [`sql/c2_10_concentracao.sql`](../sql/c2_10_concentracao.sql) · 4 linhas

| faixa_processos | empresas | processos | pct_do_total |
|---|---|---|---|
| 1 a 5 | 307 | 612 | 14,0 |
| 6 a 20 | 84 | 867 | 19,8 |
| 21 a 50 | 25 | 831 | 19,0 |
| mais de 50 | 16 | 1.522 | 34,7 |

## c2_11_titulares_lavra

**quem detém os processos em fase de lavra (requerimento de lavra e concessão)? Nos requerimentos, só empresas. Nas concessões, o empresário individual aparece sem nome e sem a UF.**

Consulta: [`sql/c2_11_titulares_lavra.sql`](../sql/c2_11_titulares_lavra.sql) · 34 linhas

| fase | titular | processos | ufs |
|---|---|---|---|
| Concessão de Lavra | SERRA VERDE PESQUISA E MINERACAO LTDA | 7 | GO |
| Concessão de Lavra | INDUSTRIAS NUCLEARES DO BRASIL S.A - INB | 3 | ES | RJ |
| Concessão de Lavra | AURION MINERACAO LTDA | 2 | MG |
| Concessão de Lavra | Brita Vale Ltda Me | 2 | MG |
| Concessão de Lavra | AWA MINERACOES LTDA | 1 | PB |
| Concessão de Lavra | COMERCIO DE AREIA RIO SAPUCAI LTDA | 1 | MG |
| Concessão de Lavra | COMPANHIA BRASILEIRA DE METALURGIA E MINERACAO | 1 | MG |
| Concessão de Lavra | COMPANHIA DE DESENVOLVIMENTO ECONOMICO DE MINAS GERAIS - CODEMIG | 1 | MG |
| Concessão de Lavra | COMPANHIA MINERADORA DO PIROCLORO DE ARAXA | 1 | MG |
| Concessão de Lavra | EMACC - EMPRESA DE MINERACAO DE AGREGADOS DA CONSTRUCAO CIVIL LTDA | 1 | MG |
| Concessão de Lavra | Empresário individual (não identificado) | 1 | omitida |
| Concessão de Lavra | MARCOS PAULO RISSO & CIA LTDA | 1 | MG |
| Concessão de Lavra | MINERADORA SUCURI LTDA | 1 | MG |
| Concessão de Lavra | MINERADORA VALE DAS GARCAS LTDA. | 1 | MG |
| Concessão de Lavra | MORAIS E GOUVEIA LTDA. | 1 | MG |
| Concessão de Lavra | Mineração Terras Raras S A | 1 | MG |
| Concessão de Lavra | PORTO INACIO DEPOSITO DE AREIA LTDA | 1 | MG |
| Concessão de Lavra | RAMOS E MORAIS LTDA | 1 | MG |
| Requerimento de Lavra | Araxá Metals S.a. | 6 | MG |
| Requerimento de Lavra | MULTIVERSE MINERACAO LTDA | 5 | BA |
| Requerimento de Lavra | LASTRA MINERAÇÃO LTDA | 4 | ES |
| Requerimento de Lavra | ACLARA RESOURCES MINERACAO LTDA. | 3 | GO |
| Requerimento de Lavra | ENERGY FUELS BRAZIL LTDA | 3 | BA |
| Requerimento de Lavra | MAGNESITA REFRATARIOS S.A | 3 | ES |
| Requerimento de Lavra | MINERAÇÃO DA ALEGRIA LTDA | 3 | ES |
| Requerimento de Lavra | TERRA BRANCA LOGISTICA E TRANSPORTES LTDA | 2 | ES |
| Requerimento de Lavra | VALE S.A. | 2 | ES |
| Requerimento de Lavra | ADL MINERACAO E PARTICIPACOES EIRELI | 1 | BA |
| Requerimento de Lavra | AGRICOLA ESPERANCA LTDA | 1 | MG |
| Requerimento de Lavra | ARAXA MINERACAO E METALURGIA S.A. | 1 | MG |
| Requerimento de Lavra | COMERCIO DE AREIA RIO SAPUCAI LTDA | 1 | MG |
| Requerimento de Lavra | Riper Industria e Comercio Ltda | 1 | BA |
| Requerimento de Lavra | SERRA VERDE PESQUISA E MINERACAO LTDA | 1 | GO |
| Requerimento de Lavra | UTRA PARTICIPACOES E INVESTIMENTOS LTDA | 1 | BA |

## c2_12_substancia_principal

**terras raras são a substância principal da área ou aparecem como secundárias? (por fase)**

Consulta: [`sql/c2_12_substancia_principal.sql`](../sql/c2_12_substancia_principal.sql) · 3 linhas

| fase | processos | tr_principal | tr_secundaria | sem_poligono | pct_tr_principal |
|---|---|---|---|---|---|
| Autorização de Pesquisa | 3.517 | 2.597 | 920 | 0 | 73,8 |
| Demais fases | 865 | 493 | 366 | 6 | 57,0 |
| Total | 4.382 | 3.090 | 1.286 | 6 | 70,5 |

## c2_13_substancia_principal_lavra

**nas concessões e requerimentos de lavra de empresas, qual é a substância principal da área?**

Consulta: [`sql/c2_13_substancia_principal_lavra.sql`](../sql/c2_13_substancia_principal_lavra.sql) · 7 linhas

| fase | substancia_principal_sigmine | processos |
|---|---|---|
| Concessão de Lavra | TERRAS RARAS | 7 |
| Concessão de Lavra | MINÉRIO DE TITÂNIO | 6 |
| Concessão de Lavra | ILMENITA | 5 |
| Concessão de Lavra | outras (menos de 5 cada) | 7 |
| Requerimento de Lavra | ILMENITA | 20 |
| Requerimento de Lavra | TERRAS RARAS | 14 |
| Requerimento de Lavra | outras (menos de 5 cada) | 4 |
