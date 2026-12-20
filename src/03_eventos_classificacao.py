# Fase 3, parte 1: classifica os códigos de evento dos processos de terras raras do capítulo 3
# (5.977 processos: ativos e inativos, ver registrar_universo_cap3 em src/comum.py).
# Gera:
#   sql/resultados/c3_01_eventos_inventario.csv  inventário (código, descrição, contagens, período)
#   docs/eventos_classificacao.csv               uma linha por código, com grupo, marco e desfecho
# Regras aprovadas em 16/12/2026 (docs/regras.md §6).
#
# Grupos (coluna grupo):
#   marco              -> avanço de fase (lista fechada, em MARCOS)
#   andamento          -> ato técnico ou administrativo de substância no processo (titular ou ANM)
#   saida              -> encerramento pedido ou declarado (renúncia, desistência, indeferimento, caducidade...)
#   relatorio_negativo -> relatório final de pesquisa negativo: desfecho à parte, não é avanço
#   relatorio_nao_aprovado -> relatório não aprovado pela ANM: desfecho à parte
#   titularidade       -> mudança de dono ou oneração: não é andamento (vai para o capítulo 4)
#   rotina             -> pagamento, taxa, multa, cobrança, RAL, sigilo, lançamento em lote: não é andamento
#   bloqueio           -> bloqueio judicial ou suspensão de análise: não é andamento
#   arquivo            -> guarda/destruição do processo físico após o fim: não é andamento
# Coluna desfecho (só para os desfechos concorrentes do tempo até a fase):
#   renuncia, desistencia, indeferimento, caducidade  -> "saída" (os quatro tipos aprovados)
#   nulidade_cancelamento, arquivamento, area_disponibilidade -> "outro encerramento"
#   relatorio_negativo -> desfecho à parte (795 relatório negativo; 297 relatório arquivado, art. 30, III, CM)
#   relatorio_nao_aprovado -> desfecho à parte (318, 298: relatório não aprovado, art. 30, II, CM)
# Coluna generico: True para os códigos genéricos de juntada de documento ("DOCUMENTO DIVERSO PROTOC"),
#   usada no teste de sensibilidade do tempo desde o último andamento.
import os
import re

import duckdb

from comum import registrar_universo_cap3
from config import RAIZ

os.chdir(RAIZ)

# Marcos de fase: código -> (ordem, nome do marco)
MARCOS = {
    # 1. Protocolo: o cálculo usa Processo.DTProtocolo (cobre todos); o evento 100 é só referência
    100: (1, "requerimento de pesquisa protocolado"),
    **{c: (2, "alvará de pesquisa publicado") for c in (323, 322, 321, 201, 176, 272)},
    # 795 (relatório negativo) NÃO é marco: é desfecho à parte
    **{c: (3, "relatório final de pesquisa positivo entregue") for c in (794, 290)},
    **{c: (4, "relatório de pesquisa aprovado") for c in (317, 291, 299)},
    350: (5, "requerimento de lavra protocolado"),
    **{c: (6, "concessão de lavra (portaria) ou manifesto de mina") for c in (400, 680, 343)},
    405: (7, "início de lavra comunicado"),
}

# Ordem importa: a primeira regra que casar define o grupo.
REGRAS = [
    ("arquivo", r"PROCESSO DESTRUÍDO|DESTINAÇÃO DE DOCUMENTOS|TRANSFERIDO P/ ARQUIVO"),
    ("bloqueio", r"BLOQUEAD|BLOQUEIO|SUSPENSÃO DE ANÁLISE|INGRESSO JUDICIAL|OFÍCIO AO JUIZ|DECISÃO JUDICIAL"),
    ("titularidade", r"TRANSF DIREITOS|ONERA|ARRENDAMENTO|CISÃO|INCORPORAÇÃO|SUCESSÃO|PROVENIENTE DE CESSÃO|"
                     r"PROVENIENTE DE ARRENDAMENTO|EMOLUMENTOS CESSÃO"),
    ("rotina", r"TAH|PAGAMENTO|PAGAM|PAG TAXA|MULTA|DÉBITO|PARCELA|NOTIFICAÇÃO|AUTO INFRAÇÃO|AUTO DE INFRAÇÃO|"
               r"\bRAL\b|COBRANÇA|EMOLUMENTOS|CFEM|SIGILO|SANCIONADOR|FAIXA DE FRONTEIRA|RESOLUÇÃO 76/2021|"
               r"VISTORIA|TAXA PAGA"),
    ("saida", r"RENÚNCIA|DESISTÊNCIA|INDEFERIMENTO|INDEFERID|CADUC|NULO|NULIDADE|CANCELAD|NÃO APROVADO|"
              r"NÃO APV|ARQUIVAMENTO PROCESSO|ARQUIVAMENTO DO PROCESSO|ARQUIVADO|ÁREA LIVRE|AREA LIVRE|"
              r"ÁREA APTA PARA DISPONIBILIDADE|NÃO CONHECE"),
]

# Exceções revisadas à mão (a palavra-chave levaria ao grupo errado)
EXCECOES = {
    100: "marco",
    795: "relatorio_negativo",
    650: "saida",       # TAH - declaração de caducidade do alvará (é perda do direito, não rotina)
    651: "andamento",   # TAH - torna sem efeito a caducidade (desfaz a saída)
    2306: "andamento",  # torna sem efeito indeferimento (desfaz a saída)
    139: "andamento",   # idem
    2105: "saida",      # arquivamento do processo por área onerada
    207: "andamento",   # ofício ao juiz: acesso à área do superficiário (art. 27 CM), não bloqueio
    208: "andamento",   # ingresso judicial na área: idem
    2308: "andamento",  # decisão judicial protocolada pelo titular
    1812: "andamento",  # área desbloqueada judicialmente (fim do bloqueio)
    # Revisão dos códigos que só aparecem nos inativos (cap. 3):
    260: "saida",       # torna sem efeito o alvará (art. 43 ADCT): o alvará deixa de valer
    297: "relatorio_negativo",  # relatório arquivado por inexistência de jazida (art. 30, III, CM): resultado negativo
    2035: "saida",      # indeferimento por interferência com área ambiental (Lei do SNUC)
    359: "andamento",   # habilitação em edital indeferida: pedido de terceiro, não encerra o processo
    318: "relatorio_nao_aprovado",  # relatório não aprovado (art. 30, II, CM): desfecho à parte
    298: "relatorio_nao_aprovado",  # idem (art. 30 "B" = inciso II)
    267: "andamento",   # indeferida a renovação do alvará: nega um pedido específico; o processo segue (relatório devido)
}

# Desfecho concorrente: só para eventos que encerram o processo inteiro (não parcial, não pedido negado
# de prorrogação/guia, não abertura de procedimento ainda sem decisão).
# (?<!CON)CESSÃO: pedido de cessão não é desfecho, mas "CONCESSÃO" (renúncia/nulidade/caducidade da concessão) é.
NAO_E_DESFECHO = r"TORNA S/EFEITO|PARCIAL|INSTAURA|INTIMA|GUIA|PRORROGAÇÃO|OPÇÃO REGIME|(?<!CON)CESSÃO|EDITAL|NÃO CONHECE"
DESFECHOS = [
    ("renuncia", r"RENÚNCIA"),
    ("desistencia", r"DESISTÊNCIA"),
    ("indeferimento", r"INDEFERIMENTO|INDEFERID"),
    ("caducidade", r"CADUC"),
    ("nulidade_cancelamento", r"NULO|NULIDADE|CANCELAD"),
    ("arquivamento", r"ARQUIVAMENTO PROCESSO|ARQUIVAMENTO DO PROCESSO|PROCESSO ARQUIVADO|ÁREA ONERADA|"
                     r"ÁREA LIVRE|AREA LIVRE"),
    ("relatorio_nao_aprovado", r"NÃO APROVADO|NÃO APV"),
    ("area_disponibilidade", r"ÁREA APTA PARA DISPONIBILIDADE"),
]
DESFECHO_EXCECOES = {
    795: "relatorio_negativo",
    260: "nulidade_cancelamento",
    297: "relatorio_negativo",       # art. 30, III, CM: a ANM conclui que não há jazida (aprovado em 16/12/2026)
    2048: "arquivamento",            # relatório arquivado por interferência com área ambiental (não julga a jazida)
    2035: "indeferimento",
}


def classificar(codigo: int, descricao: str) -> str:
    if codigo in EXCECOES:
        return EXCECOES[codigo]
    if codigo in MARCOS:
        return "marco"
    d = (descricao or "").upper()
    for grupo, padrao in REGRAS:
        if re.search(padrao, d):
            return grupo
    return "andamento"


def ocultar_pequenos(inv):
    """Cópia para publicação, sem contagens de 1 a 4 processos.

    Com menos de 5 processos no código, as três contagens viram "<5". Quando só uma das partes (ativos ou
    inativos) é pequena, a outra também é omitida, para não sair por subtração do total. Nos dois casos a
    linha fica sem ocorrências e sem datas.
    """
    partes = ["processos_ativos", "processos_inativos"]
    poucos = inv.processos.between(1, 4)
    parte = inv[partes].apply(lambda c: c.between(1, 4)).any(axis=1) & ~poucos
    pub = inv.assign(**{c: inv[c].astype(str) for c in ["primeira", "ultima"]})
    pub["primeira"], pub["ultima"] = pub.primeira.str[:10], pub.ultima.str[:10]
    pub = pub.astype({c: object for c in ["ocorrencias", "processos", *partes, "primeira", "ultima"]})
    pub.loc[poucos, ["processos", *partes]] = "<5"
    for c in partes:
        pub.loc[parte, c] = ["<5" if 1 <= n <= 4 else None for n in inv.loc[parte, c]]
    pub.loc[poucos | parte, ["ocorrencias", "primeira", "ultima"]] = None
    return pub


def desfecho(codigo: int, descricao: str, grupo: str):
    if codigo in DESFECHO_EXCECOES:
        return DESFECHO_EXCECOES[codigo]
    d = (descricao or "").upper()
    if grupo not in ("saida", "relatorio_nao_aprovado") or re.search(NAO_E_DESFECHO, d):
        return None
    for nome, padrao in DESFECHOS:
        if re.search(padrao, d):
            return nome
    return None


if __name__ == "__main__":
    con = duckdb.connect()
    registrar_universo_cap3(con)
    inv = con.execute(open("sql/c3_01_eventos_inventario.sql", encoding="utf-8").read()).df()
    ocultar_pequenos(inv).to_csv("sql/resultados/c3_01_eventos_inventario.csv", index=False)

    inv["grupo"] = [classificar(c, d) for c, d in zip(inv.codigo, inv.descricao)]
    inv["ordem_marco"] = inv.codigo.map(lambda c: MARCOS.get(c, (None, None))[0]).astype("Int64")
    inv["marco"] = inv.codigo.map(lambda c: MARCOS.get(c, (None, None))[1])
    inv["desfecho"] = [desfecho(c, d, g) for c, d, g in zip(inv.codigo, inv.descricao, inv.grupo)]
    inv["conta_como_andamento"] = inv.grupo.isin(["marco", "andamento", "saida", "relatorio_negativo"])
    inv["generico"] = inv.descricao.fillna("").str.contains("DOCUMENTO DIVERSO PROTOC")
    inv["so_em_inativos"] = inv.processos_ativos == 0
    inv["status"] = "aprovado em 16/12/2026"
    ocultar_pequenos(inv).to_csv("docs/eventos_classificacao.csv", index=False)

    con.register("cls", inv[["codigo", "grupo"]])
    print(con.execute("""
        SELECT c.grupo, count(DISTINCT c.codigo) AS codigos, count(*) AS eventos, count(DISTINCT e.DSProcesso) AS processos
        FROM 'data/processed/scm/ProcessoEvento.parquet' e JOIN u3 USING (DSProcesso)
        JOIN cls c ON c.codigo = e.IDEvento::INTEGER
        GROUP BY 1 ORDER BY eventos DESC""").df().to_string(index=False))
    print(f"\n{len(inv)} códigos; {int(inv.so_em_inativos.sum())} aparecem só em processos inativos")
