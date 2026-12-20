# Receita de montagem do painel "Terras raras no Brasil" (10 páginas)

Tamanho de cada página: 16:9, 1280 × 720. Os números de posição abaixo são x, y, largura e altura nessa grade. Autor: Pedro Christo.

## 1. Preparar o arquivo (uma vez)

1. Abra `powerbi\terras_raras.pbip` (junção já criada) e salve uma cópia de trabalho do painel, fora do repositório, como `terras_raras_painel.pbix`. O `.pbix` vai para o GitHub Release, não para o repositório.
2. **Tema:** Exibir → Temas → Procurar temas → `tema_terras_raras.json`. Ele liga cores de dados, remove título, borda, sombra e legenda dos visuais, esconde o eixo de valores e as linhas de grade das barras. Se algo não pegar, formate à mão como na seção 3.
3. **Tamanho da página:** Formatar página → Configurações da tela → Tipo "16:9".
4. **Mapa de formas:** Arquivo → Opções → Recursos de visualização → "Mapa de formas" (reiniciar). Detalhes em `docs/powerbi_modelo.md`, seção "Mapas".
5. Crie 10 páginas com estes nomes e ordem: `00_inicio`, `01_mundo`, `02_fases`, `03_tempo`, `04_controle`, `05_onde`, `06_territorios`, `07_mercado`, `08_conclusao`, `09_metodo`.

## 2. Fundo e abas (em cada página)

1. **Fundo:** Formatar página → Plano de fundo da tela → Imagem → `fundos/fundo_<página>.png`; Ajuste = "Ajustar"; Transparência = 0%. Plano de fundo da página (cor) = `#F7F0EC`.
2. **Abas:** o fundo já traz o desenho das 10 abas, com a aba ativa sublinhada. Falta o clique. Para cada linha de `abas.json`, insira Botões → **Em branco**, ponha x, y, largura e altura da linha e, em Ação, Tipo = **Navegação de página**, Destino = a página da linha. Deixe preenchimento, borda e sombra desligados. Dica: crie os 10 botões em uma página, copie e cole nas outras e só mude a ação do botão da própria página para "Nenhuma".
3. Cada página tem 10 botões de aba, mais os visuais da seção 4 (no máximo 2 a 3 por página).

## 3. Formatação comum dos gráficos de barras

Visual: **Gráfico de barras empilhadas** (barras horizontais), uma série só.

- Título, legenda, borda, plano de fundo: desligados. Eixo de valores: desligado. Linhas de grade: desligadas.
- Eixo das categorias: Segoe UI 12, cor `#283D3B`, sem título. Espaço interno entre as barras: cerca de 45%.
- Rótulos de dados: ligados, Segoe UI 12, cor `#5C6A67`, posição "Fora da extremidade".
- Cor das barras: `#197278`. A barra de destaque da página vai em `#C44536` (Barras → Cores → por categoria, ou Mostrar tudo → escolher a categoria). O rótulo de dados da barra de destaque também vai em `#C44536`, em negrito.
- Ordem: decrescente pelo valor, exceto onde a página diz outra.
- Anotações do tipo "← fase em que a lavra é autorizada": caixa de texto, Segoe UI 12, cor `#5C6A67`.

Cores de apoio: `#283D3B` títulos e rótulos; `#5C6A67` texto secundário; `#C44536` só destaque; `#197278` barras e links; `#E2D3CA` filetes.

## 4. Visuais por página

Estado: **modelo** = já existe no modelo (25 tabelas, 77 medidas) e foi testado no Desktop pelo Claude Code; **manual** = faz-se à mão na página.

### 00_inicio, 08_conclusao, 09_metodo
Só o fundo e os 10 botões. Os números são texto fixo do fundo e já foram conferidos contra a base (`docs/painel_conferencia.md`).

### 01_mundo
| Visual | Posição | Campos | Estado |
|---|---|---|---|
| Barras (reservas por país) | 413, 227, 840, 360 | Eixo: `Países[País]`; Valores: `Reservas (t)`; filtro do visual: Tipo de linha = USGS, só os 8 países da página, em ordem decrescente. Brasil em `#C44536`. Rótulos em milhões: Unidades de exibição = Milhões | modelo |

A nota da ANM (11,5 milhões de t) fica no texto do fundo, não no gráfico. Os países que não informam reserva ficam fora.

### 02_fases
| Visual | Posição | Campos | Estado |
|---|---|---|---|
| Barras (6 fases) | 373, 227, 880, 348 | Eixo: `Totais de território e cobertura[Item]` (ou a tabela de totais das fases; use o nome que o `docs/painel_conferencia.md` indicar), filtro Grupo = fases; Valores: `Processos por fase (publicado)`. Barras: Autorização de pesquisa 3.517; Requerimento de pesquisa e disponibilidade 720; Requerimento de lavra e apto para disponibilidade 73; Direito de requerer a lavra 37; Concessão de lavra 28 (`#C44536`); Outras fases 7. Soma 4.382 | modelo |
| Caixa de texto | ao lado da barra "Concessão de lavra", cerca de 835, 465 | "← fase em que a lavra é autorizada" | manual |

As fases pequenas ficam agrupadas para proteger pessoas físicas. O 28 é a exceção declarada em `docs/regras.md` §3.

### 03_tempo
| Visual | Posição | Campos | Estado |
|---|---|---|---|
| Barras (4 situações dos 664 alvarás vencidos) | 413, 250, 840, 257 | Eixo: `Item` da tabela de totais, Grupo = alvarás vencidos; Valores: `Alvarás vencidos, por situação (publicado)`. 301 relatório final entregue ou decidido; 208 prorrogação pendente; 86 saída registrada, sem relatório; 69 sem relatório, saída nem prorrogação (`#C44536`). Soma 664 | modelo |
| Caixa de texto | ao lado da barra de 69 | "← o que o título chama de "sem próximo passo"" | manual |

### 04_controle
| Visual | Posição | Campos | Estado |
|---|---|---|---|
| Barras (processos de empresas por país da controladora) | 413, 227, 840, 355 | Eixo: `Item`, Grupo = país da controladora; Valores: `Processos por país da controladora (publicado)`. Base 3.832: Controladora desconhecida 2.697 (`#197278`); Austrália 659, Estados Unidos 284, Ilhas Marshall 71, Canadá 44, Países Baixos 5 (todas `#C44536`, as estrangeiras); Brasil (entes públicos) 66 e Sem controlador único declarado 6 (`#197278`). País é o de **registro** da controladora | modelo |

Use a medida nova para "desconhecida" (2.697). A medida `Controladora desconhecida` dá 2.632, porque conta só os 3.767 detalhados.

### 05_onde
| Visual | Posição | Campos | Estado |
|---|---|---|---|
| Mapa de formas (por UF) | 393, 210, 380, 363 | Localização: `Processos por UF[Código IBGE]`; Saturação da cor: `Processos atribuídos à UF`; filtro: Tipo de linha = UF. Mapa personalizado `powerbi\mapas\uf_2025.json` (chave `codigo_ibge`). Faixas e cores: ver abaixo | modelo (o mapa precisa ser testado no Desktop) |
| Barras (8 municípios) | 777, 237, 475, 337 | Eixo: `Processos por município[Município]` (junto com a UF, no rótulo); Valores: `Processos atribuídos ao município`; filtro: Tipo de linha = município e Top 8 por valor. Jequié em `#C44536` | modelo |

Cores do mapa (Cores de dados → Regras ou por faixa): sem processo ou somado `#E2D3CA`; 1 a 49 `#D6DDDB`; 50 a 149 `#9EBEBE`; 150 a 499 `#5C989B`; 500 ou mais `#197278`. Os rótulos BA, MG e GO do desenho são caixas de texto opcionais sobre o mapa.

### 06_territorios
| Visual | Posição | Campos | Estado |
|---|---|---|---|
| Barras (coincidências por tipo de território) | 413, 240, 840, 333 | Eixo: `Item`, Grupo = tipos de território; Valores: `Coincidem, por tipo de território (publicado)`. Seis barras: Qualquer território 382 (`#C44536`); Toca APA, com ou sem outro 234; UC de uso sustentável, sem APA e RPPN 85; Quilombo 53; Terra indígena e UC de proteção integral 19; RPPN 16 | modelo |

As barras não somam 382, porque um processo pode coincidir com mais de um tipo; a nota do fundo explica. A tabela "Território" saiu do modelo (para não expor células pequenas de pessoa física): não há mais medida por tipo e distância.

### 07_mercado
Três gráficos de duas barras (2025 em `#197278`, 2026 em `#C44536`), sem título; os títulos dos blocos estão no fundo.
| Visual | Posição | Campos | Estado |
|---|---|---|---|
| Barras: peso exportado (t) | 420, 245, 833, 69 | Eixo: `Ano da exportação[Ano]` (2025 e 2026); Valores: `Peso comercializado (t)`; filtros: NCM = 28469090, Fluxo = exportação | modelo |
| Barras: valor exportado (US$ mi) | 420, 349, 833, 69 | Valores: `Valor comercializado (US$ milhões)`; mesmos filtros | modelo |
| Barras: destino do peso | 420, 453, 833, 68 | Eixo: Ano; Valores: `Parte do país principal no peso (%)`; rótulo "China 99,8%" e "Estados Unidos 92,6%" com País principal como detalhe do rótulo | modelo (o rótulo com o nome do país é manual) |

O 28.603 US$/t e o 1.263 t de ímãs são texto do fundo; `Valor médio (US$ por tonelada)` e `Ímãs importados, inclui ímãs sem terras raras (t)` conferem esses números.

## 5. Pendências

1. **Fases, Tempo, Controle e Territórios** já têm medidas no modelo (commits locais). Se o seu `.pbip` estava aberto antes, feche **sem salvar**, abra de novo e clique em **Atualizar**.
2. **Onde:** o mapa por município (861) pode entrar depois, em uma página extra. O painel usa o mapa por UF.
3. **Fase 8:** limpar o histórico do Git, escanear antes do primeiro push e apagar os backups.

## 6. Conferência final no Power BI

- [ ] Nenhum visual tem título próprio, borda, sombra ou legenda (exceto o mapa).
- [ ] Os 10 botões de aba navegam para a página certa em todas as páginas.
- [ ] Os números do fundo batem com os do modelo (`docs/painel_conferencia.md`); cartões e gráficos conferem com as medidas listadas acima.
- [ ] Barras de destaque e rótulos em `#C44536`; as demais em `#197278`.
- [ ] A tela fica legível em "Ajustar à página" no Power BI Service.
- [ ] Nenhum nome ou número de processo de pessoa física aparece em dica de ferramenta, tabela ou visual.
- [ ] Se você adicionar uma segmentação por município, titular ou substância, ponha também um cartão com a medida `Aviso de cobertura`.
