"""Fase 7 (extensão): dados e mapas da página "Onde" do painel.

Gera:
- sql/resultados/c7_04_processos_uf.csv e c7_05_processos_municipio.csv
- powerbi/mapas/uf_2025.json e municipios_2025.json (TopoJSON para o Mapa de formas do Power BI)

Base: os 3.767 processos de empresas publicados um a um na planilha pública. Os 615 protegidos entram somados,
numa linha sem lugar. Duas medidas, porque respondem a perguntas diferentes:
- processos: quantos processos tocam o lugar (regra de processos_tr_municipio; um processo conta em cada lugar; não somar)
- *_alocados: cada processo num município só, o que tem a maior parte do polígono entre os que o SCM lista (soma o total)

Rodar da raiz, depois de src/06_excel.py: python src/07_onde.py
"""
import json
import os

import geopandas as gpd
import pandas as pd
import shapely

from config import CRS_METRICO

MALHA = "data/raw/ibge_malha"
BASE = "data/release/terras_raras_conferencia_publica.xlsx"
SAIDA, MAPAS = "sql/resultados", "powerbi/mapas"
MINIMO = 5
# mesmos estados somados em c2_04_uf.csv, para que nenhum número saia por subtração entre as duas tabelas
UFS_JUNTAS = ["MA", "PA", "SE"]
COLS = ["processos", "concessoes_lavra", "requerimentos_lavra"]
ALOC = ["processos_alocados", "concessoes_alocadas", "requerimentos_alocados", "area_requerida_ha"]


def alocar(pm, geo, mun):
    """Em que município fica a maior parte do polígono de cada processo, entre os municípios que o SCM lista?"""
    x = pm[["DSProcesso", "IDMunicipio"]].merge(geo, on="DSProcesso", how="left")
    com = x.geometry.notna().to_numpy()
    g = shapely.make_valid(gpd.GeoSeries(x.geometry[com], crs=geo.crs).to_crs(CRS_METRICO).to_numpy())
    m = mun.loc[x.IDMunicipio[com]].geometry.to_numpy()
    x["area_no_mun"], x["dist"] = 0.0, float("nan")
    x.loc[com, "area_no_mun"] = shapely.area(shapely.intersection(g, m))
    x.loc[com, "dist"] = shapely.distance(g, m)
    # maior área; se o polígono não toca nenhum município listado, o mais próximo; sem polígono, o menor código
    x = x.sort_values(["DSProcesso", "area_no_mun", "dist", "IDMunicipio"], ascending=[True, False, True, True])
    r = x.drop_duplicates("DSProcesso").set_index("DSProcesso")
    n = x.groupby("DSProcesso").size()
    r["criterio"] = "maior área"
    r.loc[r.area_no_mun == 0, "criterio"] = "município listado mais próximo"
    r.loc[r.dist.isna(), "criterio"] = "sem polígono, menor código"
    r.loc[n[n == 1].index, "criterio"] = "um só município no SCM"
    return r[["IDMunicipio", "criterio"]]


def contar(pm, p, chave):
    """Quantos processos tocam cada lugar, e quantos foram alocados a ele?"""
    toca = pm.drop_duplicates(["DSProcesso", chave]).merge(p[["DSProcesso", "DSFaseProcesso"]], on="DSProcesso")
    a = toca.groupby(chave).DSFaseProcesso.agg(
        processos="size", concessoes_lavra=lambda s: (s == "Concessão de Lavra").sum(),
        requerimentos_lavra=lambda s: (s == "Requerimento de Lavra").sum())
    b = p.groupby("aloc_" + chave).agg(
        processos_alocados=("DSProcesso", "size"), concessoes_alocadas=("DSFaseProcesso", lambda s: (s == "Concessão de Lavra").sum()),
        requerimentos_alocados=("DSFaseProcesso", lambda s: (s == "Requerimento de Lavra").sum()), area_requerida_ha=("QTAreaHA", "sum"))
    return a.join(b, how="outer").fillna(0)


def grupo(pm, p, chave, lugares):
    """Uma linha que junta vários lugares, contando cada processo uma vez."""
    f = p[p.DSProcesso.isin(pm[pm[chave].isin(lugares)].DSProcesso)].DSFaseProcesso
    return [len(f), (f == "Concessão de Lavra").sum(), (f == "Requerimento de Lavra").sum()]


def topojson(gdf, nome, props, arquivo):
    """Grava TopoJSON com arcos compartilhados, coordenadas inteiras e o código IBGE como texto em `id` e nas propriedades.

    A malha já chega simplificada como cobertura, então a divisa de dois vizinhos tem os mesmos pontos dos dois lados.
    """
    x0, y0, x1, y1 = gdf.total_bounds
    passo = max(x1 - x0, y1 - y0) / 99_999
    def anel(r):
        pts = []
        for x, y in shapely.get_coordinates(r):
            q = (round((x - x0) / passo), round((y - y0) / passo))
            if not pts or pts[-1] != q:
                pts.append(q)
        return pts[:-1]  # sem repetir o ponto de fechamento
    formas = []
    for g in gdf.geometry:
        # anel externo em sentido horário, como o Mapa de formas espera
        partes = shapely.get_parts(shapely.orient_polygons(g, exterior_cw=True))
        polis = []
        for parte in partes:
            aneis = [anel(parte.exterior)] + [anel(i) for i in parte.interiors]
            if len(aneis[0]) >= 3:
                polis.append([a for a in aneis if len(a) >= 3])
        assert polis, "lugar sumiu na simplificação"
        formas.append(polis)
    viz = {}
    for polis in formas:
        for a in (a for pol in polis for a in pol):
            for i, pt in enumerate(a):
                viz.setdefault(pt, set()).update((a[i - 1], a[(i + 1) % len(a)]))
    no = {pt for pt, v in viz.items() if len(v) != 2}  # pontos onde três ou mais trechos se encontram
    arcos, indice = [], {}
    def arco(pts):
        pts = tuple(pts)
        if pts in indice:
            return indice[pts]
        if pts[::-1] in indice:
            return ~indice[pts[::-1]]
        indice[pts] = len(arcos)
        arcos.append(pts)
        return indice[pts]
    def ligar(a):
        corte = [i for i, pt in enumerate(a) if pt in no] or [a.index(min(a))]
        a = a[corte[0]:] + a[:corte[0]]
        corte = [i - corte[0] for i in corte] + [len(a)]
        a = a + a[:1]
        return [arco(a[i:j + 1]) for i, j in zip(corte, corte[1:])]
    geoms = []
    for prop, polis in zip(props, formas):
        geoms.append({"type": "MultiPolygon", "id": prop["codigo_ibge"], "properties": prop,
                      "arcs": [[ligar(a) for a in pol] for pol in polis]})
    delta = [[list(a[0])] + [[a[i][0] - a[i - 1][0], a[i][1] - a[i - 1][1]] for i in range(1, len(a))] for a in arcos]
    topo = {"type": "Topology", "bbox": [round(v, 5) for v in (x0, y0, x1, y1)],
            "transform": {"scale": [passo, passo], "translate": [x0, y0]},
            "objects": {nome: {"type": "GeometryCollection", "geometries": geoms}}, "arcs": delta}
    with open(arquivo, "w", encoding="utf-8", newline="\n") as f:
        json.dump(topo, f, ensure_ascii=False, separators=(",", ":"))
    conferir_topojson(arquivo, nome, gdf, props)


def conferir_topojson(arquivo, nome, gdf, props):
    """Lê o arquivo de volta, remonta os polígonos e compara chaves e áreas com a malha simplificada."""
    t = json.load(open(arquivo, encoding="utf-8"))
    (sx, sy), (tx, ty) = t["transform"]["scale"], t["transform"]["translate"]
    arcos = []
    for a in t["arcs"]:
        x = y = 0
        pts = []
        for dx, dy in a:
            x, y = x + dx, y + dy
            pts.append((x * sx + tx, y * sy + ty))
        arcos.append(pts)
    def anel(ids):
        pts = []
        for i in ids:
            seg = arcos[i] if i >= 0 else arcos[~i][::-1]
            assert not pts or pts[-1] == seg[0]
            pts += seg[1 if pts else 0:]
        assert pts[0] == pts[-1]
        return pts
    gs = t["objects"][nome]["geometries"]
    assert [g["id"] for g in gs] == [p["codigo_ibge"] for p in props] and all(isinstance(g["id"], str) for g in gs)
    areas, externos_horarios = [], True
    for g in gs:
        polis = [shapely.Polygon(anel(p[0]), [anel(b) for b in p[1:]]) for p in g["arcs"]]
        externos_horarios &= all(not p.exterior.is_ccw for p in polis)
        areas.append(sum(p.area for p in polis))
    erro = (abs(pd.Series(areas) / shapely.area(gdf.geometry.to_numpy()) - 1)).max()
    assert externos_horarios and erro < 0.02, (externos_horarios, erro)
    print(f"{arquivo}: {len(gs)} lugares, {len(t['arcs'])} arcos, {os.path.getsize(arquivo) / 1e6:.2f} MB, "
          f"maior diferença de área na quantização {100 * erro:.2f}%")


def simplificar(gdf, tolerancia):
    """Simplifica sem abrir buracos entre vizinhos e tira as ilhas oceânicas, que encolheriam o mapa."""
    g = gdf.copy()
    partes = g.explode(index_parts=False)
    partes = partes[partes.geometry.bounds.minx < -34.5]  # o extremo leste do continente fica em -34,8
    g = partes.dissolve(by=gdf.columns[0], as_index=False, sort=True) if len(partes) != len(g) else partes
    g["geometry"] = shapely.coverage_simplify(g.geometry.to_numpy(), tolerancia)
    assert g.geometry.is_valid.all() and not g.geometry.is_empty.any()
    return g


def main():
    p = pd.read_parquet("data/processed/processos_tr.parquet", columns=["DSProcesso", "DSFaseProcesso", "QTAreaHA"])
    pm = pd.read_parquet("data/processed/processos_tr_municipio.parquet").astype({"IDMunicipio": str})
    geo = gpd.read_parquet("data/processed/cap5_geometrias.parquet")[["DSProcesso", "geometry"]]
    assert len(p) == 4382 and set(pm.DSProcesso) == set(p.DSProcesso)
    malha = gpd.read_file(f"{MALHA}/BR_Municipios_2025.zip", columns=["CD_MUN", "NM_MUN", "SIGLA_UF"])
    ufs = gpd.read_file(f"{MALHA}/BR_UF_2025.zip", columns=["CD_UF", "NM_UF", "SIGLA_UF"]).sort_values("CD_UF", ignore_index=True)
    mun = malha[malha.CD_MUN.isin(pm.IDMunicipio)].set_index("CD_MUN")
    assert len(ufs) == 27 and len(mun) == pm.IDMunicipio.nunique() == 1018
    assert (pm.SGUF.to_numpy() == mun.SIGLA_UF.loc[pm.IDMunicipio].to_numpy()).all()  # UF do SCM = UF do IBGE
    metrico = mun.to_crs(CRS_METRICO)
    metrico["geometry"] = shapely.make_valid(metrico.geometry.to_numpy())

    a = alocar(pm, geo, metrico)
    p["aloc_IDMunicipio"] = p.DSProcesso.map(a.IDMunicipio)
    p["aloc_SGUF"] = p.aloc_IDMunicipio.map(mun.SIGLA_UF)
    p["QTAreaHA"] = p.QTAreaHA.astype(float)
    assert p.aloc_SGUF.notna().all()
    print("critério usado, 4.382 processos:", a.criterio.value_counts().to_dict())

    # só os processos publicados um a um entram por lugar
    pub = set(pd.read_excel(BASE, sheet_name="Base", usecols=["Processo"], dtype=str).Processo)
    d, dm = p[p.DSProcesso.isin(pub)], pm[pm.DSProcesso.isin(pub)]
    prot = p[~p.DSProcesso.isin(pub)]
    assert len(d) == 3767 and len(prot) == 615
    print("critério usado, 3.767 publicados:", a.loc[d.DSProcesso].criterio.value_counts().to_dict())
    linha_prot = dict(zip(COLS + ALOC, [len(prot), pd.NA, pd.NA, len(prot), pd.NA, pd.NA, prot.QTAreaHA.sum()]))
    obs_prot = "Pessoas físicas, empresários individuais e empresas com nome de pessoa: só o total, sem o lugar, para proteger dados pessoais"

    # ---------- UF ----------
    u = contar(dm, d, "SGUF")
    m = contar(dm, d, "IDMunicipio")
    por_uf = m.groupby(mun.SIGLA_UF.loc[m.index].to_numpy())[ALOC].sum()
    assert (por_uf.processos_alocados == u.processos_alocados.reindex(por_uf.index)).all()  # municípios somam a UF
    assert u.processos_alocados.sum() == m.processos_alocados.sum() == 3767
    linhas = []
    for r in ufs.itertuples():
        base = dict(codigo_ibge=r.CD_UF, uf=r.SIGLA_UF, nome=r.NM_UF, tipo_linha="UF", observacao="")
        if r.SIGLA_UF in UFS_JUNTAS:
            base["observacao"] = "Somado em 'outros estados (MA, PA, SE)'"
        elif r.SIGLA_UF in u.index:
            base |= u.loc[r.SIGLA_UF].to_dict()
        else:
            base |= dict.fromkeys(COLS + ALOC, 0)
            base["observacao"] = "Nenhum processo publicado em detalhe"
        linhas.append(base)
    linhas.append(dict(codigo_ibge="", uf="", nome="outros estados (MA, PA, SE)", tipo_linha="grupo", observacao="Cada processo contado uma vez",
                       **dict(zip(COLS, grupo(dm, d, "SGUF", UFS_JUNTAS))), **u.reindex(UFS_JUNTAS)[ALOC].sum().to_dict()))
    linhas.append(dict(codigo_ibge="", uf="", nome="processos protegidos, sem lugar publicado", tipo_linha="protegidos", observacao=obs_prot, **linha_prot))
    cu = pd.DataFrame(linhas)

    # ---------- município ----------
    # aparece o município com pelo menos 5 processos; se menos de 5 foram alocados a ele, essa parte vai para "outros"
    vis = m[m.processos >= MINIMO].index
    ufm = mun.SIGLA_UF.reindex(m.index)
    linhas = []
    for c in vis:
        l = dict(codigo_ibge=c, municipio=mun.NM_MUN[c], uf=mun.SIGLA_UF[c], tipo_linha="município", observacao="", **m.loc[c].to_dict())
        if m.processos_alocados[c] < MINIMO:
            l |= dict.fromkeys(ALOC, pd.NA)
            l["observacao"] = "Menos de 5 processos alocados aqui: somados em 'outros municípios'"
        linhas.append(l)
    visiveis = m.index.isin(vis)
    resto_aloc = m[ALOC].where(~visiveis | (m.processos_alocados < MINIMO), 0)
    grupos, pequenas = {}, []
    for sg in sorted(set(ufm)):
        meus = [c for c in m.index[~visiveis] if ufm[c] == sg]
        n_toca, n_aloc = grupo(dm, d, "IDMunicipio", meus)[0], resto_aloc[ufm == sg].processos_alocados.sum()
        # UF que ficaria com menos de 5, e os quatro estados somados, vão para uma linha só
        if sg in UFS_JUNTAS or n_toca < MINIMO or n_aloc < MINIMO:
            pequenas.append(sg)
        else:
            grupos[sg] = [sg]
    if pequenas:
        grupos["várias"] = pequenas
    for sg, lista in grupos.items():
        meus = [c for c in m.index[~visiveis] if ufm[c] in lista]
        linhas.append(dict(codigo_ibge="", municipio=f"outros municípios ({', '.join(lista)})", uf=sg if sg != "várias" else "", tipo_linha="grupo",
                           observacao=f"{len(meus)} municípios com menos de 5 processos cada; em 'processos', cada um contado uma vez",
                           **dict(zip(COLS, grupo(dm, d, "IDMunicipio", meus))), **resto_aloc[ufm.isin(lista)].sum().to_dict()))
    linhas.append(dict(codigo_ibge="", municipio="processos protegidos, sem lugar publicado", uf="", tipo_linha="protegidos", observacao=obs_prot, **linha_prot))
    cm = pd.DataFrame(linhas)

    for df, rotulo, arq in [(cu, ["codigo_ibge", "uf", "nome"], "c7_04_processos_uf"), (cm, ["codigo_ibge", "municipio", "uf"], "c7_05_processos_municipio")]:
        for c in COLS + ALOC[:3]:
            df[c] = df[c].astype("Int64")
        df["area_requerida_ha"] = df.area_requerida_ha.astype("Float64").round(2)
        # conferência: os alocados somam os 4.382 e a área soma a da base inteira; nenhum número publicado entre 1 e 4
        assert df.processos_alocados.sum() == 4382, (arq, df.processos_alocados.sum())
        assert abs(df.area_requerida_ha.sum() - p.QTAreaHA.sum()) < 1, arq
        assert not df.processos.between(1, MINIMO - 1).any() and not df.processos_alocados.between(1, MINIMO - 1).any(), arq
        ordem = df.tipo_linha.map({"UF": 0, "município": 0, "grupo": 1, "protegidos": 2})
        df = df.assign(o=ordem).sort_values(["o", "processos", rotulo[1]], ascending=[True, False, True], na_position="last").drop(columns="o")
        df[rotulo + ["tipo_linha"] + COLS + ALOC + ["observacao"]].to_csv(f"{SAIDA}/{arq}.csv", index=False, encoding="utf-8", lineterminator="\n")
        print(f"\n{arq}: {len(df)} linhas; alocados somam {df.processos_alocados.sum()}; concessões {df.concessoes_alocadas.sum()}, "
              f"requerimentos {df.requerimentos_alocados.sum()}; área {df.area_requerida_ha.sum():,.2f} ha")
        print(df[df.tipo_linha.isin(["UF", "município"])].head(10)[rotulo + COLS + ALOC].to_string(index=False))
        print(df[~df.tipo_linha.isin(["UF", "município"])][rotulo[1:] + COLS + ALOC].to_string(index=False))
    print(f"\nmunicípios: {len(mun)} com processo, {len(m)} com processo publicado, {len(vis)} com 5 ou mais")

    # ---------- mapas ----------
    os.makedirs(MAPAS, exist_ok=True)
    s = simplificar(ufs, 0.03)
    topojson(s, "uf", [dict(codigo_ibge=r.CD_UF, nome=r.NM_UF, uf=r.SIGLA_UF) for r in s.itertuples()], f"{MAPAS}/uf_2025.json")
    # só os municípios que já aparecem na planilha pública: desenhar os outros 157 mostraria onde só há processo protegido
    s = simplificar(malha[malha.CD_MUN.isin(dm.IDMunicipio)].reset_index(drop=True), 0.01)
    assert len(s) == dm.IDMunicipio.nunique()
    topojson(s, "municipios", [dict(codigo_ibge=r.CD_MUN, nome=r.NM_MUN, uf=r.SIGLA_UF) for r in s.itertuples()], f"{MAPAS}/municipios_2025.json")
    assert set(cm[cm.tipo_linha == "município"].codigo_ibge) <= set(s.CD_MUN)


if __name__ == "__main__":
    main()
