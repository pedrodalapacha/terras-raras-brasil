"""Fase 5: 10 mapas de conferência + o teste de distância Serra Verde x TI Avá-Canoeiro.

Lê o que src/05_territorios.py gravou, sorteia os casos (semente fixa) só entre processos de
empresas e desenha cada um com latitude e longitude, para comparar com o mapa da ANM.
Não escreve nome de titular. Saída: docs/conferencia_cap5/*.png e indice.csv.

Uso: python src/05_mapas.py
"""
import importlib.util

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shapely
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from pyproj import Geod, Transformer

from config import CRS_METRICO, PROCESSED, RAIZ

esp = importlib.util.spec_from_file_location("territorios", RAIZ / "src" / "05_territorios.py")
c5 = importlib.util.module_from_spec(esp)
esp.loader.exec_module(c5)

DESTINO = RAIZ / "docs" / "conferencia_cap5"
GRAUS = "EPSG:4674"
COR_PROC, COR_TERR, COR_50 = "#C2410C", "#2F6F4F", "#1F2937"
BIOMA_COR = {"Mata Atlântica": "#9CC5A1", "Cerrado": "#E6D3A3", "Caatinga": "#E3B5A4", "Amazônia": "#7FB7BE",
             "Pampa": "#C9CBA3", "Pantanal": "#A7B8D9"}
volta = Transformer.from_crs(CRS_METRICO, GRAUS, always_xy=True)
geod = Geod(ellps="GRS80")


def em_graus(g):
    return gpd.GeoSeries([g], crs=CRS_METRICO).to_crs(GRAUS)


def desenhar(arq, titulo, sub, proc, terr=None, linha=None, zoom=None, fundo=None, rotulo_terr="Território"):
    """proc e terr em EPSG:5880; zoom = (x, y, meia-largura em metros) ou None para enquadrar tudo."""
    fig, ax = plt.subplots(figsize=(7.2, 7.6), dpi=110)
    alvo = proc if linha is None else shapely.union_all([proc, linha])
    x0, y0, x1, y1 = alvo.bounds
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    meia = max(x1 - x0, y1 - y0) * .5 * 1.35 + 150
    if zoom:
        cx, cy, meia = zoom
    quadro = shapely.box(cx - meia * 1.3, cy - meia * 1.3, cx + meia * 1.3, cy + meia * 1.3)
    leg = []
    if fundo is not None:
        for nome, g in fundo:
            em_graus(shapely.intersection(g, quadro)).plot(ax=ax, color=BIOMA_COR[nome], zorder=0)
            leg.append(Patch(color=BIOMA_COR[nome], label=nome))
    if terr is not None:
        pedaco = c5.so_poligonos(shapely.intersection(terr, quadro))
        em_graus(pedaco).plot(ax=ax, color=COR_TERR, alpha=.28, zorder=1)
        contorno = terr.boundary.intersection(quadro)
        if not contorno.is_empty:  # processo todo dentro: o contorno fica fora do quadro
            em_graus(contorno).plot(ax=ax, color=COR_TERR, lw=1.4, zorder=3)
        leg.append(Patch(facecolor=COR_TERR, alpha=.4, label=rotulo_terr))
        dentro = c5.recortar(terr, proc).buffer(-c5.TOL)
        b = dentro.boundary.intersection(quadro)
        if meia < 6_000 and not b.is_empty:
            em_graus(b).plot(ax=ax, color=COR_50, lw=.9, ls="--", zorder=3)
            leg.append(Line2D([], [], color=COR_50, lw=.9, ls="--", label="50 m para dentro do território"))
    em_graus(proc).plot(ax=ax, facecolor=COR_PROC, alpha=.22, zorder=2)
    em_graus(proc.boundary).plot(ax=ax, color=COR_PROC, lw=1.8, zorder=4)
    leg.insert(0, Patch(facecolor=COR_PROC, alpha=.45, label="Processo minerário"))
    if linha is not None:
        em_graus(linha).plot(ax=ax, color="black", lw=1.3, zorder=5)
        leg.append(Line2D([], [], color="black", lw=1.3, label="Menor distância"))
    # enquadramento e escala
    (lo0, lo1), (la0, la1) = volta.transform([cx - meia, cx + meia], [cy, cy])[0], volta.transform([cx, cx], [cy - meia, cy + meia])[1]
    ax.set_xlim(lo0, lo1); ax.set_ylim(la0, la1)
    ax.set_aspect(1 / np.cos(np.radians((la0 + la1) / 2)))
    largura = geod.inv(lo0, la0, lo1, la0)[2]
    barra = max(v for v in (10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000) if v <= max(largura * .28, 10))
    xb, yb = lo0 + .05 * (lo1 - lo0), la0 + .05 * (la1 - la0)
    ax.plot([xb, xb + (lo1 - lo0) * barra / largura], [yb, yb], color="black", lw=3, zorder=6, solid_capstyle="butt")
    ax.text(xb, yb + .012 * (la1 - la0), f"{barra} m" if barra < 1000 else f"{barra // 1000} km", fontsize=9, zorder=6)
    ax.ticklabel_format(useOffset=False, style="plain")
    ax.locator_params(nbins=5)
    ax.tick_params(labelsize=8)
    ax.grid(color="#9CA3AF", lw=.4, alpha=.6)
    ax.set_xlabel("Longitude (SIRGAS 2000)", fontsize=8); ax.set_ylabel("Latitude", fontsize=8)
    fig.text(.02, .975, titulo, fontsize=11.5, weight="bold", va="top")
    fig.text(.02, .945, sub, fontsize=8.8, va="top", linespacing=1.4)
    fig.legend(handles=leg, loc="lower center", ncol=2, fontsize=8, frameon=False, bbox_to_anchor=(.5, .004))
    fig.subplots_adjust(left=.13, right=.97, top=.84, bottom=.15)
    fig.savefig(DESTINO / arq)
    plt.close(fig)


def main():
    DESTINO.mkdir(parents=True, exist_ok=True)
    for velho in DESTINO.glob("*.png"):
        velho.unlink()
    g = gpd.read_parquet(PROCESSED / "cap5_geometrias.parquet").set_index("DSProcesso")
    f = pd.read_parquet(PROCESSED / "cap5_processos.parquet").set_index("DSProcesso")
    r = pd.read_parquet(PROCESSED / "cap5_pares.parquet")
    t = c5.ler_territorios().to_crs(CRS_METRICO)
    P = pd.Series(c5.validar(g.to_crs(CRS_METRICO).geometry.values), index=g.index)
    bruto = gpd.read_parquet(PROCESSED / "sigmine_tr.parquet")
    ruins = set(bruto[bruto.no_universo & ~bruto.geometry.is_valid].DSProcesso)

    def terr(x):
        k = t.index[(t.tipo == x.tipo) & (t.codigo == x.codigo) & (t.nome == x.nome)]
        # nomes repetidos: fica com o que reproduz a distância gravada
        return min((t.geometry[i] for i in k), key=lambda q: abs(shapely.distance(P[x.DSProcesso], q) - x.dist_m))

    r = r[r.DSProcesso.map(f.tipo_pessoa) == "J"].copy()  # só empresas
    r["n_pol"] = r.DSProcesso.map(f.n_poligonos)
    casos, usados = [], set()

    def sortear(df, n, motivo):
        df = df[~df.DSProcesso.isin(usados)].drop_duplicates("DSProcesso")
        for _, x in df.sample(n, random_state=2026).iterrows():
            usados.add(x.DSProcesso)
            casos.append((motivo, x))

    sortear(r[r.s50 & (r.tipo == "UC")], 1, "coincidência sorteada (UC)")
    sortear(r[r.s50 & (r.tipo == "Quilombo")], 1, "coincidência sorteada (quilombo)")
    sortear(r[r.s50 & (r.tipo == "TI")], 1, "coincidência sorteada (TI)")
    sortear(r[r.s0 & ~r.s50], 1, "perto do limite: entra menos de 50 m")
    sortear(r[r.s50 & ~r.s100], 1, "perto do limite: entra entre 50 e 100 m")
    sortear(r[(r.dist_m > 500) & (r.dist_m <= 5000)], 2, "até 5 km, sem encostar")
    sortear(r[r.s50 & (r.n_pol > 1)], 1, "processo com mais de um polígono")
    com_par = r[r.DSProcesso.isin(ruins)]
    sortear(com_par.sort_values("dist_m").drop_duplicates("DSProcesso").head(3), 1, "geometria corrigida")

    indice = []
    for n, (motivo, x) in enumerate(casos, 1):
        p, q = P[x.DSProcesso], terr(x)
        perto = c5.recortar(q, p)
        ha_p = f.area_ha[x.DSProcesso]
        zoom = linha = None
        if x.s0:
            inter = shapely.intersection(p, perto)
            dentro = gpd.GeoSeries([inter], crs=CRS_METRICO).to_crs(c5.CRS_AREA).area.iloc[0] / 1e4
            veredito = "COINCIDE com o território" if x.s50 else "não conta como coincidência: entra menos de 50 m (faixa até 5 km)"
            medida = f"{dentro:,.2f} ha dentro do território ({100 * dentro / ha_p:.1f}% do processo)".replace(",", "X").replace(".", ",").replace("X", ".")
            if "limite" in motivo:
                # aproxima no maior pedaço que entra no território
                alvo = max(shapely.get_parts(c5.so_poligonos(inter)), key=lambda z: z.area)
                fundo_pt = alvo.representative_point()
                if x.s50:
                    fundo_pt = shapely.intersection(p, perto.buffer(-c5.TOL)).representative_point()
                zoom = (fundo_pt.x, fundo_pt.y, 350)
        else:
            linha = shapely.shortest_line(p, perto)
            veredito = f"faixa {c5.faixa(x.dist_m, False)}"
            medida = (f"distância {x.dist_m / 1000:.2f} km (EPSG:5880); {x.dist_geodesica_m / 1000:.2f} km no elipsoide").replace(".", ",")
        c = g.geometry[x.DSProcesso].centroid
        arq = f"{n:02d}_{x.DSProcesso.replace('.', '').replace('/', '-')}.png"
        desenhar(arq, f"{n}. {x.DSProcesso} — {motivo}",
                 f"{x['nome']} ({x.fase})\nResultado: {veredito}\n{medida}"
                 f" · centro do processo: {c.y:.5f}, {c.x:.5f}", p, q, linha, zoom, rotulo_terr=x.tipo)
        indice.append({"mapa": arq, "processo": x.DSProcesso, "uf": f.ufs[x.DSProcesso], "motivo": motivo, "territorio": x["nome"],
                       "tipo": x.grupo, "resultado": veredito, "medida": medida, "lat_centro": round(c.y, 5), "lon_centro": round(c.x, 5)})

    # 10º mapa: processo que cruza dois biomas (com pelo menos 20% da área em cada um)
    b = gpd.read_parquet(PROCESSED / "biomas.parquet").to_crs(CRS_METRICO)
    B = c5.validar(b.geometry.values)
    cand = f[(f.n_biomas == 2) & (f.tipo_pessoa == "J") & (f.n_poligonos == 1)].sample(frac=1, random_state=2026)
    for proc in cand.index:
        p = P[proc]
        partes = {nm: shapely.intersection(p, c5.recortar(q, p, 8_000)).area / p.area for nm, q in zip(b.NM_BIOMA, B)
                  if shapely.box(*q.bounds).intersects(p)}
        partes = {k: v for k, v in partes.items() if v > 0}
        if len(partes) == 2 and min(partes.values()) > .2:
            break
    texto = " · ".join(f"{k} {100 * v:.1f}%".replace(".", ",") for k, v in sorted(partes.items(), key=lambda z: -z[1]))
    c = g.geometry[proc].centroid
    arq = f"10_{proc.replace('.', '').replace('/', '-')}.png"
    desenhar(arq, f"10. {proc} — cruza dois biomas", f"Área do processo: {texto}\nBioma atribuído: {f.bioma[proc]}\n"
             f"centro do processo: {c.y:.5f}, {c.x:.5f}", p,
             fundo=[(nm, c5.recortar(q, p, 8_000)) for nm, q in zip(b.NM_BIOMA, B) if nm in partes])
    indice.append({"mapa": arq, "processo": proc, "uf": f.ufs[proc], "motivo": "cruza dois biomas", "territorio": "", "tipo": "Bioma",
                   "resultado": f.bioma[proc], "medida": texto, "lat_centro": round(c.y, 5), "lon_centro": round(c.x, 5)})

    # Teste de distância: concessões da Serra Verde (CNPJ raiz 08842895) x TI Avá-Canoeiro (Funai 4602)
    u = pd.read_parquet(PROCESSED / "processos_tr.parquet")
    conc = u[(u.cnpj_raiz == "08842895") & (u.DSFaseProcesso == "Concessão de Lavra")].DSProcesso
    ti = t[(t.tipo == "TI") & (t.codigo == "4602")].geometry.iloc[0]
    lin = {k: shapely.shortest_line(P[k], ti) for k in conc}
    perto = min(lin, key=lambda k: lin[k].length)
    (xa, ya), (xb, yb) = lin[perto].coords
    (loa, lob), (laa, lab) = volta.transform([xa, xb], [ya, yb])
    km_g = geod.inv(loa, laa, lob, lab)[2] / 1000
    todas = shapely.union_all([P[k] for k in conc])
    desenhar("11_serra_verde_ava_canoeiro.png", f"Teste de distância: 7 concessões da Serra Verde x TI Avá-Canoeiro",
             f"Mais próxima: {perto}, a {lin[perto].length / 1000:.2f} km (EPSG:5880); {km_g:.2f} km no elipsoide\n".replace(".", ",").replace(perto.replace(".", ","), perto)
             + f"Ponto na concessão: {laa:.5f}, {loa:.5f}\nPonto na terra indígena: {lab:.5f}, {lob:.5f}", todas, ti,
             shapely.union_all([lin[perto]]), zoom=(*shapely.union_all([todas, lin[perto]]).envelope.centroid.coords[0], 27_000), rotulo_terr="TI Avá-Canoeiro")
    print(f"Serra Verde: {perto} | 5880 {lin[perto].length:.0f} m | elipsoide {km_g * 1000:.0f} m | {laa:.5f},{loa:.5f} -> {lab:.5f},{lob:.5f}")

    pd.DataFrame(indice).to_csv(DESTINO / "indice.csv", index=False, encoding="utf-8")
    print(pd.DataFrame(indice).drop(columns=["mapa"]).to_string())


if __name__ == "__main__":
    main()
