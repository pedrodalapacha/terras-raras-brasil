"""Fase 7 (extensão): dados das páginas "Brasil no mundo" e "Mercado" do painel.

Gera em sql/resultados/:
- c7_01_reservas_producao_pais.csv: produção e reservas por país (USGS, MCS 2026), com a linha da ANM à parte
- c7_02_exportacao_valor.csv: peso e valor por código NCM e ano, janeiro ao último mês publicado
- c7_03_exportacao_destino.csv: o mesmo, por país de destino

A tabela do USGS é lida do PDF original (data/raw/usgs/) pela posição de cada palavra: a leitura em texto
corrido desalinha as linhas. As chamadas de nota (números pequenos, colados ao valor) são separadas do valor
pelo tamanho da letra; sem isso, a nota 13 da Austrália viraria 136.300.000.

A exportação vem dos CSVs do capítulo 4 (src/04_comex.py). Só a importação de ímãs é consultada de novo na API,
com o certificado verificado (padrão do urllib). Rodar da raiz: python src/07_brasil_mundo_mercado.py
"""
import importlib.util
import re

import pandas as pd
import pdfplumber

PDF = "data/raw/usgs/mcs2026-rare-earths.pdf"
SAIDA = "sql/resultados"
LEITURA = "2026-12-19"
FONTE_USGS = "USGS, Mineral Commodity Summaries 2026, Rare Earths (https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-rare-earths.pdf)"
FONTE_ANM = ("ANM, Sumário Mineral Brasileiro 2026, Terras Raras (https://www.gov.br/anm/pt-br/assuntos/economia-mineral/"
             "publicacoes/sumario-mineral/sumario-mineral-brasileiro-2026/terras-raras-.pdf)")
PAISES = {
    "United States": "Estados Unidos", "Australia": "Austrália", "Brazil": "Brasil", "Burma": "Mianmar", "Canada": "Canadá",
    "China": "China", "Greenland": "Groenlândia", "India": "Índia", "Madagascar": "Madagascar", "Malaysia": "Malásia",
    "Nigeria": "Nigéria", "Russia": "Rússia", "South Africa": "África do Sul", "Tanzania": "Tanzânia",
    "Thailand": "Tailândia", "Vietnam": "Vietnã", "Other": "Outros países", "World total (rounded)": "Total mundial (arredondado)",
}
NOTA_GERAL = ("Toneladas de óxidos de terras raras (equivalente). Inclui lantanídeos e ítrio e exclui a maior parte do escândio "
              "(nota 1). Produção de 2025 estimada. Definição de reservas no Apêndice C do USGS (nota 10)")
NOTAS = {
    "11": "produção informada, não estimada, em 2024 (nota 11)",
    "12": "produção estimada a partir das importações informadas pela China (nota 12)",
    "13": "as reservas no padrão JORC ou equivalente são de 3,3 milhões de t (nota 13)",
    "14": "a fonte não informa reservas de terras raras; relatório de 2015 da OSCOM indicou 256.000 t de monazita (nota 14)",
}


def ler_usgs():
    """Quanto cada país produziu em 2024 e 2025 e quanto tem de reservas, segundo o USGS?"""
    with pdfplumber.open(PDF) as pdf:
        pag = pdf.pages[1]
        letras = pag.chars
        palavras = pag.extract_words(extra_attrs=["size"], keep_blank_chars=False)
    topo = min(p["top"] for p in palavras if p["text"] == "Reserves" and p["x0"] > 400)
    fim = min(p["top"] for p in palavras if p["text"] == "Resources:" and p["top"] > topo)
    area = [c for c in letras if topo < c["top"] < fim]
    normais = [c for c in area if c["size"] > 8 and c["text"].strip()]
    pequenas = [c for c in area if c["size"] <= 8 and c["text"].strip()]
    linhas = {}
    for c in normais:
        linhas.setdefault(round(c["bottom"]), []).append(c)
    saida = []
    for y, cs in sorted(linhas.items()):
        cs.sort(key=lambda c: c["x0"])
        # colunas: nome à esquerda, 2024, 2025 e reservas (limites medidos na página, em pontos)
        def celula(a, b):
            achadas = [c for c in cs if a <= c["x0"] < b]
            notas = sorted((c for c in pequenas if a <= c["x0"] < b and abs(c["top"] - cs[0]["top"]) < 5), key=lambda c: c["x0"])
            return "".join(c["text"] for c in achadas), "".join(c["text"] for c in notas)
        nome = celula(0, 240)[0]
        ingles = next((k for k in PAISES if k.replace(" ", "") == nome), None)
        if not ingles:
            continue
        saida.append((ingles, *celula(240, 330), *celula(330, 400), *celula(400, 600)))
    assert [s[0] for s in saida] == list(PAISES), [s[0] for s in saida]
    return saida


def numero(texto):
    """'—' é zero e 'NA' é não informado (legenda do USGS); '>' fica na observação."""
    if texto == "NA":
        return pd.NA
    if texto == "—":
        return 0
    assert re.fullmatch(r">?\d{1,3}(,\d{3})*", texto), texto
    return int(texto.lstrip(">").replace(",", ""))


def tabela_paises():
    linhas = []
    for ingles, p24, n24, p25, n25, res, nres in ler_usgs():
        obs = [NOTAS[n] for n in dict.fromkeys([n24, n25, nres]) if n]
        if "NA" in (p24, p25, res) and nres != "14":
            obs.append("reservas não informadas (NA)")
        if res.startswith(">"):
            obs.append("o USGS publica as reservas como mais de 75.000.000 t")
        tipo = {"Other": "outros", "World total (rounded)": "total"}.get(ingles, "país")
        linhas.append([tipo, PAISES[ingles], numero(p24), numero(p25), numero(res), "; ".join([NOTA_GERAL] + obs), FONTE_USGS, LEITURA])
    linhas.append(["Brasil (ANM)", "Brasil (ANM, Sumário Mineral 2026)", pd.NA, 40, 11_500_000,
                   "Outra fonte, com outro método: não somar com o USGS. Reservas provadas e prováveis declaradas pelas empresas no "
                   "relatório anual de lavra, ano-base 2025, em óxido contido (p. 4); produção de 2025 (p. 5), na versão no ar em 19/12/2026",
                   FONTE_ANM, LEITURA])
    df = pd.DataFrame(linhas, columns=["tipo_linha", "pais", "producao_2024_t", "producao_2025_t_estimada", "reservas_t",
                                       "observacao", "fonte", "data_leitura"])
    for c in ["producao_2024_t", "producao_2025_t_estimada", "reservas_t"]:
        df[c] = df[c].astype("Int64")
    # conferência com os valores que o Pedro leu na captura da tabela
    ref = df.set_index("pais")
    assert ref.loc["Brasil"].tolist()[1:4] == [560, 2000, 11_000_000], ref.loc["Brasil"].tolist()
    assert ref.loc["China", "reservas_t"] == 44_000_000
    # a soma das linhas, arredondada, precisa dar o total do USGS (pega coluna trocada ou nota colada ao valor)
    soma = df[df.tipo_linha.isin(["país", "outros"])][["producao_2024_t", "producao_2025_t_estimada", "reservas_t"]].sum()
    assert [round(soma.iloc[0], -4), round(soma.iloc[1], -4)] == [380_000, 390_000] and 75e6 <= soma.iloc[2] < 76e6, soma
    print("soma das linhas do USGS:", soma.to_dict())
    return df


# NCMs confirmados na tabela oficial do Comex Stat (/tables/ncm) em 19/12/2026
NCMS = ["25309030", "28053010", "28053090", "28469090", "85051100"]
LIMITE_NCM = {
    "25309030": "Minério declarado neste código; o que sai em códigos genéricos não aparece",
    "28053010": "Liga de cério (mischmetal)",
    "28053090": "Outros metais de terras raras, escândio e ítrio",
    "28469090": "Código genérico ('outros compostos'): não isola o carbonato misto nem identifica a empresa",
    "85051100": "Ímãs permanentes de qualquer metal, inclusive os que não são de terras raras (por exemplo, Alnico): "
                "não mede ímã de terras raras",
}


def importacao_imas(de, ate):
    """Quanto o Brasil importou de ímãs permanentes de metal, por ano e país de origem?"""
    esp = importlib.util.spec_from_file_location("comex", "src/04_comex.py")
    comex = importlib.util.module_from_spec(esp)
    esp.loader.exec_module(comex)
    dados = {}
    for detalhe in ("country", "state"):
        corpo = {"flow": "import", "monthDetail": False, "period": {"from": de, "to": ate},
                 "filters": [{"filter": "ncm", "values": ["85051100"]}],
                 "details": ["ncm", detalhe], "metrics": ["metricFOB", "metricKG"]}
        x = pd.DataFrame(comex.chamar("/general", corpo)["list"])
        x = x.rename(columns={"coNcm": "ncm", "ncm": "descricao", "year": "ano", "metricFOB": "fob_usd", "metricKG": "kg"})
        x[["ano", "fob_usd", "kg"]] = x[["ano", "fob_usd", "kg"]].astype("int64")
        dados[detalhe] = x
    return dados["country"], dados["state"], comex.chamar("/general/dates/updated")["updated"]


def principal(df, col):
    """Maior país ou UF em peso, por código e ano, com a parte dele no peso total."""
    x = df.groupby(["ncm", "ano", col]).kg.sum().reset_index().sort_values(["ncm", "ano", "kg", col], ascending=[True, True, False, True])
    total = x.groupby(["ncm", "ano"]).kg.transform("sum")
    x["pct"] = (100 * x.kg / total.where(total > 0)).round(1)
    return x.drop_duplicates(["ncm", "ano"]).set_index(["ncm", "ano"])


def valor(pais, uf, fluxo, meses, fonte, atualizado):
    """Peso, valor, valor por tonelada, principal país e principal UF de cada código, ano a ano (com os anos zerados)."""
    desc = pais.drop_duplicates("ncm").set_index("ncm").descricao
    tot = pais.groupby(["ncm", "ano"])[["kg", "fob_usd"]].sum()
    a, b = principal(pais, "country"), principal(uf, "state")
    # as duas saídas da API (por país e por UF) precisam dar o mesmo total
    assert tot.equals(uf.groupby(["ncm", "ano"])[["kg", "fob_usd"]].sum()), f"{fluxo}: país e UF com totais diferentes"
    linhas = []
    for ncm in [n for n in NCMS if n in desc.index]:
        for ano in range(2015, 2027):
            tem = (ncm, ano) in tot.index
            kg, fob = tot.loc[(ncm, ano)] if tem else (0, 0)
            obs = LIMITE_NCM[ncm]
            # abaixo de 1 t o valor por tonelada é de amostra, não de mercado
            por_t = round(fob / (kg / 1000)) if kg >= 1000 else pd.NA
            if 0 < kg < 1000:
                obs += "; menos de 1 t no período: valor por tonelada não calculado"
            com_peso = tem and kg > 0
            linhas.append([fluxo, ncm, desc[ncm], ano, meses, kg / 1000, fob, por_t,
                           a.loc[(ncm, ano), "country"] if com_peso else "", a.loc[(ncm, ano), "pct"] if com_peso else pd.NA,
                           b.loc[(ncm, ano), "state"] if com_peso else "", b.loc[(ncm, ano), "pct"] if com_peso else pd.NA,
                           obs, fonte, atualizado])
    return pd.DataFrame(linhas, columns=["fluxo", "ncm", "descricao", "ano", "meses", "toneladas", "fob_usd", "usd_por_t",
                                         "pais_principal", "pct_peso_pais_principal", "uf_principal", "pct_peso_uf_principal",
                                         "observacao", "fonte", "atualizado"])


def main():
    paises = tabela_paises()
    paises.to_csv(f"{SAIDA}/c7_01_reservas_producao_pais.csv", index=False, encoding="utf-8", lineterminator="\n")
    print(paises.drop(columns=["observacao", "fonte"]).to_string(index=False))

    pais, uf = (pd.read_csv(f"{SAIDA}/c4_comex_mesmo_periodo_{r}.csv", dtype={"ncm": str}) for r in ("pais", "uf"))
    pais, uf = pais[pais.ncm.isin(NCMS)], uf[uf.ncm.isin(NCMS)]
    meses, fonte, atualizado = pais.meses.iloc[0], pais.fonte.iloc[0], pais.atualizado.iloc[0]
    assert meses == "01-11" and pais.ano.max() == 2026
    ip, iu, agora = importacao_imas("2015-01", f"2026-{meses[-2:]}")
    assert agora == atualizado, f"Comex Stat mudou ({atualizado} -> {agora}): rodar src/04_comex.py de novo"
    v = pd.concat([valor(pais, uf, "exportação", meses, fonte, atualizado), valor(ip, iu, "importação", meses, fonte, atualizado)])
    for c in ["fob_usd", "usd_por_t"]:
        v[c] = v[c].astype("Int64")
    v["toneladas"] = v.toneladas.round(3)
    v.to_csv(f"{SAIDA}/c7_02_exportacao_valor.csv", index=False, encoding="utf-8", lineterminator="\n")

    # por país de destino: só exportação
    d = pais.groupby(["ncm", "descricao", "ano", "country"])[["kg", "fob_usd"]].sum().reset_index()
    d["pct_peso"] = (100 * d.kg / d.groupby(["ncm", "ano"]).kg.transform("sum").replace(0, float("nan"))).round(1)
    d["pct_valor"] = (100 * d.fob_usd / d.groupby(["ncm", "ano"]).fob_usd.transform("sum")).round(1)
    d["toneladas"] = (d.kg / 1000).round(3)
    d = d.sort_values(["ncm", "ano", "kg", "country"], ascending=[True, True, False, True]).rename(columns={"country": "pais_destino"})
    d["meses"], d["fonte"], d["atualizado"] = meses, fonte, atualizado
    d[["ncm", "descricao", "ano", "meses", "pais_destino", "toneladas", "pct_peso", "fob_usd", "pct_valor", "fonte", "atualizado"]].to_csv(
        f"{SAIDA}/c7_03_exportacao_destino.csv", index=False, encoding="utf-8", lineterminator="\n")
    print(v[["fluxo", "ncm", "ano", "toneladas", "fob_usd", "usd_por_t", "pais_principal", "pct_peso_pais_principal", "uf_principal", "pct_peso_uf_principal"]].to_string(index=False))
    print(len(v), "linhas em c7_02;", len(d), "em c7_03")


if __name__ == "__main__":
    main()
