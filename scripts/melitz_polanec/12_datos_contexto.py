"""Tablas de contexto para el boletín empresarial (secciones 1, 2 y 6).

Fuentes (todas fuera del repositorio; se localizan con CJC_SOURCE_ROOT y GEIH_DIR):
  - data/productividad_laboral.csv (este repositorio): productividad laboral y PTF agregadas, DANE.
  - Datos/Raw/WDI/*.json: Banco Mundial, Indicadores del Desarrollo Mundial (API v2, descargados el 2026-11-24).
      NE.GDI.FTOT.ZS formación bruta de capital fijo (% PIB); GB.XPD.RSDV.GD.ZS gasto en I+D (% PIB);
      FS.AST.PRVT.GD.ZS crédito interno al sector privado (% PIB).
  - Datos/Raw/EMICRON_anexos/anex-EMICRON-2024.xlsx: DANE, Encuesta de Micronegocios 2024, anexos publicados.
  - GEIH_DIR/GEIH_2025_total.dta: GEIH 2025 consolidada (ocupados, tamaño de empresa P3069, FORMAL, INGLABO).
  - Datos/Raw/EDIT/EDIT_X_2019_2020.dta: DANE, EDIT X industria 2019-2020 (nombres asignados con el diccionario por orden).

Salidas: data/melitz_polanec/tables/contexto_*.csv
Uso    : python scripts/melitz_polanec/12_datos_contexto.py   (desde la raíz del repositorio)
"""
import json
import os
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd
import pyreadstat

ROOT = Path(__file__).resolve().parents[2]
SRC = Path(os.environ.get("CJC_SOURCE_ROOT", ROOT.parent))
GEIH = Path(os.environ.get("GEIH_DIR", r"C:/Users/jorge/Documents/Databases/GEIH"))
OUT = ROOT / "data" / "melitz_polanec" / "tables"
OUT.mkdir(parents=True, exist_ok=True)


def guardar(df, nombre):
    df.to_csv(OUT / f"contexto_{nombre}.csv", index=False)
    print(f"\n== {nombre}\n", df.head(30).to_string(index=False))


# ---- 1. Productividad agregada (índices 2005 = 100) ------------------------------------------------------
p = pd.read_csv(ROOT / "data" / "productividad_laboral.csv")
idx = pd.DataFrame({"anio": [2004] + p.anio.tolist()})
for col, nom in [("productividad_hora_pct_log", "prod_hora"), ("productividad_persona_pct_log", "prod_persona"), ("ptf_pp", "ptf")]:
    idx[nom] = 100 * np.exp(np.concatenate([[0], np.cumsum(p[col].values / 100)]))
idx = idx[idx.anio >= 2005].copy()
for c in ["prod_hora", "prod_persona", "ptf"]:
    idx[c] = 100 * idx[c] / idx.loc[idx.anio == 2005, c].iloc[0]
guardar(idx.round(2), "productividad_indices")

# ---- 1b. Banco Mundial: inversión, I+D y crédito -----------------------------------------------------------
filas = []
for f in (SRC / "Datos" / "Raw" / "WDI").glob("*.json"):
    meta, datos = json.loads(f.read_text(encoding="utf-8"))
    for d in datos or []:
        if d["value"] is not None:
            filas.append(dict(indicador=d["indicator"]["id"], pais=d["countryiso3code"] or d["country"]["id"], anio=int(d["date"]), valor=d["value"]))
wdi = pd.DataFrame(filas).sort_values(["indicador", "pais", "anio"])
guardar(wdi, "wdi")

# ---- 2. EMICRON 2024 -------------------------------------------------------------------------------------
wb = openpyxl.load_workbook(SRC / "Datos" / "Raw" / "EMICRON_anexos" / "anex-EMICRON-2024.xlsx", read_only=True, data_only=True)


def cuadro_cantidad(hoja):
    """Primer bloque (cantidades) de un cuadro de categorías: columna 'Total' nacional."""
    filas, dentro = [], False
    for r in wb[hoja].iter_rows(values_only=True):
        if r and len(r) > 2 and r[1] == "Total" and r[2] == "L.i":       # encabezado del bloque de cantidades
            if dentro:
                break
            dentro = True
            continue
        if dentro and r and isinstance(r[0], str) and isinstance(r[1], (int, float)):
            filas.append((r[0].strip(), float(r[1])))
        elif dentro and filas and (not r or r[0] is None or str(r[0]).startswith("Cuadro")):
            break
    d = pd.DataFrame(filas, columns=["categoria", "micronegocios"])
    tot = d.loc[d.categoria == "Total", "micronegocios"]
    total = tot.iloc[0] if len(tot) else d.micronegocios.sum()
    d = d[d.categoria != "Total"].assign(pct=lambda x: 100 * x.micronegocios / total, cuadro=hoja)
    return d


emi = pd.concat([cuadro_cantidad(h) for h in ["E.2", "C.2", "F.1", "F.6", "H.2", "H.3", "A1.10", "C.4"]])
guardar(emi.round(2), "emicron_cuadros")
res = []
for r in wb["I.3"].iter_rows(values_only=True):
    if r and isinstance(r[0], str) and isinstance(r[1], (int, float)) and len([x for x in r if x is not None]) > 10:
        v = [x for x in r if x is not None]
        res.append(dict(grupo=v[0].strip(), micronegocios=v[1], personal=v[2], ventas_miles=v[7], valor_agregado_miles=v[9], remuneracion_miles=v[10]))
res = pd.DataFrame(res).drop_duplicates("grupo")
res["va_por_persona_millones_anual"] = res.valor_agregado_miles / res.personal / 1e3
guardar(res.round(3), "emicron_resumen_tamano")

# ---- 2b. GEIH 2025: empleo por tamaño de empresa, informalidad e ingreso laboral ----------------------------------
g, _ = pyreadstat.read_dta(GEIH / "GEIH_2025_total.dta", usecols=["MES", "FEX_C18", "OCI", "P3069", "P6430", "FORMAL", "INGLABO"])
g = g[g.OCI == 1].copy()
g["w"] = g.FEX_C18 / g.MES.nunique()
cat = {1: "1", 2: "2-3", 3: "4-5", 4: "6-10", 5: "11-19", 6: "20-30", 7: "31-50", 8: "51-100", 9: "101-200", 10: "201 o más"}
g["tam"] = g.P3069.map(cat)
grupos = {"1": "Trabaja solo", "2-3": "2 a 10", "4-5": "2 a 10", "6-10": "2 a 10", "11-19": "11 a 50", "20-30": "11 a 50", "31-50": "11 a 50",
          "51-100": "51 a 200", "101-200": "51 a 200", "201 o más": "Más de 200"}
g["tam5"] = g.tam.map(grupos)


def resumen(d):
    w = d.w
    ing = d[(d.INGLABO > 0)]
    return pd.Series(dict(ocupados_millones=w.sum() / 1e6, pct_formal=100 * (w * (d.FORMAL == 1)).sum() / w.sum(),
                          pct_cuenta_propia=100 * (w * (d.P6430 == 4)).sum() / w.sum(),
                          ingreso_laboral_mediano=np.nan if ing.empty else ing.INGLABO.repeat(1).iloc[np.argsort(ing.INGLABO.values)].pipe(
                              lambda s: s.iloc[np.searchsorted(np.cumsum(ing.w.values[np.argsort(ing.INGLABO.values)]), ing.w.sum() / 2)])))


tab = g.dropna(subset=["tam5"]).groupby("tam5").apply(resumen).reset_index()
orden = ["Trabaja solo", "2 a 10", "11 a 50", "51 a 200", "Más de 200"]
tab["orden"] = tab.tam5.map({k: i for i, k in enumerate(orden)})
tab = tab.sort_values("orden").drop(columns="orden")
tab["pct_ocupados"] = 100 * tab.ocupados_millones / tab.ocupados_millones.sum()
tab["sin_dato_tamano_millones"] = g[g.tam5.isna()].w.sum() / 1e6
guardar(tab.round(2), "geih_tamano")
print("FORMAL valores:", g.FORMAL.value_counts(dropna=False).to_dict())

# ---- 6. EDIT X (2019-2020) --------------------------------------------------------------------------------
dic = pd.read_excel(SRC / "Diccionarios" / "EDIT" / "EDIT_Diccionarios_Consolidado.xlsx", sheet_name="variables", dtype=str)
dic = dic[dic.period == "2019_2020"].assign(o=lambda x: x.order_global.astype(int)).sort_values("o")
e, _ = pyreadstat.read_dta(SRC / "Datos" / "Raw" / "EDIT" / "EDIT_X_2019_2020.dta")
assert len(dic) == e.shape[1], (len(dic), e.shape[1])
e.columns = dic.variable.tolist()
num = lambda s: pd.to_numeric(s, errors="coerce").fillna(0)
# El boletín del DANE cuenta como no innovadoras también a las empresas con intención de innovar (INTENC): 4.628 + 192 = 4.820.
tip = {"ESTRIC": "Estricto", "AMPLIA": "Amplio", "POTENC": "Potencial", "NOINNO": "No innovadora", "INTENC": "No innovadora"}
e["tipologia"] = e.TIPOLO.astype(str).str.strip().map(tip)
e["personal"] = num(e.IV1R11C1)
e["tam"] = pd.cut(e.personal, [-1, 50, 200, np.inf], labels=["50 o menos", "51 a 200", "Más de 200"])
t1 = (e.groupby(["tam", "tipologia"], observed=True).size().unstack(fill_value=0))
t1["total"] = t1.sum(axis=1)
t1.loc["Total"] = t1.sum()
t1["pct_no_innovadora"] = 100 * t1["No innovadora"] / t1.total
t1["pct_innovadora"] = 100 * (t1.get("Estricto", 0) + t1.get("Amplio", 0)) / t1.total
guardar(t1.reset_index().round(1), "edit_tipologia")

destino = {"II1R1C1": "I+D interna", "II1R2C1": "I+D externa", "II1R3C1": "Maquinaria y equipo", "II1R4C1": "TIC y software",
           "II1R5C1": "Mercadotecnia", "II1R6C1": "Propiedad intelectual", "II1R7C1": "Asistencia técnica",
           "II1R8C1": "Ingeniería y diseño", "II1R9C1": "Formación y capacitación"}
d = pd.DataFrame({"rubro": list(destino.values()), "miles_pesos": [num(e[c]).sum() for c in destino]})
d["pct"] = 100 * d.miles_pesos / num(e.II1R10C1).sum()
d["total_reportado_miles"] = num(e.II1R10C1).sum()
guardar(d.sort_values("pct", ascending=False).round(2), "edit_destino_2019")

fuentes = {"Recursos propios": ["III1R1C1"], "Otras empresas del grupo": ["III1R2C1"], "Recursos públicos": ["III1R3C1"],
           "Banca privada": ["III1R4C1", "III1R4C2"], "Otras empresas": ["III1R5C1", "III1R5C2"],
           "Fondos de capital privado": ["III1R6C1", "III1R6C2"], "Cooperación o donaciones": ["III1R7C1", "III1R7C2"]}
filas = []
for tam, sub in [("Total", e)] + [(str(k), v) for k, v in e.groupby("tam", observed=True)]:
    tot = sum(num(sub[c]).sum() for cs in fuentes.values() for c in cs)
    for f, cs in fuentes.items():
        m = sum(num(sub[c]).sum() for c in cs)
        filas.append(dict(tam=tam, fuente=f, miles_pesos=m, pct=100 * m / tot if tot else np.nan,
                          empresas_con_fuente=int((sum(num(sub[c]) for c in cs) > 0).sum())))
guardar(pd.DataFrame(filas).round(3), "edit_financiacion_2019")
ventas = num(e.I3R1C1)
inten = pd.DataFrame({"tam": e.tam.astype(str), "acti": num(e.II1R10C1), "id": num(e.II1R1C1) + num(e.II1R2C1), "ventas": ventas})
inten = inten[inten.ventas > 0].groupby("tam").sum()
inten["acti_pct_ventas"] = 100 * inten.acti / inten.ventas
inten["id_pct_ventas"] = 100 * inten.id / inten.ventas
guardar(inten.reset_index().round(3), "edit_intensidad_2019")
