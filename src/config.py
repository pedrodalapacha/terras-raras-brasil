"""Configurações compartilhadas do projeto: caminhos, regra de contagem e datas de corte."""
from pathlib import Path

# Raiz do repositório (pasta acima de src/)
RAIZ = Path(__file__).resolve().parents[1]
DATA = RAIZ / "data"
RAW = DATA / "raw"            # cópias dos arquivos baixados (nunca editar)
SCM = RAW / "scm"             # microdados do Cadastro Mineiro descompactados
SIGMINE = RAW / "sigmine" / "BRASIL.shp"
PROCESSED = DATA / "processed"  # Parquet gerados pelos scripts

# Datas de corte dos arquivos usados
CORTE_SIGMINE = "2026-12-14"
CORTE_SCM = "2026-12-15"

# Regra de contagem: substâncias cujo NOME contém um destes termos.
# Fica de fora quem tem só outro mineral de terras raras (bastnaesita, gadolinita, samário...):
# o efeito disso é medido em src/00_conferencia.py e registrado em docs/regras.md.
PADRAO_TR = (
    r"TERRAS? RARAS|MONAZ|XENOT|CÉRIO|NEODÍMIO|LANTÂNIO|"
    r"DISPRÓSIO|PRASEODÍMIO|ÍTRIO"
)

# Projeção métrica para áreas e distâncias (SIRGAS 2000 / Brazil Polyconic)
CRS_METRICO = "EPSG:5880"

# Leitura padrão do SCM: separador ';' e codificação latin1; tudo como texto
# para não perder zeros à esquerda (CNPJ, códigos).
SCM_LEITURA = dict(sep=";", encoding="latin1", dtype=str)

# Fases somadas na planilha pública e nas tabelas publicadas por fase: sozinhas, teriam grupos com menos de
# 5 processos de pessoa física ou de empresário individual (regra das células pequenas, docs/regras.md §3)
FASES_JUNTAS = {
    "Apto para Disponibilidade, Concessão de Lavra e Requerimento de Lavra":
        ["Apto para Disponibilidade", "Concessão de Lavra", "Requerimento de Lavra"],
    "Requerimento de Pesquisa e Disponibilidade": ["Requerimento de Pesquisa", "Disponibilidade"],
}

# Fase 7 (Power BI): únicos arquivos que podem entrar em data/powerbi/, com a justificativa de cada um.
# Critério: nenhum número menor que 5 que seja de pessoa física ou de empresário individual, nem por subtração
# da planilha pública. CSV fora desta lista não entra (src/07_powerbi.py copia e src/99_privacidade.py confere).
POWERBI_XLSX = 'terras_raras_conferencia_publica.xlsx'
POWERBI_CSV = {
    'c2_01_visao_geral.csv': 'uma linha só, com os totais do país (área, UFs e municípios)',
    'c3_06_composicao_100.csv': 'percentuais de 5 mil protocolos, sem fase atual, titular nem lugar',
    'c3_08_alvara_vencido_funil.csv': 'totais da autorização de pesquisa; o menor número não é de pessoa física nem de empresário individual',
    'c3_09_alvara_vencido_faixas.csv': 'totais por tempo de vencido; os números menores que 5 são de empresas',
    'c4_comex_mesmo_periodo_pais.csv': 'exportação do Comex Stat, que não traz titular nem processo',
    'c4_comex_mesmo_periodo_uf.csv': 'exportação do Comex Stat, que não traz titular nem processo',
    'c5_biomas.csv': 'totais por bioma; o menor (Pantanal, 2) é de empresas, e o bioma não existe na planilha pública',
    'c7_01_reservas_producao_pais.csv': 'produção e reservas por país (USGS e ANM); não traz titular nem processo',
    'c7_02_exportacao_valor.csv': 'Comex Stat por código e ano, com peso, valor e principal destino; não traz titular nem processo',
    'c7_03_exportacao_destino.csv': 'Comex Stat por código, ano e país; não traz titular nem processo',
    'c7_04_processos_uf.csv': 'contagens por UF da base pública; UF com menos de 5 processos vai para "outros estados"',
    'c7_05_processos_municipio.csv': 'contagens por município da base pública; município com menos de 5 processos vai para "outros municípios"',
    'c7_06_regioes_recursos.csv': 'transcrição de publicações do SGB, da ANM e do USGS; não traz titular nem processo',
    'c7_07_totais_painel.csv': 'totais já publicados nos capítulos 2 a 5, um por linha; o único menor que 5 (concessões sem polígono, 2) já está no capítulo 5; a concessão de lavra (28) é exceção declarada em docs/regras.md §3',
}
