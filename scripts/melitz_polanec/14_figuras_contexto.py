"""Figuras de contexto (sin nota de fuente en la imagen: la fuente va en el pie de LaTeX) del boletín (secciones 1, 2, 3, 5 y 6). Solo lee tablas agregadas de data/melitz_polanec/tables
(producidas por 12_datos_contexto.py y 13_analisis_paneles.R); no lee microdatos.

Salidas: Paper/figures/melitz_polanec/ctx_*.pdf
Uso    : python scripts/melitz_polanec/14_figuras_contexto.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
T = ROOT / "data" / "melitz_polanec" / "tables"
O = ROOT / "Paper" / "figures" / "melitz_polanec"
O.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titleweight": "bold", "axes.titlesize": 11, "axes.titlelocation": "left"})
AZUL, GRIS, NAR, VERDE, TINTA, CLARO = "#2378bd", "#81909e", "#e66a32", "#139a76", "#152536", "#c9d2da"
c1 = lambda v, d=1: f"{v:.{d}f}".replace(".", ",")
PAIS = {"COL": "Colombia", "CHL": "Chile", "MEX": "México", "BRA": "Brasil", "PER": "Perú", "KOR": "Corea", "OED": "OCDE"}


def guardar(fig, nombre):
    fig.savefig(O / f"ctx_{nombre}.pdf")
    fig.savefig(O / f"ctx_{nombre}.png", dpi=150)
    plt.close(fig)
    print("ok", nombre)


def anual(ax, paso=5):
    from matplotlib.ticker import FormatStrFormatter, MultipleLocator
    ax.xaxis.set_major_locator(MultipleLocator(paso))
    ax.xaxis.set_major_formatter(FormatStrFormatter("%d"))


def malla(ax, eje="y"):
    ax.grid(axis=eje, alpha=.18)
    ax.set_axisbelow(True)


# ---- 1. Productividad e inversión ---------------------------------------------------------------------------
idx = pd.read_csv(T / "contexto_productividad_indices.csv")
wdi = pd.read_csv(T / "contexto_wdi.csv")
fig, (a, b) = plt.subplots(1, 2, figsize=(10.5, 4.1), gridspec_kw={"wspace": .3})
for col, lab, c, ls in [("prod_hora", "Productividad laboral por hora", AZUL, "-"), ("prod_persona", "Productividad laboral por ocupado", GRIS, "--"),
                        ("ptf", "Productividad total de los factores", NAR, "-")]:
    a.plot(idx.anio, idx[col], color=c, ls=ls, lw=2.2, label=lab)
    v = idx[col].iloc[-1]
    a.annotate(c1(v), (idx.anio.iloc[-1], v), xytext=(4, 0), textcoords="offset points", va="center", color=c, fontweight="bold", fontsize=9.5)
a.axhline(100, color=CLARO, lw=1)
a.set_title("A. Productividad agregada (2005 = 100)")
a.legend(frameon=False, fontsize=8.8, loc="upper left")
a.set_xlim(2005, 2027); anual(a)
malla(a)
inv = wdi[wdi.indicador == "NE.GDI.FTOT.ZS"].pivot(index="anio", columns="pais", values="valor").loc[2005:2025]
for p, c, lw in [("COL", AZUL, 2.6), ("CHL", GRIS, 1.4), ("MEX", "#a7b4bf", 1.4), ("PER", "#5f6f7d", 1.4), ("OED", NAR, 1.6)]:
    s = inv[p].dropna()
    b.plot(s.index, s.values, color=c, lw=lw, label=PAIS[p])
    b.annotate(f"{PAIS[p]} {c1(s.iloc[-1])}", (s.index[-1], s.iloc[-1]), xytext=(4, {"MEX": 7, "OED": -7}.get(p, 0)), textcoords="offset points", va="center", fontsize=8.5,
               color=c, fontweight="bold" if p == "COL" else "normal")
b.set_title("B. Formación bruta de capital fijo (% del PIB)")
b.set_xlim(2005, 2030); anual(b)
malla(b)
fig.subplots_adjust(left=.06, right=.97, top=.9, bottom=.12)
guardar(fig, "productividad_inversion")

# ---- 2. Tejido empresarial: empleo y productividad por tamaño ----------------------------------------------------
gt = pd.read_csv(T / "contexto_geih_tamano.csv")
pt = pd.read_csv(T / "paneles_productividad_tamano_2024.csv")
fig, (a, b) = plt.subplots(1, 2, figsize=(10.8, 4.4), gridspec_kw={"wspace": .38, "width_ratios": [1, 1.15]})
y = np.arange(len(gt))
a.barh(y, gt.pct_ocupados, color=[NAR, NAR, AZUL, AZUL, AZUL], height=.6)
for i, r in gt.iterrows():
    a.text(r.pct_ocupados + .8, i, f"{c1(r.pct_ocupados)} %  ·  formal: {c1(r.pct_formal, 0)} %", va="center", fontsize=9)
a.set_yticks(y, ["Trabaja solo", "2 a 10 personas", "11 a 50", "51 a 200", "Más de 200"])
a.invert_yaxis()
a.set_xlim(0, 60)
a.set_xlabel("% de los ocupados, 2025")
a.set_title("A. ¿Dónde trabajan los ocupados?")
malla(a, "x")
tot = lambda e: pt[pt.encuesta == e].eval("va_millones_por_trabajador*personal").sum() / pt[pt.encuesta == e].personal.sum()
barras = [("Servicios (EAS)", tot("EAS"), AZUL), ("Comercio (EAC)", tot("EAC"), AZUL), ("Industria (EAM)", tot("EAM"), AZUL)]
y = np.arange(len(barras))
b.barh(y, [v for _, v, _ in barras], color=[c for *_, c in barras], height=.55)
for i, (_, v, _) in enumerate(barras):
    b.text(v + 3, i, c1(v, 0), va="center", fontsize=9.5, fontweight="bold")
b.set_xlim(0, max(v for _, v, _ in barras) * 1.15)
b.set_yticks(y, [n for n, *_ in barras])
b.invert_yaxis()
b.set_xlabel("Millones de pesos por trabajador, 2024")
b.set_title("B. Valor agregado por trabajador")
malla(b, "x")
fig.subplots_adjust(left=.13, right=.97, top=.9, bottom=.12)
guardar(fig, "tejido_empresarial")

# ---- 3. Rasgos de los micronegocios ----------------------------------------------------------------------------
ec = pd.read_csv(T / "contexto_emicron_cuadros.csv")
g = lambda cuadro, cat: ec[(ec.cuadro == cuadro) & (ec.categoria.str.startswith(cat))].pct.iloc[0]
rasgos = [("Trabaja una sola persona", g("E.2", "1 persona")), ("El dueño es trabajador por cuenta propia", g("A1.10", "Trabajador")),
          ("No tiene RUT", g("F.1", "No")), ("No tiene registro en Cámara de Comercio", g("F.6", "No")),
          ("Se creó porque no había otra alternativa de ingresos", g("C.2", "No tiene otra")),
          ("Se financió con ahorros personales", g("C.4", "Ahorros")), ("No pidió crédito en 2023", g("H.2", "No")),
          ("Se financió con préstamos bancarios", g("C.4", "Préstamos bancarios")), ("Se financió con capital semilla", g("C.4", "Capital semilla"))]
fig, ax = plt.subplots(figsize=(9.4, 4.3))
y = np.arange(len(rasgos))
ax.barh(y, [v for _, v in rasgos], color=[NAR] * 7 + [AZUL] * 2, height=.62)
for i, (_, v) in enumerate(rasgos):
    ax.text(v + 1, i, f"{c1(v)} %", va="center", fontsize=9.5, fontweight="bold")
ax.set_yticks(y, [n for n, _ in rasgos])
ax.invert_yaxis()
ax.set_xlim(0, 105)
ax.set_xlabel("% de los 5,3 millones de micronegocios, 2024")
malla(ax, "x")
fig.subplots_adjust(left=.43, right=.97, top=.97, bottom=.12)
guardar(fig, "micronegocios")

# ---- 4. Dispersión y tipo de reasignación -------------------------------------------------------------------------
dp = pd.read_csv(T / "paneles_dispersion.csv")
rs = pd.read_csv(T / "paneles_tipo_reasignacion.csv")
fig, (a, b) = plt.subplots(1, 2, figsize=(10.8, 4.2), gridspec_kw={"wspace": .28})
for e, c, n, lab in [("EAM", AZUL, "Industria", None), ("EAC", NAR, "Comercio", None), ("EAS", VERDE, "Servicios", None)]:
    s = dp[(dp.encuesta == e) & (dp.anio >= 2005) & ~((e == "EAC") & (dp.anio < 2013))].sort_values("anio")
    r = np.exp(s.p90_p10)
    a.plot(s.anio, r, color=c, lw=2.2, label=n)
    a.annotate(c1(r.iloc[-1]), (s.anio.iloc[-1], r.iloc[-1]), xytext=(4, 0), textcoords="offset points", va="center", color=c, fontweight="bold", fontsize=9.5)
a.set_ylim(0, 13)
a.set_title("A. Cuántas veces más produce por trabajador\nla empresa del percentil 90 que la del 10")
a.legend(frameon=False, loc="lower left"); anual(a)
malla(a)
ult = [("EAM", "2019-2024", "Industria\n2019–2024"), ("EAC", "2020-2024", "Comercio\n2020–2024"), ("EAS", "2019-2024", "Servicios\n2019–2024")]
cols = ["#c9d2da", "#a7b4bf", "#6a9fcf", AZUL]
x = np.arange(len(ult))
for q in range(1, 5):
    v = [rs[(rs.encuesta == e) & (rs.ventana == w) & (rs.cuartil == q)].cambio_empleo_pct.iloc[0] for e, w, _ in ult]
    bars = b.bar(x + (q - 2.5) * .2, v, width=.19, color=cols[q - 1], label=["25 % menos productivo", "Segundo cuartil", "Tercer cuartil", "25 % más productivo"][q - 1])
    for xi, vi in zip(x + (q - 2.5) * .2, v):
        b.text(xi, vi + (0.6 if vi >= 0 else -1.8), c1(vi, 0), ha="center", fontsize=8)
b.axhline(0, color=GRIS, lw=.8)
b.set_xticks(x, [l for *_, l in ult])
b.set_ylabel("Cambio del empleo (%)")
b.set_title("B. Empresas sobrevivientes: cambio del empleo\nsegún su productividad inicial")
b.legend(frameon=False, fontsize=8, loc="upper left")
malla(b)
fig.subplots_adjust(left=.06, right=.97, top=.86, bottom=.12)
guardar(fig, "dispersion_reasignacion")

# ---- 5. Innovación: quién innova, en qué invierte y cómo se financia ------------------------------------------------
tp = pd.read_csv(T / "contexto_edit_tipologia.csv")
de = pd.read_csv(T / "contexto_edit_destino_2019.csv")
fi = pd.read_csv(T / "contexto_edit_financiacion_2019.csv")
fig, (a, b, c) = plt.subplots(1, 3, figsize=(12, 4.3), gridspec_kw={"wspace": 1.05, "width_ratios": [.7, 1.1, 1.1]})
t = tp[tp.tam != "Total"]
a.bar(np.arange(3), t.pct_no_innovadora, color=[NAR, "#f0a27c", "#f6c8b1"], width=.6)
for i, v in enumerate(t.pct_no_innovadora):
    a.text(i, v + 1.5, f"{c1(v)} %", ha="center", fontweight="bold", fontsize=9.5)
a.set_xticks(np.arange(3), ["50 o\nmenos", "51 a\n200", "Más de\n200"])
a.set_ylim(0, 100)
a.set_xlabel("Personal ocupado")
a.set_title("A. Empresas que no\ninnovaron (%)")
malla(a)
de = de.sort_values("pct")
b.barh(de.rubro, de.pct, color=[AZUL if r == "I+D interna" else (NAR if r == "Maquinaria y equipo" else GRIS) for r in de.rubro], height=.62)
for i, v in enumerate(de.pct):
    b.text(v + 1, i, f"{c1(v)} %", va="center", fontsize=8.5)
b.set_xlim(0, 62)
b.set_title("B. En qué se invirtió\n(% de $2,2 billones, 2019)")
malla(b, "x")
f = fi[fi.tam == "Total"].sort_values("pct")
b2 = c.barh(f.fuente, f.pct, color=[NAR if s == "Recursos propios" else GRIS for s in f.fuente], height=.62)
for i, (v, n) in enumerate(zip(f.pct, f.empresas_con_fuente)):
    c.text(v + 1, i, (f"{c1(v)} %" if v >= .1 else f"{c1(v, 3)} %") + f"  ({n} emp.)", va="center", fontsize=8.5)
c.set_xlim(0, 135)
c.set_title("C. Cómo se financió\n(% del monto, 2019)")
malla(c, "x")
fig.subplots_adjust(left=.05, right=.98, top=.86, bottom=.12)
guardar(fig, "innovacion")

# ---- 6. Financiación e I+D en perspectiva ---------------------------------------------------------------------------
fig, (a, b) = plt.subplots(1, 2, figsize=(10.5, 3.9), gridspec_kw={"wspace": .35})
for ax, ind, tit, lim in [(a, "GB.XPD.RSDV.GD.ZS", "A. Gasto en I+D (% del PIB)", 5.6), (b, "FS.AST.PRVT.GD.ZS", "B. Crédito al sector privado (% del PIB)", 185)]:
    d = wdi[wdi.indicador == ind].dropna().sort_values("anio").groupby("pais").last().reset_index()
    d = d[d.pais.isin(PAIS)].sort_values("valor")
    ax.barh([f"{PAIS[p]} ({a_})" for p, a_ in zip(d.pais, d.anio)], d.valor, color=[NAR if p == "COL" else GRIS for p in d.pais], height=.6)
    for i, v in enumerate(d.valor):
        ax.text(v + lim * .015, i, c1(v, 2 if lim < 10 else 0), va="center", fontsize=9, fontweight="bold")
    ax.set_xlim(0, lim)
    ax.set_title(tit)
    malla(ax, "x")
fig.subplots_adjust(left=.13, right=.97, top=.9, bottom=.12)
guardar(fig, "id_credito")

# ---- 7. Supervivencia empresarial (cifras publicadas por Confecámaras con base en el RUES) ------------------------------
# A: Confecámaras (2023), «La supervivencia empresarial en Colombia»: cohorte creada en 2017, activa en 2022.
# B: Confecámaras (2024), «Dinámica de cancelaciones de empresas en Colombia»: empresas canceladas 2017–2023
#    (6 años y 2 meses; 2 años y 9 meses).
sup = [("Total", 33.5, TINTA), ("Microempresas", 33.4, NAR), ("Pequeñas", 60.9, AZUL), ("Medianas", 73.7, AZUL), ("Grandes", 85.7, AZUL),
       ("Personas naturales", 30.2, NAR), ("Sociedades", 44.5, AZUL)]
vida = [("Cancelación declarada\npor el empresario", 6 + 2 / 12), ("Depuración por no\nrenovar la matrícula", 2 + 9 / 12)]
fig, (a, b) = plt.subplots(1, 2, figsize=(10.8, 4.0), gridspec_kw={"wspace": .62, "width_ratios": [1.25, 1]})
y = np.array([0, 1.4, 2.4, 3.4, 4.4, 5.8, 6.8])
a.barh(y, [v for _, v, _ in sup], color=[c for *_, c in sup], height=.7)
for yi, (_, v, _) in zip(y, sup):
    a.text(v + 1.2, yi, f"{c1(v)} %", va="center", fontsize=9.5, fontweight="bold")
a.axvline(40, color=GRIS, ls="--", lw=1.1)
a.text(40.8, 7.6, "Promedio OCDE: más de 40 %", fontsize=8.3, color=GRIS, va="center")
a.set_yticks(y, [n for n, *_ in sup])
a.set_ylim(7.9, -.6)
a.set_xlim(0, 100)
a.set_xlabel("% de las empresas creadas en 2017 que seguían activas en 2022")
a.set_title("A. Supervivencia a cinco años")
malla(a, "x")
b.barh(np.arange(2), [v for _, v in vida], color=[AZUL, NAR], height=.45)
for i, (_, v) in enumerate(vida):
    b.text(v + .12, i, f"{int(v)} años y {round((v % 1) * 12)} meses", va="center", fontsize=9.5, fontweight="bold")
b.set_yticks(np.arange(2), [n for n, _ in vida])
b.invert_yaxis()
b.set_xlim(0, 10)
b.set_xlabel("Años de funcionamiento, promedio")
b.set_title("B. Edad al cerrar, 2017–2023")
malla(b, "x")
fig.subplots_adjust(left=.15, right=.97, top=.9, bottom=.14)
guardar(fig, "supervivencia")
