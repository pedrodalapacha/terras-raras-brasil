"""Fase 4 — extrai do CNPJ (Receita) só as empresas e os sócios ligados aos titulares de terras raras.

Pergunta: para cada CNPJ raiz titular, qual a natureza jurídica e quem está no quadro de sócios?

- Lê os zips de data/raw/receita/<edicao>/ direto (sem descompactar no disco), em blocos.
- Sobe a cadeia de sócios PJ até 3 níveis acima dos 432 CNPJs raiz titulares. A cadeia é só pista
  de pesquisa: controladora e país vêm de fonte primária (docs/controladoras.csv), nunca daqui.
- Privacidade (CLAUDE.md):
  * sócio pessoa física (identificador 2): sem nome e sem CPF; só a qualificação e a data de entrada;
  * representante legal e faixa etária: descartados;
  * sócio estrangeiro (identificador 3): nome mantido só se tiver marcador de empresa
    (LTD, INC, CORP...); senão fica sem nome, só com o país;
  * empresário individual (natureza 2135): razão social apagada (costuma ser o nome da pessoa).
- Saídas: data/processed/receita_empresas.parquet e data/processed/receita_socios.parquet.

Uso: python src/04_receita_filtrar.py [edicao]   (padrão: 2026-12)
"""
import re
import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
EDICAO = sys.argv[1] if len(sys.argv) > 1 else "2026-12"
ORIGEM = RAIZ / "data" / "raw" / "receita" / EDICAO
SAIDA = RAIZ / "data" / "processed"

# Layout oficial (cnpj-metadados.pdf): arquivos sem cabeçalho, ';', latin1, aspas.
COL_EMP = ["cnpj_basico", "razao_social", "natureza_juridica", "qualificacao_responsavel",
           "capital_social", "porte", "ente_federativo"]
COL_SOC = ["cnpj_basico", "identificador_socio", "nome_socio", "cnpj_cpf_socio", "qualificacao_socio",
           "data_entrada", "pais", "cpf_representante", "nome_representante",
           "qualificacao_representante", "faixa_etaria"]
EMPRESARIO_INDIVIDUAL = {"2135"}  # Empresário (Individual), inclui MEI
MARCADOR_EMPRESA = re.compile(r"\b(LTD|LTDA|LIMITED|INC|CORP|CORPORATION|PTY|PLC|LLC|LP|L\.P|GMBH|AG|S\.?A|"
                              r"SA|SAS|SARL|BV|B\.V|NV|N\.V|HOLDINGS?|FUND|CAPITAL|PARTNERS|RESOURCES|"
                              r"MINING|MINERALS?|METALS?|COMPANY|CO|GROUP|TRUST|AB|AS|ASA|OY|SPA|KK)\b")


def ler_zip(prefixo, colunas, filtro):
    """Lê <prefixo>0..9.zip em blocos e devolve só as linhas cujo cnpj_basico está em `filtro`."""
    partes = []
    for i in range(10):
        for bloco in pd.read_csv(ORIGEM / f"{prefixo}{i}.zip", sep=";", encoding="latin1", header=None,
                                 names=colunas, dtype=str, keep_default_na=False, chunksize=1_000_000):
            partes.append(bloco[bloco.cnpj_basico.isin(filtro)])
        print(f"  {prefixo}{i}: ok")
    return pd.concat(partes, ignore_index=True)


def tabela(nome):
    """Tabelas de códigos (2 colunas: código; descrição)."""
    t = pd.read_csv(ORIGEM / f"{nome}.zip", sep=";", encoding="latin1", header=None,
                    names=["codigo", "descricao"], dtype=str)
    return dict(zip(t.codigo, t.descricao))


if __name__ == "__main__":
    proc = pd.read_parquet(SAIDA / "processos_tr.parquet")
    titulares = set(proc.loc[proc.tipo_pessoa == "J", "cnpj_raiz"].dropna())
    print(f"CNPJs raiz titulares: {len(titulares)}")

    # 1) Sócios, subindo a cadeia PJ até 3 níveis (cada nível relê Socios só para as raízes novas).
    nivel_de = {r: 0 for r in titulares}
    socios, novos = [], set(titulares)
    for nivel in range(4):
        if not novos:
            break
        print(f"Socios, nível {nivel}: {len(novos)} raízes")
        s = ler_zip("Socios", COL_SOC, novos)
        s["nivel"] = nivel
        socios.append(s)
        # Edição 2026-12: o CNPJ do sócio PJ vem só com a raiz (8 dígitos), não com 14 como no layout.
        acima = {d[:8] for d in s.loc[s.identificador_socio == "1", "cnpj_cpf_socio"] if len(d) in (8, 14) and d.isdigit()}
        novos = acima - set(nivel_de) if nivel < 3 else set()
        for r in novos:
            nivel_de[r] = nivel + 1
    soc = pd.concat(socios, ignore_index=True)

    # 2) Empresas de todas as raízes encontradas (titulares + sócios PJ acima).
    print(f"Empresas: {len(nivel_de)} raízes")
    emp = ler_zip("Empresas", COL_EMP, set(nivel_de))
    emp["nivel"] = emp.cnpj_basico.map(nivel_de)
    emp["natureza_desc"] = emp.natureza_juridica.map(tabela("Naturezas"))
    emp["empresario_individual"] = emp.natureza_juridica.isin(EMPRESARIO_INDIVIDUAL)
    emp.loc[emp.empresario_individual, "razao_social"] = None  # nome da pessoa: nunca guardar
    emp["capital_social"] = pd.to_numeric(emp.capital_social.str.replace(",", ".", regex=False), errors="coerce")
    emp = emp.drop(columns=["qualificacao_responsavel"])

    # 3) Privacidade nos sócios.
    pf = soc.identificador_socio == "2"
    estrangeiro = soc.identificador_socio == "3"
    estrang_pessoa = estrangeiro & ~soc.nome_socio.str.upper().str.contains(MARCADOR_EMPRESA.pattern.replace("(", "(?:", 1))
    soc.loc[pf | estrang_pessoa, "nome_socio"] = None
    soc.loc[soc.identificador_socio != "1", "cnpj_cpf_socio"] = None  # só CNPJ de sócio PJ fica
    soc = soc.drop(columns=["cpf_representante", "nome_representante", "qualificacao_representante", "faixa_etaria"])
    soc["tipo_socio"] = soc.identificador_socio.map({"1": "PJ", "2": "PF", "3": "estrangeiro"})
    soc["qualificacao_desc"] = soc.qualificacao_socio.map(tabela("Qualificacoes"))
    soc["pais_nome"] = soc.pais.map(tabela("Paises"))
    soc["data_entrada"] = pd.to_datetime(soc.data_entrada, format="%Y%m%d", errors="coerce")
    # sócio de empresário individual não é publicado (é a própria pessoa)
    soc = soc[~soc.cnpj_basico.isin(emp.loc[emp.empresario_individual, "cnpj_basico"])]

    emp.to_parquet(SAIDA / "receita_empresas.parquet", index=False)
    soc.to_parquet(SAIDA / "receita_socios.parquet", index=False)

    tit = emp[emp.nivel == 0]
    print(f"\nTitulares achados no CNPJ: {len(tit)} de {len(titulares)}")
    print(f"Empresário individual (natureza 2135): {tit.empresario_individual.sum()} raízes, "
          f"{proc[proc.cnpj_raiz.isin(tit.loc[tit.empresario_individual, 'cnpj_basico'])].shape[0]} processos")
    print("Naturezas dos titulares:\n" + tit.natureza_desc.value_counts().head(10).to_string())
    print(f"Sócios (todas as camadas): {len(soc)}; por tipo: {soc.tipo_socio.value_counts().to_dict()}")
    raizes_socio = set(soc.loc[soc.tipo_socio == "PJ", "cnpj_cpf_socio"].str[:8])
    print(f"Raízes de sócios PJ: {len(raizes_socio)}; achadas em Empresas: {len(raizes_socio & set(emp.cnpj_basico))}")
    print(f"Estrangeiros sem nome (possível pessoa): {int((soc.tipo_socio.eq('estrangeiro') & soc.nome_socio.isna()).sum())}")
