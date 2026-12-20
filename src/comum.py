"""Funções usadas por mais de um script: descompactar os brutos e ler tabelas do SCM."""
import csv
import re
import zipfile

import pandas as pd

from config import RAW, SCM, SCM_LEITURA

# zip -> pasta de destino (dentro de data/raw) e um arquivo que prova que já foi extraído
ZIPS = {
    "microdados-scm.zip": ("scm", "Processo.txt"),
    "BRASIL.zip": ("sigmine", "BRASIL.shp"),
    "shp_cnuc_2025_08.zip": ("cnuc", "cnuc_2025_08.shp"),
    "2025_Biomas-e-Sistema-Costeiro-Marinho-do-Brasil-1-250000_shp.zip": ("biomas", "lml_bioma_e250k_v20250911_A.shp"),
    "vw_incra_area_qlb.zip": ("quilombos", "vw_incra_area_qlb.shp"),
}


def descompactar():
    """Extrai cada zip de data/raw para a sua pasta, se ainda não foi extraído."""
    for nome, (pasta, marcador) in ZIPS.items():
        destino = RAW / pasta
        if not (destino / marcador).exists():
            print(f"Extraindo {nome} -> data/raw/{pasta}/")
            zipfile.ZipFile(RAW / nome).extractall(destino)


def ler_scm(nome, **kw):
    """Lê uma tabela do SCM (';', latin1, tudo texto, sem aspas como delimitador de campo)."""
    return pd.read_csv(SCM / nome, **SCM_LEITURA, quoting=csv.QUOTE_NONE, **kw)


def contar_linhas(caminho):
    """Conta linhas de dados (sem o cabeçalho), para provar que a leitura não perdeu registros."""
    with open(caminho, "rb") as f:
        return sum(buf.count(b"\n") for buf in iter(lambda: f.read(1 << 24), b"")) - 1


def registrar_universo_cap3(con):
    """Cria no DuckDB a visão u3: universo do capítulo 3 (tempo parado).
    Mesma regra de substância dos 4.382 (vínculo de terras raras sem data de fim), SEM o filtro
    BTAtivo: entram ativos e inativos (5.977 no corte de 15/12/2026). Sem titular nem nome."""
    from config import PADRAO_TR, PROCESSED
    s = PROCESSED / "scm"
    con.execute(f"""
        CREATE OR REPLACE VIEW u3 AS
        SELECT pr.DSProcesso, pr.BTAtivo, pr.DTProtocolo, year(pr.DTProtocolo) AS ano_protocolo,
               f.DSFaseProcesso, t.DSTipoRequerimento
        FROM '{s / "Processo.parquet"}' pr
        LEFT JOIN '{s / "FaseProcesso.parquet"}' f USING (IDFaseProcesso)
        LEFT JOIN '{s / "TipoRequerimento.parquet"}' t USING (IDTipoRequerimento)
        WHERE pr.DSProcesso IN (
            SELECT ps.DSProcesso FROM '{s / "ProcessoSubstancia.parquet"}' ps
            JOIN '{s / "Substancia.parquet"}' su USING (IDSubstancia)
            WHERE ps.DTFimVigencia IS NULL AND regexp_matches(su.NMSubstancia, '{PADRAO_TR}'))
    """)


def pessoas_ligadas():
    """Pessoas físicas e empresários individuais ligados aos processos, em qualquer relação.

    Devolve (pf, mei, nomes, docs, ei_raiz). Serve só para esconder ou procurar esses dados: nunca publicar.
    """
    tr = set(pd.read_parquet('data/processed/processos_tr.parquet').DSProcesso)
    pp = ler_scm('ProcessoPessoa.txt'); pp = pp[pp.DSProcesso.isin(tr)]
    pe = ler_scm('Pessoa.txt').set_index('IDPessoa')
    ligados = pe.loc[pe.index.intersection(pp.IDPessoa.unique())]
    pf = ligados[ligados.TPPessoa == 'F']
    # empresários individuais ocultados (nome de pessoa em CNPJ)
    mei_re = re.compile(r"(?:LTDA|S\.?/?A\.?$|S\.A|S/A|EIRELI|\bME\b|\bEPP\b|MINERA|COMPANHIA|CIA|EMPRESA|PARTICIPA|INDUSTRI|COMERCIO|COOPERATIVA|GEOLOG|RESOURCES|MINERAL|METAL|BRASIL|BRAZIL|ASSOCIA|INSTITUTO|UNIVERSIDADE|PREFEITURA|MUNICIPIO|FUNDA|SERVI|HOLDING|GROUP|INC|CORP|LIMITED)")
    pj = ligados[ligados.TPPessoa == 'J']
    # natureza jurídica 2135 (Receita Federal) + critério antigo pelo nome, por segurança
    ei_raiz = set(pd.read_parquet('data/processed/receita_empresas.parquet').query("natureza_juridica == '2135'").cnpj_basico)
    raiz_pj = pj.NRCPFCNPJ.fillna('').str.replace(r'\D', '', regex=True).str[:8]
    mei = pj[~pj.NMPessoa.fillna('').str.upper().str.contains(mei_re) | raiz_pj.isin(ei_raiz)]
    nomes = {n.strip().upper() for n in pd.concat([pf.NMPessoa, mei.NMPessoa]).dropna() if len(n.strip()) >= 8}
    docs = {re.sub(r'\D', '', d) for d in pd.concat([pf.NRCPFCNPJ, mei.NRCPFCNPJ]).dropna()} - {''}
    return pf, mei, nomes, docs, ei_raiz
