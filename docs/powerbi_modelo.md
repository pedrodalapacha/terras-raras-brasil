# Modelo do Power BI

O projeto está em `powerbi/terras_raras.pbip`, com as tabelas, as relações e as medidas prontas e as dez páginas do painel montadas. Usa só a base pública: 3.767 processos de empresas em detalhe e 615 processos protegidos, que aparecem somados em 7 linhas.

## Como abrir

1. Gere a pasta de dados: `python src/07_powerbi.py` e depois `python src/99_privacidade.py`.
2. O modelo lê os arquivos em `C:\terras-raras-brasil\data\powerbi\`. Para não gravar um caminho pessoal no projeto, ligue esse endereço à pasta real. No PowerShell, na raiz do repositório:

   ```powershell
   New-Item -ItemType Directory -Force C:\terras-raras-brasil\data
   New-Item -ItemType Junction -Path C:\terras-raras-brasil\data\powerbi -Target "$PWD\data\powerbi"
   ```

3. Abra `powerbi/terras_raras.pbip` no Power BI Desktop e clique em **Atualizar**.

Também dá para trocar o parâmetro `PastaDados` (Transformar dados → Editar parâmetros), com a barra no fim. Nesse caso, o caminho fica gravado no projeto e no `.pbix`: volte ao valor original antes do commit e antes de publicar.

## Aviso na tela

Os filtros por município, titular ou substância valem só para os 3.767 processos detalhados.

| Medida | Onde pôr | O que mostra |
|---|---|---|
| `Aviso de cobertura` | Cartão fixo, perto dos filtros, em toda página com filtro por município, titular ou substância | "Os filtros por município, titular ou substância valem só para os 3.767 processos detalhados. Outros 615 (…) aparecem só somados, para proteger dados pessoais." |
| `Aviso de filtro` | Cartão perto dos totais | Texto que muda com a seleção e diz quantos detalhados atendem ao filtro |

- `Processos (total)` soma detalhados e protegidos. Só muda com fase agrupada, faixa do ano e coincidência com território.
- `Processos detalhados` muda com todos os filtros.
- As medidas com "(publicado)" são os números fechados dos capítulos e não mudam com filtro.
- Bioma, exportação, desfechos e alvarás são tabelas de totais: não respondem aos filtros de processo. Convém dizer isso na página.
- 39 processos protegidos que coincidem com território não têm faixa do ano publicada. Por isso, a coincidência em percentual fica em branco quando há filtro de ano.

## Arquivos que entram

| Arquivo | Por que entra |
|---|---|
| `terras_raras_conferencia_publica.xlsx` | Base pública da Fase 6, já sem pessoa física, empresário individual e empresa com nome de pessoa |
| `c2_01_visao_geral.csv` | uma linha só, com os totais do país (área, UFs e municípios) |
| `c3_06_composicao_100.csv` | percentuais de 5 mil protocolos, sem fase atual, titular nem lugar |
| `c3_08_alvara_vencido_funil.csv` | totais da autorização de pesquisa; o menor número não é de pessoa física nem de empresário individual |
| `c3_09_alvara_vencido_faixas.csv` | totais por tempo de vencido; os números menores que 5 são de empresas |
| `c4_comex_mesmo_periodo_pais.csv` | exportação do Comex Stat, que não traz titular nem processo |
| `c4_comex_mesmo_periodo_uf.csv` | exportação do Comex Stat, que não traz titular nem processo |
| `c5_biomas.csv` | totais por bioma; o menor (Pantanal, 2) é de empresas, e o bioma não existe na planilha pública |
| `c7_01`, `c7_02`, `c7_04`, `c7_05` e `c7_06` | dados das páginas Mundo, Mercado e Onde, já somados por país, produto, UF, município ou depósito |
| `c7_07_totais_painel.csv` | totais já publicados nos capítulos 2 a 5, um por linha |
| `c7_03_exportacao_destino.csv` | está na pasta, mas fora do modelo: repete Exportação por país |

Os outros CSVs ficam fora, porque repetem o que a base pública já responde ou trazem detalhe que o painel não usa. Nas tabelas publicadas, os grupos pequenos de pessoa física e empresário individual estão somados ou omitidos (`docs/regras.md` §3).

## Tabelas

| Tabela | O que é | Campos visíveis |
|---|---|---|
| Processos | Uma linha por processo de empresa publicado em detalhe (3.767). Não inclui os 615 protegidos, que estão somados em Protegidos. | Processo, Fase, Ano de protocolo, Terra rara é a principal (SIGMINE), Coincide, sem contar APA, Coincide só com APA, Coincide com TI, proteção integral ou quilombo |
| Protegidos | Os 615 processos de pessoas físicas, de empresários individuais e de empresas com nome de pessoa, só somados. Uma linha por combinação de fase agrupada, faixa do ano e coincidência; nenhuma tem menos de 5 processos. | (nenhum) |
| Fase | Fases agrupadas como na planilha pública. Filtra os processos detalhados e os protegidos. | Fase agrupada |
| Faixa do ano | Faixas do ano de protocolo. "Sem faixa publicada" são 39 processos protegidos que coincidem com território. | Faixa do ano de protocolo |
| Coincidência | sim ou não: se a área do processo coincide com algum território. Filtra os detalhados e os protegidos. | Coincide com algum território |
| Titular | Uma linha por raiz de CNPJ dos processos detalhados (413), com a controladora identificada no capítulo 4. | Raiz do CNPJ ou código, Titular, Controladora, País de registro da controladora, País da sede da controladora, Controle, pelo registro, Controle, pela sede |
| Localização | Uma linha por processo detalhado e município. Um processo em dois municípios tem duas linhas; as medidas contam processos, não linhas. | Município, UF |
| Substância | Uma linha por processo detalhado e substância de terras raras. As medidas contam processos, não linhas. | Substância |
| Números publicados | Números fechados dos capítulos (coluna Publicado da aba Conferência). Não respondem a filtro. | Capítulo, O que é |
| Visão geral | Uma linha com os totais do país (capítulo 2). | (nenhum) |
| Desfechos | Percentual dos pedidos em cada desfecho, 3 e 5 anos depois de entrar na etapa (capítulo 3, versão principal). Uma linha por etapa, prazo e desfecho; os desfechos de uma etapa e prazo somam 100. | Etapa, Descrição da etapa, Anos depois, Desfecho |
| Alvará vencido | Situação dos alvarás dos processos em autorização de pesquisa em 15/12/2026 (capítulo 3). As linhas se contêm umas às outras: nunca somar. | Situação |
| Tempo de vencido | Os 69 alvarás vencidos sem relatório, saída nem prorrogação pendente, por tempo de vencido. | Vencido há |
| Bioma | Processos por bioma (capítulo 5). Soma 4.376: 6 processos não têm polígono. Não cruza com as outras tabelas. | Bioma |
| Exportação por país | Exportação de janeiro a novembro de cada ano, por produto e país de destino (Comex Stat/MDIC). Peso do produto, não do teor de terras raras. | País de destino |
| Exportação por UF | Exportação de janeiro a novembro de cada ano, por produto e UF de origem (Comex Stat/MDIC). Peso do produto, não do teor de terras raras. | UF de origem |
| Produto exportado | Um código NCM por linha. Filtra as duas tabelas de exportação e Comércio por produto. | NCM, Produto, Produto (nome curto) |
| Ano da exportação | Anos do Comex Stat, sempre de janeiro a novembro. Filtra as duas tabelas de exportação e Comércio por produto. | Ano |
| Países | Reservas e produção por país (USGS 2026), com uma linha à parte para o Brasil na ANM. | Tipo de linha, País, Observação, Fonte |
| Comércio por produto | Exportação e importação de janeiro a novembro, por produto e ano, com o principal país e a principal UF. | Fluxo, País principal, UF principal, Observação, Fonte |
| Processos por UF | Processos já somados por UF, mais "outros estados" e uma linha para os 615 protegidos. | Código IBGE, UF, Estado, Tipo de linha, Observação |
| Processos por município | 296 municípios com 5 processos ou mais, 20 linhas de "outros municípios" e uma linha para os 615 protegidos. | Código IBGE, Município, UF, Tipo de linha, Observação |
| Recursos por região | Reservas, recursos, potencial e ocorrências, como cada publicação registra. Sem medida: os valores nunca se somam. | Todos, com categoria, unidade e base |
| Totais de território e cobertura | Trinta totais já publicados nos capítulos 2 a 5, um por linha, sem relação com as outras tabelas. Três grupos fecham um total: as quatro situações do alvará vencido (664), os oito países da controladora (3.832) e as seis fases (4.382). | Grupo, Item, Unidade, Observação, Fonte |
| Medidas | Todas as medidas do modelo. | (nenhum) |

## Relações

| De (muitos) | Para (um) | Campo | Filtro |
|---|---|---|---|
| Processos | Fase | Fase agrupada | um sentido |
| Protegidos | Fase | Fase agrupada | um sentido |
| Processos | Faixa do ano | Faixa do ano de protocolo | um sentido |
| Protegidos | Faixa do ano | Faixa do ano de protocolo | um sentido |
| Processos | Coincidência | Coincide com algum território | um sentido |
| Protegidos | Coincidência | Coincide com algum território | um sentido |
| Processos | Titular | Raiz do CNPJ ou código | um sentido |
| Localização | Processos | Processo | nos dois sentidos |
| Substância | Processos | Processo | nos dois sentidos |
| Exportação por país | Produto exportado | NCM | um sentido |
| Exportação por UF | Produto exportado | NCM | um sentido |
| Exportação por país | Ano da exportação | Ano | um sentido |
| Exportação por UF | Ano da exportação | Ano | um sentido |
| Comércio por produto | Produto exportado | NCM | um sentido |
| Comércio por produto | Ano da exportação | Ano | um sentido |

Localização e Substância filtram nos dois sentidos porque um processo tem várias linhas em cada uma. As medidas contam processos, não linhas.

## Medidas

Todas ficam na tabela `Medidas`, em pastas.

### 1 Totais

**Processos detalhados**: Processos de empresas publicados um a um. Responde a todos os filtros. Formato `#,##0`.

```dax
Processos detalhados =
COUNTROWS ( 'Processos' )
```

**Processos protegidos**: Processos de pessoas físicas, empresários individuais e empresas com nome de pessoa, só somados. Responde a fase agrupada, faixa do ano e coincidência. Formato `#,##0`.

```dax
Processos protegidos =
SUM ( 'Protegidos'[Quantidade de processos] )
```

**Processos (total)**: Detalhados + protegidos. Responde só a fase agrupada, faixa do ano e coincidência; ignora os filtros que os protegidos não têm. Formato `#,##0`.

```dax
Processos (total) =
VAR _detalhados =
    CALCULATE (
        [Processos detalhados],
        // tira os filtros que só existem nos detalhados e devolve os três que valem para os dois grupos
        REMOVEFILTERS ( 'Localização' ),
        REMOVEFILTERS ( 'Substância' ),
        REMOVEFILTERS ( 'Processos' ),
        VALUES ( 'Fase'[Fase agrupada] ),
        VALUES ( 'Faixa do ano'[Faixa do ano de protocolo] ),
        VALUES ( 'Coincidência'[Coincide com algum território] )
    )
RETURN
    _detalhados + [Processos protegidos]
```

**Processos detalhados (% do total)**: Quanto do total aparece em detalhe. Formato `0.0%`.

```dax
Processos detalhados (% do total) =
DIVIDE ( [Processos detalhados], [Processos (total)] )
```

**Área requerida (milhões de ha) (total)**: Número fechado do capítulo 2. Não responde a filtro. Formato `#,##0.00`.

```dax
Área requerida (milhões de ha) (total) =
MAX ( 'Visão geral'[Área requerida (milhões de ha)] )
```

**UFs com processo (total)**: Número fechado do capítulo 2. Não responde a filtro. Formato `#,##0`.

```dax
UFs com processo (total) =
MAX ( 'Visão geral'[UFs com processo] )
```

**Municípios com processo (total)**: Número fechado do capítulo 2. Não responde a filtro. Formato `#,##0`.

```dax
Municípios com processo (total) =
MAX ( 'Visão geral'[Municípios com processo] )
```

### 2 Números publicados

**Concessões de lavra (publicado)**: Número fechado do capítulo, com os protegidos. Não responde a filtro. Formato `#,##0`.

```dax
Concessões de lavra (publicado) =
CALCULATE (
    MAX ( 'Números publicados'[Publicado] ),
    REMOVEFILTERS ( 'Números publicados' ),
    'Números publicados'[O que é] = "Fase: Concessão de Lavra"
)
```

**Requerimentos de lavra e aptos para disponibilidade (publicado)**: Número fechado do capítulo, com os protegidos. Não responde a filtro. Formato `#,##0`.

```dax
Requerimentos de lavra e aptos para disponibilidade (publicado) =
CALCULATE (
    MAX ( 'Números publicados'[Publicado] ),
    REMOVEFILTERS ( 'Números publicados' ),
    'Números publicados'[O que é] = "Fase: Requerimento de Lavra e Apto para Disponibilidade"
)
```

**Processos de empresas (publicado)**: Número fechado do capítulo, com os protegidos. Não responde a filtro. Formato `#,##0`.

```dax
Processos de empresas (publicado) =
CALCULATE (
    MAX ( 'Números publicados'[Publicado] ),
    REMOVEFILTERS ( 'Números publicados' ),
    'Números publicados'[O que é] = "Processos de pessoa jurídica"
)
```

**Processos de pessoas físicas (publicado)**: Número fechado do capítulo, com os protegidos. Não responde a filtro. Formato `#,##0`.

```dax
Processos de pessoas físicas (publicado) =
CALCULATE (
    MAX ( 'Números publicados'[Publicado] ),
    REMOVEFILTERS ( 'Números publicados' ),
    'Números publicados'[O que é] = "Processos de pessoa física"
)
```

**Abertos de 2023 a 2026 (publicado) (%)**: Número fechado do capítulo, com os protegidos. Não responde a filtro. Formato `0%`.

```dax
Abertos de 2023 a 2026 (publicado) (%) =
CALCULATE (
    MAX ( 'Números publicados'[Publicado] ),
    REMOVEFILTERS ( 'Números publicados' ),
    'Números publicados'[O que é] = "% abertos de 2023 a 2026"
) / 100
```

**Controle estrangeiro, pelo registro (publicado) (%)**: Número fechado do capítulo, com os protegidos. Não responde a filtro. Base: 3.832 processos de empresas. Formato `0.0%`.

```dax
Controle estrangeiro, pelo registro (publicado) (%) =
CALCULATE (
    MAX ( 'Números publicados'[Publicado] ),
    REMOVEFILTERS ( 'Números publicados' ),
    'Números publicados'[O que é] = "% com controladora estrangeira, pelo registro"
) / 100
```

**Controle estrangeiro, pela sede (publicado) (%)**: Número fechado do capítulo, com os protegidos. Não responde a filtro. Base: 3.832 processos de empresas. Formato `0.0%`.

```dax
Controle estrangeiro, pela sede (publicado) (%) =
CALCULATE (
    MAX ( 'Números publicados'[Publicado] ),
    REMOVEFILTERS ( 'Números publicados' ),
    'Números publicados'[O que é] = "% com controladora estrangeira, pela sede"
) / 100
```

**Controladora desconhecida (publicado) (%)**: Número fechado do capítulo, com os protegidos. Não responde a filtro. Base: 3.832 processos de empresas. Formato `0.0%`.

```dax
Controladora desconhecida (publicado) (%) =
CALCULATE (
    MAX ( 'Números publicados'[Publicado] ),
    REMOVEFILTERS ( 'Números publicados' ),
    'Números publicados'[O que é] = "% com controladora desconhecida"
) / 100
```

**Coincidem, sem contar APA (publicado)**: Número fechado do capítulo, com os protegidos. Não responde a filtro. Formato `#,##0`.

```dax
Coincidem, sem contar APA (publicado) =
CALCULATE (
    MAX ( 'Números publicados'[Publicado] ),
    REMOVEFILTERS ( 'Números publicados' ),
    'Números publicados'[O que é] = "Coincidem, sem contar APA"
)
```

**Coincidem só com APA (publicado)**: Número fechado do capítulo, com os protegidos. Não responde a filtro. Formato `#,##0`.

```dax
Coincidem só com APA (publicado) =
CALCULATE (
    MAX ( 'Números publicados'[Publicado] ),
    REMOVEFILTERS ( 'Números publicados' ),
    'Números publicados'[O que é] = "Coincidem só com APA"
)
```

**Coincidem com TI, proteção integral ou quilombo (publicado)**: Número fechado do capítulo, com os protegidos. Não responde a filtro. Formato `#,##0`.

```dax
Coincidem com TI, proteção integral ou quilombo (publicado) =
CALCULATE (
    MAX ( 'Números publicados'[Publicado] ),
    REMOVEFILTERS ( 'Números publicados' ),
    'Números publicados'[O que é] = "Coincidem com TI, proteção integral ou quilombo"
)
```

### 3 Controle

**Empresas detalhadas**: Raízes de CNPJ distintas nos processos detalhados. CNPJ não é grupo econômico. Formato `#,##0`.

```dax
Empresas detalhadas =
DISTINCTCOUNT ( 'Processos'[Raiz do CNPJ ou código] )
```

**Controle estrangeiro, pelo registro**: Processos detalhados com controladora estrangeira, pelo registro. Todos os processos com controladora conhecida estão nos detalhados. Formato `#,##0`.

```dax
Controle estrangeiro, pelo registro =
CALCULATE (
    [Processos detalhados],
    KEEPFILTERS ( 'Titular'[Controle, pelo registro] = "estrangeira" )
)
```

**Controle estrangeiro, pela sede**: Processos detalhados com controladora estrangeira, pela sede. Todos os processos com controladora conhecida estão nos detalhados. Formato `#,##0`.

```dax
Controle estrangeiro, pela sede =
CALCULATE (
    [Processos detalhados],
    KEEPFILTERS ( 'Titular'[Controle, pela sede] = "estrangeira" )
)
```

**Controle estrangeiro, pelo registro (% dos detalhados)**: Parte estrangeira entre os processos detalhados do filtro. Sem filtro dá 28,2%; o número publicado (27,7%) tem como base os 3.832 processos de empresas. Formato `0.0%`.

```dax
Controle estrangeiro, pelo registro (% dos detalhados) =
DIVIDE ( [Controle estrangeiro, pelo registro], [Processos detalhados] )
```

**Controladora desconhecida**: Processos detalhados sem controladora confirmada em fonte primária. Formato `#,##0`.

```dax
Controladora desconhecida =
CALCULATE (
    [Processos detalhados],
    KEEPFILTERS ( 'Titular'[Controle, pelo registro] = "controladora desconhecida" )
)
```

**Dez maiores titulares (% do total)**: Processos das dez raízes de CNPJ com mais processos, sobre o total. Muda com fase, faixa do ano e coincidência; não usar com filtro por município, titular ou substância. Formato `0.0%`.

```dax
Dez maiores titulares (% do total) =
VAR _empresas =
    ADDCOLUMNS ( VALUES ( 'Titular'[Raiz do CNPJ ou código] ), "@Processos", [Processos detalhados] )
VAR _dez =
    TOPN ( 10, _empresas, [@Processos], DESC, 'Titular'[Raiz do CNPJ ou código], ASC )
RETURN
    IF ( [Filtro só dos detalhados ativo] = 0, DIVIDE ( SUMX ( _dez, [@Processos] ), [Processos (total)] ) )
```

### 4 Territórios

**Coincidem com algum território (total)**: Detalhados + protegidos cuja área sobrepõe terra indígena, unidade de conservação ou quilombo. Não prova ilegalidade nem dano. Formato `#,##0`.

```dax
Coincidem com algum território (total) =
CALCULATE (
    [Processos (total)],
    KEEPFILTERS ( 'Coincidência'[Coincide com algum território] = "sim" )
)
```

**Coincidem com algum território (% do total)**: Sobre todos os processos da fase escolhida. Em branco com filtro de faixa do ano, porque 39 processos que coincidem foram publicados sem a faixa. Formato `0.0%`.

```dax
Coincidem com algum território (% do total) =
IF (
    NOT ISFILTERED ( 'Faixa do ano' ),
    DIVIDE (
        [Coincidem com algum território (total)],
        CALCULATE ( [Processos (total)], REMOVEFILTERS ( 'Coincidência' ) )
    )
)
```

**Coincidem (detalhados)**: Só processos detalhados. Responde a todos os filtros. Formato `#,##0`.

```dax
Coincidem (detalhados) =
CALCULATE (
    [Processos detalhados],
    KEEPFILTERS ( 'Coincidência'[Coincide com algum território] = "sim" )
)
```

### 5 Tempo parado

**Desfecho (%)**: Percentual dos pedidos no desfecho. Pede uma etapa e um prazo; sem os dois, fica em branco. Formato `0.0%`.

```dax
Desfecho (%) =
IF (
    HASONEVALUE ( 'Desfechos'[Etapa] ) && HASONEVALUE ( 'Desfechos'[Anos depois] ),
    SUM ( 'Desfechos'[Percentual] ) / 100
)
```

**Pedidos na etapa**: Quantos entraram na etapa. Mostrar junto do percentual. Formato `#,##0`.

```dax
Pedidos na etapa =
IF ( HASONEVALUE ( 'Desfechos'[Etapa] ), MAX ( 'Desfechos'[Entraram na etapa] ) )
```

**Pedidos ainda acompanhados**: Quantos ainda estavam em observação no prazo. Abaixo de 10, o percentual tem pouca base. Formato `#,##0`.

```dax
Pedidos ainda acompanhados =
IF (
    HASONEVALUE ( 'Desfechos'[Etapa] ) && HASONEVALUE ( 'Desfechos'[Anos depois] ),
    MAX ( 'Desfechos'[Ainda acompanhados] )
)
```

**Processos por situação do alvará**: Uma situação por vez: as linhas se contêm umas às outras. Sem situação escolhida, fica em branco. Formato `#,##0`.

```dax
Processos por situação do alvará =
IF ( HASONEVALUE ( 'Alvará vencido'[Situação] ), SUM ( 'Alvará vencido'[Processos] ) )
```

**Alvarás vencidos sem andamento**: Alvarás vencidos sem relatório, saída nem prorrogação pendente. Vencido não prova abandono. Formato `#,##0`.

```dax
Alvarás vencidos sem andamento =
SUM ( 'Tempo de vencido'[Processos] )
```

### 6 Biomas

**Processos por bioma**: Total de 4.376 processos com polígono. Não responde aos filtros das outras tabelas. Formato `#,##0`.

```dax
Processos por bioma =
SUM ( 'Bioma'[Processos] )
```

### 7 Exportação

**Toneladas exportadas, por país**: Peso líquido do produto, de janeiro a novembro. Pede um produto; sem ele, fica em branco para não somar produtos diferentes. Formato `#,##0.0`.

```dax
Toneladas exportadas, por país =
IF (
    HASONEVALUE ( 'Produto exportado'[NCM] ),
    SUM ( 'Exportação por país'[Peso líquido (kg)] ) / 1000
)
```

**Valor exportado (US$ milhões), por país**: Valor FOB, de janeiro a novembro. Pede um produto; sem ele, fica em branco para não somar produtos diferentes. Formato `#,##0.0`.

```dax
Valor exportado (US$ milhões), por país =
IF (
    HASONEVALUE ( 'Produto exportado'[NCM] ),
    SUM ( 'Exportação por país'[Valor FOB (US$)] ) / 1000000
)
```

**Toneladas exportadas, por UF**: Peso líquido do produto, de janeiro a novembro. Pede um produto; sem ele, fica em branco para não somar produtos diferentes. Formato `#,##0.0`.

```dax
Toneladas exportadas, por UF =
IF (
    HASONEVALUE ( 'Produto exportado'[NCM] ),
    SUM ( 'Exportação por UF'[Peso líquido (kg)] ) / 1000
)
```

**Valor exportado (US$ milhões), por UF**: Valor FOB, de janeiro a novembro. Pede um produto; sem ele, fica em branco para não somar produtos diferentes. Formato `#,##0.0`.

```dax
Valor exportado (US$ milhões), por UF =
IF (
    HASONEVALUE ( 'Produto exportado'[NCM] ),
    SUM ( 'Exportação por UF'[Valor FOB (US$)] ) / 1000000
)
```

### 8 Avisos

**Filtro só dos detalhados ativo**: 1 quando há filtro por município, UF, titular, controladora, substância ou outro campo que só os processos detalhados têm. Formato `0`.

```dax
Filtro só dos detalhados ativo =
IF (
    ISFILTERED ( 'Localização' ) || ISFILTERED ( 'Substância' )
        || ISFILTERED ( 'Titular' ) || ISFILTERED ( 'Processos' ),
    1,
    0
)
```

**Aviso de cobertura**: Texto fixo. Deixar visível em toda página com filtro por município, titular ou substância.

```dax
Aviso de cobertura =
VAR _detalhados = CALCULATE ( COUNTROWS ( 'Processos' ), REMOVEFILTERS () )
VAR _protegidos = CALCULATE ( [Processos protegidos], REMOVEFILTERS () )
RETURN
    "Os filtros por município, titular ou substância valem só para os "
        & FORMAT ( _detalhados, "#,##0", "pt-BR" ) & " processos detalhados. Outros "
        & FORMAT ( _protegidos, "#,##0", "pt-BR" )
        & " (pessoas físicas, empresários individuais e empresas com nome de pessoa) aparecem só somados, para proteger dados pessoais."
```

**Aviso de filtro**: Texto que muda com a seleção. Pôr perto dos cartões de total.

```dax
Aviso de filtro =
VAR _total = FORMAT ( [Processos (total)], "#,##0", "pt-BR" )
VAR _detalhados = FORMAT ( COALESCE ( [Processos detalhados], 0 ), "#,##0", "pt-BR" )
VAR _semFaixa =
    IF (
        ISFILTERED ( 'Faixa do ano' ),
        " Com filtro de ano, 39 processos protegidos que coincidem com território ficam em ""sem faixa publicada""."
    )
RETURN
    IF (
        [Filtro só dos detalhados ativo] = 1,
        "Filtro ativo: " & _detalhados & " processos detalhados atendem à seleção. O total de " & _total & " não muda com este filtro.",
        "Sem filtro por município, titular ou substância: os totais somam detalhados e protegidos (" & _total & ")."
    ) & _semFaixa
```

### 9 Extensão

Em quatro subpastas: Mundo, Mercado, Onde e Totais dos capítulos.

#### Mundo

**Reservas (t)**: Reservas em óxidos de terras raras, na fonte da linha. Pede um país; sem ele, fica em branco para não somar países com o total nem USGS com ANM. Formato `#,##0`.

```dax
Reservas (t) =
IF (
    HASONEVALUE ( 'Países'[País] ),
    SUM ( 'Países'[Reservas informadas (t)] )
)
```

**Produção em 2024 (t)**: Produção de 2024 no USGS, em óxidos. Pede um país. A linha da ANM não tem esse ano. Formato `#,##0`.

```dax
Produção em 2024 (t) =
IF (
    HASONEVALUE ( 'Países'[País] ),
    SUM ( 'Países'[Produção 2024 (t)] )
)
```

**Produção em 2025 (t)**: Produção de 2025, em óxidos: estimativa no USGS e valor do Sumário Mineral na linha da ANM. Pede um país. Formato `#,##0`.

```dax
Produção em 2025 (t) =
IF (
    HASONEVALUE ( 'Países'[País] ),
    SUM ( 'Países'[Produção 2025 (t)] )
)
```

#### Mercado

**Peso comercializado (t)**: Peso líquido do produto, de janeiro a novembro. Pede um produto e um fluxo; sem os dois, fica em branco. Formato `#,##0.0`.

```dax
Peso comercializado (t) =
IF (
    HASONEVALUE ( 'Produto exportado'[NCM] ) && HASONEVALUE ( 'Comércio por produto'[Fluxo] ),
    SUM ( 'Comércio por produto'[Toneladas] )
)
```

**Valor comercializado (US$ milhões)**: Valor FOB, de janeiro a novembro. Pede um produto e um fluxo; sem os dois, fica em branco. Formato `#,##0.00`.

```dax
Valor comercializado (US$ milhões) =
IF (
    HASONEVALUE ( 'Produto exportado'[NCM] ) && HASONEVALUE ( 'Comércio por produto'[Fluxo] ),
    SUM ( 'Comércio por produto'[Valor FOB (US$)] ) / 1000000
)
```

**Valor médio (US$ por tonelada)**: Valor FOB dividido pelo peso. Pede um produto, um fluxo e um ano. Em branco abaixo de 1 t. Não é preço: o código reúne produtos com teores diferentes. Formato `#,##0`.

```dax
Valor médio (US$ por tonelada) =
IF (
    COUNTROWS ( 'Comércio por produto' ) = 1,
    MAX ( 'Comércio por produto'[US$ por tonelada] )
)
```

**Variação do peso em um ano (%)**: Último ano da seleção contra o ano anterior, sempre de janeiro a novembro. Pede um produto e um fluxo; sem os dois, fica em branco. Formato `+0%;-0%;0%`.

```dax
Variação do peso em um ano (%) =
VAR _ano = MAX ( 'Ano da exportação'[Ano] )
VAR _atual =
    CALCULATE ( [Peso comercializado (t)], 'Ano da exportação'[Ano] = _ano )
VAR _anterior =
    CALCULATE ( [Peso comercializado (t)], 'Ano da exportação'[Ano] = _ano - 1 )
RETURN
    IF (
        NOT ISBLANK ( _atual ),
        DIVIDE ( _atual - _anterior, _anterior )
    )
```

**Variação do valor em um ano (%)**: Último ano da seleção contra o ano anterior, sempre de janeiro a novembro. Pede um produto e um fluxo; sem os dois, fica em branco. Formato `+0%;-0%;0%`.

```dax
Variação do valor em um ano (%) =
VAR _ano = MAX ( 'Ano da exportação'[Ano] )
VAR _atual =
    CALCULATE ( [Valor comercializado (US$ milhões)], 'Ano da exportação'[Ano] = _ano )
VAR _anterior =
    CALCULATE ( [Valor comercializado (US$ milhões)], 'Ano da exportação'[Ano] = _ano - 1 )
RETURN
    IF (
        NOT ISBLANK ( _atual ),
        DIVIDE ( _atual - _anterior, _anterior )
    )
```

**Parte do país principal no peso (%)**: Parte do principal destino (exportação) ou da principal origem (importação) no peso. Pede um produto, um fluxo e um ano. Usar com o campo País principal. Formato `0.0%`.

```dax
Parte do país principal no peso (%) =
IF (
    COUNTROWS ( 'Comércio por produto' ) = 1,
    MAX ( 'Comércio por produto'[Peso do país principal (%)] ) / 100
)
```

**Ímãs importados, inclui ímãs sem terras raras (t)**: Importação do código 8505.11.00, de janeiro a novembro. Reúne ímãs permanentes de qualquer metal: não mede ímã de terras raras. Formato `#,##0.0`.

```dax
Ímãs importados, inclui ímãs sem terras raras (t) =
CALCULATE (
    SUM ( 'Comércio por produto'[Toneladas] ),
    KEEPFILTERS ( 'Comércio por produto'[Fluxo] = "importação" ),
    KEEPFILTERS ( 'Produto exportado'[NCM] = "85051100" )
)
```

**Ímãs importados, inclui ímãs sem terras raras (US$ milhões)**: Valor da importação do código 8505.11.00, de janeiro a novembro. Reúne ímãs permanentes de qualquer metal. Formato `#,##0.00`.

```dax
Ímãs importados, inclui ímãs sem terras raras (US$ milhões) =
CALCULATE (
    SUM ( 'Comércio por produto'[Valor FOB (US$)] ) / 1000000,
    KEEPFILTERS ( 'Comércio por produto'[Fluxo] = "importação" ),
    KEEPFILTERS ( 'Produto exportado'[NCM] = "85051100" )
)
```

#### Onde

**Processos atribuídos à UF**: Cada processo conta uma vez, na UF com a maior parte da área. É a medida do painel. A soma de todas as linhas é 4.382, com os protegidos. Formato `#,##0`.

```dax
Processos atribuídos à UF =
SUM ( 'Processos por UF'[Processos atribuídos] )
```

**Processos atribuídos à UF (% do total)**: Parte dos 4.382 processos. É um piso: os protegidos contam no total, mas não têm lugar publicado. Formato `0.0%`.

```dax
Processos atribuídos à UF (% do total) =
DIVIDE (
    [Processos atribuídos à UF],
    CALCULATE (
        [Processos atribuídos à UF],
        REMOVEFILTERS ( 'Processos por UF' )
    )
)
```

**Processos que tocam a UF, com repetição**: Conta o processo em toda UF onde ele está. Pede um lugar só, porque a soma repetiria processos. O painel usa a medida dos atribuídos. Formato `#,##0`.

```dax
Processos que tocam a UF, com repetição =
IF (
    HASONEVALUE ( 'Processos por UF'[Estado] ),
    SUM ( 'Processos por UF'[Processos que tocam] )
)
```

**Área requerida na UF (ha)**: Área dos processos atribuídos à UF. Áreas pedidas podem se sobrepor. Formato `#,##0`.

```dax
Área requerida na UF (ha) =
SUM ( 'Processos por UF'[Área requerida (ha)] )
```

**Processos atribuídos ao município**: Cada processo conta uma vez, no município com a maior parte da área. É a medida do painel. A soma de todas as linhas é 4.382, com os protegidos. Formato `#,##0`.

```dax
Processos atribuídos ao município =
SUM ( 'Processos por município'[Processos atribuídos] )
```

**Processos atribuídos ao município (% do total)**: Parte dos 4.382 processos. É um piso: os protegidos contam no total, mas não têm lugar publicado. Formato `0.0%`.

```dax
Processos atribuídos ao município (% do total) =
DIVIDE (
    [Processos atribuídos ao município],
    CALCULATE (
        [Processos atribuídos ao município],
        REMOVEFILTERS ( 'Processos por município' )
    )
)
```

**Processos que tocam o município, com repetição**: Conta o processo em todo município onde ele está. Pede um lugar só, porque a soma repetiria processos. O painel usa a medida dos atribuídos. Formato `#,##0`.

```dax
Processos que tocam o município, com repetição =
IF (
    HASONEVALUE ( 'Processos por município'[Município] ),
    SUM ( 'Processos por município'[Processos que tocam] )
)
```

**Área requerida no município (ha)**: Área dos processos atribuídos ao município. Áreas pedidas podem se sobrepor. Formato `#,##0`.

```dax
Área requerida no município (ha) =
SUM ( 'Processos por município'[Área requerida (ha)] )
```

#### Totais dos capítulos

**Coincidem, por tipo de território (publicado)**: Uma das seis barras, com os protegidos: qualquer território (382) e cinco tipos. Pede uma barra; sem ela, fica em branco, porque um processo pode tocar dois tipos e as barras não se somam. Não responde aos filtros do painel. Formato `#,##0`.

```dax
Coincidem, por tipo de território (publicado) =
IF (
    HASONEVALUE ( 'Totais de território e cobertura'[Item] ),
    CALCULATE (
        SUM ( 'Totais de território e cobertura'[Valor] ),
        KEEPFILTERS ( 'Totais de território e cobertura'[Grupo] = "Coincidem, por tipo de território" )
    )
)
```

**Coincidem com qualquer território (publicado)**: Número fechado do capítulo 5. Não responde a filtro. Conta cada processo uma vez. Com os protegidos. Formato `#,##0`.

```dax
Coincidem com qualquer território (publicado) =
CALCULATE (
    MAX ( 'Totais de território e cobertura'[Valor] ),
    REMOVEFILTERS ( 'Totais de território e cobertura' ),
    'Totais de território e cobertura'[Nº] = 1
)
```

**Coincidem com APA (publicado)**: Número fechado do capítulo 5. Não responde a filtro. 210 tocam só APA e 24 tocam também outro tipo. Formato `#,##0`.

```dax
Coincidem com APA (publicado) =
CALCULATE (
    MAX ( 'Totais de território e cobertura'[Valor] ),
    REMOVEFILTERS ( 'Totais de território e cobertura' ),
    'Totais de território e cobertura'[Nº] = 2
)
```

**Coincidem com uso sustentável, sem APA e RPPN (publicado)**: Número fechado do capítulo 5. Não responde a filtro. Unidades de conservação de uso sustentável, fora APA e RPPN, que têm medida própria. Formato `#,##0`.

```dax
Coincidem com uso sustentável, sem APA e RPPN (publicado) =
CALCULATE (
    MAX ( 'Totais de território e cobertura'[Valor] ),
    REMOVEFILTERS ( 'Totais de território e cobertura' ),
    'Totais de território e cobertura'[Nº] = 3
)
```

**Coincidem com quilombo (publicado)**: Número fechado do capítulo 5. Não responde a filtro. A base de quilombos está incompleta: é um mínimo. Formato `#,##0`.

```dax
Coincidem com quilombo (publicado) =
CALCULATE (
    MAX ( 'Totais de território e cobertura'[Valor] ),
    REMOVEFILTERS ( 'Totais de território e cobertura' ),
    'Totais de território e cobertura'[Nº] = 4
)
```

**Coincidem com terra indígena ou proteção integral (publicado)**: Número fechado do capítulo 5. Não responde a filtro. Conta uma vez o processo que toca os dois. Formato `#,##0`.

```dax
Coincidem com terra indígena ou proteção integral (publicado) =
CALCULATE (
    MAX ( 'Totais de território e cobertura'[Valor] ),
    REMOVEFILTERS ( 'Totais de território e cobertura' ),
    'Totais de território e cobertura'[Nº] = 5
)
```

**Coincidem com RPPN (publicado)**: Número fechado do capítulo 5. Não responde a filtro. Reserva particular do patrimônio natural. Formato `#,##0`.

```dax
Coincidem com RPPN (publicado) =
CALCULATE (
    MAX ( 'Totais de território e cobertura'[Valor] ),
    REMOVEFILTERS ( 'Totais de território e cobertura' ),
    'Totais de território e cobertura'[Nº] = 6
)
```

**Tocam APA e outro tipo de território (publicado)**: Número fechado do capítulo 5. Não responde a filtro. Faz parte dos 234 que tocam APA. Formato `#,##0`.

```dax
Tocam APA e outro tipo de território (publicado) =
CALCULATE (
    MAX ( 'Totais de território e cobertura'[Valor] ),
    REMOVEFILTERS ( 'Totais de território e cobertura' ),
    'Totais de território e cobertura'[Nº] = 7
)
```

**Coincidem ou ficam a até 5 km (publicado)**: Número fechado do capítulo 5. Não responde a filtro. Inclui os 382 que coincidem; 667 só ficam perto. Formato `#,##0`.

```dax
Coincidem ou ficam a até 5 km (publicado) =
CALCULATE (
    MAX ( 'Totais de território e cobertura'[Valor] ),
    REMOVEFILTERS ( 'Totais de território e cobertura' ),
    'Totais de território e cobertura'[Nº] = 8
)
```

**Coincidem ou ficam a até 5 km (publicado) (%)**: Parte dos 4.382 processos. Inclui os que coincidem. Não responde a filtro. Formato `0.0%`.

```dax
Coincidem ou ficam a até 5 km (publicado) (%) =
DIVIDE (
    [Coincidem ou ficam a até 5 km (publicado)],
    CALCULATE (
        MAX ( 'Totais de território e cobertura'[Base do percentual] ),
        REMOVEFILTERS ( 'Totais de território e cobertura' ),
        'Totais de território e cobertura'[Nº] = 8
    )
)
```

**Concessões com polígono (publicado)**: Número fechado do capítulo 5. Não responde a filtro. Nenhuma delas coincide com território protegido. Formato `#,##0`.

```dax
Concessões com polígono (publicado) =
CALCULATE (
    MAX ( 'Totais de território e cobertura'[Valor] ),
    REMOVEFILTERS ( 'Totais de território e cobertura' ),
    'Totais de território e cobertura'[Nº] = 9
)
```

**Concessões sem polígono (publicado)**: Número fechado do capítulo 5. Não responde a filtro. Sobre estas não se sabe se coincidem. Formato `#,##0`.

```dax
Concessões sem polígono (publicado) =
CALCULATE (
    MAX ( 'Totais de território e cobertura'[Valor] ),
    REMOVEFILTERS ( 'Totais de território e cobertura' ),
    'Totais de território e cobertura'[Nº] = 10
)
```

**Alvarás vencidos, no cenário mais amplo (publicado)**: Número fechado do capítulo 3. Não responde a filtro. Pela regra do projeto são 69. Vencido não prova abandono. Formato `#,##0`.

```dax
Alvarás vencidos, no cenário mais amplo (publicado) =
CALCULATE (
    MAX ( 'Totais de território e cobertura'[Valor] ),
    REMOVEFILTERS ( 'Totais de território e cobertura' ),
    'Totais de território e cobertura'[Nº] = 11
)
```

**Alvarás vencidos, no cenário mais amplo (publicado) (%)**: Parte dos 3.517 processos em autorização de pesquisa. Não responde a filtro. Formato `0.0%`.

```dax
Alvarás vencidos, no cenário mais amplo (publicado) (%) =
DIVIDE (
    [Alvarás vencidos, no cenário mais amplo (publicado)],
    CALCULATE (
        MAX ( 'Totais de território e cobertura'[Base do percentual] ),
        REMOVEFILTERS ( 'Totais de território e cobertura' ),
        'Totais de território e cobertura'[Nº] = 11
    )
)
```

**Empresas com controladora pesquisada (publicado)**: Número fechado do capítulo 4. Não responde a filtro. São raízes de CNPJ, e CNPJ não é grupo econômico. Formato `#,##0`.

```dax
Empresas com controladora pesquisada (publicado) =
CALCULATE (
    MAX ( 'Totais de território e cobertura'[Valor] ),
    REMOVEFILTERS ( 'Totais de território e cobertura' ),
    'Totais de território e cobertura'[Nº] = 12
)
```

**Alvarás vencidos, por situação (publicado)**: Uma das quatro situações dos 664 alvarás vencidos. Cada processo está em uma só. Pede uma situação; sem ela, fica em branco. Não responde aos filtros do painel. Formato `#,##0`.

```dax
Alvarás vencidos, por situação (publicado) =
IF (
    HASONEVALUE ( 'Totais de território e cobertura'[Item] ),
    CALCULATE (
        SUM ( 'Totais de território e cobertura'[Valor] ),
        KEEPFILTERS ( 'Totais de território e cobertura'[Grupo] = "Alvará vencido, por situação" )
    )
)
```

**Processos por país da controladora (publicado)**: Processos de empresas por país de registro da controladora, com os protegidos. Os oito grupos somam 3.832. Pede um país; sem ele, fica em branco. Não responde aos filtros do painel. Formato `#,##0`.

```dax
Processos por país da controladora (publicado) =
IF (
    HASONEVALUE ( 'Totais de território e cobertura'[Item] ),
    CALCULATE (
        SUM ( 'Totais de território e cobertura'[Valor] ),
        KEEPFILTERS ( 'Totais de território e cobertura'[Grupo] = "Controladora, por país de registro" )
    )
)
```

**Processos por fase (publicado)**: Processos por fase, com os protegidos, em seis barras que somam 4.382. Pede uma fase; sem ela, fica em branco. Não responde aos filtros do painel. Formato `#,##0`.

```dax
Processos por fase (publicado) =
IF (
    HASONEVALUE ( 'Totais de território e cobertura'[Item] ),
    CALCULATE (
        SUM ( 'Totais de território e cobertura'[Valor] ),
        KEEPFILTERS ( 'Totais de território e cobertura'[Grupo] = "Processos por fase" )
    )
)
```

## Mapas (página Onde)

O visual é o Mapa de formas, que a Microsoft ainda trata como prévia.

1. Se o ícone não aparecer em Visualizações: **Arquivo → Opções e configurações → Opções → Recursos de visualização**, marcar **Mapa de formas** e reiniciar o Power BI. A [página da Microsoft](https://learn.microsoft.com/en-us/power-bi/visuals/power-bi-shape-map) já não traz esse passo: o nome do menu pode ser outro.
2. Inserir o **Mapa de formas**. Em **Localização**, pôr `Código IBGE`; em **Saturação da cor**, a medida `Processos atribuídos à UF` ou `Processos atribuídos ao município`.
3. Em **Formatar visual → Configurações do mapa**, escolher **Mapa personalizado** e **Adicionar tipo de mapa**. Os arquivos são `powerbi/mapas/uf_2025.json` e `powerbi/mapas/municipios_2025.json`. Se a janela só mostrar `.topojson`, usar uma cópia com essa extensão, fora do repositório.
4. Conferir a ligação em **Exibir chave do tipo de mapa**: a chave é `codigo_ibge`, em texto (2 dígitos na UF, 7 no município).
5. Filtrar o visual por `Tipo de linha` igual a "UF" ou "município". As linhas somadas não têm código e não aparecem no mapa.
6. Pôr ao lado um cartão ou tabela com "outros municípios" e "processos protegidos, sem lugar publicado" (615).

- **Sem cor no mapa:** 565 dos 861 municípios têm menos de 5 processos. Legenda sugerida: "1 a 4 processos, somados em outros municípios".
- **Estados sem cor:** MA, PA e SE estão somados em "outros estados". Os demais sem cor não têm processo publicado em detalhe.

## Cuidados com as tabelas das páginas novas

- **Onde:** Processos por UF e Processos por município já vêm somadas e não mudam com os filtros do painel. Dizer isso na página e manter o `Aviso de cobertura` à vista.
- **Atribuído e "toca":** o painel usa os atribuídos, em que cada processo conta uma vez. "Com repetição" conta o processo em cada lugar e não tem total.
- **Mundo:** no gráfico de países, filtrar `Tipo de linha` por "país", para deixar fora o total mundial e a linha da ANM. A ANM só tem 2025: não há série de vários anos.
- **Categorias separadas:** reserva, recurso, potencial e processo nunca se somam. Por isso, Recursos por região não tem medida.
- **Mercado:** peso e valor pedem um produto e um fluxo; sem os dois, ficam em branco. O 8505.11.00 inclui ímãs sem terras raras, e o nome do produto já diz isso.
- **Seis barras de território:** usar `Item`, da tabela Totais de território e cobertura, com a medida `Coincidem, por tipo de território (publicado)`. Para cartões, há uma medida por barra. A primeira barra (382) contém as outras cinco. Um processo pode tocar dois tipos: as barras não se somam. Não há filtro por tipo de território, porque a planilha pública não traz o tipo por processo.
- **Alvará vencido, quatro situações:** usar `Item` com a medida `Alvarás vencidos, por situação (publicado)`. Na tabela Alvará vencido, as linhas se contêm.
- **Controladora, oito barras:** usar `Item` com a medida `Processos por país da controladora (publicado)`. `Controladora desconhecida` conta só os detalhados e dá 2.632, e não 2.697: faltam 65 processos protegidos de empresários individuais e de empresas com nome de pessoa.
- **Fases, seis barras:** usar `Item` com a medida `Processos por fase (publicado)`. `Processos (total)` por `Fase agrupada` dá outros grupos, que também somam 4.382: lá, a concessão de lavra fica junto do requerimento de lavra e do apto para disponibilidade (101 = 73 + 28).

## Teste

Em 19/12/2026, uma cópia do projeto foi aberta no Power BI Desktop, atualizada com os dados de `data/powerbi/` e consultada em DAX.

| Conferência | Esperado | Modelo |
|---|---|---|
| Processos (total) | 4.382 | 4.382 |
| Detalhados / protegidos | 3.767 / 615 | 3.767 / 615 |
| Autorização de pesquisa: total / coincidem | 3.517 / 229 | 3.517 / 229 |
| Coincidem com algum território | 382 (8,7%) | 382 (8,7%) |
| Concessões / requerimentos de lavra e aptos para disponibilidade (publicado) | 28 / 73 | 28 / 73 |
| Controle estrangeiro, registro / sede (publicado) | 27,7% / 25,9% | 27,7% / 25,9% |
| Dez maiores titulares | 26% | 26,2% |
| Filtro Jequié (BA): processos / empresas | 127 / 13 | 127 / 13 |
| Filtro Bahia, até 2019: processos / empresas | 117 / 20 | 117 / 20 |
| Filtro por município, titular ou substância: total | não muda | 4.382, com aviso |
| Bioma | 4.376 | 4.376 |
| Alvarás vencidos sem andamento | 69 | 69 |
| Exportação da NCM 28469090, jan–nov de 2025 | 679,1 t | 679,1 t |

### Teste da extensão

Em 20/12/2026, com as 25 tabelas, as 16 relações e as 60 medidas. Nenhuma medida com erro, nenhum código de produto ou ano sem par, e os números da tabela acima continuam iguais.

| Conferência | Esperado | Modelo |
|---|---|---|
| Soma dos atribuídos, por UF e por município | 4.382 | 4.382 |
| BA / MG / GO | 1.171 / 746 / 654 | 1.171 / 746 / 654 |
| BA + MG + GO | 2.571 (58,7%) | 2.571 (58,7%) |
| PE / ES / PR / SP / PI / RS | 151 / 125 / 88 / 87 / 80 / 75 | iguais |
| Jequié, Minaçu, Presidente Olegário, Caldas | 92, 63, 56, 48 | iguais |
| Jequié, "toca" | 127 | 127 |
| Protegidos, em linha própria | 615 | 615 |
| Compostos: peso, jan–nov 2025 e 2026 | 679,1 t e 455,3 t (−33%) | iguais |
| Compostos: valor | US$ 11,97 mi e 13,02 mi (+9%) | iguais |
| Compostos: US$ por tonelada | 17.621 e 28.603 | iguais |
| Compostos: destino principal | China 99,8% e EUA 92,6% | iguais |
| Ímãs importados (8505.11.00) | 1.014,8 t e 1.263,1 t; US$ 15,32 mi e 18,54 mi | iguais |
| Reservas (USGS 2026): Brasil / China | 11.000.000 t / 44.000.000 t | iguais |

**Corrigido no teste:** as duas medidas de ímãs importados ignoravam o filtro de fluxo e apareciam em linhas de exportação. Agora ficam em branco fora da importação.

**Testado depois, em 20/12/2026:** as dez páginas e o mapa por UF. **Não testado:** o mapa por município e a junção `C:\terras-raras-brasil\data\powerbi`. A cópia do teste lia a pasta real.

### Teste dos totais dos capítulos

Em 20/12/2026, com a tabela Totais de território e cobertura: 26 tabelas, 16 relações e 72 medidas, nenhuma com erro. Os totais antigos continuam iguais.

| Conferência | Publicado | Modelo |
|---|---|---|
| Tocam APA e outro tipo | 24 | 24 |
| Coincidem ou ficam a até 5 km | 1.049 (23,9%) | 1.049 (23,9%) |
| Concessões com / sem polígono | 26 / 2 | 26 / 2 |
| Alvarás vencidos, no cenário mais amplo | 91 (2,6%) | 91 (2,6%) |
| Empresas com controladora pesquisada | 56 | 56 |
| 24 e 23,9% com filtro de fase ou de coincidência | não mudam | não mudam |
| Alvará vencido: relatório final / prorrogação pendente / saída / nada disso | 301 / 208 / 86 / 69 (soma 664) | iguais |
| Controladora desconhecida / Austrália / Estados Unidos / Ilhas Marshall | 2.697 / 659 / 284 / 71 | iguais |
| Brasil (entes públicos) / Canadá / sem controlador único / Países Baixos | 66 / 44 / 6 / 5 (os oito somam 3.832) | iguais |
| `Controladora desconhecida` (só detalhados) | 2.632 | 2.632 |
| Processos por fase (publicado), na ordem da página | 3.517 / 720 / 73 / 37 / 28 / 7 (somam 4.382) | iguais |

### Teste da troca do tipo de território

Em 20/12/2026, depois que a tabela Território saiu do modelo: 25 tabelas, 15 relações e 77 medidas, nenhuma com erro. Os totais antigos continuam iguais. As linhas por tipo de território do teste anterior foram trocadas por estas.

| Conferência | Publicado | Modelo |
|---|---|---|
| Qualquer território / APA / uso sustentável, sem APA e RPPN | 382 / 234 / 85 | iguais |
| Quilombo / terra indígena ou proteção integral / RPPN | 53 / 19 / 16 | iguais |
| As mesmas seis medidas com filtro de fase | não mudam | não mudam |
| Seis barras, sem escolher uma | em branco | em branco |
| Processos (total) / detalhados / protegidos | 4.382 / 3.767 / 615 | iguais |
| Autorização de pesquisa: total / coincidem | 3.517 / 229 | iguais |
