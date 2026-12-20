"""Fase 0: confere as contagens de referência do projeto a partir dos arquivos brutos.

Uso:  python src/00_conferencia.py
Saída: tabela no terminal com valor esperado x obtido; termina com erro se algo não bater.
Pré-requisito: microdados-scm.zip descompactado em data/raw/scm e BRASIL.zip em data/raw/sigmine
(o script faz isso sozinho se os zips estiverem em data/raw; ver src/comum.py).
"""
import sys
import warnings

import pandas as pd
import pyogrio

from comum import descompactar, ler_scm as ler
from config import SIGMINE, PADRAO_TR

warnings.filterwarnings("ignore", message="Measured")  # SIGMINE vem com eixo M, que é descartado


def main():
    descompactar()
    res = []  # (indicador, esperado, obtido)

    # 1. Substâncias que entram na regra (pelo nome)
    subs = ler("Substancia.txt")
    alvo = subs[subs.NMSubstancia.str.contains(PADRAO_TR, regex=True)]

    # 2. Processos ativos: vínculo com a substância sem data de fim + BTAtivo = S
    ps = ler("ProcessoSubstancia.txt")
    ps_tr = ps[ps.IDSubstancia.isin(alvo.IDSubstancia) & ps.DTFimVigencia.isna()]
    proc = ler("Processo.txt")
    ativos = proc[proc.DSProcesso.isin(ps_tr.DSProcesso) & (proc.BTAtivo == "S")]
    res.append(("SCM: processos ativos", 4382, ativos.DSProcesso.nunique()))

    # 3. Fases
    fases = ler("FaseProcesso.txt")
    f = ativos.merge(fases, on="IDFaseProcesso", how="left").DSFaseProcesso.value_counts()
    # fases pequenas somadas, como nas tabelas publicadas (docs/regras.md §3)
    principais = {
        ("Autorização de Pesquisa",): 3517, ("Requerimento de Pesquisa", "Disponibilidade"): 720,
        ("Requerimento de Lavra", "Apto para Disponibilidade"): 73, ("Direito de Requerer a Lavra",): 37,
        ("Concessão de Lavra",): 28,
    }
    for nomes, esperado in principais.items():
        res.append((f"Fase: {' + '.join(nomes)}", esperado, int(f.reindex(list(nomes)).sum())))
    citadas = [x for nomes in principais for x in nomes]
    res.append(("Fase: outras", 7, int(f.drop(citadas, errors="ignore").sum())))

    # 4. Ano de abertura (protocolo)
    ano = ativos.DTProtocolo.str[:4].astype(int)
    res.append(("% abertos 2023-2026", 82, round(100 * ano.between(2023, 2026).mean())))

    # 5. Titulares: relação 1 (titular/requerente) sem data de fim
    pp = ler("ProcessoPessoa.txt")
    pp = pp[(pp.IDTipoRelacao == "1") & pp.DTFimVigencia.isna() & pp.DSProcesso.isin(ativos.DSProcesso)]
    tit = pp.merge(ler("Pessoa.txt"), on="IDPessoa")
    pj = tit[tit.TPPessoa == "J"]
    res.append(("Processos de pessoa jurídica", 3832, pj.DSProcesso.nunique()))
    res.append(("CNPJs distintos", 432, pj.NRCPFCNPJ.nunique()))
    res.append(("Processos de pessoa física", 550, tit[tit.TPPessoa == "F"].DSProcesso.nunique()))
    top10 = pj.groupby("NRCPFCNPJ").DSProcesso.nunique().nlargest(10).sum()
    res.append(("% dos 10 maiores CNPJs", 26, round(100 * top10 / len(ativos))))

    # 6. SIGMINE: uma substância por área; ligação pelo campo DSProcesso (formato 000.000/0000)
    sig = pyogrio.read_dataframe(SIGMINE, read_geometry=False, columns=["DSProcesso", "SUBS"])
    sig_tr = set(sig.loc[sig.SUBS.str.contains(PADRAO_TR, na=False), "DSProcesso"])
    a = set(ativos.DSProcesso)
    res.append(("SIGMINE: processos", 3094, len(sig_tr)))
    res.append(("Nos dois", 3090, len(sig_tr & a)))

    # 7. Processos sem nenhuma substância no SCM (limitação da regra, capítulos 3 e 6).
    #    Quem não tem data de protocolo é contado à parte: num corte por ano com ELSE, o vazio cairia
    #    em "2020 em diante" e inflaria o grupo recente (19.876 em vez de 120).
    sem = proc[~proc.DSProcesso.isin(ps.DSProcesso)]
    ano_sem = pd.to_numeric(sem.DTProtocolo.str[:4])  # vazio continua vazio, fora da comparação
    res.append(("Sem substância: todos os anos", 20203, sem.DSProcesso.nunique()))
    res.append(("Sem substância: sem data de protocolo", 19756, int(ano_sem.isna().sum())))
    res.append(("Sem substância: protocolo desde 2020", 120, int((ano_sem >= 2020).sum())))

    # Tabela final
    tab = pd.DataFrame(res, columns=["indicador", "esperado", "obtido"])
    tab["ok"] = tab.esperado == tab.obtido
    print(tab.to_string(index=False))

    # Informações extras (não têm valor de referência)
    print("\nInformações para as próximas fases:")
    print(f"- Ativos SCM com polígono no SIGMINE completo (qualquer substância): {ativos.DSProcesso.isin(sig.DSProcesso).sum()}")
    print(f"- Ativos SCM sem polígono: {(~ativos.DSProcesso.isin(sig.DSProcesso)).sum()}")
    print(f"- Só no SIGMINE (inativos no SCM): {sorted(sig_tr - a)}")
    # Sensibilidade da regra: quantos processos ativos a mais entrariam com outros minerais de TR
    outros = subs[subs.IDSubstancia.str.match(r"^(1017|1053)") & ~subs.IDSubstancia.isin(alvo.IDSubstancia)]
    ps_o = ps[ps.IDSubstancia.isin(outros.IDSubstancia) & ps.DTFimVigencia.isna()]
    extra = proc[proc.DSProcesso.isin(ps_o.DSProcesso) & (proc.BTAtivo == "S") & ~proc.DSProcesso.isin(a)]
    print(f"- Processos ativos que só têm outro mineral de TR (fora da regra): {len(extra)}")

    if not tab.ok.all():
        sys.exit("\nATENÇÃO: há contagens que não batem. Parar e explicar a diferença.")
    print("\nTodas as contagens batem.")


if __name__ == "__main__":
    main()
