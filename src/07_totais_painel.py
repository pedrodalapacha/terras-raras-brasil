"""Fase 7 (extensão): os totais já publicados nos capítulos que ainda faltavam no modelo do Power BI.

Gera sql/resultados/c7_07_totais_painel.csv, com um número por linha:
- as seis barras de território (qualquer um e cinco tipos, com terra indígena e proteção integral juntas), os que tocam APA e outro tipo e os que coincidem ou ficam a até 5 km (capítulo 5)
- as concessões de lavra com e sem polígono (capítulo 5)
- os alvarás vencidos, pelas quatro situações que não se repetem e no cenário mais amplo (capítulo 3), e as empresas com controladora pesquisada (capítulo 4)
- os processos de empresas por país de registro da controladora (capítulo 4)
- os processos por fase, em seis barras que não revelam células pequenas (capítulos 2 e 5; docs/regras.md §3)

Nada é recontado: os números vêm das tabelas publicadas. As concessões, que só estavam no texto, são conferidas
em processos_tr.parquet. Se um número mudar em relação ao publicado, o script para.

Rodar da raiz, depois de src/05_territorios.py: python src/07_totais_painel.py
"""
import pandas as pd

from config import PROCESSED

R = "sql/resultados"
UNIVERSO, AUTORIZACAO = 4382, 3517

faixas = pd.read_csv(f"{R}/c5_faixas.csv").set_index("recorte")
combina = pd.read_csv(f"{R}/c5_combinacoes.csv").set_index("recorte").processos
cenarios = pd.read_csv(f"{R}/c3_10_alvara_vencido_cenarios.csv").set_index("cenario").processos
alvara = pd.read_csv(f"{R}/c3_08_alvara_vencido_funil.csv")
alvara = alvara.set_index(alvara.item.str.strip(" -=")).processos
# uma linha por raiz; a do empresário individual está sem o CNPJ, por privacidade, e também conta
empresas = len(pd.read_csv("docs/controladoras.csv", dtype=str))
tr = pd.read_parquet(PROCESSED / "processos_tr.parquet", columns=["DSFaseProcesso", "tem_poligono"])
concessoes = tr[tr.DSFaseProcesso.eq("Concessão de Lavra")].tem_poligono

BARRA = "Coincidem, por tipo de território"
repete = "Um processo pode tocar dois tipos. Os cinco tipos somam 407; qualquer território, que conta cada processo uma vez, são 382."
coincide = faixas["sobrepõe"]
# número, grupo, item, unidade, valor publicado (conferência), valor lido, base do percentual, observação, fonte
linhas = [
    (1, BARRA, "Qualquer território", "processos", 382, coincide["Total qualquer território"], UNIVERSO, repete,
     "Capítulo 5, c5_faixas.csv"),
    (2, BARRA, "APA", "processos", 234, coincide["UC APA"], UNIVERSO, repete, "Capítulo 5, c5_faixas.csv"),
    (3, BARRA, "UC de uso sustentável, sem APA e RPPN", "processos", 85, coincide["UC uso sustentável (sem APA e RPPN)"],
     UNIVERSO, repete, "Capítulo 5, c5_faixas.csv"),
    (4, BARRA, "Quilombo", "processos", 53, coincide["Total Quilombo"], UNIVERSO, repete, "Capítulo 5, c5_faixas.csv"),
    (5, BARRA, "Terra indígena ou UC de proteção integral", "processos", 19,
     combina["Terra indígena ou UC de proteção integral"], UNIVERSO, repete, "Capítulo 5, c5_combinacoes.csv"),
    (6, BARRA, "RPPN (reserva particular)", "processos", 16, coincide["UC RPPN"], UNIVERSO, repete, "Capítulo 5, c5_faixas.csv"),
    (7, "Território", "Tocam APA e outro tipo de território", "processos", 24, combina["Toca APA e outro tipo"], None,
     "Fazem parte dos 234 que tocam APA; os outros 210 tocam só APA.", "Capítulo 5, c5_combinacoes.csv"),
    (8, "Território", "Coincidem ou ficam a até 5 km de algum território", "processos", 1049,
     faixas["acumulado até 5 km"]["Total qualquer território"], UNIVERSO, "Inclui os 382 que coincidem; 667 só ficam perto.",
     "Capítulo 5, c5_faixas.csv"),
    (9, "Concessões de lavra", "Com polígono", "processos", 26, concessoes.sum(), None,
     "Nenhuma coincide com território protegido. Concessão não é produção.", "Capítulo 5, texto"),
    (10, "Concessões de lavra", "Sem polígono", "processos", 2, (~concessoes).sum(), None,
     "Sem polígono, não se sabe se coincidem.", "Capítulo 5, texto"),
    (11, "Alvará vencido", "Vencidos sem andamento, no cenário mais amplo", "processos", 91, cenarios["Os dois critérios juntos"],
     AUTORIZACAO, "Pela regra do projeto são 69. Vencido não prova abandono.", "Capítulo 3, c3_10_alvara_vencido_cenarios.csv"),
    (12, "Controle", "Empresas com controladora pesquisada", "empresas", 56, empresas, None,
     "Raízes de CNPJ. CNPJ não é grupo econômico.", "Capítulo 4, docs/controladoras.csv"),
]
# as quatro situações do alvará vencido: cada processo está em uma só, e juntas fecham os 664
VENCIDOS = 664
SITUACAO = "Alvará vencido, por situação"
for n, item, publicado, chave in [
    (13, "Relatório final entregue ou decidido", 301, "com relatório final entregue ou decidido"),
    (14, "Prorrogação pendente", 208, "sem relatório nem saída, com prorrogação pendente"),
    (15, "Saída registrada, sem relatório", 86, "sem relatório, com saída registrada"),
    (16, "Sem relatório, saída nem prorrogação", 69, "vencido sem relatório, saída nem prorrogação pendente"),
]:
    linhas.append((n, SITUACAO, item, "processos", publicado, alvara[chave], VENCIDOS,
                   "As quatro situações somam os 664 alvarás vencidos.", "Capítulo 3, c3_08_alvara_vencido_funil.csv"))
# os processos de empresas por país de registro da controladora: cada processo está em um só, e juntos fecham os 3.832
EMPRESAS = 3832
PAIS = "Controladora, por país de registro"
paises = pd.read_csv("docs/controladoras_pais.csv").query("medida == 'pais_registro'").set_index("pais").processos
for n, item, publicado, chave in [
    (17, "Desconhecida", 2697, "controladora desconhecida"),
    (18, "Austrália", 659, "Austrália"),
    (19, "Estados Unidos", 284, "Estados Unidos"),
    (20, "Ilhas Marshall", 71, "Ilhas Marshall"),
    (21, "Brasil (entes públicos)", 66, "Brasil"),
    (22, "Canadá", 44, "Canadá"),
    (23, "Sem controlador único declarado", 6, "não se aplica"),
    (24, "Países Baixos", 5, "Países Baixos"),
]:
    linhas.append((n, PAIS, item, "processos", publicado, paises[chave], EMPRESAS,
                   "País de registro, que pode não ser o da sede. Os oito somam os 3.832 processos de empresas.",
                   "Capítulo 4, docs/controladoras_pais.csv"))
# os processos por fase, com as pequenas somadas; a concessão fica separada por exceção declarada (docs/regras.md §3)
FASE = "Processos por fase"
fases = pd.read_csv(f"{R}/c5_fase.csv").set_index("DSFaseProcesso").universo
lavra_ou_apto = fases["Apto para Disponibilidade, Concessão de Lavra e Requerimento de Lavra"] - len(concessoes)
outras = ["Requerimento de Licenciamento", "Lavra Garimpeira", "Requerimento de Lavra Garimpeira"]
for n, item, publicado, valor in [
    (25, "Autorização de pesquisa", 3517, fases["Autorização de Pesquisa"]),
    (26, "Requerimento de pesquisa e disponibilidade", 720, fases["Requerimento de Pesquisa e Disponibilidade"]),
    (27, "Requerimento de lavra e apto para disponibilidade", 73, lavra_ou_apto),
    (28, "Direito de requerer a lavra", 37, fases["Direito de Requerer a Lavra"]),
    (29, "Concessão de lavra", 28, len(concessoes)),
    (30, "Outras fases", 7, fases[outras].sum()),
]:
    linhas.append((n, FASE, item, "processos", publicado, valor, UNIVERSO,
                   "As seis barras somam os 4.382 processos. Fases pequenas somadas, para não expor pessoa física.",
                   "Capítulos 2 e 5, c5_fase.csv"))
df = pd.DataFrame(linhas, columns=["n", "grupo", "item", "unidade", "publicado", "valor", "base", "observacao", "fonte"])
difere = df[df.publicado != df.valor]
if len(difere): raise SystemExit(f"Número diferente do publicado:\n{difere[['item', 'publicado', 'valor']]}")
if len(tr) != UNIVERSO or tr.DSFaseProcesso.eq("Autorização de Pesquisa").sum() != AUTORIZACAO:
    raise SystemExit("A base do percentual mudou em relação ao publicado.")
if not df[df.grupo.eq(SITUACAO)].valor.sum() == alvara["Alvará vencido"] == VENCIDOS:
    raise SystemExit("As situações do alvará vencido não somam 664.")
if not df[df.grupo.eq(PAIS)].valor.sum() == paises.sum() == EMPRESAS:
    raise SystemExit("Os países não somam os 3.832 processos de empresas.")
if not df[df.grupo.eq(FASE)].valor.sum() == fases.sum() == UNIVERSO:
    raise SystemExit("As fases não somam os 4.382 processos.")
barras = df[df.grupo.eq(BARRA)].valor
if barras.iloc[1:].sum() != 407 or barras.iloc[0] != 382: raise SystemExit("As barras de território não somam 407.")
df["base"] = df.base.astype("Int64")
df.drop(columns="publicado").to_csv(f"{R}/c7_07_totais_painel.csv", index=False, encoding="utf-8")
print(df[["n", "grupo", "item", "valor", "base"]].to_string(index=False))
