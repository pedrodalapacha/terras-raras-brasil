# Dicionário de dados

Arquivos brutos ficam em `data/raw/` (fora do Git). Os scripts em `src/` leem só de lá.

## Fontes

| Arquivo | Conteúdo | Órgão | Data do arquivo | Link |
|---|---|---|---|---|
| `BRASIL.zip` | SIGMINE: polígonos dos processos minerários | ANM | 14/12/2026 | https://dadosabertos.anm.gov.br/SIGMINE/ |
| `microdados-scm.zip` | Cadastro Mineiro (SCM): 27 tabelas | ANM | 15/12/2026 | https://dadosabertos.anm.gov.br/SCM/ |
| `tis_poligonais.kml` | Terras indígenas (667 polígonos) | Funai | atualização mais recente: 18/11/2026 | https://www.gov.br/funai/pt-br/atuacao/terras-indigenas/geoprocessamento-e-mapas |
| `shp_cnuc_2025_08.zip` | Unidades de conservação (3.122 polígonos + 180 pontos) | MMA (CNUC) | 08/2025 | https://www.gov.br/mma/pt-br/assuntos/biodiversidade-e-biomas/areas-protegidas/plataforma-cnuc-1 |
| `2025_Biomas-...-1-250000_shp.zip` | Biomas, escala 1:250.000 (6 polígonos) | IBGE | versão 11/09/2025 | https://www.ibge.gov.br/geociencias/informacoes-ambientais/vegetacao.html |
| `vw_incra_area_qlb.zip` | Territórios quilombolas (394 polígonos) | Incra, republicado pelo SGB | publicação mais recente: 21/03/2024 | https://geoportal.sgb.gov.br |
| `usgs/mcs2026-rare-earths.pdf` | Produção e reservas por país | USGS | edição 2026 | https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-rare-earths.pdf |
| `ibge_malha/*.zip` | Malha de UFs e municípios | IBGE | 2025 | https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_municipais/municipio_2025/Brasil/ |
| `anm/sumario-mineral-2026-terras-raras.pdf` | Sumário Mineral, terras raras | ANM | 16/11/2026 | https://www.gov.br/anm/pt-br/assuntos/economia-mineral/publicacoes/sumario-mineral/sumario-mineral-brasileiro-2026/terras-raras-.pdf |
| `sgb/*.pdf` | Publicações sobre recursos de terras raras | SGB | 2015 a 2026 | https://rigeo.sgb.gov.br (link de cada uma em `c7_06_regioes_recursos.csv`) |

**Fontes de contexto (sem arquivo de dados):** os controles de exportação da China (MOFCOM, 2025 e 2026) e o financiamento dos EUA à mina de Pela Ema (DFC, 2025 e 2026) estão em `docs/fontes_contexto_mercado.md`, com título, órgão, data e link.

> Links de página a conferir de novo na Fase 8, antes da publicação.

## SCM (Cadastro Mineiro)

Texto separado por `;`, codificação **latin1**. Ler tudo como texto (`dtype=str`) para não perder zeros à esquerda.

| Tabela | Linhas | Chave | Campos usados | Observação |
|---|---|---|---|---|
| `Processo` | 974.535 | `DSProcesso` | `BTAtivo`, `IDFaseProcesso`, `DTProtocolo`, `QTAreaHA`, `IDTipoRequerimento` | Área com vírgula decimal |
| `ProcessoSubstancia` | 1.175.159 | `DSProcesso` + `IDSubstancia` | `DTFimVigencia` | Vazio = vínculo vigente |
| `Substancia` | 862 | `IDSubstancia` | `NMSubstancia` | Minerais de TR nos grupos 1017xx e 1053xx |
| `ProcessoPessoa` | 2.301.238 | `DSProcesso` + `IDPessoa` | `IDTipoRelacao`, `DTFimVigencia` | Relação 1 = titular/requerente |
| `Pessoa` | 411.923 | `IDPessoa` | `NRCPFCNPJ`, `TPPessoa` (F/J), `NMPessoa` | **CPF e nome de PF nunca saem do projeto** |
| `ProcessoMunicipio` | 1.144.290 | `DSProcesso` + `IDMunicipio` | | Um processo pode ter vários municípios |
| `Municipio` | 5.631 | `IDMunicipio` (código IBGE) | `NMMunicipio`, `SGUF` | |
| `ProcessoEvento` | ~1,1 GB | `DSProcesso` | `IDEvento`, `DTEvento` | Ler em blocos (Fase 3) |
| `Evento` | 2.930 | `IDEvento` | `DSEvento` | Base das regras de "andamento" |
| `ProcessoTitulo` | 682.338 | `DSProcesso` | títulos (alvará, portaria) | Fase 3 |
| `FaseProcesso` | 19 | `IDFaseProcesso` | `DSFaseProcesso` | Códigos 97, 98 e 99 sem descrição |

## SIGMINE (`BRASIL.shp`)

272.003 polígonos, SIRGAS 2000 (EPSG:4674), geometria com eixo M (descartado na leitura).

| Campo | Uso |
|---|---|
| `DSProcesso` | **Chave de ligação com o SCM** (formato `000.000/0000`). O campo `PROCESSO` não tem ponto e não liga. |
| `SUBS` | Uma única substância por área (a principal) |
| `FASE`, `ULT_EVENTO`, `NOME`, `UF`, `AREA_HA`, `USO` | Informativos; a fase oficial do projeto vem do SCM |

Não tem CNPJ nem município. Um processo pode ter mais de um polígono (66 dos processos do projeto).

## Bases territoriais

| Base | Campos-chave | Observação |
|---|---|---|
| Terras indígenas | `terrai_codigo`, `terrai_nome`, `fase_ti`, `modalidade_ti` | Fases: Regularizada 494, Declarada 72, Delimitada 46, Encaminhada RI 30, Homologada 17, Em Estudo 8. KML em EPSG:4326 |
| Unidades de conservação | `cd_cnuc`, `nome_uc`, `grupo`, `categoria`, `esfera` | Proteção Integral 1.021, Uso Sustentável 2.101 (APA = 508, tratada à parte). DBF com texto truncado: ler em latin1 e reconverter para UTF-8. 180 UCs só como ponto |
| Biomas | `CD_BIOMA`, `NM_BIOMA` | Só os 6 biomas terrestres; o sistema costeiro-marinho não está neste shapefile |
| Quilombos | `cd_quilomb`, `nm_comunid`, `fase`, `esfera` | Texto com grafias inconsistentes (`FEDEERAL`, `Federal`, codificação quebrada em `Contestação`). Datas no formato dd/mm/aaaa (ler com formato explícito). `dt_publica` vai de 30/03/2005 a 21/03/2024. Erros: `dt_public1` com uma data em 2201; `dt_titulac` e `dt_decreto` com 9 valores inválidos (`0000/00/00`, `02/14/2014`, `223/1/2009`) |

## Tabelas derivadas (`data/processed/`, geradas por `src/01_tratamento.py`)

| Arquivo | Linhas | Conteúdo |
|---|---|---|
| `scm/<Tabela>.parquet` | igual ao SCM | Todas as tabelas, datas `DT*` como data e `QT*` como número. `Pessoa`: PF sem nome e CPF |
| `processos_tr.parquet` | 4.382 | 1 linha por processo do universo: fase, requerimento, `DTProtocolo`, `ano_protocolo`, `QTAreaHA`, `substancias_tr`, `n_substancias_vigentes`, `tipo_pessoa`, `cnpj`, `cnpj_raiz`, `titular` (só PJ), `IDPessoa`, `ufs`, `n_municipios`, `tem_poligono` |
| `processos_tr_municipio.parquet` | 6.348 | Processo x município (com `SGUF`) |
| `sigmine_tr.parquet` | 4.505 | Polígonos (2D, EPSG:4674) com `no_universo` e `subs_tr_no_sigmine`. Sem a coluna `NOME` (titular) |
| `ti`, `uc`, `uc_pontos`, `biomas`, `quilombos` `.parquet` | 667 / 3.122 / 180 / 6 / 394 | Bases territoriais em EPSG:4674. `uc.grupo_analise` = Proteção Integral, Uso Sustentável ou APA |
| `cap5_pares.parquet` | 3.076 | Par processo x território a até 10 km: distância (5880 e elipsoide) e se sobrepõe com 0, 50 e 100 m. Gerado por `src/05_territorios.py` |
| `cap5_processos.parquet` | 4.376 | Faixa do processo em cada grupo de território, hectares sobrepostos, bioma. Mesmo script |
| `cap5_geometrias.parquet` | 4.376 | Polígonos corrigidos e juntos por processo. Mesmo script |
| `_manifesto.csv` | | Linhas lidas x gravadas por tabela |
