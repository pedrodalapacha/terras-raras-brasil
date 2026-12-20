# Dados do painel — Brasil no mundo, Mercado, Onde e Recursos por região

Gerado por `src/07_brasil_mundo_mercado.py`, `src/07_onde.py` e `src/07_regioes.py` (Fase 7). As regras estão em `docs/regras.md` §§3, 4 e 9.

## Em resumo

- **O Brasil tem muita reserva e pouca produção:** 11 milhões de t de reservas, atrás só da China (44 milhões), e 2.000 t produzidas em 2025, de 390.000 t no mundo (USGS).
- **As fontes oficiais não concordam sobre o Brasil:** a ANM informa 11,5 milhões de t de reservas e 40 t produzidas em 2025.
- **A exportação de compostos caiu em peso e subiu em valor:** de janeiro a novembro, 679 t e US$ 12,0 milhões em 2025; 455 t e US$ 13,0 milhões em 2026.
- **O destino mudou:** a China recebeu 99,8% do peso em 2025; os Estados Unidos, 92,6% em 2026.
- **O país importa ímãs:** 1.263 t em 2026, 92,9% da China. O código inclui ímãs sem terras raras.
- **Bahia, Minas Gerais e Goiás concentram os processos publicados:** 1.179, 762 e 667. Jequié (BA) lidera entre os municípios, com 127.
- **Nenhuma fonte lida traz a reserva por estado.** Os percentuais de 46,3% (BA), 36,9% (GO) e 8,8% (MG) da ANM são de investimento em pesquisa.

## 1. Brasil no mundo

Arquivo: `c7_01_reservas_producao_pais.csv`. Toneladas de óxidos de terras raras.

| País | Produção em 2024 | Produção em 2025 (estimada) | Reservas |
|---|---:|---:|---:|
| Estados Unidos | 45.500 | 51.000 | 1.900.000 |
| Austrália | 29.000 | 29.000 | 6.300.000 |
| Brasil | 560 | 2.000 | 11.000.000 |
| Mianmar | 27.000 | 22.000 | não informado |
| Canadá | 0 | 0 | 830.000 |
| China | 270.000 | 270.000 | 44.000.000 |
| Groenlândia | 0 | 0 | 1.500.000 |
| Índia | 2.900 | 2.900 | não informado |
| Madagascar | 1.400 | 2.700 | não informado |
| Malásia | 140 | 110 | 710.000 |
| Nigéria | 1.500 | 1.500 | não informado |
| Rússia | 2.600 | 2.600 | 3.800.000 |
| África do Sul | 0 | 0 | 860.000 |
| Tanzânia | 0 | 0 | 890.000 |
| Tailândia | 2.100 | 4.800 | não informado |
| Vietnã | 300 | 150 | 3.500.000 |
| Outros países | 1.000 | 550 | não informado |
| Total mundial (arredondado) | 380.000 | 390.000 | mais de 75.000.000 |
| Brasil (ANM, Sumário Mineral 2026) | – | 40 | 11.500.000 |

- O total mundial é o publicado pelo USGS, arredondado. A soma das linhas dá 384.000 t em 2024 e 389.310 t em 2025.
- A Austrália tem 3,3 milhões de t de reservas no padrão JORC ou equivalente (nota 13 do USGS).
- A última linha é da ANM: reservas provadas e prováveis declaradas pelas empresas, ano-base 2025. As duas fontes não se somam, e nenhuma foi escolhida.

## 2. Mercado

Arquivos: `c7_02_exportacao_valor.csv` e `c7_03_exportacao_destino.csv`. Todos os anos, de 2015 a 2026, vão de janeiro a novembro.

| Produto (NCM) | t em 2025 | t em 2026 | US$ milhões em 2025 | US$ milhões em 2026 | US$ por t em 2025 | US$ por t em 2026 |
|---|---:|---:|---:|---:|---:|---:|
| Exportação: compostos (2846.90.90) | 679,1 | 455,3 | 11,97 | 13,02 | 17.621 | 28.603 |
| Exportação: minério (2530.90.30) | 0,6 | 182,4 | 0,00 | 0,68 | não calculado | 3.746 |
| Exportação: metais (2805.30.10) | 0,0 | 0,0 | 0,00 | 0,00 | não calculado | não calculado |
| Exportação: ímãs de metal (8505.11.00) | 36,5 | 8,7 | 1,08 | 0,41 | 29.651 | 47.467 |
| Importação: ímãs de metal (8505.11.00) | 1.014,8 | 1.263,1 | 15,32 | 18,54 | 15.093 | 14.680 |

- **Compostos:** o peso caiu 33%, o valor subiu 9% e o valor médio por tonelada subiu 62%. O código reúne produtos com teores diferentes; a alta do valor médio não prova alta de preço.
- **Origem dos compostos:** Goiás, com 100% do peso em 2025 e 95,6% em 2026.
- **Valor por tonelada:** só é calculado dentro do mesmo código e a partir de 1 t no período.
- **Metais de terras raras:** o código 2805.30.90 não tem registro. O 2805.30.10 teve 0,5 t em 2022.

Principal destino da exportação, por peso:

| Ano | Compostos (2846.90.90) | Minério (2530.90.30) |
|---|---|---|
| 2015 | menos de 1 t | China (100,0%) |
| 2016 | menos de 1 t | China (80,5%) |
| 2017 | sem exportação | China (100,0%) |
| 2018 | sem exportação | China (100,0%) |
| 2019 | menos de 1 t | China (100,0%) |
| 2020 | menos de 1 t | China (100,0%) |
| 2021 | sem exportação | China (100,0%) |
| 2022 | sem exportação | Canadá (100,0%) |
| 2023 | sem exportação | sem exportação |
| 2024 | China (99,5%) | menos de 1 t |
| 2025 | China (99,8%) | menos de 1 t |
| 2026 | Estados Unidos (92,6%) | China (91,1%) |

**Ímãs:** o código 8505.11.00 reúne todos os ímãs permanentes de metal, inclusive os que não têm terras raras, como os de Alnico. Ele mostra que o país compra ímã de metal no exterior, mas não diz quanto disso é ímã de terras raras.

**Tamanho do mercado mundial:** linha vazia.

| Valor | Ano | Definição | Link | Data de leitura |
|---|---|---|---|---|
| não preenchido | – | – | – | – |

O site da Agência Internacional de Energia (IEA) recusou a leitura automática do relatório, e nenhuma outra fonte primária com valor e definição foi lida. O projeto não multiplica reserva por preço.

## 3. Onde

Arquivos: `c7_04_processos_uf.csv`, `c7_05_processos_municipio.csv`, `powerbi/mapas/uf_2025.json` e `powerbi/mapas/municipios_2025.json`.

Os dados são os 3.767 processos da base pública. Os outros 615, de pessoas físicas, empresários individuais e empresas com nome de pessoa, aparecem numa linha só, sem lugar.

| UF | Processos que tocam a UF | Processos atribuídos à UF |
|---|---:|---:|
| Bahia | 1.179 | 1.171 |
| Minas Gerais | 762 | 746 |
| Goiás | 667 | 654 |
| Pernambuco | 160 | 151 |
| Espírito Santo | 125 | 125 |
| São Paulo | 99 | 87 |
| Paraná | 92 | 88 |
| Piauí | 84 | 80 |
| Rio Grande do Sul | 75 | 75 |
| Tocantins | 72 | 55 |

| Município | Processos que tocam o município | Processos atribuídos ao município |
|---|---:|---:|
| Jequié (BA) | 127 | 92 |
| Minaçu (GO) | 78 | 63 |
| Jaguaquara (BA) | 69 | 47 |
| Presidente Olegário (MG) | 67 | 56 |
| Caldas (MG) | 63 | 48 |
| Poços de Caldas (MG) | 56 | 44 |
| Itarantim (BA) | 52 | 38 |
| Rio Verde (GO) | 52 | 46 |
| Ubaíra (BA) | 49 | 27 |
| Maracás (BA) | 46 | 36 |

- **Tocam:** o processo conta em cada lugar onde está. É o número dos capítulos anteriores, e a soma das linhas passa do total.
- **Atribuídos:** cada processo conta uma vez, no município com a maior parte do polígono. A soma é 3.767, e com os 615 protegidos dá 4.382, por UF e por município.
- **Área requerida:** segue a atribuição. São 7.911.862 ha no total, dos quais 6.662.476 nos publicados e 1.249.386 nos protegidos. Áreas pedidas podem se sobrepor.
- **Lavra:** a base pública tem 27 das 28 concessões. A outra é de titular protegido e fica sem lugar.
- **Lugares pequenos:** 296 municípios têm 5 processos ou mais. Os outros 565 estão somados em "outros municípios" da UF. MA, PA e SE formam "outros estados".
- **Mapa:** 861 municípios, e não os 1.018 com processo. Nos outros 157 só há processos protegidos, e desenhá-los revelaria onde estão.

## 4. Recursos por região

Arquivo: `c7_06_regioes_recursos.csv`, com 36 linhas. **Os valores nunca se somam:** há reserva, recurso e potencial, medidos em minério, óxido ou monazita.

**O que são os 46,3% (BA), 36,9% (GO) e 8,8% (MG):** a divisão, por estado, do investimento em pesquisa mineral que as empresas declararam à ANM. Foram R$ 162,4 milhões em 2025 (Sumário Mineral 2026, seção 7, p. 10). Não é reserva nem quantidade de processos. O documento só traz a reserva do país inteiro (p. 4).

| Região | UF | Tipo | O que o SGB registra |
|---|---|---|---|
| Araxá | MG | carbonatito | reserva lavrável de 14,20 e 7,73 milhões de t (2013); em 2026, recurso de 17,22 milhões de t |
| Catalão I | GO | carbonatito | reserva lavrável de 78,9 milhões de t de minério a 8,67%; há outros números na mesma publicação |
| Minaçu | GO | argila iônica | reserva, com valor só da empresa (omitido); outras áreas com potencial |
| Seis Lagos | AM | carbonatito | recurso de 43,5 milhões de t (2015) ou de 250 mil t (2019) |
| Complexo Jequié | BA | argila iônica, monazita e rocha dura | potencial; valores só de empresa (omitidos) |
| Litoral (BA, ES, PR, RJ, SE) | – | placer com monazita | recursos pequenos, de 55 t a 62 mil t de monazita |
| Bacia do Parnaíba | PI | rocha fosfática | 39 novas ocorrências, sem quantidade |

Divergências registradas na coluna `observacao`, sem escolher uma fonte:

- **Reserva do Brasil:** 21 milhões de t, ou 23% do mundo (SGB 2026, com base no USGS de 2025); 11 milhões (USGS 2026); 11,5 milhões (ANM 2026).
- **Araxá:** o SGB chama os 22 milhões de t de óxido contido, mas dá um teor para cada parte, o que é próprio de minério.
- **Seis Lagos:** 43,5 milhões de t a 1,5% ou 250 mil t a 0,65%.
- **Cumuruxatiba (BA):** 4,5 mil t de monazita numa publicação e 4,5 milhões na outra, com a mesma fonte de 1972. A segunda parece erro de unidade.
- **Grupo Bambuí (BA):** o SGB traz 28 milhões de t de neodímio, mais que o dobro da reserva brasileira de todas as terras raras no USGS 2026. O valor foi omitido.

## 5. Limites

- A produção de 2025 no USGS é estimada, e vários países não têm reserva informada.
- O Comex Stat registra o peso do produto, não o teor de terras raras, e não identifica a empresa.
- O mapa usa a malha de 2025 do IBGE, simplificada: serve para ver, não para medir área.
- Parte dos recursos do SGB vem de trabalhos antigos, desde 1972. O que esses trabalhos chamam de "reserva medida" ou "estimada" entrou como recurso; o termo original está em `termo_na_fonte`.
- Valores declarados só por empresas ficaram de fora, porque a fonte primária de cada uma não foi conferida.
- A busca no repositório do SGB não achou uma síntese só de Goiás.

## Fontes

Lidas em 19/12/2026, salvo indicação.

1. USGS, *Mineral Commodity Summaries 2026 — Rare Earths*. [PDF](https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-rare-earths.pdf)
2. ANM, *Sumário Mineral Brasileiro 2026 — Terras Raras*, ano-base 2025. [PDF](https://www.gov.br/anm/pt-br/assuntos/economia-mineral/publicacoes/sumario-mineral/sumario-mineral-brasileiro-2026/terras-raras-.pdf)
3. Comex Stat/MDIC, atualizado em 04/12/2026. [Página](https://comexstat.mdic.gov.br)
4. ANM, SCM e SIGMINE, corte de 14 e 15/12/2026.
5. IBGE, malha municipal 2025. [Arquivos](https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_municipais/municipio_2025/Brasil/)
6. SGB, *Avaliação do Potencial de Terras Raras no Brasil*, 2015. [RIGEO](https://rigeo.sgb.gov.br/handle/doc/16923)
7. SGB, *Morro dos Seis Lagos*, 2019. [RIGEO](https://rigeo.sgb.gov.br/handle/doc/21245)
8. SGB, *Terras Raras no Estado da Bahia*, 2025. [RIGEO](https://rigeo.sgb.gov.br/handle/doc/25798)
9. SGB, *Panorama do Potencial de Minerais Críticos*, 2026. [RIGEO](https://rigeo.sgb.gov.br/handle/doc/26038)
10. SGB, outros informes: [Goiás, 2020](https://rigeo.sgb.gov.br/handle/doc/21964), [Roraima, 2023](https://rigeo.sgb.gov.br/handle/doc/24598) e [Piauí, 2025](https://rigeo.sgb.gov.br/handle/doc/25587)

Processo não é mina, concessão não é produção, e reserva, recurso e potencial não são a mesma coisa.
