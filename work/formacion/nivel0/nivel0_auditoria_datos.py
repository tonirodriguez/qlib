"""Nivel 0 del plan de aprendizaje: auditoría del dataset de EE. UU. (us_data).

    python nivel0_auditoria_datos.py --sintetico   # solo el test de respuesta conocida
    python nivel0_auditoria_datos.py               # test + auditoría (solo lee)
    python nivel0_auditoria_datos.py --json r.json # además guarda las cifras

Lee los ficheros .bin directamente, sin qlib, para ver lo que hay en disco y no
lo que una capa intermedia haya rellenado. Cada .bin es float32: el primer valor
es la posición inicial en el calendario y el resto, los datos.

Si el test sintético falla, la auditoría no se ejecuta: no se usa una
herramienta que no acierta cuando la respuesta se conoce.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DATOS = Path("~/.qlib/qlib_data/us_data").expanduser()
INICIO, FIN = "2018-01-01", "2026-12-31"
SESIONES = 252

# Empresas que siguieron cotizando con otro símbolo. Yahoo guarda toda la historia
# bajo el nuevo, pero sp500.txt conserva el antiguo hasta el día del cambio.
RENOMBRADOS = dict(x.split(">") for x in """
FB>META ANTM>ELV ABC>COR RE>EG WLTW>WTW BLL>BALL CTL>LUMN HRS>LHX UTX>RTX PCLN>BKNG HCN>WELL
FBHS>FBIN TMK>GL JEC>J KORS>CPRI LB>BBWI GPS>GAP FLT>CPAY MMC>MRSH COG>CTRA NLOK>GEN SYMC>GEN
BHGE>BKR DISCA>WBD ADS>BFH HFC>DINO HCP>DOC PEAK>DOC LUK>JEF CBG>CBRE PKI>RVTY FI>FISV DWDP>DD
ARNC>HWM WYN>TNL CHK>EXE BRK.B>BRK-B BF.B>BF-B
""".split())


# --------------------------------------------------------------- test sintético
def mercado_sintetico(anios=10, rent_precio=0.06, dividendo=0.02, semilla=0):
    """Precio cotizado con dos splits (2:1 y 3:1) y dividendo trimestral.

    Devuelve la tabla y la rentabilidad total que hemos impuesto nosotros.
    """
    n = anios * SESIONES
    rng = np.random.default_rng(semilla)
    ruido = rng.normal(0, 0.01, n)
    ruido -= ruido.mean()
    bruto = np.exp(np.log1p(rent_precio) / SESIONES + ruido)  # sin dividendos
    split = np.ones(n)
    split[n // 3], split[2 * n // 3] = 2.0, 3.0
    pago = np.zeros(n)  # dividendo como fracción del cierre anterior
    pago[62::63] = dividendo / 4
    # Total impuesto: lo que sube el valor más lo que se cobra y se reinvierte.
    total = bruto * (1 + pago / bruto)
    precio = 100 * np.cumprod(bruto / split)
    previo = np.r_[100.0, precio[:-1]]
    tabla = pd.DataFrame({"precio": precio, "split": split, "div": pago * previo / split})
    return tabla, float(np.prod(total))


def total_contando_acciones(t: pd.DataFrame, inicial=100.0) -> float:
    """Camino 1: una acción, se multiplica en los splits y reinvierte lo cobrado."""
    acciones = 1.0
    for precio, split, div in t[["precio", "split", "div"]].to_numpy():
        acciones *= split
        acciones += acciones * div / precio
    return acciones * t["precio"].iloc[-1] / inicial


def total_con_factor(t: pd.DataFrame, inicial=100.0) -> tuple[float, float]:
    """Camino 2: serie ajustada hacia atrás, como `adjclose` de Yahoo.

    Devuelve (total con dividendos, solo precio ajustado por splits).
    """
    precio = np.r_[inicial, t["precio"]]
    split = np.r_[1.0, t["split"]]
    div = np.r_[0.0, t["div"]]
    ajustado = precio / (np.cumprod(split[::-1])[::-1] / split)  # solo splits
    # El dividendo reduce los precios anteriores en P/(P+D), con P el cierre ex-dividendo.
    f = precio / (precio + div)
    factor = np.cumprod(f[::-1])[::-1] / f
    adj = ajustado * factor
    return adj[-1] / adj[0], ajustado[-1] / ajustado[0]


def test_sintetico(verboso=True) -> bool:
    anios = 10
    t, real = mercado_sintetico(anios)
    a = total_contando_acciones(t)
    b, solo_precio = total_con_factor(t)
    anual = lambda x: x ** (1 / anios) - 1
    sin_ajustar = t["precio"].iloc[-1] / 100
    ok = abs(a / real - 1) < 1e-10 and abs(b / real - 1) < 1e-10
    ok &= abs(anual(solo_precio) - 0.06) < 1e-10
    # Control negativo: ignorar los splits tiene que dar un resultado muy distinto.
    ok &= abs(sin_ajustar / solo_precio - 1 / 6) < 1e-10
    if verboso:
        print("TEST SINTÉTICO (respuesta conocida)")
        print(f"  impuesta              {anual(real):8.4%} anual")
        print(f"  contando acciones     {anual(a):8.4%}")
        print(f"  con factor de ajuste  {anual(b):8.4%}")
        print(f"  sin dividendos        {anual(solo_precio):8.4%}")
        print(f"  sin ajustar splits    {anual(sin_ajustar):8.4%}   <- el error a evitar")
        print("  RESULTADO:", "OK" if ok else "FALLO")
    return bool(ok)


# --------------------------------------------------------------------- lectura
class Dataset:
    def __init__(self, raiz: Path):
        self.raiz = Path(raiz)
        self.cal = pd.DatetimeIndex((self.raiz / "calendars/day.txt").read_text().split())
        self.dirs = {p.name.lower(): p for p in (self.raiz / "features").iterdir() if p.is_dir()}

    def carpeta(self, s: str):
        s = s.lower()
        return self.dirs.get(s) or self.dirs.get("_qlib_" + s)

    def serie(self, simbolo: str, campo: str) -> np.ndarray:
        """Serie alineada con el calendario completo; NaN donde no hay dato."""
        out = np.full(len(self.cal), np.nan, dtype=np.float32)
        d = self.carpeta(simbolo)
        if d is None or not (f := d / f"{campo}.day.bin").exists():
            return out
        x = np.fromfile(f, dtype="<f4")
        if len(x) < 2:
            return out
        i, v = int(x[0]), x[1:]
        v = v[: len(out) - i]
        out[i : i + len(v)] = v
        return out

    def matriz(self, simbolos, campo) -> pd.DataFrame:
        return pd.DataFrame({s: self.serie(s, campo) for s in simbolos}, index=self.cal)

    def lista(self, nombre: str) -> pd.DataFrame:
        f = self.raiz / f"instruments/{nombre}.txt"
        if not f.exists():  # listas propias que no están instaladas en el dataset
            f = Path(__file__).resolve().parents[2] / f"estrategias/{nombre}.txt"
        d = pd.read_csv(f, sep="\t", header=None, names=["s", "ini", "fin"], keep_default_na=False)
        d["ini"], d["fin"] = pd.to_datetime(d["ini"]), pd.to_datetime(d["fin"])
        return d

    def pertenencia(self, lista: pd.DataFrame) -> pd.DataFrame:
        m = pd.DataFrame(False, index=self.cal, columns=sorted(lista["s"].unique()))
        for s, a, b in lista.itertuples(index=False):
            m.loc[a:b, s] = True
        return m


def cagr(ret: pd.Series) -> float:
    ret = ret.dropna()
    return float((1 + ret).prod() ** (SESIONES / len(ret)) - 1)


# ------------------------------------------------------------------- preguntas
def p1_campos(ds: Dataset, r: dict):
    """¿Qué es $close y qué es $factor?"""
    out = {}
    for s in ["AAPL", "KO", "SPY", "^GSPC"]:
        if ds.carpeta(s) is None:
            out[s] = "sin datos"
            continue
        c = pd.Series(ds.serie(s, "close"), ds.cal).loc[INICIO:FIN].dropna().astype(float)
        f = pd.Series(ds.serie(s, "factor"), ds.cal).reindex(c.index).astype(float)
        p = c / f
        n = len(c) / SESIONES
        a, b = (c.iloc[-1] / c.iloc[0]) ** (1 / n) - 1, (p.iloc[-1] / p.iloc[0]) ** (1 / n) - 1
        out[s] = {
            "close_anual": a, "close/factor_anual": b, "diferencia_pp": 100 * (a - b),
            "cambios_de_factor_por_anio": float(((f / f.shift(1) - 1).abs() > 2e-4).sum() / n),
            "ultimo_close": c.iloc[-1], "ultimo_factor": f.iloc[-1], "ultimo_precio": p.iloc[-1],
            "ultima_fecha": str(c.index[-1].date()),
        }
    # Split 4:1 de Apple, 2020-08-31. Cotizó a 499,23 USD el día 28.
    if ds.carpeta("AAPL") is not None:
        p = pd.Series(ds.serie("AAPL", "close") / ds.serie("AAPL", "factor"), ds.cal)
        f = pd.Series(ds.serie("AAPL", "factor"), ds.cal)
        out["split_AAPL"] = {
            "close/factor_2020-08-28": float(p["2020-08-28"]), "cotizado_ese_dia": 499.23,
            "close/factor_2020-08-31": float(p["2020-08-31"]),
            "factor_31_entre_factor_28": float(f["2020-08-31"] / f["2020-08-28"]),
        }
    r["p1"] = out


def p2_historia(ds: Dataset, r: dict, todo: pd.DataFrame, m: pd.DataFrame):
    out = {}
    ventana = todo.loc[INICIO:FIN]
    ultimo = len(ventana) - 1
    for nombre, cols in {"all": todo.columns, "sp500 (miembros 2018-2026)": m.columns[m.loc[INICIO:FIN].any()]}.items():
        v = ventana.reindex(columns=cols).notna().to_numpy()
        hay = v.any(0)
        ini = np.where(hay, v.argmax(0), -1)
        fin = np.where(hay, ultimo - v[::-1].argmax(0), -1)
        empieza, acaba = ini <= 5, fin >= ultimo - 5
        out[nombre] = {
            "tickers": len(cols), "sin_datos_en_el_periodo": int((~hay).sum()),
            "historia_completa": int((hay & empieza & acaba & (v.mean(0) >= 0.99)).sum()),
            "de_principio_a_fin_pero_con_huecos": int((hay & empieza & acaba & (v.mean(0) < 0.99)).sum()),
            "empiezan_despues": int((hay & ~empieza & acaba).sum()),
            "terminan_antes": int((hay & empieza & ~acaba).sum()),
            "empiezan_y_terminan_dentro": int((hay & ~empieza & ~acaba).sum()),
        }
    mv = m.loc[INICIO:FIN]
    c = mv.astype(int).diff().iloc[1:]
    out["altas_en_sp500"], out["bajas_en_sp500"] = int((c == 1).sum().sum()), int((c == -1).sum().sum())
    r["p2"] = out


def p3_huecos(ds: Dataset, r: dict, todo: pd.DataFrame, m: pd.DataFrame, cierre: pd.DataFrame):
    out = {}
    for nombre, desde in {"2018-2026": INICIO, "2000-2026": "2000-01-01"}.items():
        mm = m.loc[desde:FIN].to_numpy()
        nan = mm & cierre.loc[desde:FIN].isna().to_numpy()
        total = nan.sum()
        por_t = pd.Series(nan.sum(0), m.columns)
        dias = pd.Series(mm.sum(0), m.columns)
        por_d = pd.Series(nan.sum(1) / np.maximum(mm.sum(1), 1), m.loc[desde:FIN].index)
        activos = dias[dias > 0].index
        frac = (por_t / dias)[activos]
        out[nombre] = {
            "celdas_miembro_dia": int(mm.sum()), "celdas_nan": int(total), "pct_nan": 100 * total / mm.sum(),
            "pct_de_los_nan_en_tickers_vacios_>95%": 100 * por_t[activos][frac > 0.95].sum() / max(total, 1),
            "tickers_vacios_>95%": int((frac > 0.95).sum()),
            "tickers_con_huecos_1-95%": int(((frac > 0.01) & (frac <= 0.95)).sum()),
            "pct_nan_por_dia_min_mediana_max": [100 * float(x) for x in (por_d.min(), por_d.median(), por_d.max())],
            "peores_dias_%": {str(k.date()): 100 * float(v) for k, v in (por_d - por_d.rolling(21, center=True, min_periods=1).median()).nlargest(8).items()},
        }
    # Huecos internos: NaN entre el primer y el último dato de cada ticker.
    v = todo.loc[INICIO:FIN].notna()
    dentro = v.cummax() & v[::-1].cummax()[::-1]
    h = dentro & ~v
    por_dia = h.sum(axis=1)
    por_tk = h.sum()
    out["all_huecos_internos"] = {
        "pct": 100 * float(h.to_numpy().sum() / dentro.to_numpy().sum()),
        "tickers_con_alguno": int((por_tk > 0).sum()),
        "pct_en_el_10%_de_tickers_peores": 100 * float(por_tk.nlargest(max(1, len(por_tk) // 10)).sum() / max(por_tk.sum(), 1)),
        "dias_con_mas_huecos": {str(k.date()): int(x) for k, x in por_dia.nlargest(10).items()},
        "mediana_huecos_por_dia": float(por_dia.median()),
    }
    r["p3"] = out


def p4_supervivencia(ds: Dataset, r: dict, lista: pd.DataFrame, m: pd.DataFrame, cierre: pd.DataFrame):
    out = {"miembros_historicos": int(m.shape[1])}
    hay = cierre.notna()
    cob = {}
    for y in range(2000, 2027):
        mm, hh = m[m.index.year == y], hay[hay.index.year == y]
        if len(mm):
            cob[y] = {"miembros_dia": round(float(mm.sum(axis=1).mean()), 1), "con_precio_%": 100 * float((mm & hh).to_numpy().sum() / mm.to_numpy().sum())}
    out["cobertura_por_anio"] = cob
    # Miembros que siguen hoy frente a los que salieron.
    hoy = m.iloc[-1]
    dias = m.sum()
    con = (m & hay).sum()
    frac = (con / dias).fillna(0)
    for nombre, sel in {"siguen_hoy": hoy, "salieron": ~hoy}.items():
        out[nombre] = {"n": int(sel.sum()), "sin_ningun_precio_siendo_miembros": int((frac[sel] == 0).sum()), "cobertura_media_%": 100 * float(frac[sel].mean())}
    v = m.loc[INICIO:FIN]
    faltan = [s for s in m.columns[v.any()] if con[s] == 0]
    out["miembros_desde_2018_sin_ningun_precio"] = faltan
    # Parte de esos huecos no son empresas desaparecidas, solo símbolos cambiados.
    arreglado, usados = hay.copy(), []
    for viejo, nuevo in RENOMBRADOS.items():
        if viejo not in m or frac[viejo] > 0.05:
            continue
        x = np.isfinite(ds.serie(nuevo, "close"))
        if x[m[viejo].to_numpy()].mean() > 0.5:
            arreglado[viejo] = x
            usados.append(f"{viejo}>{nuevo}")
    out["cobertura_si_se_siguen_los_cambios_de_simbolo_%"] = {
        "simbolos": usados,
        **{y: 100 * float((m & arreglado)[m.index.year == y].to_numpy().sum() / m[m.index.year == y].to_numpy().sum()) for y in range(2000, 2027) if (m.index.year == y).any()},
    }
    # Símbolo reciclado: hay precios, pero solo empiezan tras la última baja del índice.
    rec = []
    fin = lista.groupby("s")["fin"].max()
    for s in m.columns[(con == 0) & hay.any() & ~hoy]:
        primero = hay[s].idxmax()
        if primero > fin[s]:
            rec.append([s, str(fin[s].date()), str(primero.date())])
    out["simbolos_con_precios_solo_despues_de_salir"] = rec
    # Efecto de usar la lista de hoy hacia atrás (equiponderada, rebalanceo diario).
    ret = cierre.astype(float).pct_change(fill_method=None)
    # Series rotas: precios negativos o muchos saltos imposibles. Un salto aislado
    # puede ser real (MRNA, +177 % el 2026-08-19) y se conserva.
    rotas = m.columns[((cierre <= 0).sum() > 0) | (((ret.abs() > 0.4) & m).sum() > 20)]
    out["series_rotas_excluidas_del_calculo"] = list(rotas)
    ret[rotas] = np.nan
    ef = {}
    for nombre, desde in {"2018-2026": INICIO, "2008-2026": "2008-01-01"}.items():
        rr = ret.loc[desde:FIN]
        ayer = m.shift(1, fill_value=False).loc[desde:FIN]
        pit, act = rr.where(ayer).mean(axis=1), rr[m.columns[hoy]].mean(axis=1)
        ef[nombre] = {"composicion_de_cada_dia": cagr(pit), "lista_de_hoy_hacia_atras": cagr(act), "sesgo_pp_anio": 100 * (cagr(act) - cagr(pit))}
    out["efecto_lista_actual"] = ef
    r["p4"] = out


def p5_dividendos(ds: Dataset, r: dict, m: pd.DataFrame, cierre: pd.DataFrame, factor: pd.DataFrame):
    """Rentabilidad por dividendo implícita: cuánto sube el factor cada día."""
    c, f = cierre.astype(float), factor.astype(float)
    paso = f / f.shift(1) - 1
    # Ruido de redondeo fuera; un paso >20 % no es un dividendo ordinario.
    raro = paso.abs() > 0.20
    y = paso.where((paso > 1e-4) & ~raro, 0.0).where(c.notna() & c.shift(1).notna())
    ayer = m.shift(1, fill_value=False)
    out = {"anual_equiponderado_%": {}}
    for a in range(2010, 2027):
        yy = y[y.index.year == a].where(ayer[ayer.index.year == a])
        if len(yy):
            out["anual_equiponderado_%"][a] = 100 * float(yy.mean(axis=1).sum())
    v = y.loc[INICIO:FIN].where(ayer.loc[INICIO:FIN])
    out["media_2018_2026_%"] = 100 * float(v.mean(axis=1).sum() / (len(v) / SESIONES))
    neg = ((paso < -1e-3) & ayer).loc[INICIO:FIN]
    out["bajadas_de_factor_2018_2026"] = {"n": int(neg.to_numpy().sum()), "tickers": list(neg.columns[neg.any()][:25])}
    rr = (raro & ayer).loc[INICIO:FIN]
    out["pasos_de_factor_>20%"] = [[s, str(d.date()), float(paso.at[d, s])] for d, s in rr.stack()[lambda x: x].index][:25]
    # Las 292 de sp500_liquid: con y sin dividendos (la diferencia de 2,64 pp del cierre).
    try:
        li = ds.lista("sp500_liquid")["s"].unique()
    except FileNotFoundError:
        out["sp500_liquid"] = "no encuentro la lista"
    else:
        cl = ds.matriz(li, "close").loc[INICIO:FIN].astype(float)
        pl = cl / ds.matriz(li, "factor").loc[INICIO:FIN].astype(float)
        a_, b_ = (cagr(x.pct_change(fill_method=None).mean(axis=1)) for x in (cl, pl))
        out["sp500_liquid"] = {"con_dividendos": a_, "sin_dividendos": b_, "diferencia_pp": 100 * (a_ - b_), "dividendo_implicito_%": 100 * ((1 + a_) / (1 + b_) - 1)}
    for s in ["SPY", "KO", "JNJ", "AAPL", "MSFT"]:
        if ds.carpeta(s) is None:
            out[s] = "sin datos"
            continue
        fs = pd.Series(ds.serie(s, "factor"), ds.cal).astype(float)
        ps = pd.Series(ds.serie(s, "close"), ds.cal).astype(float) / fs
        d = (1 - fs.shift(1) / fs) * ps.shift(1)  # factor de Yahoo = 1 - D / cierre previo
        d = d.where(d > ps * 1e-4)
        out[s] = {str(a): [round(float(d[d.index.year == a].sum()), 3), int(d[d.index.year == a].count())] for a in (2019, 2021, 2023, 2024, 2025)}
    r["p5"] = out


def extra_calidad(ds: Dataset, r: dict, m: pd.DataFrame, cierre: pd.DataFrame):
    cal = ds.cal
    out = {
        "primera": str(cal[0].date()), "ultima": str(cal[-1].date()), "sesiones": len(cal),
        "fechas_duplicadas": int(cal.duplicated().sum()), "ordenado": bool(cal.is_monotonic_increasing),
        "fines_de_semana": int((cal.dayofweek >= 5).sum()),
        "sesiones_por_anio": {int(k): int(v) for k, v in pd.Series(1, cal).groupby(cal.year).sum().items()},
    }
    dentro = m & cierre.notna()
    cols = m.columns
    ohlc = {c: ds.matriz(cols, c) for c in ("open", "high", "low")}
    tol = 1 + 1e-4
    mal = (ohlc["high"] * tol < ohlc["low"]) | (ohlc["high"] * tol < cierre) | (ohlc["low"] > cierre * tol) | (ohlc["high"] * tol < ohlc["open"]) | (ohlc["low"] > ohlc["open"] * tol)
    mal &= dentro
    out["ohlc_incoherentes"] = {"n": int(mal.to_numpy().sum()), "tickers": mal.sum()[lambda x: x > 0].nlargest(10).to_dict()}
    out["cierres_<=0"] = int(((cierre <= 0) & dentro).to_numpy().sum())
    ret = cierre.astype(float).pct_change(fill_method=None)
    g = ret.where(m & m.shift(1, fill_value=False))
    s = g.stack()
    s = s[s.abs() > 0.4]
    out["saltos_>40%_siendo_miembro"] = {"n": len(s), "desde_2018": [[t, str(d.date()), round(float(x), 3)] for (d, t), x in s.items() if d >= pd.Timestamp(INICIO)]}
    # ¿$change es la variación de $close (con dividendos) o la del precio (sin ellos)?
    ch = ds.matriz(cols, "change").astype(float)
    precio = cierre.astype(float) / ds.matriz(cols, "factor").astype(float)
    rp = precio.pct_change(fill_method=None)
    ex = ((ret - rp).abs() > 1e-3) & dentro & ch.notna()  # días con dividendo
    out["change_en_dias_con_dividendo"] = {
        "n": int(ex.to_numpy().sum()),
        "igual_al_precio_%": 100 * float((((ch - rp).abs() < 1e-4) & ex).to_numpy().sum() / max(ex.to_numpy().sum(), 1)),
        "igual_a_close_%": 100 * float((((ch - ret).abs() < 1e-4) & ex).to_numpy().sum() / max(ex.to_numpy().sum(), 1)),
    }
    dif = ((ch - rp).abs() > 0.01) & dentro
    out["change_distinto_del_precio"] = {"n": int(dif.to_numpy().sum()), "tickers": dif.sum()[lambda x: x > 0].nlargest(10).to_dict()}
    igual = (cierre.diff() == 0) & dentro
    run5 = np.logical_and.reduce([igual.shift(k, fill_value=False).to_numpy() for k in range(5)])
    out["cierre_repetido_5_dias"] = {"n": int(run5.sum()), "tickers": [c for c, x in zip(cols, run5.any(0)) if x][:20]}
    r["calidad"] = out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--datos", type=Path, default=DATOS)
    ap.add_argument("--sintetico", action="store_true", help="solo el test de respuesta conocida")
    ap.add_argument("--json", type=Path, help="guarda las cifras en este fichero")
    a = ap.parse_args()
    if not test_sintetico():
        return 1
    if a.sintetico:
        return 0
    ds = Dataset(a.datos.expanduser())
    lista = ds.lista("sp500")
    m = ds.pertenencia(lista)
    cierre, factor = ds.matriz(m.columns, "close"), ds.matriz(m.columns, "factor")
    todo = ds.matriz([s.upper() for s in ds.dirs], "close").loc[INICIO:FIN]
    r: dict = {"datos": str(ds.raiz), "carpetas_en_features": len(ds.dirs), "listas": {p.stem: sum(1 for _ in p.open()) for p in sorted((ds.raiz / "instruments").glob("*.txt"))}}
    p1_campos(ds, r)
    p2_historia(ds, r, todo, m)
    p3_huecos(ds, r, todo, m, cierre)
    p4_supervivencia(ds, r, lista, m, cierre)
    p5_dividendos(ds, r, m, cierre, factor)
    extra_calidad(ds, r, m, cierre)
    txt = json.dumps(r, ensure_ascii=False, indent=1, default=float)
    print(txt)
    if a.json:
        a.json.write_text(txt, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
