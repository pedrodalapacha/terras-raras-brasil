# Capítulo 3 — Tempo parado: resultados

Gerado por `src/03_eventos_classificacao.py` e `src/03_tempo_parado.py` (Fase 3). As regras estão em `docs/regras.md` §6. Os dados são do SCM/ANM com corte em 15/12/2026.

**Universo:** 5.977 processos com vínculo de terras raras (4.382 ativos e 1.595 inativos). Sem os inativos, só sobreviveriam no cálculo os processos que ainda não saíram, e o tempo pareceria melhor do que é.

## 1. Quanto tempo cada etapa leva (com desfechos concorrentes)

As porcentagens são a incidência acumulada de Aalen-Johansen: a parte dos processos que, até aquele ano, avançou, saiu ou se encerrou de outro jeito. O processo que ainda não avançou entra na conta. "Ainda na etapa" é o que sobra até 100%: a parte estimada que, naquele ano, ainda não teve nenhum desfecho (inclui os processos ativos acompanhados até o corte). Cada linha soma 100%.

O que é cada coluna:
- **Saiu:** renúncia, desistência, indeferimento ou caducidade do processo inteiro.
- **Relatório negativo:** relatório final negativo entregue pelo titular (795, só na E2) ou relatório arquivado pela ANM por inexistência de jazida (297, art. 30, III, do Código de Mineração, em qualquer etapa).
- **Relatório não aprovado:** a ANM não aprova o relatório por trabalhos insuficientes ou deficiência técnica (318 e 298, art. 30, II). Não é avanço, saída nem relatório negativo.
- **Outro encerramento:** alvará nulo ou cancelado, arquivamento, área livre, área posta em disponibilidade, ou processo inativo sem nenhum evento de decisão registrado (ver limites).

**Em 5 anos (todas as coortes):**

| Etapa | n | Avançou | Saiu | Relatório negativo | Relatório não aprovado | Outro encerramento | Ainda na etapa |
|---|---:|---:|---:|---:|---:|---:|---:|
| E1 Protocolo → alvará de pesquisa | 5.689 | 76,4% | 18,1% | — | — | 0,8% | 4,7% |
| E2 Alvará → relatório final entregue | 4.303 | 23,0% | 18,6% | 13,4% | 0,1% | 9,0% | 35,9% |
| E3 Relatório entregue → relatório aprovado | 597 | 17,3% | 13,6% | 4,2% | 11,4% | 17,5% | 36,0% |
| E4 Relatório aprovado → requerimento de lavra | 124 | 76,1% | 7,5% | — | — | 0,0% | 16,4% |
| E5 Requerimento de lavra → concessão | 82 | 38,3% | 10,2% | — | — | 0,0% | 51,5% |

**Em 3 anos (todas as coortes):**

| Etapa | n | Avançou | Saiu | Relatório negativo | Relatório não aprovado | Outro encerramento | Ainda na etapa |
|---|---:|---:|---:|---:|---:|---:|---:|
| E1 | 5.689 | 74,0% | 16,5% | — | — | 0,8% | 8,7% |
| E2 | 4.303 | 12,7% | 16,6% | 11,0% | 0,0% | 1,2% | 58,5% |
| E3 | 597 | 13,7% | 13,6% | 4,2% | 9,9% | 16,3% | 42,3% |
| E4 | 124 | 64,6% | 2,6% | — | — | 0,0% | 32,8% |
| E5 | 82 | 26,2% | 5,1% | — | — | 0,0% | 68,7% |

- Na E4, só 7 processos seguem em risco aos 5 anos (21 aos 3 anos). O valor de 5 anos é instável.
- Na E3, 98 dos 107 "outro encerramento" são processos inativos sem evento de decisão (95 deles da coorte até 2009).

- **O alvará sai rápido.** Metade dos pedidos recebe o alvará em cerca de 4 meses (0,34 ano). Na coorte 2010–2019, 85,6% têm alvará em 5 anos (n = 423); na coorte 2020–2026, 86,3% em 3 anos (n = 4.002).
- **Do alvará ao relatório final, 35,9% dos processos ainda estavam na etapa depois de 5 anos (n = 4.303).** 23,0% entregaram um relatório que não era negativo, 18,6% saíram, 13,4% entregaram relatório negativo e 9,1% se encerraram de outro jeito (0,1% por relatório não aprovado).
  - Na coorte 2010–2019 (n = 396), em 5 anos: 12,4% avançaram, 38,4% saíram (quase sempre por renúncia), 5,8% entregaram relatório negativo, 3,3% se encerraram de outro jeito e 40,1% seguiam na etapa.
  - Na coorte 2020–2026 (n = 3.314), em 3 anos: 6,4% avançaram, 13,3% saíram, 15,9% entregaram relatório negativo, 0,7% tiveram outro encerramento e 63,7% seguiam na etapa. Para essa coorte, o horizonte de 5 anos tem só 94 processos em risco, por isso o texto usa 3 anos.
- **Do relatório entregue à aprovação,** em 5 anos (n = 597): 17,3% foram aprovados, 11,4% não foram aprovados, 4,2% foram arquivados por inexistência de jazida, 13,6% saíram, 17,5% se encerraram de outro jeito e 36,0% seguiam na etapa. Na coorte 2020–2026 (n = 184), 17,6% tiveram o relatório não aprovado em 3 anos.
- **Quem tem o relatório aprovado costuma pedir a lavra.** 76,1% pedem em 5 anos e metade em 1 ano (n = 124).
- **Do pedido de lavra à concessão,** 38,3% em 5 anos (n = 82). Dos 21 pedidos de lavra de 2020–2026, nenhum virou concessão até agora.

Tipos de saída: na E1, indeferimento (639) e desistência (362). Na E2, renúncia (509) e caducidade (87).

### Com e sem as saídas ainda não homologadas

Renúncia e desistência têm dois eventos: o pedido do titular (protocolo) e a homologação da ANM. Em 169 processos ativos há o pedido sem a homologação (150 renúncias de alvará, 14 desistências de requerimento de pesquisa, 3 de requerimento de lavra e 2 renúncias de concessão). A versão principal conta o pedido como saída. A outra versão ignora o pedido pendente.

| Etapa, 5 anos | Versão | Avançou | Saiu | Relatório negativo | Relatório não aprovado | Outro encerramento | Ainda na etapa |
|---|---|---:|---:|---:|---:|---:|---:|
| E1 (n = 5.689) | principal | 76,4% | 18,1% | — | — | 0,8% | 4,7% |
| | sem não homologadas | 76,5% | 17,9% | — | — | 0,8% | 4,8% |
| E2 (n = 4.303) | principal | 23,0% | 18,6% | 13,4% | 0,1% | 9,0% | 35,9% |
| | sem não homologadas | 24,0% | 14,4% | 13,7% | 0,2% | 9,5% | 38,2% |
| E3 (n = 597) | principal | 17,3% | 13,6% | 4,2% | 11,4% | 17,5% | 36,0% |
| | sem não homologadas | 17,3% | 13,5% | 4,2% | 11,6% | 17,5% | 35,9% |
| E5 (n = 82) | principal | 38,3% | 10,2% | — | — | 0,0% | 51,5% |
| | sem não homologadas | 38,3% | 6,8% | — | — | 0,0% | 54,9% |

E4 não muda. A diferença aparece quase toda na E2 (saída cai 4,2 p.p.) e não muda a leitura: depois de 5 anos, mais de um terço continua na etapa.

### Quem fica fora da E1 (288 dos 5.977)

A E1 começa no protocolo do requerimento de autorização de pesquisa. Ficam fora:

- 259 processos de outro tipo de requerimento, que não passam por essa etapa. Pesquisa por leilão (101), disponibilidade para pesquisa (53 + 4 por cumprimento de exigência), tipo "Desconhecido" (39, todos inativos e antigos), cessão parcial (32), oferta pública (12), manifesto de mina (4), mudança de regime (6), lavra garimpeira (3), disponibilidade para lavra (2), lavra por leilão (2) e arrendamento parcial (1).
- 19 processos sem alvará registrado, mas com indício de que tiveram alvará. Ao todo são 39 nessa situação; os outros 20 já estão entre os de outro tipo.
- 10 processos sem nenhum evento.

Tabela: `sql/resultados/c3_07_fora_da_e1.csv`.

Tabelas: `sql/resultados/c3_03_etapas_desfechos.csv` (contagens), `sql/resultados/c3_04_incidencia_acumulada.csv` (1, 2, 3, 5 e 10 anos, por coorte, com "ainda na etapa") e `sql/resultados/c3_06_composicao_100.csv` (3 e 5 anos, as duas versões). As tabelas trazem o número em risco e marcam `pouco_em_risco` quando há menos de 20. Por coorte, os tipos de saída e encerramento aparecem somados, e as linhas com menos de 5 processos em risco ficam em branco (`docs/regras.md` §3).

## 2. Há quanto tempo cada processo ativo não anda

Só os 4.382 ativos. O tempo é contado até 15/12/2026, a partir do último evento de andamento. Pagamento de taxa, multa, cessão e bloqueio não contam como andamento.

| Versão | Mediana | < 1 ano | 2 anos ou mais | 5 anos ou mais |
|---|---:|---:|---:|---:|
| Com os códigos genéricos de juntada de documento | 0,8 ano | 2.469 (56,3%) | 22,1% | 2,8% |
| Sem os códigos genéricos | 0,9 ano | 2.305 (52,6%) | 24,8% | 3,1% |

- **A conclusão não muda.** Tirar os genéricos muda a faixa de 223 dos 4.382 processos. A parte com 2 anos ou mais sem andamento sobe 2,7 p.p. e a ordem entre as fases quase não muda: só a concessão de lavra passa à frente da autorização de pesquisa (35,7% contra 25,4%; com os genéricos, 21,4% contra 22,5%).
- Por fase, sem genéricos:
  - autorização de pesquisa: 25,4% com 2 anos ou mais (n = 3.517);
  - requerimento de lavra e apto para disponibilidade: 56,2% com 2 anos ou mais e 17,8% com 5 anos ou mais (n = 73);
  - concessão de lavra: 35,7% com 2 anos ou mais (n = 28; eram 21,4% com genéricos).
- A concessão é a fase em que os genéricos mais pesam, porque o titular junta documentos com frequência.
- Tabela: `sql/resultados/c3_05_ultimo_andamento.csv`. As fases aparecem nos seis grupos do capítulo 2, com uma só faixa de 5 anos ou mais (`docs/regras.md` §3).

### Alvará vencido, sem próximo passo registrado

Em 15/12/2026, de 69 a 91 dos 3.517 processos em autorização de pesquisa (2,0% a 2,6%) tinham alvará vencido sem relatório final, prorrogação pendente ou saída registrada. O número depende de dois critérios. O primeiro é aceitar a renúncia ou a desistência desde o pedido do titular, ou só depois da confirmação da ANM. O segundo é aceitar qualquer pedido de prorrogação sem decisão, ou só os feitos até 60 dias antes do vencimento. Com a versão mais rígida de um dos dois, são 80 processos; com a dos dois, 91. Isso não prova irregularidade: alguns já têm andamento na ANM que a regra não conta como saída.

| Cenário | Processos | % dos 3.517 |
|---|---:|---:|
| Regra do projeto | 69 | 2,0% |
| Renúncia ou desistência só conta depois de confirmada pela ANM | 80 | 2,3% |
| Pedido de prorrogação só conta se feito até 60 dias antes do vencimento | 80 | 2,3% |
| Os dois critérios juntos | 91 | 2,6% |

- Nos quatro cenários, a mediana do tempo desde o vencimento é de 1,4 ano.
- A data de vencimento é a do SCM, que já inclui as prorrogações concedidas e a extensão da pandemia.
- Tabelas: `sql/resultados/c3_08_alvara_vencido_funil.csv`, `c3_09_alvara_vencido_faixas.csv` (tempo desde o vencimento, regra do projeto) e `c3_10_alvara_vencido_cenarios.csv`. Script: `src/03_alvara_vencido.py`.

## 3. Qualidade da medida (ponto de decisão)

- **Os eventos medem o tempo com segurança a partir de 2010.**
  - Há alvará registrado em 3.515 de 3.517 processos em autorização de pesquisa.
  - Nenhuma duração é negativa.
  - O cálculo manual bate com o lifelines (diferença máxima de 0,01 p.p.).
- **Na coorte até 2009, o registro é incompleto.**
  - 139 processos na E2 e 95 na E3 estão inativos sem nenhum evento de decisão registrado. Eles entram como "outro encerramento", na data do último evento (ver limites).
  - 39 processos (26 de antes de 2000) não têm o alvará registrado e ficam fora da E1 e da E2.
  - Por isso a coorte antiga aparece separada e não é comparada diretamente com as recentes.
- **Decisão:** o capítulo mantém a medida de tempo. Não é preciso trocar para "há quanto tempo cada área foi aberta".

## 4. Limites

- 882 processos ativos têm um evento que encerra o processo inteiro: 598 de saída (renúncia, desistência, indeferimento, caducidade), 271 com relatório não aprovado e os demais com outro encerramento (alguns têm mais de um). A versão principal conta a saída na data do evento. Em 161 deles a única saída é um pedido de renúncia ou desistência ainda não homologado; a versão sem esses pedidos está na seção 1.
- Indeferimento de um pedido específico (renovação do alvará, prorrogação, cessão) e renúncia parcial não contam como saída.
- 20.203 processos do SCM não têm nenhuma substância registrada. Desses, 19.756 também não têm data de protocolo, e quase todos estão na fase de disponibilidade; só 120 foram protocolados desde 2020. Algum processo de terras raras pode estar entre eles.
- **Processos encerrados sem evento de decisão.** 254 processos inativos se encerraram sem nenhum evento que diga como terminaram: 10 na E1, 145 na E2, 98 na E3 e 1 na E4 (244 deles da coorte até 2009). O cálculo os conta como "outro encerramento", na data do último evento que não seja de arquivo físico. Em muitos, o último registro é o relatório final protocolado (62 na E3) seguido da destruição do processo físico. O resultado da análise do relatório (aprovado, não aprovado ou arquivado) não está no SCM. Por isso, na E3, a aprovação e a não aprovação da coorte até 2009 podem estar subestimadas, e "outro encerramento" reúne casos que não dá para separar.
- O código 244 (recurso negado) não diz qual decisão foi recorrida, e o texto do evento, que poderia dizer, contém nomes de pessoas e não é lido.
- Processo não é mina: "avançar" é passar de fase no papel, não produzir.
- E5 e E4 têm n pequeno (82 e 124). Por isso as porcentagens vêm sempre com o n.
