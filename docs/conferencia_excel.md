# Conferência em Excel

Gerado por `src/06_excel.py`. Recalculado de forma automática no Excel instalado na máquina do autor.

> **O que esta conferência cobre.** A base vem dos arquivos já tratados pelo projeto, e as marcações de território vêm do cálculo geométrico do capítulo 5. O Excel confere a contagem, não o tratamento nem a geometria.

O número publicado fica em outra coluna, só para comparar. O tempo parado (capítulo 3) não entra.

## Resultado

- **Planilha completa:** 26 de 26 números batem; nas tabelas, 24 de 24 linhas; 0 células com erro de fórmula.
- **Planilha pública:** 12 de 12 números batem e 14 ficam só na versão completa; nas tabelas, 14 de 14 linhas; 0 células com erro de fórmula.
- Os números conferidos nas duas planilhas são iguais.

| Nº | Cap. | O que é | Publicado | Excel, completa | Excel, pública | Resultado na completa |
|---:|---:|---|---:|---:|---:|---|
| 1 | 2 | Processos ativos | 4.382 | 4.382 | 4.382 | bate |
| 2 | 2 | Fase: Autorização de Pesquisa | 3.517 | 3.517 | 3.517 | bate |
| 3 | 2 | Fase: Requerimento de Pesquisa e Disponibilidade | 720 | 720 | 720 | bate |
| 4 | 2 | Fase: Requerimento de Lavra e Apto para Disponibilidade | 73 | 73 | só na versão completa | bate |
| 5 | 2 | Fase: Direito de Requerer a Lavra | 37 | 37 | 37 | bate |
| 6 | 2 | Fase: Concessão de Lavra | 28 | 28 | só na versão completa | bate |
| 7 | 2 | Fase: outras | 7 | 7 | 7 | bate |
| 8 | 2 | % abertos de 2023 a 2026 | 82 | 82 | só na versão completa | bate |
| 9 | 2 | Processos de pessoa jurídica | 3.832 | 3.832 | só na versão completa | bate |
| 10 | 2 | Processos de pessoa física | 550 | 550 | só na versão completa | bate |
| 11 | 2 | CNPJs distintos (pela raiz) | 432 | 432 | só na versão completa | bate |
| 12 | 2 | % dos processos com os 10 maiores titulares | 26 | 26 | 26 | bate |
| 13 | 2 | Terra rara é a substância principal | 3.090 | 3.090 | só na versão completa | bate |
| 14 | 4 | % com controladora estrangeira, pelo registro | 27,7 | 27,7 | só na versão completa | bate |
| 15 | 4 | % com controladora estrangeira, pela sede | 25,9 | 25,9 | só na versão completa | bate |
| 16 | 4 | % com controladora desconhecida | 70,4 | 70,4 | só na versão completa | bate |
| 17 | 4 | Processos com controladora da Austrália | 659 | 659 | 659 | bate |
| 18 | 4 | Concessões: controladora estrangeira | 8 | 8 | 8 | bate |
| 19 | 4 | Concessões: ente público brasileiro | 4 | 4 | 4 | bate |
| 20 | 4 | Concessões: sem controlador único | 1 | 1 | 1 | bate |
| 21 | 4 | Concessões: controladora desconhecida | 15 | 15 | só na versão completa | bate |
| 22 | 5 | Coincidem com algum território | 382 | 382 | 382 | bate |
| 23 | 5 | Coincidem só com APA | 210 | 210 | só na versão completa | bate |
| 24 | 5 | Coincidem, sem contar APA | 172 | 172 | só na versão completa | bate |
| 25 | 5 | Coincidem com TI, proteção integral ou quilombo | 72 | 72 | só na versão completa | bate |
| 26 | 5 | Processos sem polígono | 6 | 6 | 6 | bate |

## Tabelas refeitas

| Tabela | Linhas que batem, completa | Linhas que batem, pública |
|---|---:|---:|
| Tabela 1. Processos por fase e coincidência com territórios (CONT.SES) | 7 de 7 | 7 de 7 |
| Tabela 2. Processos por ano de protocolo (SOMARPRODUTO) | 9 de 9 | só na versão completa |
| Tabela 3. Processos de empresas por país de registro da controladora (SOMARPRODUTO) | 8 de 8 | 7 de 7 |

## Duas versões

- **Completa:** fica só no computador do autor. Uma linha por processo, todos com número.
- **Pública:** vai como Release do GitHub, fora do repositório. Os 615 processos de pessoas físicas, empresários individuais e empresas cuja razão social é o nome de uma pessoa não aparecem um a um. Estão somados em 7 linhas, por fase, faixa de ano e coincidência com algum território. A menor linha tem 6 processos (mínimo exigido: 5).
- **O que se perde na pública:** os números que dependem de detalhe dessas linhas, como os 72 que coincidem com terra indígena, proteção integral ou quilombo, aparecem como "só na versão completa". Quem quiser conferi-los precisa refazer a base com os scripts do projeto.
- **Território na pública:** a aba Base traz quatro agrupamentos (algum território, sem contar APA, só APA, e terra indígena, proteção integral ou quilombo), sem dizer o tipo em cada processo. Os totais por tipo estão no capítulo 5.
- **Limite da proteção:** o Cadastro Mineiro é público. Somar as linhas tira o detalhe desta planilha, mas não impede que alguém refaça a base a partir da fonte oficial.
- `src/99_privacidade.py` verifica também a planilha pública.

### Linhas agregadas da versão pública

| Fase | Faixa do ano de protocolo | Coincide com algum território | Processos |
|---|---|---|---:|
| Apto para Disponibilidade, Concessão de Lavra e Requerimento de Lavra | até 2019 | não | 6 |
| Autorização de Pesquisa | até 2019 | não | 24 |
| Autorização de Pesquisa | 2020 a 2026 | não | 378 |
| Autorização de Pesquisa | todos os anos | sim | 39 |
| Requerimento de Pesquisa e Disponibilidade | 2020 a 2026 | não | 143 |
| Requerimento de Pesquisa e Disponibilidade | até 2019 | sim | 7 |
| Requerimento de Pesquisa e Disponibilidade | 2020 a 2026 | sim | 18 |
