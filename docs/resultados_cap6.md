# Capítulo 6 — Limites e próximos passos

Este capítulo não traz cálculo novo. Reúne as respostas dos capítulos 1 a 5 e o que pesa contra cada uma. Dados da ANM: SCM com corte em 15/12/2026 e SIGMINE de 14/12/2026.

## Em resumo

Quem controla as áreas de terras raras no Brasil, em que fase estão e quantas coincidem com territórios protegidos?

| Pergunta | Resposta | Principal limite |
|---|---|---|
| **Em que fase estão?** | Quase todas no começo. Dos 4.382 processos ativos, 3.517 (80,3%) têm autorização de pesquisa e 720 (16,4%) estão em requerimento de pesquisa ou em disponibilidade. Só 28 (0,6%) são concessões de lavra. (Cap. 2) | A fase é a do papel. Ela não diz se há trabalho no terreno. |
| **Quem controla?** | Pelo menos 27,7% dos 3.832 processos de empresas têm controladora estrangeira confirmada. A Austrália lidera entre as controladoras estrangeiras, com 659 processos. (Cap. 4) | Em 70,4% dos processos de empresas, a controladora é desconhecida. |
| **Quantas coincidem com territórios protegidos?** | 382 (8,7%), dos quais 210 só com Área de Proteção Ambiental (APA). Com terra indígena, proteção integral ou quilombo são 72 (1,6%). (Cap. 5) | As bases de terras indígenas e de quilombos estão incompletas. O resultado é um mínimo. |

## 1. O que os dados não permitem dizer

- **Que há uma mina.** Processo é um pedido ou um título na ANM. Nem a concessão de lavra prova que há produção.
- **Que a área é só de terras raras.** A substância pode ser secundária. No SIGMINE, a terra rara é a principal em 3.090 dos 4.382 processos.
- **Que há ilegalidade ou dano.** Coincidir com um território é posição no mapa.
- **Quantos grupos econômicos existem.** CNPJ não é grupo: a mesma controladora pode ter vários.

## 2. Limites que mais pesam

| Limite | Tamanho | O que muda na leitura | Cap. |
|---|---|---|---|
| Processos sem substância, protocolados desde 2020 | 120 | É o grupo que pode esconder pedidos recentes de terras raras. | 3 |
| Processos sem substância e sem data de protocolo | 19.756 | Em quase todos os casos (19.684) são áreas em disponibilidade, isto é, que voltaram para a ANM oferecer de novo. Pouco afetam a conta de pedidos recentes. | 3 |
| Controladora desconhecida | 70,4% dos processos de empresas | Os 27,7% estrangeiros são um piso. O restante não é "brasileiro": não se sabe. | 4 |
| Encerrados sem evento de decisão | 254 processos | Não se sabe como terminaram. Aprovações e recusas antigas podem estar subestimadas. | 3 |
| Alvarás vencidos sem próximo passo | 69 a 91 processos | O número depende do critério, e não prova irregularidade. | 3 |
| Poucas concessões | 28 | Um único caso muda o percentual em 3,6 pontos. | 2 a 5 |
| Bases de territórios incompletas | Quilombos só até 21/03/2024; terras indígenas em estudo, só 8 com polígono | As coincidências são um mínimo. | 5 |
| Coincidências só com APA | 210 dos 382 | Ficam separadas das demais, porque a APA costuma abranger cidades e terras privadas. Sem elas são 172 (3,9%). | 5 |
| Processos sem polígono | 6, sendo 2 concessões (831.883/2025 e 082.001/1937) | Não se sabe se coincidem com algum território. | 5 |
| O SIGMINE traz uma substância por polígono, sem CNPJ nem município | Toda a base | Sozinho, não mostra substâncias secundárias nem quem é o titular. Por isso a contagem vem do SCM, e o SIGMINE dá só a geometria. | 2 e 5 |
| Produção de 2025 sem número único | 40 t, 325,8 t ou 2.000 t | Depende da fonte. O projeto mostra as três e não escolhe uma. | 1 |

Sobre as duas primeiras linhas: 20.203 processos do SCM não têm nenhuma substância registrada. Desses, 19.756 também não têm data de protocolo, e quase todos estão na fase de disponibilidade; só 120 foram protocolados desde 2020. Algum processo de terras raras pode estar entre eles.

A lista completa de limites está no fim de cada capítulo.

## 3. O que foi conferido e o que não foi

**Conferido**
- **Contagens de referência:** refeitas dos arquivos brutos por `src/00_conferencia.py`, que para com erro se alguma não bater.
- **Tempo parado:** 10 processos comparados pelo autor com o Cadastro Mineiro da ANM; os 10 bateram. O cálculo foi comparado com uma biblioteca estatística, com diferença de até 0,01 ponto percentual.
- **Alvarás vencidos:** um segundo cálculo, em SQL, deu 66 em vez de 69. Os 3 de diferença foram explicados.
- **Territórios:** um segundo caminho de cálculo deu os mesmos totais.
- **Dados pessoais:** `src/99_privacidade.py` procura nomes e CPFs de pessoas físicas nos arquivos publicados.

**Conferido só em parte**
- **Mapas 4 e 5 do capítulo 5** (832.384/2024 e 880.077/2025): conferidos só pela forma. O desenho dos processos bate com o mapa da ANM, mas a divisa com o parque não foi vista, porque a camada de unidades de conservação estava desligada.
- **Ponto da concessão da Serra Verde** (teste de distância do capítulo 5): não foi visto no mapa da ANM.
- **Reserva de 21 milhões de toneladas (USGS, edição de 2025):** vista só em trecho de resultado de busca.

**Não conferido**
- **Base aberta de produção da ANM:** recusou a conexão. Por isso a diferença entre 40 t e 325,8 t continua sem explicação oficial.
- **CBMM:** o certificado de segurança do site falhou, e a página não foi aberta. A controladora ficou como "não identificado".

**Uso de IA.** Os scripts, as consultas e os textos foram feitos com o Claude, um assistente de IA. O autor definiu as perguntas, aprovou as regras e cada etapa e fez as conferências indicadas como dele. Houve vários erros ao longo do projeto, corrigidos e registrados em `docs/diario.md`:

- **Eventos:** alguns códigos da ANM estavam na classificação errada.
- **Ordenação:** em empates, a ordem dos resultados podia mudar de uma rodada para outra.
- **Comex Stat:** arquivos chamados de "ano" tinham só janeiro a novembro.
- **Quilombos:** datas lidas no formato errado faziam a base parecer terminar em 2023, e não em março de 2024.
- **Processos sem substância (o mais recente, 19/12/2026):** a contagem de 19.876 "desde 2020" misturava os 120 recentes com os 19.756 sem data de protocolo.

## 4. Próximos passos

1. **Atualizar os dados** e comparar com o corte de 15/12/2026: quantos processos mudaram de fase, saíram ou entraram.
2. **Acompanhar a Lei 15.506/2026:** se as terras raras entrarem na lista do conselho (CIMCE), a pesquisa passa a ter limite de 10 anos (capítulo 1).
3. **Ampliar a pesquisa de controladoras** além das 56 raízes de CNPJ já pesquisadas.
4. **Trocar a base de quilombos** quando sair uma versão oficial mais nova com polígonos.
5. **Perguntar à ANM** por que a produção de 2025 aparece como 325,8 t e depois como 40 t.

## 5. Como refazer

Os arquivos brutos e os endereços estão em `docs/dicionario_dados.md`, e as regras, em `docs/regras.md`. Os scripts ficam em `src/` e rodam nesta ordem:

1. `04_baixar_receita.py`, só na primeira vez
2. `01_tratamento.py`
3. `04_receita_filtrar.py`
4. `02_consultas.py`
5. `03_eventos_classificacao.py`
6. `03_tempo_parado.py`
7. `03_alvara_vencido.py`
8. `04_comex.py`
9. `04_controladoras.py`
10. `05_territorios.py`
11. `05_mapas.py`
12. `99_privacidade.py`
13. `00_conferencia.py`

A ANM atualiza as bases. Com um arquivo mais novo, as contagens mudam, e `00_conferencia.py` vai acusar a diferença em relação a este corte.
