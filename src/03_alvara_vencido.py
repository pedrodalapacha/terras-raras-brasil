# Capítulo 3, complemento: processos ativos em Autorização de Pesquisa com alvará vencido no corte
# (15/12/2026) e sem relatório final, prorrogação pendente ou saída. Não muda nenhuma regra do projeto.
#
# Vencimento = maior DTVencimento dos títulos do processo em ProcessoTitulo, fora os cancelados. Essa tabela
#   já traz como linhas próprias as prorrogações concedidas (326, 325, 324) e a da COVID (Resolução ANM 76/2021).
# Relatório final = entrega (794, 290, 795, 1884) ou decisão sobre ele (317, 291, 299, 318, 298, 297, 320).
# Prorrogação pendente = pedido (265) sem decisão (326, 325, 324, 275, 271, 197) nem desistência (1007) depois.
# Saída = desfechos do capítulo 3 (docs/regras.md §6), já sem os tornados sem efeito, a partir do 1º alvará.
#
# Gera: sql/resultados/c3_08_alvara_vencido_funil.csv, c3_09_alvara_vencido_faixas.csv
#   e c3_10_alvara_vencido_cenarios.csv (só totais).
import importlib.util
import os
import sys

import duckdb
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
from config import CORTE_SCM, PROCESSED, RAIZ  # noqa: E402

spec = importlib.util.spec_from_file_location("tp", RAIZ / "src" / "03_tempo_parado.py")
tp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tp)

CORTE = pd.Timestamp(CORTE_SCM)
RELATORIO = {794, 290, 795, 1884, 317, 291, 299, 318, 298, 297, 320}
PEDIDO, DECISAO = {265}, {326, 325, 324, 275, 271, 197, 1007}
SAI = tp.SAIDA | tp.OUTRO


def montar():
    """Uma linha por processo ativo em autorização de pesquisa, com vencimento e situação."""
    ev, pr = tp.carregar()
    dval, _ = tp.desfechos_validos(ev)
    u = pr[(pr.BTAtivo == "S") & (pr.fase == "Autorização de Pesquisa")].set_index("DSProcesso")[["fase"]]
    s = PROCESSED / "scm"
    u["venc"] = duckdb.sql(f"""
        SELECT t.DSProcesso, max(t.DTVencimento) AS venc
        FROM '{s / "ProcessoTitulo.parquet"}' t
        LEFT JOIN '{s / "SituacaoDocumentoLegal.parquet"}' d USING (IDSituacaoDocumentoLegal)
        WHERE d.DSSituacaoDocumentoLegal IS DISTINCT FROM 'Cancelado' GROUP BY 1""").df().set_index("DSProcesso").venc
    u["venc"] = pd.to_datetime(u.venc)

    def ultimo(e, cods):
        return e[e.codigo.isin(cods)].groupby("DSProcesso").dt.max().reindex(u.index)

    u["alvara"] = ev[ev.ordem_marco == 2].groupby("DSProcesso").dt.min().reindex(u.index)
    u["relatorio"] = ultimo(ev, RELATORIO).notna()
    u["dt_pedido"], u["dt_decisao"] = ultimo(ev, PEDIDO), ultimo(ev, DECISAO)
    u["pendente"] = u.dt_pedido.notna() & ~(u.dt_decisao >= u.dt_pedido)
    # pedido feito até 60 dias antes do vencimento (Decreto 9.406/2018, art. 21)
    u["no_prazo"] = u.pendente & (u.dt_pedido <= u.venc - pd.DateOffset(days=60))

    def tem_saida(d):
        x = d[d.desfecho.isin(SAI)].merge(u.alvara.rename("alv"), left_on="DSProcesso", right_index=True)
        return u.index.isin(x[x.alv.isna() | (x.dt >= x.alv)].DSProcesso)

    u["saida"] = tem_saida(dval)
    u["saida_homologada"] = tem_saida(tp.sem_nao_homologadas(dval, pr)[0])
    u["bloqueio"] = u.index.isin(ev[ev.codigo.isin([1811, 2982, 1974])].DSProcesso)
    u["anos"] = (CORTE - u.venc).dt.days / tp.ANO
    u["vencido"] = u.venc < CORTE
    u["alvo"] = u.vencido & ~u.relatorio & ~u.pendente & ~u.saida
    return u


if __name__ == "__main__":
    u = montar()
    n = len(u)
    v = u[u.vencido]
    a = u[u.alvo]
    r1 = v[v.relatorio]
    r2 = v[~v.relatorio & v.saida]
    r3 = v[~v.relatorio & ~v.saida & v.pendente]
    funil = pd.DataFrame([
        ("Ativos em autorização de pesquisa", n),
        ("Sem data de vencimento no SCM", int(u.venc.isna().sum())),
        ("Alvará vigente em 15/12/2026", int((u.venc >= CORTE).sum())),
        ("Alvará vencido", len(v)),
        ("  - com relatório final entregue ou decidido", len(r1)),
        ("  - sem relatório, com saída registrada", len(r2)),
        ("  - sem relatório nem saída, com prorrogação pendente", len(r3)),
        ("  = vencido sem relatório, saída nem prorrogação pendente", len(a)),
    ], columns=["item", "processos"])
    funil["pct_da_fase"] = (funil.processos / n * 100).round(1)
    assert len(r1) + len(r2) + len(r3) + len(a) == len(v)
    assert funil.processos[1] + funil.processos[2] + funil.processos[3] == n
    fx = pd.cut(a.anos, [0, .5, 1, 2, 5, 10, 99], right=False,
                labels=["< 6 meses", "6 a 12 meses", "1 a 2 anos", "2 a 5 anos", "5 a 10 anos", "10 anos ou mais"])
    faixas = fx.value_counts(sort=False).rename_axis("vencido_ha").reset_index(name="processos")
    faixas["pct"] = (faixas.processos / len(a) * 100).round(1)
    funil.to_csv("sql/resultados/c3_08_alvara_vencido_funil.csv", index=False, encoding="utf-8")
    faixas.to_csv("sql/resultados/c3_09_alvara_vencido_faixas.csv", index=False, encoding="utf-8")
    print(funil.to_string(), "\n\n", faixas.to_string())
    print("\nmediana (anos):", round(a.anos.median(), 2), "quartis:", a.anos.quantile([.25, .75]).round(2).tolist(),
          "| vencimentos de", a.venc.min().date(), "a", a.venc.max().date())
    # Quatro cenários: as duas escolhas de critério (saída e prorrogação), sozinhas e juntas
    base = u.vencido & ~u.relatorio
    cen = pd.DataFrame([
        ("Regra do projeto", int((base & ~u.pendente & ~u.saida).sum())),
        ("Renúncia ou desistência só conta depois de confirmada pela ANM",
         int((base & ~u.pendente & ~u.saida_homologada).sum())),
        ("Pedido de prorrogação só conta se feito até 60 dias antes do vencimento",
         int((base & ~u.no_prazo & ~u.saida).sum())),
        ("Os dois critérios juntos", int((base & ~u.no_prazo & ~u.saida_homologada).sum())),
    ], columns=["cenario", "processos"])
    cen["pct_da_fase"] = (cen.processos / n * 100).round(1)
    cen.to_csv("sql/resultados/c3_10_alvara_vencido_cenarios.csv", index=False, encoding="utf-8")
    print(cen.to_string())
    print("no grupo, com bloqueio judicial ou suspensão registrada:", int(a.bloqueio.sum()))
