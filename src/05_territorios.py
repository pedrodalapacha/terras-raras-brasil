"""Fase 5 (capítulo 5): processos de terras raras x territórios protegidos e biomas.

Regras em docs/regras.md §8. Em resumo:
- universo: 4.382 processos ativos; os sem polígono contam como "sem geometria";
- distâncias em EPSG:5880; áreas na projeção Albers equivalente (parâmetros do IBGE);
- "sobrepõe" = o processo entra mais de 50 m no território (testa a interseção com o
  território encolhido 50 m); quem só encosta vai para "até 5 km";
- cada processo conta uma vez por categoria, na faixa mais próxima.
Sobreposição não prova ilegalidade nem dano.

Uso: python src/05_territorios.py
"""
import geopandas as gpd
import numpy as np
import pandas as pd
import shapely
from pyproj import Geod, Transformer

from config import CRS_METRICO, FASES_JUNTAS, PROCESSED, RAIZ

SAIDA = RAIZ / "sql" / "resultados"
# Albers equivalente com os parâmetros do IBGE (SIRGAS 2000): preserva área
CRS_AREA = ("+proj=aea +lat_0=-12 +lon_0=-54 +lat_1=-2 +lat_2=-22 "
            "+x_0=5000000 +y_0=10000000 +ellps=GRS80 +units=m +no_defs")
TOLERANCIAS = (0, 50, 100)   # metros para dentro do território
TOL = 50                     # a regra adotada
FAIXAS = ["sobrepõe", "até 5 km", "de 5 a 10 km", "mais de 10 km"]
MARGEM = 12_000              # recorte do território em volta do processo (> 10 km)

GRUPO_TI = {"Em Estudo": "TI em identificação", "Delimitada": "TI em identificação",
            "Declarada": "TI declarada", "Homologada": "TI homologada ou regularizada",
            "Regularizada": "TI homologada ou regularizada",
            "Encaminhada RI": "TI reserva em aquisição"}
GRUPO_QLB = {"TITULADO": "Quilombo titulado", "TITULO PARCIAL": "Quilombo titulado", "CCDRU": "Quilombo titulado",
             "RTID": "Quilombo em regularização", "PORTARIA": "Quilombo em regularização",
             "DECRETO": "Quilombo em regularização"}
RPPN = "Reserva Particular do Patrimônio Natural"


# ---------------------------------------------------------------- Geometria
def so_poligonos(g):
    """Corrige a geometria e fica só com a parte em polígono."""
    g = shapely.make_valid(g)
    if g.geom_type in ("Polygon", "MultiPolygon"):
        return g
    partes = [p for p in shapely.get_parts(g) if p.geom_type in ("Polygon", "MultiPolygon")]
    return shapely.union_all(partes) if partes else shapely.Polygon()


def validar(geoms):
    """Aplica so_poligonos apenas no que está inválido."""
    geoms = np.array(geoms, dtype=object)
    for i in np.flatnonzero(~shapely.is_valid(geoms)):
        geoms[i] = so_poligonos(geoms[i])
    return geoms


def recortar(terr, proc, margem=MARGEM):
    """Pedaço do território em volta do processo. O corte fica a mais de 10 km, então não
    muda a distância (até 10 km) nem a faixa de 50/100 m dentro do processo."""
    x0, y0, x1, y1 = proc.bounds
    return so_poligonos(shapely.clip_by_rect(terr, x0 - margem, y0 - margem, x1 + margem, y1 + margem))


def subdividir(g, max_vertices=1_000):
    """Corta um polígono muito detalhado em retângulos menores (a soma das áreas não muda)."""
    if g.is_empty:
        return []
    if shapely.get_num_coordinates(g) <= max_vertices:
        return [g]
    x0, y0, x1, y1 = g.bounds
    if x1 - x0 > y1 - y0:
        m = (x0 + x1) / 2
        metades = [(x0, y0, m, y1), (m, y0, x1, y1)]
    else:
        m = (y0 + y1) / 2
        metades = [(x0, y0, x1, m), (x0, m, x1, y1)]
    return [p for c in metades for p in subdividir(so_poligonos(shapely.clip_by_rect(g, *c)), max_vertices)]


def pares(proc, terr):
    """Para cada par processo-território a até 10 km: distância e se sobrepõe em cada tolerância.
    proc e terr são arrays de geometrias em metros (EPSG:5880)."""
    # primeiro a caixa do processo aumentada em 10 km (rápido); depois a distância exata no recorte
    caixas = shapely.box(*(shapely.bounds(proc) + np.array([-1, -1, 1, 1]) * 10_000).T)
    i, j = shapely.STRtree(terr).query(caixas)
    linhas = []
    for a, b in zip(i, j):
        p, t = proc[a], recortar(terr[b], proc[a])
        if t.is_empty or (d := shapely.distance(p, t)) > 10_000:
            continue
        s = {f"s{m}": False for m in TOLERANCIAS}
        some = False
        if d == 0:
            s["s0"] = shapely.intersection(p, t).area > 0
            for m in TOLERANCIAS[1:]:
                dentro = t.buffer(-m)
                s[f"s{m}"] = not dentro.is_empty and shapely.intersection(p, dentro).area > 0
            # território mais estreito que 100 m: some ao ser encolhido e nunca contaria
            some = s["s0"] and t.buffer(-TOL).is_empty and terr[b].buffer(-TOL).is_empty
        linhas.append((a, b, d, s["s0"], s["s50"], s["s100"], some))
    return pd.DataFrame(linhas, columns=["ip", "it", "dist_m", "s0", "s50", "s100", "terr_estreito"])


def faixa(dist, sobrepoe):
    """Faixa de um processo, dada a menor distância e se sobrepõe algum território."""
    if sobrepoe:
        return FAIXAS[0]
    if dist <= 5_000:
        return FAIXAS[1]
    return FAIXAS[2] if dist <= 10_000 else FAIXAS[3]


def testar():
    """Formas de resultado conhecido: cada uma tem de cair na faixa esperada."""
    terr = np.array([shapely.box(0, 0, 20_000, 20_000)])
    casos = {
        "dentro do território": (shapely.box(5_000, 5_000, 6_000, 6_000), "sobrepõe"),
        "encostado na borda": (shapely.box(20_000, 5_000, 21_000, 6_000), "até 5 km"),
        "entra 30 m": (shapely.box(19_970, 5_000, 21_000, 6_000), "até 5 km"),
        "entra 70 m": (shapely.box(19_930, 5_000, 21_000, 6_000), "sobrepõe"),
        "a 4,9 km": (shapely.box(24_900, 5_000, 26_000, 6_000), "até 5 km"),
        "a 5,1 km": (shapely.box(25_100, 5_000, 26_000, 6_000), "de 5 a 10 km"),
        "a 10,1 km": (shapely.box(30_100, 5_000, 31_000, 6_000), "mais de 10 km"),
        "contém o território": (shapely.box(-5_000, -5_000, 25_000, 25_000), "sobrepõe"),
    }
    for nome, (forma, esperado) in casos.items():
        r = pares(np.array([forma]), terr)
        obtido = faixa(r.dist_m.min() if len(r) else np.inf, bool(r.s50.any()))
        assert obtido == esperado, f"teste '{nome}': esperado {esperado}, obtido {obtido}"
    print(f"Testes com formas conhecidas: {len(casos)} de {len(casos)} certos")


# ---------------------------------------------------------------- Leitura
def ler_processos():
    """Um registro por processo do universo, com os polígonos juntos (dissolvidos)."""
    u = pd.read_parquet(PROCESSED / "processos_tr.parquet",
                        columns=["DSProcesso", "DSFaseProcesso", "tipo_pessoa", "cnpj_raiz", "ufs", "tem_poligono"])
    s = gpd.read_parquet(PROCESSED / "sigmine_tr.parquet", columns=["DSProcesso", "AREA_HA", "SUBS", "no_universo", "geometry"])
    s = s[s.no_universo].reset_index(drop=True)
    ruins = ~s.geometry.is_valid
    antes = s[ruins].to_crs(CRS_AREA).area.to_numpy()
    s["geometry"] = validar(s.geometry.values)
    depois = s[ruins].to_crs(CRS_AREA).area.to_numpy()
    print(f"SIGMINE: {int(ruins.sum())} geometrias corrigidas; maior mudança de área: {np.abs(depois - antes).max() / 1e4:.6f} ha")
    # polígonos idênticos ou sobrepostos do mesmo processo não somam área duas vezes
    from config import PADRAO_TR
    s["tr_principal"] = s.SUBS.str.contains(PADRAO_TR, na=False)
    g = s.dissolve("DSProcesso", aggfunc={"AREA_HA": "sum", "tr_principal": "max"}).reset_index()
    g["n_poligonos"] = g.DSProcesso.map(s.groupby("DSProcesso").size())
    g["geometry"] = validar(g.geometry.values)
    return u, s, g


def acentos(f):
    if isinstance(f, str) and "Ã" in f:
        try:
            return f.encode("latin1").decode("utf-8")
        except UnicodeError:
            return f
    return f


def ler_territorios():
    """Junta as três bases numa tabela só: tipo, grupo, código, nome e geometria."""
    ti = gpd.read_parquet(PROCESSED / "ti.parquet")
    uc = gpd.read_parquet(PROCESSED / "uc.parquet")
    q = gpd.read_parquet(PROCESSED / "quilombos.parquet")
    uc["grupo_t"] = uc.grupo_analise.map({"Proteção Integral": "UC proteção integral", "APA": "UC APA",
                                        "Uso Sustentável": "UC uso sustentável (sem APA e RPPN)"})
    uc.loc[uc.categoria == RPPN, "grupo_t"] = "UC RPPN"
    # acentos gravados errado na base do Incra ("FAMÃLIA")
    for c in ("fase", "nm_comunid"):
        q[c] = q[c].map(acentos)
    partes = [
        pd.DataFrame({"tipo": "TI", "grupo": ti.fase_ti.map(GRUPO_TI), "fase": ti.fase_ti,
                      "codigo": ti.terrai_codigo.astype(str), "nome": ti.terrai_nome, "geometry": ti.geometry}),
        pd.DataFrame({"tipo": "UC", "grupo": uc.grupo_t, "fase": uc.categoria,
                      "codigo": uc.cd_cnuc.astype(str), "nome": uc.nome_uc, "geometry": uc.geometry}),
        pd.DataFrame({"tipo": "Quilombo", "grupo": q.fase.map(GRUPO_QLB).fillna("Quilombo outros ou sem fase"),
                      "fase": q.fase, "codigo": q.cd_quilomb.astype(str), "nome": q.nm_comunid, "geometry": q.geometry}),
    ]
    t = gpd.GeoDataFrame(pd.concat(partes, ignore_index=True), geometry="geometry", crs=ti.crs)
    assert t.grupo.notna().all(), "território sem grupo"
    sem = t.geometry.isna()
    print("Territórios:", t.groupby("grupo").size().to_dict(), "| sem geometria:", t[sem].nome.tolist())
    t = t[~sem].reset_index(drop=True)
    t["geometry"] = validar(t.geometry.values)
    return t


# ---------------------------------------------------------------- Cálculos
def conferir_area(s, g):
    """Compara a área em Albers com o AREA_HA do SIGMINE, polígono a polígono."""
    c = pd.DataFrame({"DSProcesso": s.DSProcesso, "area_ha_sigmine": s.AREA_HA,
                      "area_ha_albers": s.to_crs(CRS_AREA).area / 1e4, "area_ha_5880": s.to_crs(CRS_METRICO).area / 1e4})
    c["dif_ha"] = c.area_ha_albers - c.area_ha_sigmine
    c["dif_pct"] = 100 * c.dif_ha / c.area_ha_sigmine
    c["dif_pct_5880"] = 100 * (c.area_ha_5880 / c.area_ha_sigmine - 1)
    ordem = c.dif_pct.abs().sort_values(ascending=False).index
    print("\nÁrea Albers x AREA_HA (polígonos):", len(c))
    print(" maior diferença em %:", c.loc[ordem[:1]].round(4).to_dict("records"))
    grandes = c[c.area_ha_sigmine >= 1]  # abaixo de 1 ha, o arredondamento do AREA_HA (0,01 ha) domina
    print(f" maior em % entre os {len(grandes)} com 1 ha ou mais:", grandes.loc[grandes.dif_pct.abs().idxmax()].to_dict(),
          "| na 5880 (%):", round(grandes.dif_pct_5880.abs().max(), 2))
    print(" maior diferença em ha:", c.loc[c.dif_ha.abs().idxmax()].to_dict())
    print(" |dif| > 0,1%:", int((c.dif_pct.abs() > .1).sum()), "| > 1%:", int((c.dif_pct.abs() > 1).sum()),
          "| mediana %:", round(c.dif_pct.abs().median(), 5), "| com menos de 1 ha:", int((c.area_ha_sigmine < 1).sum()))
    print(" total ha Albers:", round(c.area_ha_albers.sum()), "SIGMINE:", round(c.area_ha_sigmine.sum()))
    # processo de pessoa física: nem o número nem as áreas são publicados; a linha fica, no fim da tabela
    u = pd.read_parquet(PROCESSED / "processos_tr.parquet", columns=["DSProcesso", "tipo_pessoa"])
    pf = c.DSProcesso.isin(u[u.tipo_pessoa == "F"].DSProcesso)
    c["DSProcesso"] = c.DSProcesso.mask(pf, "processo de pessoa física, número omitido")
    c.loc[pf, c.columns.drop("DSProcesso")] = np.nan
    c = c.loc[ordem].head(20)
    c = pd.concat([c[~pf[c.index]], c[pf[c.index]]])
    c.round(4).to_csv(SAIDA / "c5_conferencia_area.csv", index=False, encoding="utf-8")


def omitir_nomes(top, so, u):
    """Tira nome e código do território em que menos de 5 processos coincidem e ao menos um é de pessoa física."""
    chave = ["tipo", "grupo", "fase", "codigo", "nome"]
    pf = so.DSProcesso.isin(u[u.tipo_pessoa == "F"].DSProcesso)
    com_pf = pf.groupby([so[c] for c in chave], dropna=False).any().rename("pf").reset_index()
    top = top.merge(com_pf, on=chave, how="left", validate="one_to_one")
    omite = top.pf & (top.processos < 5)
    top["codigo"] = top.codigo.astype(object).mask(omite, None)
    top["nome"] = top.nome.astype(object).mask(omite, "nome omitido")
    # reordena depois da troca, para a posição da linha não indicar o nome
    return top.drop(columns="pf").sort_values(["processos", "nome", "tipo", "grupo", "fase"],
                                              ascending=[False, True, True, True, True], kind="stable")


def para_publicar(resumo, sens, tf, ts, faixas):
    """Versões publicadas das tabelas, sem deixar aparecer grupos de menos de 5 processos de pessoa física.

    As fases da TI ficam só no total; por fase do processo, só o total de qualquer território, com e sem APA; por
    substância, TI, proteção integral e quilombo aparecem como uma categoria; fases pequenas são somadas.
    Os Parquet em data/processed não mudam.
    """
    junta = "Total TI, UC de proteção integral ou quilombo"
    separadas = ["Total TI", "UC proteção integral", "Total Quilombo"]
    resumo = resumo[~resumo.recorte.str.startswith("TI ")].copy()
    sens = sens[~sens.recorte.str.startswith("TI ")]
    area, metade = "ha sobrepostos", "processos com mais de metade da área dentro"
    resumo[[area, metade]] = resumo[[area, metade]].astype("Int64")
    # o recorte que soma TI, proteção integral e quilombo também fica sem área: senão a da TI sairia por subtração
    omite = resumo["sobrepõe"].between(1, 4) | (resumo.recorte == junta)
    resumo.loc[omite, [area, metade]] = pd.NA
    resumo.loc[resumo[metade].between(1, 4).fillna(False), metade] = pd.NA

    grupos = {f: g for g, fs in FASES_JUNTAS.items() for f in fs}
    tf = tf[["DSFaseProcesso", "universo", "com polígono", "Total qualquer território, sem APA", "Total qualquer território"]].copy()
    tf["DSFaseProcesso"] = tf.DSFaseProcesso.replace(grupos)
    tf = tf.groupby("DSFaseProcesso").sum().sort_values("universo", ascending=False, kind="stable").reset_index()
    ts = ts.drop(columns=separadas)
    ts.insert(1, junta, faixas[junta].eq("sobrepõe")
              .groupby(faixas.tr_principal.map({True: "principal", False: "secundária"})).sum())
    return resumo, sens, tf, ts


def combinacoes(faixas):
    """Quantos processos coincidem com um ou com mais tipos de território, e com o que a APA se combina.

    Uso sustentável e RPPN saem juntos na combinação com APA, porque separados têm menos de 5 processos (regras.md §3).
    """
    tipos = {"APA": "UC APA", "PI": "UC proteção integral", "Q": "Total Quilombo", "TI": "Total TI",
             "US": "UC uso sustentável (sem APA e RPPN)", "RPPN": "UC RPPN"}
    b = pd.DataFrame({k: faixas[c].eq("sobrepõe") for k, c in tipos.items()})
    n, com_apa = b.sum(axis=1), b.APA & (b.sum(axis=1) > 1)
    assert n.max() <= 2, "há processo em três tipos ou mais: rever as linhas de combinação"
    linhas = [
        ("total", "Coincide com algum território", n > 0),
        ("APA", "Toca APA", b.APA),
        ("APA", "Toca só APA", b.APA & (n == 1)),
        ("APA", "Toca APA e outro tipo", com_apa),
        ("APA e qual outro tipo", "UC de proteção integral", com_apa & b.PI),
        ("APA e qual outro tipo", "Quilombo", com_apa & b.Q),
        ("APA e qual outro tipo", "UC de uso sustentável ou RPPN", com_apa & (b.US | b.RPPN)),
        ("APA e qual outro tipo", "Terra indígena", com_apa & b.TI),
        ("total", "Terra indígena ou UC de proteção integral", b.TI | b.PI),
        ("sem APA", "Coincide com algum território, sem contar APA", b.drop(columns="APA").any(axis=1)),
        ("quantos tipos", "Um só tipo", n == 1),
        ("quantos tipos", "Dois tipos", n == 2),
    ]
    t = pd.DataFrame([(g, r, int(m.sum())) for g, r, m in linhas], columns=["grupo", "recorte", "processos"])
    # cada processo em dois tipos conta duas vezes: é a única razão para a soma dos tipos passar do total
    assert int(b.sum().sum()) == int((n > 0).sum() + (n == 2).sum())
    t.loc[len(t)] = ("quantos tipos", "Soma dos seis tipos (quem toca dois tipos conta duas vezes)", int(b.sum().sum()))
    return t


def biomas(g_alb):
    """Bioma de maior área por processo; divide a área de quem cruza mais de um."""
    b = gpd.read_parquet(PROCESSED / "biomas.parquet").to_crs(CRS_AREA)
    bg = validar(b.geometry.values)
    # o contorno dos biomas é muito detalhado: corta em pedaços antes de cruzar
    pedacos = [(nome, p) for nome, g in zip(b.NM_BIOMA, bg) for p in subdividir(g)]
    nomes, formas = np.array([n for n, _ in pedacos]), np.array([p for _, p in pedacos], dtype=object)
    perda = 100 * (shapely.area(formas).sum() / shapely.area(bg).sum() - 1)
    assert abs(perda) < 1e-6, f"a divisão dos biomas mudou a área em {perda}%"
    i, j = shapely.STRtree(formas).query(g_alb)
    d = pd.DataFrame({"ip": i, "bioma": nomes[j], "ha": shapely.area(shapely.intersection(g_alb[i], formas[j])) / 1e4})
    d = d.groupby(["ip", "bioma"], as_index=False).ha.sum()
    return d[d.ha > 0]


def main():
    testar()
    u, s, g = ler_processos()
    conferir_area(s, g)
    t = ler_territorios()

    P = validar(g.to_crs(CRS_METRICO).geometry.values)
    T = validar(t.to_crs(CRS_METRICO).geometry.values)
    r = pares(P, T)
    r["DSProcesso"] = g.DSProcesso.to_numpy()[r.ip]
    for c in ("tipo", "grupo", "fase", "codigo", "nome"):
        r[c] = t[c].to_numpy()[r.it]
    print("\nPares a até 10 km:", len(r), "| território mais estreito que 100 m com sobreposição:", int(r.terr_estreito.sum()))

    # Distância na 5880 x distância geodésica (no elipsoide) entre os mesmos pontos mais próximos
    volta = Transformer.from_crs(CRS_METRICO, "EPSG:4674", always_xy=True)
    geod = Geod(ellps="GRS80")
    f = r.dist_m > 0
    linhas = [shapely.shortest_line(P[a], recortar(T[b], P[a])) for a, b in zip(r.ip[f], r.it[f])]
    xy = np.array([np.array(l.coords).ravel() for l in linhas])
    lo1, la1 = volta.transform(xy[:, 0], xy[:, 1])
    lo2, la2 = volta.transform(xy[:, 2], xy[:, 3])
    r.loc[f, "dist_geodesica_m"] = geod.inv(lo1, la1, lo2, la2)[2]
    r["dist_geodesica_m"] = r.dist_geodesica_m.fillna(0)
    dif = 100 * (r.dist_m[f] / r.dist_geodesica_m[f] - 1)
    print(f"Distância 5880 x geodésica: de {dif.min():.2f}% a {dif.max():.2f}%")

    # ---- Faixa por processo em cada grupo, tipo e total
    recortes = {grupo: r.grupo == grupo for grupo in t.grupo.unique()}
    recortes |= {f"Total {tipo}": r.tipo == tipo for tipo in ("TI", "UC", "Quilombo")}
    recortes["Total TI, UC de proteção integral ou quilombo"] = r.tipo.isin(["TI", "Quilombo"]) | (r.grupo == "UC proteção integral")
    recortes["Total qualquer território, sem APA"] = r.grupo != "UC APA"
    recortes["Total qualquer território"] = pd.Series(True, index=r.index)

    n_geo, n_uni = len(g), len(u)
    faixas, resumo, sens = pd.DataFrame({"DSProcesso": g.DSProcesso}), [], []
    muda_geod = {}
    for nome, filtro in recortes.items():
        x = r[filtro].groupby("DSProcesso").agg(d=("dist_m", "min"), dg=("dist_geodesica_m", "min"),
                                              s0=("s0", "max"), s50=("s50", "max"), s100=("s100", "max"))
        x = x.reindex(g.DSProcesso)
        d, dg = x.d.fillna(np.inf), x.dg.fillna(np.inf)
        for m in TOLERANCIAS:
            so = x[f"s{m}"].eq(True)
            cl = pd.Series([faixa(a, b) for a, b in zip(d, so)], index=x.index)
            c = cl.value_counts().reindex(FAIXAS, fill_value=0)
            sens.append({"recorte": nome, "tolerancia_m": m, **c.to_dict()})
            if m == TOL:
                faixas[nome] = cl.to_numpy()
                resumo.append({"recorte": nome, **c.to_dict(), "sem geometria": n_uni - n_geo, "universo": n_uni,
                               "acumulado até 5 km": c.iloc[:2].sum(), "acumulado até 10 km": c.iloc[:3].sum(),
                               "pct sobrepõe (do universo)": round(100 * c.iloc[0] / n_uni, 1)})
                muda_geod[nome] = int((cl != pd.Series([faixa(a, b) for a, b in zip(dg, so)], index=x.index)).sum())
    resumo, sens = pd.DataFrame(resumo), pd.DataFrame(sens)
    assert (resumo[FAIXAS].sum(axis=1) + resumo["sem geometria"] == n_uni).all(), "faixas não somam o universo"
    print("Processos que mudariam de faixa com a distância geodésica:", muda_geod)

    # ---- Área sobreposta: união dos territórios do recorte dentro de cada processo que sobrepõe
    PA = validar(g.to_crs(CRS_AREA).geometry.values)
    TA = validar(t.to_crs(CRS_AREA).geometry.values)
    area_proc = shapely.area(PA) / 1e4
    so = r[r.s50].copy()
    so["pedaco"] = [shapely.intersection(PA[a], recortar(TA[b], PA[a], 1_000)) for a, b in zip(so.ip, so.it)]
    areas = {}
    for nome, filtro in recortes.items():
        x = so[filtro.reindex(so.index)]
        uniao = x.groupby("ip").pedaco.apply(lambda v: shapely.union_all(list(v)))
        por_proc = uniao.map(lambda q: q.area / 1e4)
        # a união geral evita contar duas vezes a área em que dois processos se sobrepõem entre si
        areas[nome] = (por_proc.sum(), shapely.union_all(list(uniao)).area / 1e4 if len(uniao) else 0,
                       int((por_proc / area_proc[por_proc.index] > .5).sum()) if len(uniao) else 0)
        faixas.loc[por_proc.index, f"ha|{nome}"] = por_proc.to_numpy()
    resumo["ha sobrepostos"] = [round(areas[n][1]) for n in resumo.recorte]
    resumo["processos com mais de metade da área dentro"] = [areas[n][2] for n in resumo.recorte]
    print("Soma simples x união (ha):", {n: (round(a[0]), round(a[1])) for n, a in areas.items() if n.startswith("Total")})

    # ---- Biomas
    b = biomas(PA)
    principal = b.sort_values("ha", ascending=False).drop_duplicates("ip").set_index("ip").bioma
    faixas["bioma"] = principal.reindex(range(n_geo)).fillna("fora dos biomas terrestres").to_numpy()
    cruza = b[b.ha > 0].groupby("ip").size()
    faixas["n_biomas"] = cruza.reindex(range(n_geo)).fillna(0).astype(int).to_numpy()
    tb = faixas.groupby("bioma").agg(processos=("DSProcesso", "size"), cruzam_mais_de_um=("n_biomas", lambda v: int((v > 1).sum())))
    tb["ha_divisao_real"] = b.groupby("bioma").ha.sum().round()
    tb["pct_processos"] = (100 * tb.processos / n_geo).round(1)
    tb = tb.sort_values("processos", ascending=False).reset_index()
    fora = area_proc.sum() - b.ha.sum()
    print("\nBiomas:\n", tb.to_string(index=False), f"\n área fora dos biomas: {fora:.0f} ha")

    # ---- Por fase do processo e por substância principal
    faixas = faixas.merge(u[["DSProcesso", "DSFaseProcesso", "tipo_pessoa", "ufs"]], on="DSProcesso", how="left")
    faixas["tr_principal"], faixas["n_poligonos"], faixas["area_ha"] = g.tr_principal, g.n_poligonos, area_proc
    cat = ["Total TI", "UC proteção integral", "UC uso sustentável (sem APA e RPPN)", "UC RPPN", "UC APA", "Total Quilombo",
           "Total qualquer território, sem APA", "Total qualquer território"]
    tf = faixas[cat].eq("sobrepõe").groupby(faixas.DSFaseProcesso).sum()
    tf.insert(0, "com polígono", faixas.groupby("DSFaseProcesso").size())
    tf.insert(0, "universo", u.groupby("DSFaseProcesso").size())
    tf = tf.sort_values("universo", ascending=False).reset_index()
    ts = faixas[cat].eq("sobrepõe").groupby(faixas.tr_principal.map({True: "principal", False: "secundária"})).sum()
    ts.insert(0, "com polígono", faixas.tr_principal.map({True: "principal", False: "secundária"}).value_counts())

    # ---- Territórios mais sobrepostos e UCs só com ponto
    top = (r[r.s50].groupby(["tipo", "grupo", "fase", "codigo", "nome"], dropna=False).DSProcesso.nunique()
           .rename("processos").reset_index().sort_values(["processos", "nome"], ascending=[False, True]))
    top = omitir_nomes(top, r[r.s50], u)
    pt = gpd.read_parquet(PROCESSED / "uc_pontos.parquet").to_crs(CRS_METRICO)
    ip, _ = shapely.STRtree(pt.geometry.values).query(P, predicate="dwithin", distance=10_000)
    print("\nProcessos a até 10 km de uma UC só com ponto:", len(set(ip)))
    sem_geo = u[~u.DSProcesso.isin(g.DSProcesso)]
    print("Sem polígono:", sem_geo[["DSProcesso", "DSFaseProcesso"]].to_dict("records"))

    # ---- Saídas
    r.drop(columns=["ip", "it"]).to_parquet(PROCESSED / "cap5_pares.parquet", index=False)
    faixas.to_parquet(PROCESSED / "cap5_processos.parquet", index=False)
    g[["DSProcesso", "geometry"]].to_parquet(PROCESSED / "cap5_geometrias.parquet", index=False)
    resumo, sens, tf, ts = para_publicar(resumo, sens, tf, ts, faixas)
    for nome, df in {"c5_faixas": resumo, "c5_sensibilidade": sens, "c5_biomas": tb, "c5_fase": tf,
                     "c5_substancia": ts.reset_index(names="terra_rara"), "c5_territorios": top,
                     "c5_combinacoes": combinacoes(faixas)}.items():
        df.to_csv(SAIDA / f"{nome}.csv", index=False, encoding="utf-8")
    pd.set_option("display.width", 250, "display.max_columns", 30)
    for df in (resumo, sens, tf, ts, top.head(15)):
        print("\n", df.to_string(index=False))


if __name__ == "__main__":
    main()
