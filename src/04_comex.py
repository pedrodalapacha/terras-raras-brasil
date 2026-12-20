"""Fase 4: exportações brasileiras de terras raras no Comex Stat (MDIC), por NCM, ano, país e UF.

Fonte: API oficial do Comex Stat (https://api-comexstat.mdic.gov.br), consultada com filtro
por NCM; os arquivos anuais EXP_/IMP_ não são baixados. O certificado TLS é verificado
(padrão do urllib); se falhar, o script para.

Ressalvas de NCM (regras.md §7):
- Nenhum NCM identifica a empresa: ligar um NCM ou uma UF a uma mina (ex.: Serra Verde) é inferência.
- Toneladas são do produto exportado (peso líquido), não do teor de terras raras.
- 2026 é parcial: a comparação entre anos usa os mesmos meses (janeiro ao último mês publicado).
- 2846.90.90 é "outros compostos" e mistura produtos; não isola o carbonato misto.
- 2530.90.30 ("minerais de metais das terras raras") é o único código de minério próprio;
  concentrado lançado em códigos genéricos (2530.90.90, 2617.90.00) não pode ser separado.
- 2612.20.00 é minério de tório: a monazita pode estar aqui, mas o código não é só de terras raras.
- 8505.11.00 é ímã permanente de metal, de qualquer tipo; não separa o ímã de neodímio.
- 2846.90.30 (gadopentetato de dimeglumina) é contraste médico; entra só para completar a posição 2846.

Uso: python src/04_comex.py
"""
import json
import urllib.request
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
SAIDA = RAIZ / "sql" / "resultados"
API = "https://api-comexstat.mdic.gov.br"
INICIO = "2015-01"

# NCMs do recorte, conferidos na tabela de NCM do próprio Comex Stat (/tables/ncm) em 17/12/2026.
NCMS = {
    "25309030": "minério",
    "26122000": "minério (tório; pode conter monazita)",
    "28053010": "metal",
    "28053090": "metal",
    "28461010": "composto de cério",
    "28461090": "composto de cério",
    "28469010": "composto",
    "28469020": "composto",
    "28469030": "composto (contraste médico)",
    "28469090": "composto (outros)",
    "85051100": "ímã de metal (qualquer tipo)",
}


def chamar(caminho, corpo=None):
    """GET (sem corpo) ou POST JSON na API do Comex Stat; devolve o campo 'data'."""
    dados = json.dumps(corpo).encode() if corpo else None
    req = urllib.request.Request(f"{API}{caminho}", data=dados, method="POST" if corpo else "GET",
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        resp = json.load(r)
    assert resp.get("success"), resp
    return resp["data"]


def exportacoes(de, ate, detalhe):
    """Quanto o Brasil exportou (US$ FOB e kg) de cada NCM do recorte, por ano e por `detalhe` (país ou UF)?

    Atenção: na API, o período {de, ate} aplica o mesmo intervalo de meses a cada ano
    (ex.: 2015-01 a 2026-11 devolve janeiro a novembro de cada ano, sem dezembro).
    """
    corpo = {"flow": "export", "monthDetail": False, "period": {"from": de, "to": ate},
             "filters": [{"filter": "ncm", "values": list(NCMS)}],
             "details": ["ncm", detalhe], "metrics": ["metricFOB", "metricKG"]}
    df = pd.DataFrame(chamar("/general", corpo)["list"])
    df = df.rename(columns={"coNcm": "ncm", "ncm": "descricao", "year": "ano",
                            "metricFOB": "fob_usd", "metricKG": "kg"})
    df[["fob_usd", "kg"]] = df[["fob_usd", "kg"]].astype("int64")
    df["tipo"] = df.ncm.map(NCMS)
    df["ano"] = df.ano.astype(int)
    df["meses"] = f"{de[-2:]}-{ate[-2:]}"
    return df


def toneladas(df, indice=("ncm", "tipo")):
    """Tabela de toneladas do produto por NCM e ano."""
    x = df.groupby([*indice, "ano"]).kg.sum().div(1000).round(1).reset_index()
    return x.pivot_table(index=list(indice), columns="ano", values="kg", fill_value=0)


def main():
    atual = chamar("/general/dates/updated")
    ano, mes = int(atual["year"]), int(atual["monthNumber"])
    print(f"Comex Stat atualizado em {atual['updated']}; dados até {ano}-{mes:02d}")

    # Todos os NCMs existem na tabela oficial?
    for ncm in NCMS:
        achados = chamar(f"/tables/ncm?search={ncm}")["list"]
        assert any(x["coNcm"] == ncm for x in achados), f"NCM {ncm} fora da tabela"

    rodape = dict(fonte="Comex Stat/MDIC, API /general", atualizado=atual["updated"])
    # Recorte A: anos completos (janeiro a dezembro), até o último ano fechado.
    # Recorte B: janeiro até o último mês publicado, em todos os anos, para comparar com o ano corrente.
    # Peso = toneladas do produto exportado (peso líquido declarado), não do teor de terras raras.
    recortes = {"ano_completo": (f"{INICIO[:4]}-01", f"{ano - 1}-12"),
                "mesmo_periodo": (f"{INICIO[:4]}-01", f"{ano}-{mes:02d}")}
    dados = {}
    for nome, (de, ate) in recortes.items():
        for detalhe, rot in [("country", "pais"), ("state", "uf")]:
            df = exportacoes(de, ate, detalhe)
            dados[nome, rot] = df
            df.assign(**rodape).sort_values(["ncm", "ano", "kg"], ascending=[True, True, False]).to_csv(
                SAIDA / f"c4_comex_{nome}_{rot}.csv", index=False, encoding="utf-8")

    print(f"\nAnos completos ({INICIO[:4]}–{ano - 1}), toneladas do produto:")
    print(toneladas(dados["ano_completo", "pais"]).to_string())
    print(f"\nJaneiro a {mes:02d} de cada ano, toneladas do produto:")
    print(toneladas(dados["mesmo_periodo", "pais"]).to_string())

    # Para onde e de onde saiu o 2846.90.90 e o 2530.90.30, de 2022 em diante (janeiro ao último mês)?
    for rot, col in [("pais", "country"), ("uf", "state")]:
        x = dados["mesmo_periodo", rot]
        x = x[x.ncm.isin(["28469090", "25309030"]) & (x.ano >= 2022)]
        x = x.groupby(["ncm", "ano", col])[["kg", "fob_usd"]].sum().reset_index()
        x["t"] = (x.kg / 1000).round(1)
        print(f"\n2846.90.90 e 2530.90.30 por {col}, janeiro a {mes:02d}, 2022 em diante (≥ 1 t):")
        print(x[x.t >= 1].sort_values(["ncm", "ano", "t"], ascending=[True, True, False])[["ncm", "ano", col, "t", "fob_usd"]].to_string(index=False))


if __name__ == "__main__":
    main()
