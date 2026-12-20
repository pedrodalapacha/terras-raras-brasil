"""Fase 6: conferência em Excel dos números principais dos capítulos 2, 4 e 5.

Uso:  python src/06_excel.py                 gera as duas planilhas, recalcula no Excel e grava o resultado
      python src/06_excel.py --so-conferir   relê as planilhas já salvas (depois de abertas à mão), limpa os
                                             metadados e grava o resultado, sem gerar de novo

Entradas: processos_tr, processos_tr_municipio, receita_empresas e cap5_processos (data/processed),
          docs/controladoras.csv e as tabelas publicadas em sql/resultados (para comparar).
Saídas:   data/excel/terras_raras_conferencia_completa.xlsx   completa, só local
          data/release/terras_raras_conferencia_publica.xlsx  pública, vai como Release (fora do Git)
          docs/conferencia_excel.md                           resultado do recálculo

Na base entram só os dados de cada processo. Todo total é fórmula do Excel; os números publicados ficam
numa coluna própria, para comparar. Pessoa física e empresário individual: ver montar_base().
"""
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import duckdb
import openpyxl
import pandas as pd
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter as letra

sys.path.insert(0, str(Path(__file__).parent))
from comum import pessoas_ligadas  # noqa: E402
from config import CORTE_SCM, DATA, FASES_JUNTAS, PROCESSED, RAIZ  # noqa: E402

COMPLETA = DATA / "excel" / "terras_raras_conferencia_completa.xlsx"
PUBLICA = DATA / "release" / "terras_raras_conferencia_publica.xlsx"
RELATORIO = RAIZ / "docs" / "conferencia_excel.md"
DESCONHECIDA = "controladora desconhecida"
EI = "Empresário individual (não identificado)"
SO_COMPLETA = "só na versão completa"
MINIMO = 5  # menor número de processos permitido numa linha agregada da versão pública

FAIXAS = [(None, 2009), (2010, 2019), (2020, 2026)]

# coluna do capítulo 5 -> título na planilha
TERRITORIOS = {
    "Total TI": "Terra indígena",
    "UC proteção integral": "UC de proteção integral",
    "UC uso sustentável (sem APA e RPPN)": "UC de uso sustentável, sem APA e RPPN",
    "UC RPPN": "RPPN",
    "UC APA": "APA",
    "Total Quilombo": "Quilombo",
}
LIMITE = ("A base vem dos arquivos já tratados pelo projeto, e as marcações de território vêm do cálculo "
          "geométrico do capítulo 5. O Excel confere a contagem, não o tratamento nem a geometria.")


# Como a versão pública mostra o território: só estes agrupamentos. Cada um lista os tipos que entram na conta.
AGRUPADOS = {
    "Coincide com algum território": list(TERRITORIOS.values()),
    "Coincide, sem contar APA": [t for t in TERRITORIOS.values() if t != "APA"],
    "Coincide só com APA": None,  # coincide com algum e não coincide quando a APA sai da conta
    "Coincide com TI, proteção integral ou quilombo": ["Terra indígena", "UC de proteção integral", "Quilombo"],
}
assert set(AGRUPADOS["Coincide com TI, proteção integral ou quilombo"]) < set(TERRITORIOS.values())
# Colunas da aba Base: a letra na versão completa -> a letra na pública, que não tem as seis por tipo (J a O)
NA_PUBLICA = dict(zip("ABCDEFGHI" + "VWXY" + "PQRSTU", "ABCDEFGHIJKLMNOPQRS"))


# ---------- dados ----------
def montar_base():
    """Uma linha por processo ativo. Pessoa física nunca tem nome nem documento.

    O empresário individual (o nome da empresa é o nome da pessoa) tem um código (EI-01...) no lugar do CNPJ,
    necessário para contar titulares distintos. Devolve também a marcação das linhas que a versão pública não
    pode detalhar: pessoa física, empresário individual e empresa cuja razão social traz o nome completo de uma
    pessoa ligada aos processos.
    """
    con = duckdb.connect()

    def arq(nome):
        return (PROCESSED / nome).as_posix()

    # Que dados de cada processo ativo entram na base?
    b = con.sql(f"""
        SELECT p.DSProcesso, p.DSFaseProcesso AS fase, p.ano_protocolo AS ano, p.tipo_pessoa,
               p.titular, p.cnpj_raiz, p.substancias_tr, rf.razao_social,
               coalesce(p.tipo_pessoa = 'J' AND rf.natureza_juridica = '2135', false) AS ei,
               m.municipios, c.* EXCLUDE (DSProcesso, DSFaseProcesso, tipo_pessoa, ufs)
        FROM '{arq("processos_tr.parquet")}' p
        LEFT JOIN '{arq("receita_empresas.parquet")}' rf ON rf.cnpj_basico = p.cnpj_raiz
        LEFT JOIN (SELECT DSProcesso, string_agg(NMMunicipio || ' - ' || SGUF, '; ' ORDER BY SGUF, NMMunicipio)
                   AS municipios FROM '{arq("processos_tr_municipio.parquet")}' GROUP BY 1) m
               ON m.DSProcesso = p.DSProcesso
        LEFT JOIN '{arq("cap5_processos.parquet")}' c ON c.DSProcesso = p.DSProcesso
        ORDER BY p.DSProcesso""").df()
    assert len(b) == b.DSProcesso.nunique()

    pf = b.tipo_pessoa == "F"
    assert b.loc[pf, ["titular", "cnpj_raiz"]].isna().all().all(), "pessoa física com nome ou documento"
    # Código do empresário individual: ordem por quantidade e ano, não pelo CNPJ
    ordem = b[b.ei].groupby("cnpj_raiz").agg(n=("ano", "size"), a=("ano", "min")).sort_values(["n", "a"]).index
    codigo = {r: f"EI-{i:02d}" for i, r in enumerate(ordem, 1)}

    principal = b.tr_principal.map({True: "sim", False: "não"})
    d = pd.DataFrame({
        "Processo": b.DSProcesso,
        "Fase": b.fase,
        "Ano de protocolo": b.ano.astype(int),
        "Tipo de titular": b.tipo_pessoa.map({"J": "Pessoa jurídica", "F": "Pessoa física"}),
        "Titular (razão social)": b.razao_social.where(~b.ei, EI).where(~pf),
        "Raiz do CNPJ ou código": b.cnpj_raiz.where(~b.ei, b.cnpj_raiz.map(codigo)).where(~pf),
        "Municípios": b.municipios,
        "Substâncias de terras raras (SCM)": b.substancias_tr,
        "Terra rara é a principal (SIGMINE)": principal.where(principal.notna(), "sem polígono"),
    })
    for col, titulo in TERRITORIOS.items():
        d[titulo] = b[col].replace({"sobrepõe": "coincide"}).fillna("sem polígono")
    nomes = pessoas_ligadas()[2]
    com_nome = b.razao_social.fillna("").str.upper().map(lambda r: any(x in r for x in nomes))
    return d, codigo, pf | b.ei | (~pf & com_nome)


def agregar(ocultas):
    """Versão pública: as linhas protegidas viram fase x faixa de ano x coincide com território, com quantidade.

    Faixas de ano vizinhas são somadas até nenhuma linha ter menos de MINIMO processos; entre as divisões
    possíveis, fica a mais detalhada. As fases que nem assim chegam ao mínimo são somadas em FASES_JUNTAS.
    """
    grupo = {f: g for g, fs in FASES_JUNTAS.items() for f in fs}
    o = pd.DataFrame({
        "fase": ocultas["Fase"].replace(grupo), "ano": ocultas["Ano de protocolo"],
        "coincide": (ocultas[list(TERRITORIOS.values())] == "coincide").any(axis=1).map({True: "sim", False: "não"})})
    assert o.ano.max() <= FAIXAS[-1][1]
    divisoes = [[[0], [1], [2]], [[0, 1], [2]], [[0], [1, 2]], [[0, 1, 2]]]  # da mais para a menos detalhada

    def rotulo(d):
        ini, fim = FAIXAS[d[0]][0], FAIXAS[d[-1]][1]
        return "todos os anos" if len(d) == 3 else f"até {fim}" if ini is None else f"{ini} a {fim}"

    linhas = []
    for (fase, coincide), g in o.groupby(["fase", "coincide"]):
        n = [int(g.ano.between(a or 0, z).sum()) for a, z in FAIXAS]
        for div in divisoes:
            q = [sum(n[i] for i in d) for d in div]
            if all(x == 0 or x >= MINIMO for x in q):
                linhas += [(fase, rotulo(d), coincide, x) for d, x in zip(div, q) if x]
                break
        else:
            sys.exit(f"Linha agregada com menos de {MINIMO} processos: {fase}, coincide = {coincide}. Rever FASES_JUNTAS.")
    a = pd.DataFrame(linhas, columns=["Fase", "Faixa do ano de protocolo", "Coincide com algum território",
                                      "Quantidade de processos"])
    assert a.iloc[:, 3].sum() == len(ocultas) and a.iloc[:, 3].min() >= MINIMO
    return a


def agrupar_territorios(base):
    """Versão pública: troca as seis colunas por tipo de território pelos quatro agrupamentos, já como dado.

    Não mostra por processo qual é o tipo. A regra é a mesma das fórmulas da versão completa.
    """
    toca = {g: (base[t] == "coincide").any(axis=1) for g, t in AGRUPADOS.items() if t}
    algum, sem_apa = toca["Coincide com algum território"], toca["Coincide, sem contar APA"]
    toca["Coincide só com APA"] = algum & ~sem_apa
    base = base.drop(columns=list(TERRITORIOS.values()))
    for g in AGRUPADOS:
        base[g] = toca[g].map({True: "sim", False: "não"})
    return base


def montar_controladoras(codigo, publica):
    """As raízes pesquisadas no capítulo 4. A do empresário individual é a única sem CNPJ no CSV."""
    c = pd.read_csv(RAIZ / "docs" / "controladoras.csv", dtype=str)
    vazia = c.cnpj_raiz.isna()
    assert vazia.sum() == 1 and (c[vazia].razao_social == EI).all()
    # Qual código é o dele? O único empresário individual com concessão de lavra.
    p = pd.read_parquet(PROCESSED / "processos_tr.parquet", columns=["cnpj_raiz", "DSFaseProcesso"])
    conc = p[p.cnpj_raiz.isin(list(codigo)) & (p.DSFaseProcesso == "Concessão de Lavra")].cnpj_raiz.unique()
    assert len(conc) == 1
    c.loc[vazia, "cnpj_raiz"] = codigo[conc[0]]
    if publica:
        c = c[~vazia]

    def pais(s):  # "Estados Unidos (Delaware)" -> "Estados Unidos"
        return s.str.replace(r" \(.*\)$", "", regex=True).replace({"não identificado": DESCONHECIDA})

    return pd.DataFrame({
        "Raiz do CNPJ ou código": c.cnpj_raiz, "Titular (razão social)": c.razao_social,
        "Grupo da pesquisa": c.grupo, "Controladora": c.controladora,
        "País de registro": pais(c.pais_registro), "País da sede": pais(c.pais_sede)})


# ---------- planilha ----------
AZUL = PatternFill("solid", fgColor="44546A")    # cabeçalho de dado
CINZA = PatternFill("solid", fgColor="7F7F7F")   # cabeçalho de fórmula


def cabecalho(ws, linha, nomes, n_dados=None):
    for j, nome in enumerate(nomes, 1):
        c = ws.cell(linha, j, nome)
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = AZUL if n_dados is None or j <= n_dados else CINZA
        c.alignment = Alignment(wrap_text=True, vertical="center")


def larguras(ws, valores):
    for j, v in enumerate(valores, 1):
        ws.column_dimensions[letra(j)].width = v


def cor_bate(ws, faixa):
    for texto, cor in (("bate", "C6EFCE"), ("não bate", "FFC7CE")):
        ws.conditional_formatting.add(faixa, CellIsRule(operator="equal", formula=[f'"{texto}"'],
                                                        fill=PatternFill("solid", bgColor=cor)))


def aba_base(ws, base, k):
    """Completa: dados de A a O e fórmulas de P a Y. Pública: dados de A a M e fórmulas de N a S.

    k = última linha da aba Controladoras.
    """
    n, nd = len(base) + 1, base.shape[1]
    publica = "Coincide com algum território" in base.columns
    assert nd == (13 if publica else 15)
    p = letra(nd + 1)  # coluna "Processos da mesma raiz"
    calc = ["Processos da mesma raiz", "Idem, só na 1ª linha da raiz", "País de registro da controladora",
            "País da sede da controladora", "Controle, pelo registro", "Controle, pela sede"]
    if not publica:
        calc += list(AGRUPADOS)
    cabecalho(ws, 1, list(base.columns) + calc, nd)

    def busca(col, r):  # ÍNDICE + CORRESP na aba Controladoras, pela raiz do CNPJ
        return (f'=IF($D{r}="Pessoa física","",IFERROR(INDEX(Controladoras!${col}$2:${col}${k},'
                f'MATCH($F{r},Controladoras!$A$2:$A${k},0)),"{DESCONHECIDA}"))')

    for r, linha in enumerate(base.astype(object).where(base.notna(), None).itertuples(index=False), 2):
        for j, v in enumerate(linha, 1):
            if v is not None:
                ws.cell(r, j, v)
        ws.cell(r, 6).number_format = "@"
        formulas = [
            f'=IF($F{r}="",0,COUNTIFS($F$2:$F${n},$F{r}))',
            f'=IF($F{r}="",0,IF(COUNTIFS($F$2:$F{r},$F{r})=1,${p}{r},0))',
            busca("E", r), busca("F", r), busca("G", r), busca("H", r),
            f'=IF(COUNTIF($J{r}:$O{r},"coincide")>0,"sim","não")',
            f'=IF(COUNTIF($J{r}:$M{r},"coincide")+COUNTIF($O{r},"coincide")>0,"sim","não")',
            f'=IF(AND($V{r}="sim",$W{r}="não"),"sim","não")',
            f'=IF(COUNTIF($J{r}:$K{r},"coincide")+COUNTIF($O{r},"coincide")>0,"sim","não")',
        ]
        for j, f in enumerate(formulas[:len(calc)], nd + 1):  # na pública, os agrupamentos já são dado
            ws.cell(r, j, f)
    larguras(ws, [14, 26, 10, 16, 40, 14, 30, 22, 14] + [14] * (nd - 9) + [12, 12, 24, 24, 26, 26] + [14] * (len(calc) - 6))
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = f"A1:{letra(nd + len(calc))}{n}"
    ws.row_dimensions[1].height = 62


def aba_controladoras(ws, ctrl, n):
    cabecalho(ws, 1, list(ctrl.columns) + ["Controle, pelo registro", "Controle, pela sede", "Processos na base"], 6)
    for r, linha in enumerate(ctrl.itertuples(index=False), 2):
        for j, v in enumerate(linha, 1):
            ws.cell(r, j, v)
        ws.cell(r, 1).number_format = "@"

        def regra(c, se_brasil):
            return (f'=IF({c}{r}="{DESCONHECIDA}","{DESCONHECIDA}",IF({c}{r}="não se aplica",'
                    f'"sem controlador único",IF({c}{r}="Brasil",{se_brasil},"estrangeira")))')

        ws.cell(r, 7, regra("E", '"ente público brasileiro"'))
        ws.cell(r, 8, regra("F", f'IF(E{r}="Brasil","ente público brasileiro","privada com sede no Brasil")'))
        ws.cell(r, 9, f"=COUNTIFS(Base!$F$2:$F${n},A{r})")
    larguras(ws, [14, 46, 38, 38, 26, 26, 26, 28, 12])
    ws.freeze_panes = "C2"
    ws.row_dimensions[1].height = 32


def aba_conferencia(ws, B, A=None):
    """Cada número publicado e a fórmula que o refaz. B(coluna) devolve a faixa da aba Base.

    As letras são as da versão completa; na pública, B troca pela coluna equivalente (NA_PUBLICA).

    Na versão pública, A(coluna) devolve a faixa da aba Agregado. O que depende de detalhe das linhas agregadas
    fica como "só na versão completa".
    """
    pj = f'COUNTIFS({B("D")},"Pessoa jurídica")'

    def fase(f):
        return f'=COUNTIFS({B("B")},"{f}")'

    def pct_pj(col, v):
        return f'=ROUND(100*COUNTIFS({B(col)},"{v}")/{pj},1)'

    def concessao(v):
        return f'=COUNTIFS({B("B")},"Concessão de Lavra",{B("T")},"{v}")'

    def sim(col):
        return f'=COUNTIFS({B(col)},"sim")'

    # fases pequenas somadas, para não expor pessoa física por subtração (docs/regras.md §3)
    pesquisa, lavra = ["Requerimento de Pesquisa", "Disponibilidade"], ["Requerimento de Lavra", "Apto para Disponibilidade"]
    outras = ["Requerimento de Licenciamento", "Lavra Garimpeira", "Requerimento de Lavra Garimpeira"]

    def varias(fs):
        return "=" + "+".join(fase(f)[1:] for f in fs)

    itens = [
        (2, "Processos ativos", 4382, f'=COUNTA({B("B")})'),
        (2, "Fase: Autorização de Pesquisa", 3517, fase("Autorização de Pesquisa")),
        (2, "Fase: Requerimento de Pesquisa e Disponibilidade", 720, varias(pesquisa)),
        (2, "Fase: Requerimento de Lavra e Apto para Disponibilidade", 73, varias(lavra)),
        (2, "Fase: Direito de Requerer a Lavra", 37, fase("Direito de Requerer a Lavra")),
        (2, "Fase: Concessão de Lavra", 28, fase("Concessão de Lavra")),
        (2, "Fase: outras", 7, varias(outras)),
        (2, "% abertos de 2023 a 2026", 82,
         f'=ROUND(100*COUNTIFS({B("C")},">=2023",{B("C")},"<=2026")/COUNTA({B("B")}),0)'),
        (2, "Processos de pessoa jurídica", 3832, "=" + pj),
        (2, "Processos de pessoa física", 550, f'=COUNTIFS({B("D")},"Pessoa física")'),
        (2, "CNPJs distintos (pela raiz)", 432,
         f'=ROUND(SUMPRODUCT(({B("D")}="Pessoa jurídica")/COUNTIFS({B("F")},{B("F")}&"")),0)'),
        (2, "% dos processos com os 10 maiores titulares", 26,
         f'=ROUND(100*SUMPRODUCT(LARGE({B("Q")},{{1,2,3,4,5,6,7,8,9,10}}))/COUNTA({B("B")}),0)'),
        (2, "Terra rara é a substância principal", 3090, sim("I")),
        (4, "% com controladora estrangeira, pelo registro", 27.7, pct_pj("T", "estrangeira")),
        (4, "% com controladora estrangeira, pela sede", 25.9, pct_pj("U", "estrangeira")),
        (4, "% com controladora desconhecida", 70.4, pct_pj("T", DESCONHECIDA)),
        (4, "Processos com controladora da Austrália", 659, f'=COUNTIFS({B("R")},"Austrália")'),
        (4, "Concessões: controladora estrangeira", 8, concessao("estrangeira")),
        (4, "Concessões: ente público brasileiro", 4, concessao("ente público brasileiro")),
        (4, "Concessões: sem controlador único", 1, concessao("sem controlador único")),
        (4, "Concessões: controladora desconhecida", 15, concessao(DESCONHECIDA)),
        (5, "Coincidem com algum território", 382, sim("V")),
        (5, "Coincidem só com APA", 210, sim("X")),
        (5, "Coincidem, sem contar APA", 172, sim("W")),
        (5, "Coincidem com TI, proteção integral ou quilombo", 72, sim("Y")),
        (5, "Processos sem polígono", 6, f'=COUNTIFS({B("I")},"sem polígono")'),
    ]
    if A:
        def soma(f):
            return f'=COUNTIFS({B("B")},"{f}")+SUMIFS({A("D")},{A("A")},"{f}")'

        total = f'(COUNTA({B("B")})+SUM({A("D")}))'
        publicas = {
            "Processos ativos": "=" + total,
            "Fase: Autorização de Pesquisa": soma("Autorização de Pesquisa"),
            "Fase: Requerimento de Pesquisa e Disponibilidade":
                f'{varias(pesquisa)}+SUMIFS({A("D")},{A("A")},"Requerimento de Pesquisa e Disponibilidade")',
            "Fase: Direito de Requerer a Lavra": soma("Direito de Requerer a Lavra"),
            "Fase: outras": varias(outras) + "".join(f'+SUMIFS({A("D")},{A("A")},"{f}")' for f in outras),
            "% dos processos com os 10 maiores titulares":
                f'=ROUND(100*SUMPRODUCT(LARGE({B("Q")},{{1,2,3,4,5,6,7,8,9,10}}))/{total},0)',
            "Coincidem com algum território": f'=COUNTIFS({B("V")},"sim")+SUMIFS({A("D")},{A("C")},"sim")',
        }
        # não mudam: nenhum processo agregado tem controladora identificada nem falta de polígono
        iguais = ["Processos com controladora da Austrália", "Concessões: controladora estrangeira",
                  "Concessões: ente público brasileiro", "Concessões: sem controlador único", "Processos sem polígono"]
        assert set(publicas) | set(iguais) <= {i[1] for i in itens}
        itens = [(c, nome, pub, publicas.get(nome, f if nome in iguais else None)) for c, nome, pub, f in itens]
    ini, fim = 5, 4 + len(itens)
    ws["A1"] = "Conferência: número publicado x fórmula do Excel"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"] = f'=COUNTIF(G{ini}:G{fim},"bate")&" de "&COUNT(E{ini}:E{fim})&" números batem"'
    if A:
        ws["A2"] = ws["A2"].value + f'&"; "&COUNTIF(G{ini}:G{fim},"{SO_COMPLETA}")&" ficam {SO_COMPLETA}"'
    ws["A2"].font = Font(bold=True)
    cabecalho(ws, 4, ["Nº", "Capítulo", "O que é", "Publicado", "Excel", "Diferença", "Resultado", "Fórmula usada"])
    for i, (cap, nome, pub, f) in enumerate(itens, 1):
        r = ini + i - 1
        calculo = [f, f"=ROUND(E{r}-D{r},1)", f'=IF(F{r}=0,"bate","não bate")', f"=_xlfn.FORMULATEXT(E{r})"]
        if f is None:
            calculo = [None, None, SO_COMPLETA, "depende de detalhe das linhas agregadas"]
        for j, v in enumerate([i, cap, nome, pub, *calculo], 1):
            ws.cell(r, j, v)
        for j in (4, 5, 6):
            ws.cell(r, j).number_format = "#,##0" if pub == int(pub) else "#,##0.0"
        ws.cell(r, 8).font = Font(color="7F7F7F", size=9)
    cor_bate(ws, f"G{ini}:G{fim}")
    larguras(ws, [6, 10, 50, 12, 12, 12, 22 if A else 12, 110])
    ws.freeze_panes = "A5"


def aba_tabelas(ws, B, A=None):
    """Três tabelas com CONT.SES e SOMARPRODUTO, ao lado dos valores dos CSV publicados.

    Na versão pública (com A), ficam só as linhas e colunas que não dependem de detalhe das linhas agregadas.
    """
    R = RAIZ / "sql" / "resultados"
    ws["A1"] = "Tabelas refeitas com fórmulas"
    ws["A1"].font = Font(bold=True, size=14)

    def bloco(topo, titulo, rotulo, colunas, linhas, total):
        """linhas: (rótulo, [(fórmula, publicado), ...]); § vira a célula do rótulo. Devolve a linha livre."""
        ws.cell(topo, 1, titulo).font = Font(bold=True, size=12)
        cabecalho(ws, topo + 1, [rotulo] + [x for c in colunas for x in (f"{c} (Excel)", f"{c} (publicado)")]
                  + ["Resultado"])
        ws.row_dimensions[topo + 1].height = 48
        a, nc = topo + 2, len(colunas)
        for r, (rot, pares) in enumerate(linhas, a):
            ws.cell(r, 1, rot).alignment = Alignment(horizontal="left")
            for q, (f, pub) in enumerate(pares):
                ws.cell(r, 2 + 2 * q, f.replace("§", f"$A{r}"))
                ws.cell(r, 3 + 2 * q, pub)
            iguais = ",".join(f"ROUND({letra(2 + 2 * q)}{r}-{letra(3 + 2 * q)}{r},1)=0" for q in range(nc))
            ws.cell(r, 2 + 2 * nc, f'=IF(AND({iguais}),"bate","não bate")')
        u = a + len(linhas) - 1
        cor_bate(ws, f"{letra(2 + 2 * nc)}{a}:{letra(2 + 2 * nc)}{u}")
        ws.cell(u + 1, 1, "Total").font = Font(bold=True)
        for q in total:  # só colunas em que a soma faz sentido
            for j in (2 + 2 * q, 3 + 2 * q):
                ws.cell(u + 1, j, f"=SUM({letra(j)}{a}:{letra(j)}{u})").font = Font(bold=True)
        return u + 4

    f5 = pd.read_csv(R / "c5_fase.csv")
    # a tabela publicada já traz as fases pequenas somadas: aqui cada linha vira a lista das suas fases
    fases = {g: FASES_JUNTAS.get(g, [g]) for g in f5.DSFaseProcesso}
    pub = f5.set_index("DSFaseProcesso")
    if A:
        def conta(fs, extra_b="", extra_a=""):
            partes = [f'COUNTIFS({B("B")},"{f}"{extra_b})' for f in fs]
            return "=" + "+".join(partes) + f'+SUMIFS({A("D")},{A("A")},§{extra_a})'

        r = bloco(3, "Tabela 1. Processos por fase e coincidência com territórios (CONT.SES)", "Fase",
                  ["Processos", "Coincidem, com APA"],
                  [(g, [(conta(fs), int(pub.loc[g, "universo"])),
                        (conta(fs, f',{B("V")},"sim"', f',{A("C")},"sim"'), int(pub.loc[g, "Total qualquer território"]))])
                   for g, fs in fases.items()], range(2))
        ws.cell(r, 1, f"Tabela 2. Processos por ano de protocolo: {SO_COMPLETA}").font = Font(bold=True, size=12)
        r += 3
    else:
        def conta(fs, extra=""):
            return "=" + "+".join(f'COUNTIFS({B("B")},"{f}"{extra})' for f in fs)

        r = bloco(3, "Tabela 1. Processos por fase e coincidência com territórios (CONT.SES)", "Fase",
                  ["Processos", "Com polígono", "Coincidem, sem APA", "Coincidem, com APA"],
                  [(g, [(conta(fs), int(pub.loc[g, "universo"])),
                        (conta(fs, f',{B("J")},"<>sem polígono"'), int(pub.loc[g, "com polígono"])),
                        (conta(fs, f',{B("W")},"sim"'), int(pub.loc[g, "Total qualquer território, sem APA"])),
                        (conta(fs, f',{B("V")},"sim"'), int(pub.loc[g, "Total qualquer território"]))])
                   for g, fs in fases.items()], range(4))

        def cond(ano):
            if ano == "até 2014":
                return f'({B("C")}<=2014)'
            if " a " in ano:
                de, ate = ano.split(" a ")
                return f'({B("C")}>={de})*({B("C")}<={ate})'
            return f'({B("C")}={ano})'

        a2 = pd.read_csv(R / "c2_03_ano_protocolo.csv", dtype={"ano": str})
        r = bloco(r, "Tabela 2. Processos por ano de protocolo (SOMARPRODUTO)", "Ano", ["Processos", "% do total"],
                  [(x.ano, [(f"=SUMPRODUCT({cond(x.ano)}*1)", int(x.processos)),
                            (f'=ROUND(100*SUMPRODUCT({cond(x.ano)}*1)/ROWS({B("C")}),1)', float(x.pct))])
                   for x in a2.itertuples()], [0])
    c4 = pd.read_csv(RAIZ / "docs" / "controladoras_pais.csv").query("medida == 'pais_registro'")
    if A:
        c4 = c4[c4.pais != DESCONHECIDA]
        ws.cell(r + len(c4) + 3, 1, f"{DESCONHECIDA}: {SO_COMPLETA}")
    bloco(r, "Tabela 3. Processos de empresas por país de registro da controladora (SOMARPRODUTO)", "País",
          ["Raízes de CNPJ", "Processos", "Concessões de lavra"],
          [(x.pais, [(f'=SUMPRODUCT(({B("R")}=§)*({B("Q")}>0))', int(x.raizes)),
                     (f'=SUMPRODUCT(({B("R")}=§)*1)', int(x.processos)),
                     (f'=SUMPRODUCT(({B("R")}=§)*({B("B")}="Concessão de Lavra"))', int(x.concessoes_lavra))])
           for x in c4.itertuples()], range(3))
    larguras(ws, [64] + [14] * 9)


def aba_leia_me(ws, publica):
    corte = pd.Timestamp(CORTE_SCM).strftime("%d/%m/%Y")
    if publica:
        pessoais = (f"Os processos de pessoas físicas, de empresários individuais e de empresas cuja razão social é o "
                    f"nome de uma pessoa não aparecem um a um. Estão somados na aba Agregado, por fase, faixa de ano "
                    f"e coincidência com algum território, sem número de processo, município, CNPJ ou substância. "
                    f"Nenhuma linha tem menos de {MINIMO} processos: faixas de ano vizinhas, e algumas fases, foram somadas "
                    f"para isso. Nenhum desses titulares está entre os dez maiores ou tem controladora "
                    f"identificada, e nenhum desses processos está sem polígono. Na aba Base, o território aparece em "
                    f"quatro agrupamentos, sem dizer o tipo, para proteger os processos que só aparecem somados.")
    else:
        pessoais = ("Pessoas físicas aparecem sem nome e sem documento, mas com o número do processo. Por isso esta "
                    "versão não é publicada. Empresários individuais aparecem com um código no lugar do CNPJ.")
    T, S = Font(bold=True, size=16), Font(bold=True, size=12)
    texto = [
        ("Terras raras do Brasil: conferência em Excel", T),
        ("Versão pública" if publica else "Versão completa, de uso local: não publicar", S),
        ("", None),
        ("O que é", S),
        ("Refaz com fórmulas os números principais dos capítulos 2, 4 e 5 do projeto e compara com os publicados. "
         "O tempo parado (capítulo 3) não está aqui.", None),
        ("", None),
        ("O que o Excel confere e o que não confere", S),
        (LIMITE, None),
        *([(f"Os números que dependem de detalhe das linhas agregadas, como os 72 processos que coincidem com terra "
            f"indígena, proteção integral ou quilombo, aparecem como \"{SO_COMPLETA}\" na aba Conferência. Foram "
            "conferidos na versão completa, que não é publicada.", None)] if publica else []),
        ("", None),
        ("Abas", S),
        ("Conferência: cada número publicado, a fórmula, a diferença e o resultado.", None),
        ("Tabelas: duas tabelas refeitas com CONT.SES e SOMARPRODUTO; a tabela por ano fica só na versão completa."
         if publica else "Tabelas: três tabelas refeitas com CONT.SES e SOMARPRODUTO.", None),
        ("Controladoras: " + ("55 das 56 raízes de CNPJ pesquisadas no capítulo 4 (a outra é de empresário individual)"
                              if publica else "as 56 raízes de CNPJ pesquisadas no capítulo 4")
         + ", com país de registro e de sede.", None),
        *([("Agregado: os processos protegidos, somados.", None)] if publica else []),
        ("Base: uma linha por processo" + (" de empresa" if publica else "")
         + ". Cabeçalho azul é dado; cabeçalho cinza é fórmula.", None),
        ("", None),
        ("Regra de contagem", S),
        (f"Processos ativos no Cadastro Mineiro (SCM/ANM, corte em {corte}) com substância de terras raras vigente: "
         "nome com terras raras, monazita, xenotima, cério, neodímio, lantânio, disprósio, praseodímio ou ítrio.", None),
        ("\"Coincide\" é a marcação \"sobrepõe\" do capítulo 5. Não prova ilegalidade nem dano.", None),
        ("Processo não é mina, concessão não é produção, e CNPJ não é grupo econômico.", None),
        ("", None),
        ("Dados pessoais", S),
        (pessoais, None),
        ("", None),
        ("Fontes", S),
        ("SCM e SIGMINE (ANM); CNPJ (Receita Federal); Funai, CNUC/MMA e Incra (territórios). As fontes das "
         "controladoras estão, linha a linha, em docs/controladoras.csv, no repositório do projeto.", None),
    ]
    for i, (t, fonte) in enumerate(texto, 1):
        c = ws.cell(i, 1, t or None)
        c.alignment = Alignment(wrap_text=True, vertical="top")
        if fonte:
            c.font = fonte
    ws.column_dimensions["A"].width = 110


def gerar(destino, publica):
    base, codigo, protegida = montar_base()
    ctrl = montar_controladoras(codigo, publica)
    agregado = None
    if publica:
        ocultas, base = base[protegida], base[~protegida].reset_index(drop=True)
        agregado = agregar(ocultas)
        # o que o Leia-me afirma sobre as linhas agregadas
        raizes = ocultas["Raiz do CNPJ ou código"].dropna()
        assert raizes.value_counts().max() < base["Raiz do CNPJ ou código"].value_counts().iloc[9]
        assert not set(raizes) & set(ctrl.iloc[:, 0])
        assert not (ocultas["Terra indígena"] == "sem polígono").any()
        base = agrupar_territorios(base)
        print(f"Versão pública: {len(base)} processos detalhados e {len(ocultas)} somados em {len(agregado)} linhas; "
              f"menor linha: {agregado.iloc[:, 3].min()} processos")
        print(agregado.to_string(index=False))
    n, k = len(base) + 1, len(ctrl) + 1  # última linha de cada aba

    def B(col):
        col = NA_PUBLICA[col] if publica else col
        return f"Base!${col}$2:${col}${n}"

    def A(col):
        return f"Agregado!${col}$2:${col}${len(agregado) + 1}"

    wb = openpyxl.Workbook()
    wb.active.title = "Leia-me"
    for nome in ["Conferência", "Tabelas", "Controladoras"] + ["Agregado"] * publica + ["Base"]:
        wb.create_sheet(nome)
    aba_leia_me(wb["Leia-me"], publica)
    aba_conferencia(wb["Conferência"], B, A if publica else None)
    aba_tabelas(wb["Tabelas"], B, A if publica else None)
    aba_controladoras(wb["Controladoras"], ctrl, n)
    aba_base(wb["Base"], base, k)
    if publica:
        ws = wb["Agregado"]
        cabecalho(ws, 1, agregado.columns)
        for linha in agregado.itertuples(index=False):
            ws.append([x.item() if hasattr(x, "item") else x for x in linha])
        larguras(ws, [66, 26, 30, 26])
        ws.freeze_panes = "A2"
    for nome in ("Leia-me", "Conferência", "Tabelas"):
        wb[nome].sheet_view.showGridLines = False
    destino.parent.mkdir(parents=True, exist_ok=True)
    wb.save(destino)


# ---------- recálculo, limpeza e leitura ----------
PS = r"""
param([string]$A, [string]$B)
$ErrorActionPreference = 'Stop'
$xl = New-Object -ComObject Excel.Application   # instância própria e oculta; não mexe em outra já aberta
try {
    $xl.Visible = $false; $xl.DisplayAlerts = $false
    Write-Output "Excel $($xl.Version), build $($xl.Build)"
    foreach ($f in @($A, $B)) {
        $wb = $xl.Workbooks.Open($f, 0, $false)
        $xl.CalculateFull()
        $wb.Save(); $wb.Close($false)
    }
} finally { $xl.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($xl) }
"""


def recalcular(a, b):
    """Abre no Excel instalado, recalcula tudo e salva, para os valores ficarem gravados no arquivo."""
    with tempfile.TemporaryDirectory() as t:
        ps = Path(t) / "recalcula.ps1"
        ps.write_text(PS, encoding="utf-8-sig")
        r = subprocess.run(["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps),
                            "-A", str(a), "-B", str(b)], capture_output=True, text=True, errors="replace", timeout=540)
    if r.returncode:
        sys.exit(f"O recálculo no Excel falhou:\n{r.stdout}\n{r.stderr}")
    return r.stdout.strip()


def limpar(arq):
    """Tira autor, último a modificar, caminho local e dados da impressora, que o Excel grava ao salvar."""
    novo = arq.with_suffix(".tmp")
    with zipfile.ZipFile(arq) as e, zipfile.ZipFile(novo, "w", zipfile.ZIP_DEFLATED) as s:
        for i in e.infolist():
            if i.filename.startswith("xl/printerSettings/"):
                continue
            x = e.read(i.filename)
            if i.filename == "xl/workbook.xml":
                x = re.sub(r"<mc:AlternateContent(?:(?!</mc:AlternateContent>).)*?absPath.*?</mc:AlternateContent>", "",
                           x.decode("utf-8"), flags=re.S).encode("utf-8")
            elif i.filename == "docProps/core.xml":
                x = re.sub(r"(<(?:dc:creator|cp:lastModifiedBy)>)[^<]*", r"\1", x.decode("utf-8")).encode("utf-8")
            elif i.filename == "docProps/app.xml":
                x = re.sub(r"(<(?:Company|Manager|HyperlinkBase)>)[^<]*", r"\1", x.decode("utf-8")).encode("utf-8")
            elif re.fullmatch(r"xl/worksheets/sheet\d+\.xml", i.filename):  # a folha deixa de apontar para a impressora
                x = re.sub(rb'(<pageSetup\b[^>]*?) r:id="[^"]*"', rb"\1", x)
            elif i.filename.startswith("xl/worksheets/_rels/"):
                x = re.sub(rb'<Relationship [^>]*printerSettings[^>]*/>', b"", x)
            elif i.filename == "[Content_Types].xml":
                x = re.sub(rb'<Default [^>]*printerSettings[^>]*/>', b"", x)
            s.writestr(i.filename, x)
    novo.replace(arq)


def ler_resultado(arq):
    """Lê os valores gravados pelo Excel: conferências, tabelas e número de células com erro."""
    wb = openpyxl.load_workbook(arq, data_only=True)
    erros = sum(isinstance(v, str) and v.startswith("#")
                for ws in wb for linha in ws.iter_rows(values_only=True) for v in linha)
    c = [x[:7] for x in wb["Conferência"].iter_rows(min_row=5, values_only=True) if x[0] is not None]
    c = pd.DataFrame(c, columns=["n", "cap", "nome", "publicado", "excel", "dif", "resultado"])
    tabs, atual = {}, None
    for x in wb["Tabelas"].iter_rows(values_only=True):
        if isinstance(x[0], str) and x[0].startswith("Tabela "):
            atual = tabs.setdefault(x[0], [])
        elif atual is not None:
            atual.extend(v for v in x[1:] if v in ("bate", "não bate"))
    return c, tabs, erros


def pt(v):
    """Número no formato brasileiro."""
    if v is None or pd.isna(v):
        return "vazio"
    t = f"{int(v):,}" if v == int(v) else f"{v:,.1f}"
    return t.translate(str.maketrans(",.", ".,"))


def iguais_entre_versoes(res):
    """Todo número conferido na versão pública dá o mesmo valor na completa?"""
    c, p = res["completa"][0], res["pública"][0]
    m = p.resultado != SO_COMPLETA
    return bool(m.any()) and c.excel[m].astype(float).equals(p.excel[m].astype(float))


def relatorio(res, como):
    c, p = res["completa"][0], res["pública"][0]
    agregado = pd.read_excel(PUBLICA, sheet_name="Agregado")
    q = agregado.iloc[:, 3]
    L = ["# Conferência em Excel", "", f"Gerado por `src/06_excel.py`. {como}", "",
         f"> **O que esta conferência cobre.** {LIMITE}", "",
         "O número publicado fica em outra coluna, só para comparar. O tempo parado (capítulo 3) não entra.", "",
         "## Resultado", ""]
    for nome, (c_, t_, e_) in res.items():
        tt, so = sum(t_.values(), []), int((c_.resultado == SO_COMPLETA).sum())
        L.append(f"- **Planilha {nome}:** {(c_.resultado == 'bate').sum()} de {len(c_) - so} números batem"
                 + (f" e {so} ficam {SO_COMPLETA}" if so else "")
                 + f"; nas tabelas, {tt.count('bate')} de {len(tt)} linhas; {e_} células com erro de fórmula.")
    L += [f"- Os números conferidos nas duas planilhas {'são iguais' if iguais_entre_versoes(res) else 'NÃO são iguais'}.",
          "", "| Nº | Cap. | O que é | Publicado | Excel, completa | Excel, pública | Resultado na completa |",
          "|---:|---:|---|---:|---:|---:|---|"]
    L += [f"| {x.n} | {x.cap} | {x.nome} | {pt(x.publicado)} | {pt(x.excel)} | "
          f"{SO_COMPLETA if y.resultado == SO_COMPLETA else pt(y.excel)} | {x.resultado} |"
          for x, y in zip(c.itertuples(), p.itertuples())]
    L += ["", "## Tabelas refeitas", "", "| Tabela | Linhas que batem, completa | Linhas que batem, pública |", "|---|---:|---:|"]
    publicas = {t[:8]: v for t, v in res["pública"][1].items() if v}
    for t, v in res["completa"][1].items():
        w = publicas.get(t[:8])
        pub = f"{w.count('bate')} de {len(w)}" if w else SO_COMPLETA
        L.append(f"| {t} | {v.count('bate')} de {len(v)} | {pub} |")
    L += ["", "## Duas versões", "",
          "- **Completa:** fica só no computador do autor. Uma linha por processo, todos com número.",
          f"- **Pública:** vai como Release do GitHub, fora do repositório. Os {pt(q.sum())} processos de pessoas físicas, "
          "empresários individuais e empresas cuja razão social é o nome de uma pessoa não aparecem um a um. Estão "
          f"somados em {len(q)} linhas, por fase, faixa de ano e coincidência com algum território. A menor linha tem "
          f"{q.min()} processos (mínimo exigido: {MINIMO}).",
          f"- **O que se perde na pública:** os números que dependem de detalhe dessas linhas, como os 72 que coincidem com "
          f"terra indígena, proteção integral ou quilombo, aparecem como \"{SO_COMPLETA}\". Quem quiser conferi-los "
          "precisa refazer a base com os scripts do projeto.",
          "- **Território na pública:** a aba Base traz quatro agrupamentos (algum território, sem contar APA, só APA, e "
          "terra indígena, proteção integral ou quilombo), sem dizer o tipo em cada processo. Os totais por tipo estão no "
          "capítulo 5.",
          "- **Limite da proteção:** o Cadastro Mineiro é público. Somar as linhas tira o detalhe desta planilha, mas não "
          "impede que alguém refaça a base a partir da fonte oficial.",
          "- `src/99_privacidade.py` verifica também a planilha pública.", "",
          "### Linhas agregadas da versão pública", "",
          "| Fase | Faixa do ano de protocolo | Coincide com algum território | Processos |", "|---|---|---|---:|"]
    L += [f"| {a} | {b} | {c_} | {d} |" for a, b, c_, d in agregado.itertuples(index=False)]
    RELATORIO.write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")


def main():
    arquivos = {"completa": COMPLETA, "pública": PUBLICA}
    if "--so-conferir" in sys.argv:
        como = "Calculado no Excel instalado na máquina do autor; valores relidos das planilhas já salvas, sem gerar de novo."
    else:
        gerar(COMPLETA, publica=False)
        gerar(PUBLICA, publica=True)
        print(recalcular(COMPLETA, PUBLICA))
        como = "Recalculado de forma automática no Excel instalado na máquina do autor."
    res = {}
    for nome, arq in arquivos.items():
        limpar(arq)
        res[nome] = ler_resultado(arq)
    relatorio(res, como)
    ok = iguais_entre_versoes(res) and SO_COMPLETA not in set(res["completa"][0].resultado)
    for nome, (c, tabs, erros) in res.items():
        print(f"\n== Planilha {nome}: {arquivos[nome].stat().st_size / 1e6:.1f} MB; células com erro: {erros}; "
              f"{(c.resultado == 'bate').sum()} de {(c.resultado != SO_COMPLETA).sum()} números batem; "
              f"{(c.resultado == SO_COMPLETA).sum()} {SO_COMPLETA}")
        if nome == "pública":
            print(c.to_string(index=False))
        for t, v in tabs.items():
            print(f"{t}: {v.count('bate')} de {len(v)} linhas batem")
            ok &= v.count("bate") == len(v) and (len(v) > 0 or SO_COMPLETA in t)
        ok &= erros == 0 and bool(c.resultado.isin(["bate", SO_COMPLETA]).all())
    sys.exit(0 if ok else "\nATENÇÃO: há número que não bate ou erro de fórmula. Parar e explicar.")


if __name__ == "__main__":
    main()
