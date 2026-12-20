"""Fase 2: executa as consultas SQL do capítulo 2 no DuckDB e grava os resultados.

Uso:  python src/02_consultas.py
Lê   sql/00_views.sql e cada sql/c2_*.sql (uma pergunta por arquivo; a 1ª linha diz qual).
Grava sql/resultados/<consulta>.csv e docs/resultados_cap2.md (pergunta + consulta + resultado).
As tabelas por lugar (c2_04, c2_05 e c2_06) usam só os processos publicados um a um: rodar antes src/06_excel.py.
Nenhum resultado traz nome ou documento de pessoa física (checado antes de rodar).
"""
import os

import duckdb
import pandas as pd

from config import RAIZ

SQL = RAIZ / "sql"
SAIDA = SQL / "resultados"
PUBLICA = RAIZ / "data" / "release" / "terras_raras_conferencia_publica.xlsx"


def pergunta(texto_sql):
    """Primeira linha '-- Pergunta: ...' do arquivo."""
    for linha in texto_sql.splitlines():
        if linha.startswith("-- Pergunta:"):
            return linha.removeprefix("-- Pergunta:").strip()
    raise ValueError("Consulta sem a linha '-- Pergunta:'")


def tabela_md(df):
    """DataFrame -> tabela markdown simples (números com separador brasileiro)."""
    def fmt(v):
        if isinstance(v, float):
            return f"{v:,.1f}".replace(",", "X").replace(".", ",").replace("X", ".")
        if isinstance(v, int):
            return f"{v:,}".replace(",", ".")
        return "" if v is None else str(v)
    linhas = ["| " + " | ".join(df.columns) + " |", "|" + "---|" * len(df.columns)]
    linhas += ["| " + " | ".join(fmt(v) for v in r) + " |" for r in df.itertuples(index=False)]
    return "\n".join(linhas)


def main():
    os.chdir(RAIZ)  # caminhos dos Parquet nas views são relativos à raiz
    con = duckdb.connect()
    con.execute((SQL / "00_views.sql").read_text(encoding="utf-8"))
    # p_det e pm_det = p e pm só com os processos publicados um a um na planilha pública (docs/regras.md §4)
    detalhados = pd.read_excel(PUBLICA, sheet_name="Base", usecols=["Processo"], dtype=str)
    con.register("detalhados", detalhados)
    for v in ("p", "pm"):
        con.execute(f"CREATE VIEW {v}_det AS SELECT * FROM {v} WHERE DSProcesso IN (SELECT Processo FROM detalhados)")
    n = con.execute("SELECT count(*) FROM p_det").fetchone()[0]
    assert n == len(detalhados) == 3767, f"processos detalhados: {n}"
    SAIDA.mkdir(exist_ok=True)

    # Garantia de dados pessoais: no Parquet, PF já não tem nome nem documento
    vaz = con.execute("SELECT count(*) FROM p WHERE tipo_pessoa = 'F' AND (titular IS NOT NULL OR cnpj IS NOT NULL)").fetchall()[0][0]
    assert vaz == 0, "Há pessoa física com nome ou documento no Parquet: revisar src/01_tratamento.py"

    md = ["# Capítulo 2 — Muita área, pouca mina: resultados das consultas",
          "",
          "Gerado por `src/02_consultas.py` a partir de `sql/c2_*.sql`. Corte: SCM 15/12/2026.",
          "",
          "> Nas tabelas por UF e município, um processo em mais de um lugar conta em cada um. "
          "A soma dessas colunas **não** é o total de processos.",
          ">",
          "> Essas tabelas (`c2_04`, `c2_05` e `c2_06`) contam só os 3.767 processos publicados um a um, e o percentual é "
          "sobre eles. Os outros 615, de pessoas físicas, empresários individuais e empresas com nome de pessoa, entram "
          "nos totais do país (4.382), sem o lugar.",
          ""]
    for arq in sorted(SQL.glob("c2_*.sql")):
        texto = arq.read_text(encoding="utf-8")
        df = con.sql(texto).df()
        df.to_csv(SAIDA / f"{arq.stem}.csv", index=False, encoding="utf-8")
        md += [f"## {arq.stem}", "", f"**{pergunta(texto)}**", "",
               f"Consulta: [`sql/{arq.name}`](../sql/{arq.name}) · {len(df)} linhas", "",
               tabela_md(df), ""]
        print(f"{arq.stem}: {len(df)} linhas")

    (RAIZ / "docs" / "resultados_cap2.md").write_text("\n".join(md), encoding="utf-8")
    print("Resultados em sql/resultados/ e docs/resultados_cap2.md")


if __name__ == "__main__":
    main()
