# Fase 3, parte 2: tempo parado (capítulo 3), com as regras aprovadas em 16/12/2026 (docs/regras.md §6).
#
# Medida A - tempo até a próxima fase, por etapa, com desfechos concorrentes.
#   Universo: 5.977 processos com vínculo de terras raras, ativos e inativos (visão u3).
#   Etapas (origem -> avanço):
#     E1 protocolo -> alvará de pesquisa            (só "Requerimento de Autorização de Pesquisa")
#     E2 alvará -> relatório final entregue         (relatório negativo é desfecho à parte)
#     E3 relatório entregue -> relatório aprovado
#     E4 relatório aprovado -> requerimento de lavra
#     E5 requerimento de lavra -> concessão de lavra (ou manifesto de mina)
#   Avanço = primeiro marco de ordem maior que a da origem, na data da origem ou depois.
#   Desfechos concorrentes:
#     saida              renúncia, desistência, indeferimento, caducidade
#     relatorio_negativo relatório final negativo (795, só na E2) ou relatório arquivado por inexistência
#                        de jazida (297, art. 30, III, CM, em qualquer etapa)
#     relatorio_nao_aprovado relatório não aprovado (318, 298, art. 30, II, CM)
#     outro_encerramento nulidade/cancelamento, arquivamento, área livre, área apta para disponibilidade; e processo inativo sem nenhum desses
#                        eventos (data = último evento que não seja de arquivo físico)
#     censurado          processo ativo que não avançou nem saiu até 15/12/2026
#   Estimador: incidência acumulada de Aalen-Johansen, escrita à mão (determinística, trata empates)
#   e conferida com o AalenJohansenFitter do lifelines.
#
# Medida B - tempo desde o último andamento, só para os 4.382 ativos, com e sem os códigos genéricos
#   de juntada de documento ("DOCUMENTO DIVERSO PROTOC").
#
# Gera: sql/resultados/c3_02..c3_06 (CSV) e data/processed/cap3_etapas.parquet (por processo, fora do Git).
# Não lê OBEvento nem DSPublicacaoDOU (contêm nomes de pessoas).
import os
import sys
import warnings

import duckdb
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
from comum import registrar_universo_cap3  # noqa: E402
from config import CORTE_SCM, PROCESSED, RAIZ  # noqa: E402

os.chdir(RAIZ)
CORTE = pd.Timestamp(CORTE_SCM)
ANO = 365.25
HORIZONTES = [1, 2, 3, 5, 10]
SAIDA = {"renuncia", "desistencia", "indeferimento", "caducidade"}
OUTRO = {"nulidade_cancelamento", "arquivamento", "area_disponibilidade"}
# Eventos que tornam sem efeito um desfecho anterior do mesmo tipo (o processo continua)
REVERTE = {2306: "indeferimento", 139: "indeferimento", 651: "caducidade", 191: "relatorio_nao_aprovado"}
ETAPAS = {
    "E1": (1, "protocolo -> alvará de pesquisa"),
    "E2": (2, "alvará -> relatório final entregue"),
    "E3": (3, "relatório entregue -> relatório aprovado"),
    "E4": (4, "relatório aprovado -> requerimento de lavra"),
    "E5": (5, "requerimento de lavra -> concessão de lavra"),
}
DESFECHOS = ["avanco", "saida", "relatorio_negativo", "relatorio_nao_aprovado", "outro_encerramento", "censurado"]
# Pedido de saída feito pelo titular (protocolo) -> evento de homologação pela ANM
HOMOLOGA = {278: 294, 150: 157, 351: 352, 430: 554}
# Prefixos de evento que só existem depois do alvará (indício de alvará não registrado)
POS_ALVARA = ("AUT PESQ/", "DIR REQ LAV/", "REQ LAV/", "CONC LAV/")
FASES_POS_ALVARA = {"Autorização de Pesquisa", "Direito de Requerer a Lavra", "Requerimento de Lavra",
                    "Concessão de Lavra", "Manifesto de Mina"}


def carregar():
    """Eventos (sem texto livre) e processos do universo do capítulo 3."""
    con = duckdb.connect()
    registrar_universo_cap3(con)
    cls = pd.read_csv("docs/eventos_classificacao.csv")
    con.register("cls", cls[["codigo", "descricao", "grupo", "ordem_marco", "desfecho", "generico"]])
    ev = con.execute("""
        SELECT e.DSProcesso, e.IDEvento::INTEGER AS codigo, e.DTEvento::DATE AS dt,
               c.descricao, c.grupo, c.ordem_marco, c.desfecho, c.generico
        FROM 'data/processed/scm/ProcessoEvento.parquet' e
        JOIN u3 USING (DSProcesso)
        JOIN cls c ON c.codigo = e.IDEvento::INTEGER
    """).df()
    pr = con.execute("""
        SELECT DSProcesso, BTAtivo, DTProtocolo::DATE AS dtp, DSFaseProcesso AS fase,
               DSTipoRequerimento AS tipo, ano_protocolo
        FROM u3
    """).df()
    ev["dt"] = pd.to_datetime(ev.dt)
    pr["dtp"] = pd.to_datetime(pr.dtp)
    return ev, pr


def desfechos_validos(ev):
    """Remove o desfecho que foi tornado sem efeito depois (recurso aceito): o processo seguiu."""
    d = ev[ev.desfecho.notna()].copy()
    rev = ev[ev.codigo.isin(REVERTE)].assign(tipo=lambda x: x.codigo.map(REVERTE))
    rev = rev.groupby(["DSProcesso", "tipo"]).dt.max().rename("dt_rev").reset_index()
    d = d.merge(rev, left_on=["DSProcesso", "desfecho"], right_on=["DSProcesso", "tipo"], how="left")
    anulado = d.dt_rev.notna() & (d.dt <= d.dt_rev)
    return d[~anulado].drop(columns=["tipo", "dt_rev"]), int(anulado.sum())


def sem_nao_homologadas(dval, pr):
    """Variante: tira a saída pedida por processo ativo que ainda não foi homologada pela ANM."""
    ativos = set(pr.loc[pr.BTAtivo == "S", "DSProcesso"])
    homol = dval[dval.codigo.isin(HOMOLOGA.values())][["DSProcesso", "codigo"]]
    tem = set(zip(homol.DSProcesso, homol.codigo))
    pendente = dval.codigo.isin(HOMOLOGA) & dval.DSProcesso.isin(ativos) & ~pd.Series(
        [(p, HOMOLOGA.get(c)) in tem for p, c in zip(dval.DSProcesso, dval.codigo)], index=dval.index)
    return dval[~pendente], dval[pendente]


def sem_alvara_registrado(ev, pr):
    """Processos sem evento de alvará, mas com indício de que tiveram alvará (fase, marco ou evento posterior)."""
    tem_alvara = set(ev.loc[ev.ordem_marco == 2, "DSProcesso"])
    indicio = set(ev.loc[(ev.ordem_marco >= 3) | ev.descricao.fillna("").str.startswith(POS_ALVARA)
                         | (ev.codigo == 795), "DSProcesso"])
    indicio |= set(pr.loc[pr.fase.isin(FASES_POS_ALVARA), "DSProcesso"])
    return indicio - tem_alvara


def montar_etapa(nome, ev, dval, pr, excluir):
    """Uma linha por processo na etapa: origem, desfecho e tempo em anos."""
    ordem, _ = ETAPAS[nome]
    info = pr.set_index("DSProcesso")
    if ordem == 1:
        base = pr[(pr.tipo == "Requerimento de Autorização de Pesquisa") & ~pr.DSProcesso.isin(excluir)]
        orig = base.set_index("DSProcesso").dtp.rename("origem")
    else:
        orig = ev[ev.ordem_marco == ordem].groupby("DSProcesso").dt.min().rename("origem")
    df = orig.to_frame().join(info[["BTAtivo", "fase", "ano_protocolo"]])

    def primeiro(eventos, nome):
        """Data e código do primeiro evento a partir da origem."""
        x = eventos.merge(df.origem, left_on="DSProcesso", right_index=True).reset_index(drop=True)
        x = x[x.dt >= x.origem].sort_values(["dt", "codigo"]).groupby("DSProcesso").first()
        df[f"dt_{nome}"] = x.dt
        df[f"cod_{nome}"] = x.codigo

    primeiro(ev[ev.ordem_marco > ordem], "avanco")
    # 795 (relatório negativo protocolado) só fecha a E2; 297 (arquivado por inexistência de jazida) vale em todas
    primeiro(dval[(dval.desfecho == "relatorio_negativo") & ((dval.codigo != 795) | (ordem == 2))], "negativo")
    primeiro(dval[dval.desfecho == "relatorio_nao_aprovado"], "nao_aprovado")
    primeiro(dval[dval.desfecho.isin(SAIDA)], "saida")
    primeiro(dval[dval.desfecho.isin(OUTRO)], "outro")
    # tipo do primeiro desfecho de saída (para o detalhamento)
    x = dval[dval.desfecho.isin(SAIDA)].merge(df.origem, left_on="DSProcesso", right_index=True)
    x = x[x.dt >= x.origem].sort_values(["dt", "codigo"])  # código desempata desfechos do mesmo dia
    df["tipo_saida"] = x.groupby("DSProcesso").desfecho.first()
    # último evento (não de arquivo) a partir da origem, para inativo sem desfecho registrado
    y = ev[ev.grupo != "arquivo"].merge(df.origem, left_on="DSProcesso", right_index=True)
    df["dt_ultimo"] = y[y.dt >= y.origem].groupby("DSProcesso").dt.max()
    df["dt_ultimo"] = df.dt_ultimo.fillna(df.origem)

    # Regra: se avançou, é avanço (o desfecho anterior foi revertido ou era parcial).
    # Sem avanço: o primeiro desfecho registrado; sem desfecho: inativo = outro encerramento; ativo = censurado.
    cand = df[["dt_negativo", "dt_nao_aprovado", "dt_saida", "dt_outro"]]
    primeiro_desf = cand.fillna(pd.Timestamp("2100-01-01")).idxmin(axis=1).where(cand.notna().any(axis=1))
    df["desfecho"] = np.select(
        [df.dt_avanco.notna(), primeiro_desf.notna(), df.BTAtivo == "N"],
        ["avanco", primeiro_desf.map({"dt_negativo": "relatorio_negativo", "dt_nao_aprovado": "relatorio_nao_aprovado",
                                      "dt_saida": "saida",
                                      "dt_outro": "outro_encerramento"}).fillna(""), "outro_encerramento"],
        "censurado")
    fim = np.select(
        [df.desfecho == "avanco", df.desfecho == "relatorio_negativo", df.desfecho == "relatorio_nao_aprovado",
         df.desfecho == "saida", (df.desfecho == "outro_encerramento") & df.dt_outro.notna(),
         df.desfecho == "outro_encerramento"],
        [df.dt_avanco, df.dt_negativo, df.dt_nao_aprovado, df.dt_saida, df.dt_outro, df.dt_ultimo], CORTE)
    df["fim"] = pd.to_datetime(fim)
    df["cod_fim"] = pd.array(np.select(
        [df.desfecho == "avanco", df.desfecho == "relatorio_negativo", df.desfecho == "relatorio_nao_aprovado",
         df.desfecho == "saida", (df.desfecho == "outro_encerramento") & df.dt_outro.notna()],
        [df.cod_avanco, df.cod_negativo, df.cod_nao_aprovado, df.cod_saida, df.cod_outro], np.nan), dtype="Int64")
    df["outro_sem_evento"] = (df.desfecho == "outro_encerramento") & df.dt_outro.isna()
    df["anos"] = (df.fim - df.origem).dt.days / ANO
    ano_orig = df.origem.dt.year
    df["coorte"] = np.select([ano_orig <= 2009, ano_orig <= 2019], ["até 2009", "2010-2019"], "2020-2026")
    df["etapa"] = nome
    return df.drop(columns=[c for c in df.columns if c.startswith(("dt_", "cod_")) and c != "cod_fim"]).reset_index()


def aalen_johansen(anos, desfecho):
    """Incidência acumulada de cada desfecho, em cada tempo com evento (empates tratados juntos)."""
    d = pd.DataFrame({"t": anos, "k": desfecho})
    tab = pd.crosstab(d.t, d.k).reindex(columns=DESFECHOS, fill_value=0).sort_index()
    n_risco = len(d) - tab.sum(axis=1).cumsum().shift(fill_value=0)
    eventos = tab.drop(columns="censurado")
    s_antes = (1 - eventos.sum(axis=1) / n_risco).cumprod().shift(fill_value=1.0)
    cif = eventos.mul(s_antes / n_risco, axis=0).cumsum()
    cif["n_risco"] = n_risco
    return cif


def no_horizonte(cif, h):
    """Valor da incidência acumulada no horizonte h (degrau: último tempo <= h)."""
    antes = cif[cif.index <= h]
    return antes.iloc[-1] if len(antes) else cif.iloc[0] * 0


def conferir_lifelines(df):
    """Compara o avanço em 5 anos com o lifelines (que desempata com ruído aleatório)."""
    from lifelines import AalenJohansenFitter
    cod = {"censurado": 0, "avanco": 1, "saida": 2, "relatorio_negativo": 3, "relatorio_nao_aprovado": 4,
           "outro_encerramento": 5}
    difs = []
    for etapa, g in df.groupby("etapa"):
        ajf = AalenJohansenFitter(seed=42, calculate_variance=False)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            ajf.fit(g.anos, g.desfecho.map(cod), event_of_interest=cod["avanco"])
        ll = ajf.cumulative_density_.iloc[:, 0]
        ll = ll[ll.index <= 5].iloc[-1]
        meu = no_horizonte(aalen_johansen(g.anos, g.desfecho), 5)["avanco"]
        difs.append((etapa, round(float(meu) * 100, 2), round(float(ll) * 100, 2)))
    return difs


def medida_b(ev, pr, com_genericos):
    """Anos desde o último andamento até o corte, para os processos ativos."""
    and_ = ev[ev.grupo.isin(["marco", "andamento", "saida", "relatorio_negativo", "relatorio_nao_aprovado"])]
    if not com_genericos:
        and_ = and_[~and_.generico.astype(bool)]
    ult = and_.groupby("DSProcesso").dt.max()
    a = pr[pr.BTAtivo == "S"].set_index("DSProcesso")
    a["ultimo"] = ult.reindex(a.index).fillna(a.dtp)
    a["anos"] = (CORTE - a.ultimo).dt.days / ANO
    a["faixa"] = pd.cut(a.anos, [-0.01, 1, 2, 5, 10, 1e9], right=False,
                        labels=["< 1 ano", "1 a 2 anos", "2 a 5 anos", "5 a 10 anos", "10 anos ou mais"])
    return a


if __name__ == "__main__":
    ev, pr = carregar()
    dval, n_anulados = desfechos_validos(ev)
    excluir = sem_alvara_registrado(ev, pr)
    sem_eventos = set(pr.DSProcesso) - set(ev.DSProcesso)
    print(f"Universo: {len(pr)} processos ({(pr.BTAtivo == 'S').sum()} ativos, {(pr.BTAtivo == 'N').sum()} inativos)")
    print(f"Desfechos tornados sem efeito depois (ignorados): {n_anulados}")
    print(f"Inativos/ativos sem nenhum evento: {len(sem_eventos)}")

    # Processos antigos sem alvará registrado: fora só da E1 (e não entram na E2, cuja origem é o alvará)
    sa = pr[pr.DSProcesso.isin(excluir)]
    periodo = pd.cut(sa.ano_protocolo, [0, 1999, 2009, 2019, 2100], labels=["antes de 2000", "2000-2009",
                                                                          "2010-2019", "2020-2026"])
    t_sa = pd.crosstab(periodo, sa.BTAtivo, margins=True, margins_name="total")
    t_sa.to_csv("sql/resultados/c3_02_sem_alvara_registrado.csv")
    print(f"\nSem alvará registrado, com indício de alvará: {len(excluir)}\n{t_sa}")

    def todas_etapas(dv):
        e = pd.concat([montar_etapa(n, ev, dv, pr, excluir | sem_eventos) for n in ETAPAS])
        neg = e[e.anos < 0]
        print(f"\nDuração negativa (data de avanço/desfecho antes da origem): {len(neg)} -> excluídos")
        return e[e.anos >= 0]

    # Quem fica fora da E1 (protocolo -> alvará)
    fora = pr.assign(
        outro_tipo=pr.tipo != "Requerimento de Autorização de Pesquisa",
        sem_alvara_reg=pr.DSProcesso.isin(excluir), sem_evento=pr.DSProcesso.isin(sem_eventos))
    fora["motivo"] = np.select(
        [fora.outro_tipo, fora.sem_alvara_reg, fora.sem_evento],
        ["outro tipo de requerimento: " + fora.tipo.fillna("(vazio)"), "sem alvará registrado, com indício de alvará",
         "sem nenhum evento"], "")
    fora = fora[fora.motivo != ""]
    t_fora = fora.groupby(["motivo", "BTAtivo"]).size().unstack(fill_value=0)
    t_fora["total"] = t_fora.sum(axis=1)
    t_fora = t_fora.sort_values("total", ascending=False)
    t_fora.to_csv("sql/resultados/c3_07_fora_da_e1.csv")
    print(f"\nFora da E1: {len(fora)} de {len(pr)}\n{t_fora.to_string()}")
    print("Sobreposição: outro tipo e sem alvará registrado:", int((fora.outro_tipo & fora.sem_alvara_reg).sum()),
          "| outro tipo e sem evento:", int((fora.outro_tipo & fora.sem_evento).sum()))

    # Saídas pedidas pelo titular e ainda não homologadas (processos ativos)
    dval_h, pendentes = sem_nao_homologadas(dval, pr)
    print(f"\nSaídas não homologadas em processos ativos: {len(pendentes)} eventos, "
          f"{pendentes.DSProcesso.nunique()} processos")
    print(pendentes.groupby(["codigo", "descricao"]).DSProcesso.nunique().to_string())

    etapas = todas_etapas(dval)
    etapas_h = todas_etapas(dval_h)
    etapas.to_parquet(PROCESSED / "cap3_etapas.parquet", index=False)

    # Contagem de desfechos por etapa e coorte
    cont = (etapas.groupby(["etapa", "coorte"]).desfecho.value_counts().unstack(fill_value=0)
            .reindex(columns=DESFECHOS, fill_value=0))
    tot = etapas.groupby("etapa").desfecho.value_counts().unstack(fill_value=0).reindex(columns=DESFECHOS, fill_value=0)
    tot.index = pd.MultiIndex.from_tuples([(e, "todas") for e in tot.index], names=["etapa", "coorte"])
    cont = pd.concat([cont, tot]).sort_index()
    cont.insert(0, "n", cont.sum(axis=1))
    cont["outro_sem_evento"] = etapas.groupby(["etapa", "coorte"]).outro_sem_evento.sum().reindex(cont.index)
    cont.loc[cont.index.get_level_values(1) == "todas", "outro_sem_evento"] = (
        etapas.groupby("etapa").outro_sem_evento.sum().values)
    # Na tabela publicada, as coortes mostram juntos todos os encerramentos, porque separados há células com
    # menos de 5 processos. O detalhe por tipo fica só na linha "todas". O registro completo sai na tela.
    encerra = ["saida", "relatorio_negativo", "relatorio_nao_aprovado", "outro_encerramento"]
    cont_pub = cont.drop(columns="outro_sem_evento").astype({c: "Int64" for c in encerra})
    cont_pub.insert(2, "saida_ou_encerramento", cont[encerra].sum(axis=1))
    cont_pub.loc[cont_pub.index.get_level_values(1) != "todas", encerra] = pd.NA
    cont_pub.to_csv("sql/resultados/c3_03_etapas_desfechos.csv")
    print("\nDesfechos por etapa:\n", cont.to_string())

    tipos = etapas[etapas.desfecho == "saida"].groupby("etapa").tipo_saida.value_counts().unstack(fill_value=0)
    print("\nTipos de saída:\n", tipos.to_string())

    def tabela_cif(et, versao):
        """Incidência acumulada nos horizontes; 'ainda na etapa' fecha 100% (= 100 - demais, já arredondados)."""
        linhas = []
        grupos = list(et.groupby(["etapa", "coorte"])) + [((e, "todas"), g) for e, g in et.groupby("etapa")]
        for (etapa, coorte), g in grupos:
            cif = aalen_johansen(g.anos, g.desfecho)
            for h in HORIZONTES:
                v = no_horizonte(cif, h)
                pct = {f"pct_{k}": round(100 * v[k], 1) for k in DESFECHOS if k != "censurado"}
                pct["pct_ainda_na_etapa"] = round(100 - sum(pct.values()), 1)
                linhas.append({"versao": versao, "etapa": etapa, "coorte": coorte, "n": len(g), "anos": h,
                               "n_em_risco": int((g.anos >= h).sum()),
                               # com menos de 20 ainda em risco, o valor no horizonte é instável: não usar no texto
                               "pouco_em_risco": bool((g.anos >= h).sum() < 20), **pct})
            avc = cif["avanco"]
            meio = avc[avc >= 0.5].index.min() if (avc >= 0.5).any() else np.nan
            linhas.append({"versao": versao, "etapa": etapa, "coorte": coorte, "n": len(g),
                           "anos": "metade_avancou", "pct_avanco": round(meio, 2) if pd.notna(meio) else None})
        t = pd.DataFrame(linhas)
        t.insert(2, "descricao", t.etapa.map(lambda e: ETAPAS[e][1]))
        return t

    cif_tab = tabela_cif(etapas, "principal")
    cif_h = tabela_cif(etapas_h, "sem_saidas_nao_homologadas")
    # Tabela publicada: mesmo agrupamento da c3_03 e, com menos de 5 processos em risco, sem número nem percentuais
    pct_encerra = [f"pct_{c}" for c in encerra]
    cif_pub = cif_tab.drop(columns="versao")
    cif_pub.insert(cif_pub.columns.get_loc("pct_saida"), "pct_saida_ou_encerramento",
                   cif_pub[pct_encerra].sum(axis=1, min_count=1).round(1))
    cif_pub.loc[cif_pub.coorte != "todas", pct_encerra] = np.nan
    poucos = cif_pub.n_em_risco < 5
    cif_pub.loc[poucos, ["n_em_risco", "pct_avanco", "pct_saida_ou_encerramento", *pct_encerra,
                         "pct_ainda_na_etapa"]] = np.nan
    cif_pub["n_em_risco"] = cif_pub.n_em_risco.astype("Int64")
    cif_pub.to_csv("sql/resultados/c3_04_incidencia_acumulada.csv", index=False)
    comp = pd.concat([cif_tab, cif_h])
    comp = comp[(comp.coorte == "todas") & comp.anos.isin([3, 5])].drop(columns=["coorte"])
    comp.to_csv("sql/resultados/c3_06_composicao_100.csv", index=False)
    with pd.option_context("display.width", 250, "display.max_rows", 500):
        print("\nComposição (soma 100%), todas as coortes, 3 e 5 anos:\n",
              comp.drop(columns=["descricao", "pouco_em_risco"]).to_string(index=False))
        print("\nAvanço em 5 anos por coorte:\n",
              cif_tab[cif_tab.anos == 5].pivot(index="etapa", columns="coorte", values=["n", "pct_avanco"]).to_string())
        print("\nCoortes, 3 e 5 anos (principal):\n",
              cif_tab[cif_tab.anos.isin([3, 5]) & (cif_tab.coorte != "todas")].drop(columns=["versao", "descricao"]).to_string(index=False))

    print("\nConferência com lifelines (avanço em 5 anos, %: meu cálculo, lifelines):", conferir_lifelines(etapas))

    # Amostra para conferência manual no site da ANM (fora do Git: tem número de processo)
    rng = np.random.default_rng(20261216)
    com_saida_ativo = sorted(set(dval.loc[dval.desfecho.notna() & (dval.desfecho != "relatorio_negativo"), "DSProcesso"])
                             & set(pr.loc[pr.BTAtivo == "S", "DSProcesso"]))
    pend = sorted(set(pendentes.DSProcesso))
    escolha = list(rng.choice(pend, 2, replace=False))
    escolha += list(rng.choice(sorted(set(com_saida_ativo) - set(pend)), 2, replace=False))
    resto = sorted(set(pr.DSProcesso) - set(com_saida_ativo))
    escolha += list(rng.choice(resto, 6, replace=False))
    desc = dict(zip(ev.codigo, ev.descricao))
    am = etapas[etapas.DSProcesso.isin(escolha)].merge(
        etapas_h[["DSProcesso", "etapa", "desfecho"]].rename(columns={"desfecho": "desfecho_sem_nao_homologadas"}),
        on=["DSProcesso", "etapa"], how="left")
    am["evento_fim"] = am.cod_fim.map(lambda c: f"{c} {desc.get(c, '')}" if pd.notna(c) else "")
    am = am[["DSProcesso", "BTAtivo", "fase", "etapa", "origem", "desfecho", "fim", "evento_fim",
             "desfecho_sem_nao_homologadas", "anos"]].sort_values(["DSProcesso", "etapa"])
    am["anos"] = am.anos.round(1)
    am.to_csv(PROCESSED / "amostra_conferencia_cap3.csv", index=False)
    sem_etapa = sorted(set(escolha) - set(am.DSProcesso))
    with pd.option_context("display.width", 300, "display.max_colwidth", 60):
        print("\nAmostra para conferência:\n", am.to_string(index=False))
    print("Sorteados que não entram em nenhuma etapa:", sem_etapa,
          pr[pr.DSProcesso.isin(sem_etapa)][["DSProcesso", "BTAtivo", "fase", "tipo"]].to_string(index=False))

    # Medida B: com e sem os códigos genéricos
    com = medida_b(ev, pr, True)
    sem = medida_b(ev, pr, False)
    linhas = []
    for nome, a in [("com_genericos", com), ("sem_genericos", sem)]:
        for fase, g in list(a.groupby("fase", dropna=False)) + [("Total (ativos)", a)]:
            f = g.faixa.value_counts().reindex(a.faixa.cat.categories, fill_value=0)
            linhas.append({"versao": nome, "fase": fase if pd.notna(fase) else "(sem fase)", "n": len(g),
                           "mediana_anos": round(g.anos.median(), 1),
                           **{k: int(v) for k, v in f.items()},
                           "pct_2_anos_ou_mais": round(100 * (g.anos >= 2).mean(), 1),
                           "pct_5_anos_ou_mais": round(100 * (g.anos >= 5).mean(), 1)})
    mb = pd.DataFrame(linhas)
    # Tabela publicada: fases pequenas somadas, nas mesmas seis do capítulo 2, e uma só faixa a partir de 5 anos
    seis = {"Requerimento de Pesquisa": "Requerimento de Pesquisa e Disponibilidade",
            "Disponibilidade": "Requerimento de Pesquisa e Disponibilidade",
            "Requerimento de Lavra": "Requerimento de Lavra e Apto para Disponibilidade",
            "Apto para Disponibilidade": "Requerimento de Lavra e Apto para Disponibilidade",
            **{f: "Outras fases" for f in ("Requerimento de Licenciamento", "Lavra Garimpeira",
                                           "Requerimento de Lavra Garimpeira")}}
    linhas = []
    for nome, a in [("com_genericos", com), ("sem_genericos", sem)]:
        a = a.assign(
            fase=a.fase.replace(seis),
            faixa=a.faixa.astype(str).replace({"5 a 10 anos": "5 anos ou mais", "10 anos ou mais": "5 anos ou mais"}))
        for fase, g in list(a.groupby("fase", dropna=False)) + [("Total (ativos)", a)]:
            f = g.faixa.value_counts().reindex(["< 1 ano", "1 a 2 anos", "2 a 5 anos", "5 anos ou mais"], fill_value=0)
            linhas.append({"versao": nome, "fase": fase if pd.notna(fase) else "(sem fase)", "n": len(g),
                           "mediana_anos": round(g.anos.median(), 1),
                           **{k: int(v) for k, v in f.items()},
                           "pct_2_anos_ou_mais": round(100 * (g.anos >= 2).mean(), 1),
                           "pct_5_anos_ou_mais": round(100 * (g.anos >= 5).mean(), 1)})
    pd.DataFrame(linhas).to_csv("sql/resultados/c3_05_ultimo_andamento.csv", index=False)
    with pd.option_context("display.width", 250):
        print("\nTempo desde o último andamento (ativos):\n", mb.to_string(index=False))
    mudou = (com.faixa != sem.faixa).sum()
    print(f"\nProcessos que mudam de faixa ao tirar os genéricos: {mudou} de {len(com)}")
    print("Sem nenhum andamento (usa a data de protocolo): com genéricos",
          int((~com.index.isin(ev[ev.grupo.isin(['marco', 'andamento', 'saida', 'relatorio_negativo'])].DSProcesso)).sum()))
