"""Fase 7 (extensão): recursos de terras raras por região, sem somar.

Gera sql/resultados/c7_06_regioes_recursos.csv. A tabela é uma transcrição de publicações do SGB, da ANM e do USGS,
feita à mão. Para cada linha, o script abre a página citada do PDF e confere se o valor (ou o nome do lugar) está lá.

Regras:
- "reserva" só para reserva lavrável, provada ou provável, ou para o total que a própria fonte chama de reserva do país.
- "Reserva medida" ou "estimada" de trabalhos antigos, sem estudo econômico citado, entra como recurso; o termo original
  fica em termo_na_fonte.
- A coluna "base" diz o que foi medido (óxido contido, minério ou monazita). Bases diferentes não se comparam nem se somam.
- Valor declarado só por empresa é omitido: a linha fica com valor vazio e o aviso na observação.

Os PDFs ficam em data/raw/ (fora do Git); os links estão na coluna "link". Rodar da raiz: python src/07_regioes.py
"""
import re

import pandas as pd
import pdfplumber

SAIDA = "sql/resultados/c7_06_regioes_recursos.csv"
LEITURA = "2026-12-19"
RIGEO = "https://rigeo.sgb.gov.br/handle/doc/"
FONTES = {  # sigla: (arquivo, nome, link)
    "SGB2015": ("sgb/irm_terras_raras_2015.pdf", "SGB, Avaliação do Potencial de Terras Raras no Brasil (2015)", RIGEO + "16923"),
    "SEIS": ("sgb/irm_morro_dos_seis_lagos.pdf", "SGB, Projeto Avaliação do Potencial de Terras Raras: Morro dos Seis Lagos (2019)", RIGEO + "21245"),
    "GO2020": ("sgb/informe_tecnico_18_2020.pdf", "SGB, Informe Técnico 18: Granito Serra Dourada, Goiás (2020)", RIGEO + "21964"),
    "RR2023": ("sgb/irm_07_fosfato_etr_campo_novo_rr.pdf", "SGB, Informe de Recursos Minerais: Campos Novos, Roraima (2023)", RIGEO + "24598"),
    "PI2025": ("sgb/informe_tecnico_27.pdf", "SGB, Informe Técnico 27: borda oriental da Bacia do Parnaíba (2025)", RIGEO + "25587"),
    "BA2025": ("sgb/irm_11_terras_raras_na_bahia.pdf", "SGB, Terras Raras no Estado da Bahia: Síntese dos Principais Prospectos (2025)", RIGEO + "25798"),
    "SGB2026": ("sgb/panorama_potencial_minerais_criticos_2026.pdf", "SGB, Panorama do Potencial de Minerais Críticos (2026)", RIGEO + "26038"),
    "ANM2026": ("anm/sumario-mineral-2026-terras-raras.pdf", "ANM, Sumário Mineral Brasileiro 2026, Terras Raras",
                "https://www.gov.br/anm/pt-br/assuntos/economia-mineral/publicacoes/sumario-mineral/sumario-mineral-brasileiro-2026/terras-raras-.pdf"),
    "USGS2026": ("usgs/mcs2026-rare-earths.pdf", "USGS, Mineral Commodity Summaries 2026, Rare Earths",
                 "https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-rare-earths.pdf"),
}
RES, MED, SEM, POT, OCO = "reserva", "recurso medido", "recurso sem classe definida", "potencial", "ocorrência"
OXIDO, MINERIO, MONAZITA = "óxido de terras raras contido", "minério", "monazita"
DUVIDA, DUVIDA_M = "não está claro (minério ou óxido contido)", "não está claro (monazita ou óxido contido)"
MT, MIL, T = "milhões de t", "mil t", "t"
EMPRESA = "Há valor declarado pela empresa; omitido porque a fonte primária da empresa não foi conferida"
ARAXA = ("O mesmo depósito aparece no SGB com números diferentes: 14,20 e 7,73 milhões de t (2015) e 17,22 milhões de t a 2,78% (2026). "
         "O texto de 2015 chama a soma (22 milhões) de óxido contido, mas dá um teor para cada parte, o que é próprio de minério. "
         "A dúvida fica registrada, sem escolha")
PAIS = ("As fontes divergem: SGB 2026, 21 milhões de t (23% do mundo), com base no USGS de 2025; USGS 2026, 11 milhões; "
        "ANM 2026, 11,5 milhões; ANM 2025, 11,4 milhões. Nenhuma foi escolhida")
NAO_SEPARA = "A fonte não separa a quantidade de minerais de terras raras"

# provincia, uf, tipo de depósito, categoria, termo na fonte, valor, unidade, base, teor %, ano do dado, fonte, página do PDF, conferir, observação
LINHAS = [
    # Totais do país: a mesma coisa medida por fontes diferentes
    ("Brasil (total)", "BR", "todos", RES, "reservas", 21, MT, OXIDO, None, 2025, "SGB2026", 33, "21Mt", PAIS),
    ("Brasil (total)", "BR", "todos", RES, "reservas provadas e prováveis", 11.4, MT, OXIDO, None, 2024, "SGB2026", 33, "11,4Mt",
     "O SGB cita a ANM (Sumário Mineral 2025, ano-base 2024). " + PAIS),
    ("Brasil (total)", "BR", "todos", RES, "reservas provadas e prováveis", 11.5, MT, OXIDO, None, 2025, "ANM2026", 4, "11,5",
     "Declaradas pelas empresas no relatório anual de lavra. " + PAIS),
    ("Brasil (total)", "BR", "todos", RES, "reserves", 11, MT, OXIDO, None, 2025, "USGS2026", 2, "11,000,000", PAIS),
    # Carbonatitos e complexos alcalinos
    ("Araxá", "MG", "carbonatito (manto de intemperismo)", RES, "reserva lavrável (CBMM)", 14.20, MT, DUVIDA, 3.02, 2013, "SGB2015", 86, "14,20Mt", ARAXA),
    ("Araxá", "MG", "carbonatito (manto de intemperismo)", RES, "reserva lavrável (CODEMIG)", 7.73, MT, DUVIDA, 2.35, 2013, "SGB2015", 86, "7,73Mt", ARAXA),
    ("Araxá", "MG", "carbonatito (manto de intemperismo)", SEM, "recursos estimados (CBMM/CODEMIG)", 17.22, MT, DUVIDA, 2.78, 2013, "SGB2026", 34, "17,22",
     ARAXA + ". Situação na fonte: inativo"),
    ("Catalão I", "GO", "carbonatito (manto de intemperismo)", RES, "reserva lavrável", 78.9, MT, MINERIO, 8.67, 2014, "SGB2015", 93, "78,9Mt",
     "A mesma publicação traz outros números: 119 milhões de t a 5,5% (p. 97) e 41,4 milhões de t a 5,39% como reserva medida (p. 22)"),
    ("Catalão II", "GO", "carbonatito", SEM, "recurso estimado", 25, MT, MINERIO, 0.98, 2014, "SGB2015", 94, r"25Mt@0\.98", "A fonte não informa a classe do recurso"),
    ("Seis Lagos", "AM", "carbonatito (crosta laterítica)", SEM, "recurso estimado", 43.5, MT, MINERIO, 1.5, 1996, "SGB2015", 73, "43,5Mt",
     "Diverge do estudo do SGB de 2019: 250 mil t a 0,65%. Dentro de terra indígena"),
    ("Seis Lagos", "AM", "carbonatito (crosta laterítica)", MED, "recurso medido", 250, MIL, DUVIDA, 0.65, 2019, "SEIS", 7, "250miltoneladas",
     "Diverge do SGB de 2015: 43,5 milhões de t a 1,5%. O texto não deixa claro se é minério ou óxido contido, e a p. 98 chama o mesmo número de reserva. Dentro de terra indígena"),
    ("Barra do Itapirapuã", "PR", "carbonatito", SEM, "reserva estimada", 2.4, MT, MINERIO, 1.29, 1988, "SGB2015", 83, "2,4Mt",
     "Só o lado do Paraná; equivale a 30,8 mil t de óxido na fonte. A p. 22 traz 97,96 mil t a 4,89%, como reserva aprovada em 2013"),
    ("Itapirapuã", "SP", "carbonatito", SEM, "reserva estimada", 44.8, MT, MINERIO, 0.7, 1988, "SGB2015", 82, "44,8Mt", "Estimativa antiga, sem classe informada"),
    ("Poços de Caldas (Morro do Ferro)", "MG", "complexo alcalino", SEM, "reserva estimada", 300, MIL, OXIDO, None, 1994, "SGB2015", 111, "300mt",
     "Estimativa de trabalhos da década de 1970, ligada ao tório. " + EMPRESA),
    # Argila iônica e granitos
    ("Minaçu (Pela Ema, granito Serra Dourada)", "GO", "argila iônica", RES, "reservas", None, None, None, None, 2026, "SGB2026", 34, "PelaEma",
     "Única mina de terras raras em operação em 2025 (ANM 2026, p. 11). " + EMPRESA),
    ("Minaçu (granito Serra Dourada)", "GO", "argila iônica", POT, "potencial", None, None, None, None, 2020, "GO2020", 5, "áreaspotenciais",
     "O SGB aponta novas áreas com potencial no mesmo granito, sem quantidade. Não foi achada uma síntese do SGB só de Goiás"),
    ("Nova Roma (Carina)", "GO", "argila iônica", SEM, "recursos estimados", None, None, None, None, 2026, "SGB2026", 34, "Carina", EMPRESA),
    ("Iporá (PCH)", "GO", "carbonatito e argila iônica", SEM, "recursos estimados", None, None, None, None, 2026, "SGB2026", 34, "PCH", EMPRESA),
    ("Poços de Caldas (Caldeira, Colossus)", "MG", "argila iônica", SEM, "recursos estimados", None, None, None, None, 2026, "SGB2026", 34, "Caldeira", EMPRESA),
    ("Padre Paraíso (Caladão)", "MG", "argila iônica", SEM, "recursos estimados", None, None, None, None, 2026, "SGB2026", 34, "Caladão", EMPRESA),
    ("Apuí (Ema)", "AM", "argila iônica", SEM, "recursos estimados", None, None, None, None, 2026, "SGB2026", 34, "Ema10|Ema", EMPRESA),
    ("Pitinga", "AM", "granito (xenotima)", SEM, "reserva estimada", 2, MT, "xenotima (minério)", None, 2013, "SGB2015", 22, "2Mtdexenotima",
     "O teor diverge na mesma publicação: 1% de ítrio (p. 151) ou 0,1% de óxido de ítrio (p. 153)"),
    # Bahia
    ("Complexo Jequié", "BA", "argila iônica, monazita e rocha dura", POT, "potencial", None, None, None, None, 2025, "BA2025", 6, "Jequié",
     "Reúne a maior parte das áreas pedidas no estado. " + EMPRESA),
    ("Lagoa Real", "BA", "albitito com urânio", OCO, "sem estimativa para terras raras", None, None, None, None, 2025, "BA2025", 43, "Nãoháestimativas", "Terras raras seriam subproduto do urânio"),
    ("Novo Horizonte (Remédios)", "BA", "argila iônica", OCO, "sem publicação sobre recurso", None, None, None, None, 2025, "BA2025", 47, "Nãohápublicação", "Sem quantidade publicada"),
    ("Grupo Bambuí (fluorita)", "BA", "fluorita em rocha carbonática", OCO, "recurso estimado", None, None, None, None, 2012, "BA2025", 50, "28Mt",
     "A fonte traz 28 milhões de t de neodímio, sem teor nem método. É mais que o dobro da reserva brasileira de todas as terras raras no USGS 2026; valor omitido por suspeita de erro de unidade"),
    ("Cumuruxatiba", "BA", "placer marinho", MED, "reserva medida", 4.5, MIL, MONAZITA, None, 1972, "SGB2015", 185, "4,5mt",
     "A síntese da Bahia (2025) traz 4.000 t na p. 53 e 4,5 milhões de t na p. 55, citando o mesmo trabalho de 1972; a segunda parece erro de unidade"),
    ("Pratigi", "BA", "placer antigo", MED, "reserva medida", 266, MT, "areia com minerais pesados", None, 2010, "BA2025", 56, "266milhões",
     NAO_SEPARA + ". Teor de 3,09% de minerais pesados, não de terras raras. Dentro de APA"),
    # Litoral
    ("Litoral do Brasil (placeres)", "BR", "placer marinho", SEM, "reservas conhecidas", 140.21, MIL, DUVIDA_M, None, 2013, "SGB2015", 180, "140,21",
     "Total nacional: já inclui depósitos que aparecem em outras linhas. A p. 22 da mesma publicação fala em mais de 600 mil t em placeres. A fonte não diz com clareza se o número é de monazita ou de óxido"),
    ("Brejo Grande e Pacatuba", "SE", "placer marinho", SEM, "recurso estimado", 62, MIL, MONAZITA, None, 1972, "SGB2015", 184, "62mt", "Situação na fonte: ocorrência"),
    ("Anchieta", "ES", "placer marinho", MED, "reserva medida", 698, T, MONAZITA, None, 2002, "SGB2015", 186, "698toneladas", "A monazita tem 60,02% de óxido"),
    ("Aracruz", "ES", "placer marinho", MED, "reserva medida", 2.9, MIL, MONAZITA, None, 1986, "SGB2015", 186, "2,9mt", "A monazita tem 59,98% de óxido"),
    ("São Francisco de Itabapoana (Buena)", "RJ", "placer marinho", MED, "reserva medida", None, None, MONAZITA, None, 1974, "SGB2015", 188, r"31\.883",
     "Valor omitido por unidade duvidosa: a tabela traz medida 31.883, indicada 8.768 e inferida 6.284, com o título em mil t"),
    ("Paranaguá", "PR", "placer marinho", MED, "reserva medida", 55, T, MONAZITA, None, 2002, "SGB2015", 190, "55ton", "Situação na fonte: ocorrência. A monazita tem 1,81% de óxido, segundo a fonte"),
    # Novas áreas
    ("Borda oriental da Bacia do Parnaíba", "PI", "rocha fosfática", OCO, "ocorrências", None, None, None, None, 2025, "PI2025", 1, "39novas|39new",
     "39 novas ocorrências, com teor médio de 0,4% e máximo de 2,3% nas concreções fosfáticas; sem quantidade"),
    ("Campos Novos", "RR", "rocha alcalina e fosfato", OCO, "prospecto", None, None, None, None, 2023, "RR2023", None, "prospectoparaETR", "Prospecto com anomalias; sem quantidade de terras raras"),
]
COLUNAS = ["provincia", "uf", "tipo_de_deposito", "categoria", "termo_na_fonte", "valor", "unidade", "base", "teor_pct", "ano",
           "fonte", "pagina_pdf", "link", "data_leitura", "observacao"]


def confere(abertos, sigla, pagina, padrao):
    """Procura o trecho na página citada, sem contar espaços; devolve a página onde achou (None na entrada = procurar no texto todo)."""
    if sigla not in abertos:
        abertos[sigla] = pdfplumber.open("data/raw/" + FONTES[sigla][0])
    pdf = abertos[sigla]
    for n in [pagina] if pagina else range(1, len(pdf.pages) + 1):
        p = pdf.pages[n - 1]
        meio = p.width / 2  # duas colunas: lê a página inteira e cada metade
        textos = [p.extract_text() or ""] + [p.crop((a, 0, b, p.height), strict=False).extract_text() or "" for a, b in [(0, meio), (meio, p.width)]]
        p.close()
        if any(re.search(padrao, re.sub(r"\s+", "", t)) for t in textos):
            return n
    return None


if __name__ == "__main__":
    abertos, saida, faltam = {}, [], []
    for prov, uf, tipo, cat, termo, valor, unid, base, teor, ano, sigla, pag, padrao, obs in LINHAS:
        achou = confere(abertos, sigla, pag, padrao)
        if achou is None:
            faltam.append((prov, sigla, pag, padrao))
        assert (valor is None) == (unid is None), prov
        saida.append([prov, uf, tipo, cat, termo, valor, unid, base, teor, ano, FONTES[sigla][1], achou, FONTES[sigla][2], LEITURA, obs])
    assert not faltam, f"Trecho não encontrado na página citada: {faltam}"
    df = pd.DataFrame(saida, columns=COLUNAS)
    df.to_csv(SAIDA, index=False, encoding="utf-8")
    print(f"{len(df)} linhas, {df.valor.notna().sum()} com valor; trecho conferido na página em todas")
    print(df.groupby("categoria").size().to_string())
