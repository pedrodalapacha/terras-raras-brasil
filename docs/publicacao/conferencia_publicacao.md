# Conferência dos números publicados

Cobre os textos da Fase 8, parte A: `README.pt.md`, `README.en.md`, os currículos e os posts. Conferido em 20/12/2026.

**Como foi conferido:** cada número foi recalculado a partir da base tratada ou da tabela indicada e comparado com o texto. Quando ele está na planilha de conferência, a linha da aba Conferência aparece na terceira coluna. "Só completa" quer dizer que o número só é recalculado na planilha completa, que não é publicada.

## Processos, fases e controle

| Número | Fonte (arquivo ou medida) | Planilha | Conferido? |
|---|---|---|---|
| 4.382 processos ativos | `processos_tr.parquet`; `c2_01_visao_geral.csv` | 1 | Sim |
| 80,3% com autorização de pesquisa (3.517) | `c2_02_fases.csv` | 2 | Sim |
| 28 concessões de lavra (0,6%) | `c2_02_fases.csv` | 6, só completa | Sim |
| 82% abertos entre 2023 e 2026 (3.595) | `c2_03_ano_protocolo.csv` | 8, só completa | Sim |
| 3.832 processos de pessoa jurídica | `c2_08_tipo_titular.csv` | 9, só completa | Sim |
| 432 empresas (raízes de CNPJ) | `c2_08_tipo_titular.csv` | 11, só completa | Sim |
| 70,4% com controladora desconhecida (2.697 de 3.832) | `docs/controladoras_pais.csv` | 16, só completa | Sim |
| 27,7% com controladora estrangeira confirmada (1.063 de 3.832) | `docs/controladoras_pais.csv`, por país de registro | 14, só completa | Sim |
| 56 empresas pesquisadas | `docs/controladoras.csv`, número de linhas | — | Sim |

## Territórios

| Número | Fonte (arquivo ou medida) | Planilha | Conferido? |
|---|---|---|---|
| 382 processos coincidem (8,7%) | `c5_faixas.csv` | 22 | Sim |
| 210 coincidem só com APA | `c5_combinacoes.csv` | 23, só completa | Sim |
| 0 de 26 concessões com polígono | `cap5_processos.parquet`; `c7_07_totais_painel.csv`, linha 9 | — | Sim |
| 2 concessões sem polígono | `c7_07_totais_painel.csv`, linha 10 | — | Sim |
| 6 processos sem polígono | `c5_faixas.csv` | 26 | Sim |
| Quilombos até 21/03/2024 | `docs/dicionario_dados.md`; capítulo 5 | — | Só no documento; a base não foi relida agora |

## Comércio exterior (código 2846.90.90, janeiro a novembro)

| Número | Fonte (arquivo ou medida) | Planilha | Conferido? |
|---|---|---|---|
| 679 t em 2025 e 455 t em 2026 | `c7_02_exportacao_valor.csv` (679,072 e 455,303) | — | Sim |
| 99,8% para a China em 2025 | `c7_03_exportacao_destino.csv` | — | Sim |
| 92,6% para os Estados Unidos em 2026 | `c7_03_exportacao_destino.csv` | — | Sim |
| "Quase toda em um único mês": das 421 t enviadas aos Estados Unidos de janeiro a novembro de 2026 (92,6% das 455,3 t), 399 t saíram em novembro; até outubro, 22 t. As 399 t são 87,7% das 455,3 t do ano | 421 t: `c7_03_exportacao_destino.csv` (421,444); 399 t: capítulo 4, sem tabela mensal no repositório | — | Sim: 421 t e 455 t no arquivo; 399 t em consulta nova à API do Comex Stat em 20/12/2026 (399,425 t) |

## Projeto

| Número | Fonte (arquivo ou medida) | Planilha | Conferido? |
|---|---|---|---|
| 26 de 26 números batem no Excel | `docs/conferencia_excel.md`; planilha completa | 1 a 26 | Sim. Na pública, 12 batem e 14 ficam só na completa |
| 25 tabelas e 77 medidas | arquivos `.tmdl` em `powerbi/terras_raras.SemanticModel/` | — | Sim |
| Dez páginas | `powerbi/terras_raras.Report/definition/pages/` | — | Sim |
| 17 elementos e uso em ímãs | Capítulo 1, fonte [1] (ANM) | — | Só no documento; a fonte não foi relida agora |
| Python 3.14 | ambiente `.venv` | — | Sim |

## O que não foi conferido

- **Imagens do painel:** as dez de `powerbi/painel/prints/` foram tiradas pelo Pedro em 20/12/2026 e vistas uma a uma: sem nome de pessoa física, números iguais aos do painel. Os de Mundo e Controle foram tirados de novo para sair sem a etiqueta de nome de página.
- **Ordem completa dos scripts:** foi montada a partir do capítulo 6 e das instruções de cada script. Os arquivos existem, mas a sequência inteira não foi rodada do zero agora.
- **Link do repositório:** trocado por https://github.com/pedrodalapacha/terras-raras-brasil (mesmo usuário que aparece na página Método). O endereço só funciona depois do envio ao GitHub; não foi aberto.
- **Links do GitHub e do LinkedIn do autor:** não foram abertos.

O link da Repórter Brasil foi aberto em 20/12/2026 e leva à reportagem de 20/08/2026.
