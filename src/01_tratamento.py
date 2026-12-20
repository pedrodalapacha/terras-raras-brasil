"""Fase 1: lê os arquivos brutos e gera Parquet em data/processed/.

Uso:  python src/01_tratamento.py
Roda do zero: descompacta os zips de data/raw, converte tudo e grava um manifesto
(data/processed/_manifesto.csv) com linhas lidas x linhas gravadas de cada tabela.

Saídas
  scm/<Tabela>.parquet        todas as tabelas do SCM, tipadas (Pessoa sem dados de PF)
  scm/ProcessoEvento.parquet  9,7 milhões de eventos, lidos em blocos
  processos_tr.parquet        universo do projeto: 1 linha por processo ativo de terras raras
  processos_tr_municipio.parquet   processo x município (um processo pode ter vários)
  sigmine_tr.parquet          polígonos dos processos do universo (GeoParquet, EPSG:4674)
  ti / uc / uc_pontos / biomas / quilombos .parquet   bases territoriais (GeoParquet, EPSG:4674)
"""
import shutil
import warnings

import geopandas as gpd
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import pyogrio
import shapely

from comum import contar_linhas, descompactar, ler_scm
from config import PADRAO_TR, PROCESSED, RAW, SCM, SIGMINE

warnings.filterwarnings("ignore", message="Measured")  # SIGMINE tem eixo M, descartado
CRS = "EPSG:4674"  # SIRGAS 2000 geográfico: padrão de todas as camadas gravadas
manifesto = []     # (tabela, linhas_origem, linhas_gravadas, observação)


def registrar(tabela, origem, gravadas, obs=""):
    manifesto.append((tabela, origem, gravadas, obs))
    print(f"  {tabela:<32} {origem:>10,} -> {gravadas:>10,}  {obs}")


def tipar(df):
    """Converte colunas DT* para data (formato ISO do SCM) e QT* para número com vírgula decimal."""
    obs = []
    for c in df.columns:
        if c.startswith("DT"):
            bruto = df[c]
            df[c] = pd.to_datetime(bruto.str[:10], format="%Y-%m-%d", errors="coerce")
            ruins = int((df[c].isna() & bruto.notna()).sum())
            if ruins:
                obs.append(f"{c}: {ruins} datas inválidas viraram nulas")
        elif c.startswith("QT"):
            df[c] = pd.to_numeric(df[c].str.replace(",", ".", regex=False), errors="coerce")
    return df, "; ".join(obs)


# ---------------------------------------------------------------- SCM
def scm_tabelas():
    """Converte cada .txt do SCM (menos ProcessoEvento) para Parquet."""
    destino = PROCESSED / "scm"
    destino.mkdir(parents=True, exist_ok=True)
    for arq in sorted(SCM.glob("*.txt")):
        if arq.stem == "ProcessoEvento":
            continue
        df, obs = tipar(ler_scm(arq.name))
        if arq.stem == "Pessoa":
            # Dados pessoais: pessoa física fica só com o ID interno e o tipo
            pf = df.TPPessoa == "F"
            df.loc[pf, ["NRCPFCNPJ", "NMPessoa"]] = None
            obs = (obs + "; " if obs else "") + f"{pf.sum():,} PF sem nome e CPF"
        df.to_parquet(destino / f"{arq.stem}.parquet", index=False)
        registrar(f"scm/{arq.stem}", contar_linhas(arq), len(df), obs)


def scm_eventos(tamanho_bloco=2_000_000):
    """ProcessoEvento (~1,1 GB): lê em blocos e grava num único Parquet, bloco a bloco."""
    arq = SCM / "ProcessoEvento.txt"
    saida = PROCESSED / "scm" / "ProcessoEvento.parquet"
    esquema = pa.schema([
        ("DSProcesso", pa.string()), ("IDEvento", pa.string()), ("DTEvento", pa.timestamp("ns")),
        ("OBEvento", pa.string()), ("DSPublicacaoDOU", pa.string()),
    ])
    total, ruins = 0, 0
    with pq.ParquetWriter(saida, esquema, compression="zstd") as w:
        for bloco in ler_scm(arq.name, chunksize=tamanho_bloco):
            bruto = bloco.DTEvento
            bloco, _ = tipar(bloco)
            ruins += int((bloco.DTEvento.isna() & bruto.notna()).sum())
            w.write_table(pa.Table.from_pandas(bloco, schema=esquema, preserve_index=False))
            total += len(bloco)
    registrar("scm/ProcessoEvento", contar_linhas(arq), total, f"{ruins} datas inválidas" if ruins else "")


# ---------------------------------------------------------------- Universo do projeto
def universo():
    """Monta a tabela de processos ativos de terras raras (regra em docs/regras.md)."""
    P = PROCESSED / "scm"
    rd = lambda t: pd.read_parquet(P / f"{t}.parquet")

    subs = rd("Substancia")
    alvo = subs[subs.NMSubstancia.str.contains(PADRAO_TR, regex=True)]
    ps = rd("ProcessoSubstancia")
    ps_tr = ps[ps.IDSubstancia.isin(alvo.IDSubstancia) & ps.DTFimVigencia.isna()].merge(alvo, on="IDSubstancia")
    proc = rd("Processo")
    u = proc[proc.DSProcesso.isin(ps_tr.DSProcesso) & (proc.BTAtivo == "S")].copy()

    # Substâncias de TR do processo (texto) e total de substâncias vigentes (todas)
    u = u.merge(ps_tr.groupby("DSProcesso").NMSubstancia.agg(lambda s: " | ".join(sorted(set(s))))
                .rename("substancias_tr"), on="DSProcesso", how="left")
    n_subs = ps[ps.DTFimVigencia.isna()].groupby("DSProcesso").size().rename("n_substancias_vigentes")
    u = u.merge(n_subs, on="DSProcesso", how="left")

    # Descrições de fase e tipo de requerimento
    u = u.merge(rd("FaseProcesso"), on="IDFaseProcesso", how="left")
    u = u.merge(rd("TipoRequerimento"), on="IDTipoRequerimento", how="left")

    # Titular vigente (relação 1). PF não leva nome nem documento.
    pp = rd("ProcessoPessoa")
    tit = pp[(pp.IDTipoRelacao == "1") & pp.DTFimVigencia.isna() & pp.DSProcesso.isin(u.DSProcesso)]
    tit = tit[["DSProcesso", "IDPessoa"]].merge(rd("Pessoa"), on="IDPessoa", how="left")
    assert tit.DSProcesso.is_unique, "Há processo com mais de um titular vigente: revisar regra"
    tit = tit.rename(columns={"TPPessoa": "tipo_pessoa", "NRCPFCNPJ": "cnpj", "NMPessoa": "titular"})
    u = u.merge(tit, on="DSProcesso", how="left")
    u["cnpj_raiz"] = u.cnpj.str[:8]

    # Municípios: tabela separada + UF(s) e contagem na tabela principal
    pm = rd("ProcessoMunicipio")
    pm = pm[pm.DSProcesso.isin(u.DSProcesso)].merge(rd("Municipio"), on="IDMunicipio", how="left")
    pm.to_parquet(PROCESSED / "processos_tr_municipio.parquet", index=False)
    registrar("processos_tr_municipio", len(pm), len(pm))
    agg = pm.groupby("DSProcesso").agg(
        n_municipios=("IDMunicipio", "nunique"),
        ufs=("SGUF", lambda s: " | ".join(sorted(set(s.dropna())))),
    )
    u = u.merge(agg, on="DSProcesso", how="left")
    u["n_municipios"] = u.n_municipios.fillna(0).astype(int)

    u["ano_protocolo"] = u.DTProtocolo.dt.year
    return u


# ---------------------------------------------------------------- SIGMINE
def sigmine(u):
    """Polígonos do SIGMINE completo para os processos do universo, mais os que o SIGMINE
    marca como terras raras mas estão inativos no SCM (ficam sinalizados)."""
    g = gpd.read_file(SIGMINE, engine="pyogrio")
    n_total = len(g)
    g["geometry"] = shapely.force_2d(g.geometry.values)  # descarta Z e M
    sig_tr = g.SUBS.str.contains(PADRAO_TR, na=False)
    g["no_universo"] = g.DSProcesso.isin(u.DSProcesso)
    g["subs_tr_no_sigmine"] = sig_tr
    # NOME traz o titular, inclusive pessoa física: sai do arquivo derivado (o titular PJ vem do SCM)
    sel = g[g.no_universo | sig_tr].drop(columns="NOME").to_crs(CRS)
    sel.to_parquet(PROCESSED / "sigmine_tr.parquet", index=False)
    registrar("sigmine_tr", n_total, len(sel),
              f"{sel.DSProcesso.nunique():,} processos; {int((~sel.geometry.is_valid).sum())} geometrias inválidas (tratar na Fase 5)")
    return set(sel.loc[sel.no_universo, "DSProcesso"])


# ---------------------------------------------------------------- Bases territoriais
def corrigir_texto(df):
    """CNUC: o DBF é UTF-8 mas tem campos cortados no meio de um caractere. Lido em latin1,
    cada texto é reconvertido para UTF-8 (o pedaço cortado vira '�')."""
    for c in df.columns:
        if df[c].dtype == object and c != "geometry":
            df[c] = df[c].map(lambda s: s.encode("latin1").decode("utf-8", errors="replace") if isinstance(s, str) else s)
    return df


def territorios():
    # Terras indígenas (KML, EPSG:4326): só os atributos úteis
    kml = RAW / "tis_poligonais.kml"
    ti = gpd.read_file(kml, engine="pyogrio")
    cols = ["terrai_codigo", "terrai_nome", "etnia_nome", "municipio_nome", "uf_sigla",
            "superficie_perimetro_ha", "fase_ti", "modalidade_ti", "faixa_fronteira", "data_atualizacao", "geometry"]
    ti = ti[cols].copy()
    ti["geometry"] = shapely.force_2d(ti.geometry.values)
    ti["data_atualizacao"] = pd.to_datetime(ti.data_atualizacao, format="%d/%m/%Y", errors="coerce")
    ti = ti.to_crs(CRS)
    ti.to_parquet(PROCESSED / "ti.parquet", index=False)
    registrar("ti", pyogrio.read_info(kml)["features"], len(ti))

    # Unidades de conservação: grupo de análise com APA à parte
    shp = RAW / "cnuc" / "cnuc_2025_08.shp"
    uc = corrigir_texto(gpd.read_file(shp, engine="pyogrio", encoding="latin1"))
    uc["grupo_analise"] = uc.grupo
    uc.loc[uc.categoria == "Área de Proteção Ambiental", "grupo_analise"] = "APA"
    uc.to_crs(CRS).to_parquet(PROCESSED / "uc.parquet", index=False)
    registrar("uc", pyogrio.read_info(shp)["features"], len(uc), uc.grupo_analise.value_counts().to_dict().__str__())
    shp = RAW / "cnuc" / "cnuc_2025_08_pontos.shp"
    ucp = corrigir_texto(gpd.read_file(shp, engine="pyogrio", encoding="latin1"))
    ucp.to_crs(CRS).to_parquet(PROCESSED / "uc_pontos.parquet", index=False)
    registrar("uc_pontos", pyogrio.read_info(shp)["features"], len(ucp), "UCs sem polígono: vão para as limitações")

    # Biomas
    shp = RAW / "biomas" / "lml_bioma_e250k_v20250911_A.shp"
    bi = gpd.read_file(shp, engine="pyogrio").to_crs(CRS)
    bi.to_parquet(PROCESSED / "biomas.parquet", index=False)
    registrar("biomas", pyogrio.read_info(shp)["features"], len(bi))

    # Quilombos: datas dd/mm/aaaa com formato explícito; inválidas viram nulas e são contadas
    shp = RAW / "quilombos" / "vw_incra_area_qlb.shp"
    q = gpd.read_file(shp, engine="pyogrio")
    obs = []
    for c in ["dt_publica", "dt_public1", "dt_titulac", "dt_decreto"]:
        bruto = q[c].where(q[c].astype(str).str.strip() != "")
        q[c] = pd.to_datetime(bruto, format="%d/%m/%Y", errors="coerce")
        q.loc[q[c] > pd.Timestamp.today(), c] = pd.NaT  # data no futuro (ex.: 2201) é erro
        ruins = int((q[c].isna() & bruto.notna()).sum())
        if ruins:
            obs.append(f"{c}: {ruins} inválidas")
    q["esfera"] = q.esfera.str.upper().replace({"FEDEERAL": "FEDERAL"})
    q.to_crs(CRS).to_parquet(PROCESSED / "quilombos.parquet", index=False)
    registrar("quilombos", pyogrio.read_info(shp)["features"], len(q), "; ".join(obs))


def main():
    descompactar()
    if PROCESSED.exists():
        shutil.rmtree(PROCESSED)  # sempre do zero: nada sobra de execução anterior
    PROCESSED.mkdir(parents=True)

    print("SCM")
    scm_tabelas()
    scm_eventos()

    print("Universo e SIGMINE")
    u = universo()
    com_poligono = sigmine(u)
    u["tem_poligono"] = u.DSProcesso.isin(com_poligono)
    u.to_parquet(PROCESSED / "processos_tr.parquet", index=False)
    registrar("processos_tr", len(u), len(u), f"{(~u.tem_poligono).sum()} sem polígono")

    print("Territórios")
    territorios()

    m = pd.DataFrame(manifesto, columns=["tabela", "linhas_origem", "linhas_gravadas", "observacao"])
    m.to_csv(PROCESSED / "_manifesto.csv", index=False)
    perdas = m[(m.linhas_origem != m.linhas_gravadas) & ~m.tabela.isin(["sigmine_tr"])]
    if len(perdas):
        raise SystemExit(f"Linhas perdidas na leitura:\n{perdas}")
    print("\nConcluído. Manifesto em data/processed/_manifesto.csv")


if __name__ == "__main__":
    main()
