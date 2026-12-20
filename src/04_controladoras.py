"""Fase 4: monta docs/controladoras.csv (quem controla cada CNPJ raiz titular).

Cada linha é um CNPJ raiz. A controladora só é preenchida com fonte primária
(comunicado a bolsa/SEC, demonstração financeira, ato oficial); sem ela fica
"não identificado". Não se deduz pelo nome da empresa nem pelo sócio imediato.
Regras em docs/regras.md §7.

Empresário individual (natureza jurídica 2135): razão social é o nome da pessoa
e nunca é publicada; a linha sai sem CNPJ e sem nome.

Uso: python src/04_controladoras.py
"""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
PROC = RAIZ / "data" / "processed"
SAIDA = RAIZ / "docs" / "controladoras.csv"
SAIDA_PAIS = RAIZ / "docs" / "controladoras_pais.csv"
# Data de consulta por grupo: o grupo 1 foi pesquisado em 16/12; os grupos 2 e 3 em 17/12/2026.
DATA_CONSULTA = {"1": "2026-12-16", "2": "2026-12-17", "3": "2026-12-17"}
NAO_ID = "não identificado"
GRUPOS = {"1": "1 concessão de lavra", "2": "2 requerimento de lavra", "3": "3 maiores raízes (até 50% dos processos PJ)"}

# Controladoras com fonte primária conferida (texto lido no documento).
FONTES = {
    "08842895": dict(
        controladora="USA Rare Earth, Inc.",
        fonte_primaria="USA Rare Earth, comunicado à SEC (Form 8-K, Exhibit 99.1)",
        link="https://www.sec.gov/Archives/edgar/data/1970622/000121390026097399/ea030400101ex99-1.htm",
        data_fonte="2026-09-04",
        observacao="Combinação com o Serra Verde Group concluída em 03/09/2026. O comunicado não informa o percentual.",
    ),
    "00322818": dict(
        controladora="ENBPar (União)",
        fonte_primaria="Decreto 11.235/2022, art. 1º, §3º",
        link="https://legis.senado.leg.br/norma/36493693/publicacao/36496362",
        data_fonte="2022-10-13",
        observacao="O aumento de capital previsto no decreto implica a assunção do controle da INB pela ENBPar.",
    ),
    "19791581": dict(
        controladora="Estado de Minas Gerais",
        fonte_primaria="Codemig, relatório da administração e demonstrações financeiras de 31/12/2025",
        link="https://publicidadelegal.em.com.br/wp-content/uploads/2026/04/BALANCO-CODEMIG-25-04-2026.pdf",
        data_fonte="2026-04-25",
        observacao="Estado de MG com 95% das ações; Codemge com 5%.",
    ),
    "17806779": dict(
        controladora="sem controlador único declarado",
        fonte_primaria="Codemig, demonstrações financeiras de 31/12/2025, nota 2.3",
        link="https://publicidadelegal.em.com.br/wp-content/uploads/2026/04/BALANCO-CODEMIG-25-04-2026.pdf",
        data_fonte="2026-04-25",
        observacao="Codemig tem 51% e trata a Comipa como coligada, sem controle nem controle conjunto; a outra sócia é a CBMM.",
    ),
    # CBMM: sem fonte primária com acionistas. Só a controladora fica em branco; a observação registra o que se achou.
    "33131541": dict(
        controladora=NAO_ID,
        fonte_primaria="",
        link="",
        data_fonte="",
        observacao="O site da CBMM (cbmm.com/pt/conheca-cbmm) diz 'empresa brasileira, com sede e controle no país', sem nomear acionistas. "
                   "Os relatórios de sustentabilidade não foram lidos: o certificado do site falhou na verificação em 16/12/2026.",
    ),
    "00623329": dict(
        controladora="Power Minerals Limited",
        fonte_primaria="Power Minerals, comunicado à ASX",
        link="https://announcements.asx.com.au/asxpdf/20260427/pdf/06ywbmcp3cskn6.pdf",
        data_fonte="2026-04-27",
        observacao="Compra concluída: o comunicado de 27/04/2026 diz 'completed the acquisition', por venda de 100% do capital da MTR; o de 28/04/2026 repete 'with the acquisition now complete' e cita o título ANM 005.444/1946, o processo desta linha. As ações da MTR ficam empenhadas aos vendedores até o pagamento das parcelas diferidas.",
    ),

    # ---- Grupo 2: requerimento de lavra (consulta 17/12/2026) ----
    "48057659": dict(
        controladora="Aclara Resources Inc.",
        fonte_primaria="Aclara Resources, demonstrações financeiras consolidadas de 31/12/2025, nota 1",
        link="https://cdn.prod.website-files.com/67b9c5dc15db73b34fcf2bf3/69cc1fdc3726fd2886c122f5_Consolidated%20Financial%20Statements%20Aclara%20Resources%20INC.%2031.12.2025.pdf",
        data_fonte="2026-03-18",
        observacao="A nota 1 diz 'The controlling party of Aclara Resources Mineracao Ltda. is the Company', com 100% desde 06/05/2024. "
                   "Aclara Resources Inc.: constituída na Colúmbia Britânica, listada na TSX. Sede divergente entre as fontes: o AIF de "
                   "18/03/2026 dá 'head office and registered office' em Lima (Peru); a nota 1 das demonstrações dá escritório registrado em "
                   "Vancouver. Usa-se o AIF para a sede (é o documento que fala de 'head office'). Pelo AIF de 18/03/2026, os acionistas principais "
                   "(New Hartsdale, HM Holdings e CAP) detêm cerca de 66,73% em conjunto; New Hartsdale sozinha 36,52%.",
    ),
    "33592510": dict(
        controladora="sem controlador único declarado",
        fonte_primaria="Vale S.A., Form 20-F 2025 (SEC)",
        link="https://www.sec.gov/Archives/edgar/data/917851/000129281426001844/valeform20f_2025.htm",
        data_fonte="2026-03-27",
        observacao="O 20-F diz 'we do not have a controlling shareholder' e que não há acordo de acionistas arquivado desde 2020.",
    ),
    "47628977": dict(
        controladora="Energy Fuels Inc.",
        fonte_primaria="Energy Fuels, Form 10-K 2025 (SEC)",
        link="https://www.sec.gov/Archives/edgar/data/1385849/000138584926000009/efr-20251231.htm",
        data_fonte="2026-02-26",
        observacao="O 10-K diz que a compra do Bahia Project (10/02/2023) foi feita 'through its wholly owned subsidiary Energy Fuels Brazil Ltda.' "
                   "e lista processos ANM do projeto. Energy Fuels Inc. é constituída no Canadá, com sede no Colorado (EUA); listada na NYSE American e na TSX.",
    ),
    "08684547": dict(
        controladora="RHI Magnesita N.V.",
        fonte_primaria="RHI Magnesita, Annual Report and Accounts 2024, lista de participações (notas às demonstrações da companhia)",
        link="https://ir.rhimagnesita.com/wp-content/uploads/2025/02/rhim-ar2024-interactive.pdf",
        data_fonte="2025-02-26",
        observacao="A lista de participações traz 'Magnesita Refratários S.A., Contagem, Brazil' com 100,0%. Fonte mais antiga: o relatório de 2025 "
                   "não foi achado no site de RI. RHI Magnesita N.V. é listada na Bolsa de Londres; a sede fiscal do grupo fica na Áustria.",
    ),
    "17481557": dict(
        controladora=NAO_ID,
        fonte_primaria="",
        link="",
        data_fonte="",
        observacao="Pela Receita, a cadeia de sócios chega à Vale S.A., mas a empresa não aparece na lista de subsidiárias do 20-F 2025 da Vale (Exhibit 8). "
                   "Sem fonte primária, fica não identificado.",
    ),
    "15762869": dict(
        controladora="St George Mining Limited",
        fonte_primaria="St George Mining, relatório trimestral à ASX de 30/10/2026 (lista de títulos)",
        link="https://announcements.asx.com.au/asxpdf/20261030/pdf/0760lfp8kghmyf.pdf",
        data_fonte="2026-10-30",
        observacao="O relatório diz 'Araxá Mineração e Metalurgia S.A. is the registered owner of the tenements. St George has acquired 100% "
                   "of the issued capital of Araxá Mineração' e lista 831.972/1985, 832.150/1989 e 831.436/1988. Dois batem com os 3 processos "
                   "desta raiz no SCM; o terceiro do SCM é 831.437/1988 (o 831.436/1988 não está nos dados). A Receita registra Ltda; a ASX, S.A. "
                   "O relatório semestral de 31/12/2025 (ASX, 13/03/2026) lista a subsidiária com 100%. "
                   "Consulta pelo site da ASX; stgeorgemining.com.au não foi usado (certificado falhou em 17/12/2026).",
    ),

    # ---- Grupo 3: maiores raízes (consulta 17/12/2026) ----
    "41981870": dict(
        controladora="Brazilian Rare Earths Limited",
        fonte_primaria="Brazilian Rare Earths, Annual Report 2025 (ASX)",
        link="https://announcements.asx.com.au/asxpdf/20260330/pdf/06xy3g8v1fzbl4.pdf",
        data_fonte="2026-03-30",
        observacao="O relatório chama a subsidiária de 'Borborema Mineração Ltda' (100%, Brasil); a Receita registra 'Borborema Recursos Minerais Ltda'. "
                   "A ligação se apoia em 141 dos 250 processos desta raiz (56%), que aparecem sob 'Borborema Mineração Ltda.' na tabela de "
                   "permissões de 31/12/2025; os outros 109 não aparecem no relatório, "
                   "e o relatório informa a devolução de 154 títulos em andamento no 4º tri/2025.",
    ),
    "43093229": dict(
        controladora="Rare Earths Americas, Inc.",
        fonte_primaria="Rare Earths Americas, Form 10-Q de 30/09/2026 (SEC)",
        link="https://www.sec.gov/Archives/edgar/data/2095743/000119312526455611/rea-20260930.htm",
        data_fonte="2026-11-10",
        observacao="O 10-Q diz que a compra da AMBPL foi concluída em 22/07/2025, que a AMBPL forma o segmento Brasil e que as demonstrações "
                   "consolidam as subsidiárias integrais. O percentual da AMBPL não aparece no 10-Q. REA: sociedade do Texas, listada na NYSE American.",
    ),
    "44557880": dict(
        controladora="Magnum Mining and Exploration Limited",
        fonte_primaria="Magnum Mining and Exploration, Annual Report 2025 (ASX), consolidated entity disclosure statement",
        link="https://announcements.asx.com.au/asxpdf/20260331/pdf/06y0868g2zfjy6.pdf",
        data_fonte="2026-03-31",
        observacao="'Palmares Estudos Geologicos LTDA — Body Corporate — Brazil — 100.00%'.",
    ),
    "24359727": dict(
        controladora="Atlas Critical Minerals Corporation",
        fonte_primaria="Atlas Critical Minerals, Form 20-F 2025 (SEC)",
        link="https://www.sec.gov/Archives/edgar/data/1684688/000149315226007592/form20-f.htm",
        data_fonte="2026-02-20",
        observacao="O 20-F lista 'Mineração Apollo Ltda — Brazil — 100%'. Atlas Critical Minerals (ex-Jupiter Gold) é listada na Nasdaq (ATCX). "
                   "Pelo 10-Q de 30/09/2026 da Atlas Lithium (Nasdaq: ATLX), esta detém 19,96% da Atlas Critical Minerals e a consolida como entidade de "
                   "participação variável (VIE).",
    ),
    "53566594": dict(
        controladora="Equinox Resources Limited",
        fonte_primaria="Equinox Resources, Annual Report 2025 (ASX), consolidated entity disclosure statement",
        link="https://announcements.asx.com.au/asxpdf/20250924/pdf/06pmfz7mzqkxgv.pdf",
        data_fonte="2025-09-24",
        observacao="'EQN Brazil Ltda — Body Corporate — Brazil — 100'.",
    ),
    "52660642": dict(
        controladora="OAR Resources Limited",
        fonte_primaria="OAR Resources, Annual Report 2024 (ASX), consolidated entity disclosure statement",
        link="https://announcements.asx.com.au/asxpdf/20240930/pdf/068jvyjbrbwd01.pdf",
        data_fonte="2024-09-30",
        observacao="'Mineracao Remo Ltda — Body Corporate — 100%'. Fonte mais antiga (exercício até 30/06/2024); relatório mais novo não foi achado.",
    ),
    "13554910": dict(
        controladora="Estado da Bahia",
        fonte_primaria="CBPM, Estatuto Social (arquivado na JUCEB em 06/11/2024), arts. 1º e 8º",
        link="https://www.cbpm.ba.gov.br/wp-content/uploads/2025/10/Estatuto-Social-da-CBPM-07.10.2024.pdf",
        data_fonte="2024-10-07",
        observacao="Sociedade de economia mista criada pela Lei Estadual 3.093/1972; o Estado da Bahia deve deter no mínimo 51% do capital votante.",
    ),
    "52046707": dict(
        controladora="Axel REE Limited",
        fonte_primaria="Axel REE, Annual Report 2025 (ASX)",
        link="https://announcements.asx.com.au/asxpdf/20250930/pdf/06pwklk0d52cdz.pdf",
        data_fonte="2025-09-30",
        observacao="'Axel REE Ltda — Brazil — 100%' e 'Axel REE Limited is the ultimate parent entity of the Group'; a lista de títulos traz processos ANM em nome da Axel REE Ltda.",
    ),
    "52491133": dict(
        controladora="Harvest Minerals Limited",
        fonte_primaria="Harvest Minerals, Half-Year Financial Report de 30/06/2026",
        link="https://harvestminerals.net/wp-content/uploads/2026/10/HMI-Half-Year-Financial-Report-30-June-2026.pdf",
        data_fonte="2026-09-30",
        observacao="Acordo de 21/07/2026 para comprar 100% da Scanty da Union Star Metals (ASX: USM); 'as announced on 1 September 2026, the Scanty "
                   "acquisition was completed'. Harvest Minerals: constituída na Austrália, listada no AIM (Londres).",
    ),
    "52353131": dict(
        controladora="Viridis Mining and Minerals Limited",
        fonte_primaria="Viridis Mining and Minerals, Annual Report 2025 (ASX), consolidated entity disclosure statement",
        link="https://announcements.asx.com.au/asxpdf/20250924/pdf/06pmj9kwk7j8td.pdf",
        data_fonte="2025-09-24",
        observacao="'Viridis Mineracao LTDA — Body corporate — Brazil — 100.00%'. Maior acionista relevante declarado: JGP Global, 7,71%.",
    ),
    "55530847": dict(
        controladora="Pioneer Minerals Limited",
        fonte_primaria="Pioneer Lithium (hoje Pioneer Minerals, ASX: PMM), Annual Report FY25 (ASX)",
        link="https://announcements.asx.com.au/asxpdf/20250923/pdf/06pkk816fmp0vy.pdf",
        data_fonte="2025-09-23",
        observacao="'Pioneer Critical Minerals – Brasil Ltda — Brazil — 100%'. A empresa mudou de nome de Pioneer Lithium para Pioneer Minerals.",
    ),
}

# País da controladora, em duas medidas (regras.md §7):
#   pais_registro = jurisdição onde a controladora foi constituída, como a fonte declara;
#   pais_sede     = país do escritório principal (head office / principal executive offices /
#                   principal place of business) declarado na fonte.
# Cada medida tem a sua fonte. Ente público brasileiro: Brasil nas duas, pela mesma fonte da controladora.
_USAR_10Q = "USA Rare Earth, Form 10-Q de 30/09/2026, capa (https://www.sec.gov/Archives/edgar/data/1970622/000197062226000072/usar-20260930.htm)"
_EF_10K = "Energy Fuels, Form 10-K 2025, capa (https://www.sec.gov/Archives/edgar/data/1385849/000138584926000009/efr-20251231.htm)"
_REA_10Q = "Rare Earths Americas, Form 10-Q de 30/09/2026, capa (https://www.sec.gov/Archives/edgar/data/2095743/000119312526455611/rea-20260930.htm)"
_ATCX_20F = "Atlas Critical Minerals, Form 20-F 2025, capa (https://www.sec.gov/Archives/edgar/data/1684688/000149315226007592/form20-f.htm)"
_RHI = "RHI Magnesita, Annual Report 2024, p. 328 'Shareholder information' (https://ir.rhimagnesita.com/wp-content/uploads/2025/02/rhim-ar2024-interactive.pdf)"
_PNN = "Power Minerals, Annual Report 2025, nota 1 (https://announcements.asx.com.au/asxpdf/20250918/pdf/06pd1kxntvqhvp.pdf)"


def _pais(reg, fonte_reg, sede, fonte_sede):
    return dict(pais_registro=reg, fonte_pais_registro=fonte_reg, pais_sede=sede, fonte_pais_sede=fonte_sede)


def _au(fonte, trecho="'incorporated and domiciled in Australia'"):
    """Australiana em que a mesma fonte traz o registro e o endereço do escritório."""
    return _pais("Austrália", f"{fonte}: {trecho}", "Austrália", f"{fonte}: endereço do escritório registrado/principal")


PAISES = {
    "08842895": _pais("Estados Unidos (Delaware)", _USAR_10Q, "Estados Unidos (Stillwater, Oklahoma)", _USAR_10Q),
    "00322818": _pais("Brasil", "Decreto 11.235/2022 (ENBPar, empresa pública federal)", "Brasil", "Decreto 11.235/2022"),
    "19791581": _pais("Brasil", "Codemig, demonstrações financeiras de 31/12/2025", "Brasil", "Codemig, demonstrações financeiras de 31/12/2025"),
    "13554910": _pais("Brasil", "CBPM, Estatuto Social, art. 1º", "Brasil", "CBPM, Estatuto Social, art. 1º"),
    "17806779": _pais("não se aplica", "", "não se aplica", ""),
    "33592510": _pais("não se aplica", "", "não se aplica", ""),
    "00623329": _pais("Austrália", f"{_PNN}: 'incorporated in Australia and is domiciled in Australia'",
                      "Austrália (Mount Hawthorn, WA)", f"{_PNN}: 'Registered office and principal place of business'"),
    "48057659": _pais("Canadá (Colúmbia Britânica)", "Aclara, demonstrações financeiras de 31/12/2025, nota 1",
                      "Peru (Lima)", "Aclara, Annual Information Form de 18/03/2026, p. 12: 'head office and registered office' "
                      "(https://cdn.prod.website-files.com/67b9c5dc15db73b34fcf2bf3/6a550270e41ab0ace3eb4933_AIF%202026.pdf)"),
    "47628977": _pais("Canadá (Ontário)", _EF_10K, "Estados Unidos (Lakewood, Colorado)", _EF_10K),
    "08684547": _pais("Países Baixos (sede estatutária em Arnhem)", _RHI, "Áustria (Viena)", _RHI),
    "15762869": _pais("Austrália", "St George Mining, Annual Report 2024 (ASX): 'incorporated in Australia on 19 October 2009' "
                      "(https://announcements.asx.com.au/asxpdf/20240927/pdf/068dgrmzpcp8r4.pdf)",
                      "Austrália (West Perth, WA)", "St George Mining, relatório semestral de 31/12/2025 (ASX): 'The Group is domiciled in "
                      "Australia' e endereço em West Perth (https://announcements.asx.com.au/asxpdf/20260313/pdf/06xdwzmqzj56q9.pdf)"),
    "41981870": _au("Brazilian Rare Earths, Annual Report 2025", "constituída na Austrália"),
    "43093229": _pais("Estados Unidos (Texas)", _REA_10Q, "Estados Unidos (Manchester, Geórgia)", _REA_10Q),
    "44557880": _au("Magnum Mining and Exploration, Annual Report 2025"),
    "24359727": _pais("Ilhas Marshall", _ATCX_20F, "Brasil (Belo Horizonte)", _ATCX_20F),
    "53566594": _au("Equinox Resources, Annual Report 2025", "constituída na Austrália"),
    "52660642": _au("OAR Resources, Annual Report 2024"),
    "52046707": _au("Axel REE, Annual Report 2025", "constituída na Austrália"),
    "52491133": _au("Harvest Minerals, Half-Year Financial Report de 30/06/2026", "constituída na Austrália"),
    "52353131": _au("Viridis Mining and Minerals, Annual Report 2025"),
    "55530847": _au("Pioneer Minerals, Annual Report FY25"),
}
SEM_PAIS = _pais(NAO_ID, "", NAO_ID, "")
ENTES_PUBLICOS = {"ENBPar (União)", "Estado de Minas Gerais", "Estado da Bahia"}

COLUNAS = ["grupo", "cnpj_raiz", "razao_social", "processos", "concessoes_lavra",
           "requerimentos_lavra", "quadro_societario", "controladora",
           "pais_registro", "fonte_pais_registro", "pais_sede", "fonte_pais_sede",
           "fonte_primaria", "link", "data_fonte", "data_consulta", "observacao"]


# Qualificações da Receita que indicam sócio (as demais, como administrador e diretor, não são sócios).
QUALIF_SOCIO = {"22", "37", "38", "49"}
QUALIF_EXTERIOR = {"37", "38"}  # sócio PJ domiciliado / PF residente no exterior


def quadro_societario(socios, natureza):
    """Resumo do quadro de sócios diretos (nível 0), sem nomes. Não define controladora."""
    if natureza == "2135":
        return "não se aplica (empresário individual)"
    if natureza != "2062":
        return "não se aplica: em S.A. e estatais o quadro da Receita lista administradores, não acionistas"
    s = socios[socios.qualificacao_socio.isin(QUALIF_SOCIO)]
    if s.empty:
        return "Ltda sem sócio no quadro da Receita"
    estrang = (s.qualificacao_socio.isin(QUALIF_EXTERIOR) | (s.identificador_socio == "3")
               | (s.pais_nome.notna() & (s.pais_nome != "BRASIL")))
    pf, pj = (s.tipo_socio == "PF").sum(), (s.tipo_socio == "PJ").sum()
    partes = [f"{n} {rot}" for n, rot in [(pf, "PF"), (pj, "PJ")] if n]
    paises = sorted(set(s.loc[estrang, "pais_nome"].dropna().str.title()))
    if estrang.any():
        cauda = f"{estrang.sum()} sócio(s) estrangeiro(s) direto(s)" + (f" ({', '.join(paises)})" if paises else "")
    else:
        cauda = "sem sócio estrangeiro direto"
    return f"Ltda; sócios diretos: {' + '.join(partes)}; {cauda}"


def main():
    proc = pd.read_parquet(PROC / "processos_tr.parquet")
    emp = pd.read_parquet(PROC / "receita_empresas.parquet")
    soc = pd.read_parquet(PROC / "receita_socios.parquet")
    soc = soc[soc.nivel == 0]
    pj = proc[proc.tipo_pessoa == "J"]

    # Quantos processos, concessões e requerimentos de lavra cada raiz tem?
    por_raiz = pj.groupby("cnpj_raiz").agg(
        processos=("DSProcesso", "nunique"),
        concessoes_lavra=("DSFaseProcesso", lambda s: (s == "Concessão de Lavra").sum()),
        requerimentos_lavra=("DSFaseProcesso", lambda s: (s == "Requerimento de Lavra").sum()),
    ).reset_index()

    total_pj = pj.DSProcesso.nunique()

    # Grupo 1: titulares de concessão de lavra.
    g1 = set(por_raiz.loc[por_raiz.concessoes_lavra > 0, "cnpj_raiz"])
    # Grupo 2: titulares de requerimento de lavra que não estão no grupo 1.
    g2 = set(por_raiz.loc[por_raiz.requerimentos_lavra > 0, "cnpj_raiz"]) - g1
    # Grupo 3: maiores raízes por processos, até a acumulada cobrir 50% dos processos PJ
    # (entra a raiz que cruza os 50%); as que já estão nos grupos 1 e 2 não se repetem.
    ordem = por_raiz.sort_values(["processos", "cnpj_raiz"], ascending=[False, True])
    antes = ordem.processos.cumsum().shift(fill_value=0) / total_pj
    topo = ordem[antes < 0.5]
    g3 = set(topo.cnpj_raiz) - g1 - g2
    print(f"Maiores raízes: {len(topo)} cobrem {topo.processos.sum() / total_pj:.2%} dos {total_pj} processos PJ; "
          f"{len(g3)} novas no grupo 3")

    lista = por_raiz[por_raiz.cnpj_raiz.isin(g1 | g2 | g3)].copy()
    lista["grupo"] = lista.cnpj_raiz.map(lambda c: GRUPOS["1"] if c in g1 else GRUPOS["2"] if c in g2 else GRUPOS["3"])

    lista = lista.merge(emp[["cnpj_basico", "razao_social", "natureza_juridica"]],
                        left_on="cnpj_raiz", right_on="cnpj_basico", how="left")
    assert lista.cnpj_basico.notna().all(), "raiz titular sem registro em Empresas"

    linhas = []
    for r in lista.itertuples():
        f = FONTES.get(r.cnpj_raiz, dict(controladora=NAO_ID, fonte_primaria="",
                                         link="", data_fonte="", observacao=""))
        f = {**f, **PAISES.get(r.cnpj_raiz, SEM_PAIS)}
        # Toda controladora identificada tem país; "não identificado" não tem.
        assert (f["controladora"] == NAO_ID) == (r.cnpj_raiz not in PAISES), r.cnpj_raiz
        linha = dict(grupo=r.grupo, cnpj_raiz=r.cnpj_raiz, razao_social=r.razao_social,
                     processos=r.processos, concessoes_lavra=r.concessoes_lavra,
                     requerimentos_lavra=r.requerimentos_lavra,
                     quadro_societario=quadro_societario(soc[soc.cnpj_basico == r.cnpj_raiz], r.natureza_juridica),
                     data_consulta=DATA_CONSULTA[r.grupo[0]], **f)
        if r.natureza_juridica == "2135":
            # Empresário individual: nome e CNPJ não são publicados.
            assert r.cnpj_raiz not in FONTES
            linha.update(cnpj_raiz="", razao_social="Empresário individual (não identificado)")
        linhas.append(linha)

    out = pd.DataFrame(linhas, columns=COLUNAS).sort_values(
        ["grupo", "concessoes_lavra", "requerimentos_lavra", "processos"], ascending=[True, False, False, False])
    out.to_csv(SAIDA, index=False, encoding="utf-8")

    # Cobertura de cada grupo e parcela "não identificado" (por linhas e por processos).
    for nome, g in out.groupby("grupo", sort=True):
        ni = g.controladora == NAO_ID
        print(f"{nome}: {len(g)} raízes, {g.processos.sum()} processos ({g.processos.sum() / total_pj:.1%} dos PJ); "
              f"não identificado: {ni.sum()} raízes, {g.processos[ni].sum()} processos "
              f"({g.processos[ni].sum() / g.processos.sum():.0%} do grupo)")
    ni = out.controladora == NAO_ID
    print(f"Total: {len(out)} raízes, {out.processos.sum()} processos ({out.processos.sum() / total_pj:.1%} dos PJ); "
          f"identificado: {(~ni).sum()} raízes, {out.processos[~ni].sum()} processos "
          f"({out.processos[~ni].sum() / total_pj:.1%} dos PJ)")
    print(f"Concessões: {out.concessoes_lavra.sum()}; não identificado: {out.concessoes_lavra[ni].sum()}")

    # Resumo por país (registro e sede): quantos processos e concessões PJ cada país controla.
    # "Não identificado" e as raízes fora da tabela somam-se em "controladora desconhecida":
    # nos dois casos não se sabe quem controla. Base: processos de pessoa jurídica.
    total_conc = int(por_raiz.concessoes_lavra.sum())
    DESC = "controladora desconhecida"
    resumo = []
    for medida in ["pais_registro", "pais_sede"]:
        base = out.assign(pais=out[medida].str.replace(r" \(.*\)$", "", regex=True).replace({NAO_ID: DESC}))
        # Categoria por linha: ente público brasileiro; privada com sede/registro no Brasil (Atlas, pela sede); estrangeira.
        base["categoria"] = [p if p in (DESC, "não se aplica") else
                             "brasileira (ente público)" if c in ENTES_PUBLICOS else
                             "privada com sede no Brasil" if p == "Brasil" else "estrangeira"
                             for p, c in zip(base.pais, base.controladora)]
        g = base.groupby(["pais", "categoria"]).agg(raizes=("grupo", "size"), processos=("processos", "sum"),
                                     concessoes_lavra=("concessoes_lavra", "sum")).reset_index()
        fora = pd.DataFrame([dict(pais=DESC, categoria=DESC, raizes=por_raiz.cnpj_raiz.nunique() - len(out),
                                  processos=total_pj - out.processos.sum(),
                                  concessoes_lavra=total_conc - out.concessoes_lavra.sum())])
        g = pd.concat([g, fora]).groupby(["pais", "categoria"], as_index=False).sum()
        g["pct_processos_pj"] = (g.processos / total_pj * 100).round(1)
        g["pct_concessoes_pj"] = (g.concessoes_lavra / total_conc * 100).round(1)
        g.insert(0, "medida", medida)
        resumo.append(g.sort_values("processos", ascending=False))
    resumo = pd.concat(resumo)
    assert (resumo.groupby("medida").processos.sum() == total_pj).all()
    resumo.to_csv(SAIDA_PAIS, index=False, encoding="utf-8")
    print(f"\nResumo por país (base: {total_pj} processos PJ e {total_conc} concessões PJ):")
    print(resumo.to_string(index=False))
    cat = resumo.groupby(["medida", "categoria"])[["processos", "concessoes_lavra"]].sum()
    cat["pct_processos_pj"] = (cat.processos / total_pj * 100).round(1)
    print("\nPor categoria:"); print(cat.to_string())
    conhecida = total_pj - resumo[(resumo.medida == "pais_registro") & (resumo.pais == DESC)].processos.sum()
    print(f"Cobertura: controladora conhecida em {conhecida} de {total_pj} processos PJ ({conhecida / total_pj:.1%})")


if __name__ == "__main__":
    main()
