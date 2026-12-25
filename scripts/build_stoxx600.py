#!/usr/bin/env python3
"""Dataset de Qlib con el STOXX Europe 600 y su composición histórica, en euros.

Uso:
  pip install pdfplumber
  python scripts/build_stoxx600.py              # listas de STOXX, símbolos, precios y dataset
  python scripts/build_stoxx600.py --only-data  # sin volver a mirar listas ni símbolos
  python scripts/build_stoxx600.py --cached     # además, sin bajar los precios que ya tenga

Crea ~/.qlib/qlib_data/eu600_data con estas listas:
  stoxx600_pit     en cada fecha, los miembros de ese día (backtest)
  stoxx600_liquid  de ellos, los 300 más negociados en los tres meses anteriores (backtest)
  stoxx600_ever    todas las que han pasado por el índice, en continuo (entrenar y analizar)
  stoxx600         las actuales
EXSA_DE (ETF del índice, con dividendos) sirve de benchmark y no está en ninguna de ellas.

Si se corta, vuelve a lanzarlo: los precios bajados hoy no se repiten.
"""
import argparse
import sys
import time
from datetime import date

import numpy as np
import pandas as pd

import build_extra_universes as b
import stoxx600_members as m

OUT = b.BASE / "eu600_data"
PRICES = m.CACHE / "precios"
START = "2000-01-01"
LIQUID = 300
BENCHMARK = "EXSA.DE"

# Salieron de su bolsa europea, pero la misma empresa sigue cotizando en otra.  RIC | Yahoo
RELISTED = """
CRH.L|CRH
FLTRF.L|FLUT
FERG.L|FERG
FTI.PA|FTI
CNHI.MI|CNH
INDV.L|INDV
AMRZ.S|AMRZ
TIGOsdb.ST|TIGO
UNA.AS|ULVR.L
BHPB.L|BHP.L
TUIT.L|TUI1.DE
LUN.CO|HLUN-B.CO
MS.MI|MFEB.MI
BAMN.AS|BAMNB.AS
WISEa.L|WISE.L
"""
# Encontradas por nombre o por RIC y dadas por buenas. Las demás bajas sin ISIN se descartan
ACCEPT = set("CO.PA NCC-B.ST SHA0.DE CPI.L UN0.DE AMS.SW TIT.MI ARYN.SW KMAR.OL SUNB.L OMU.L LIN.DE XTB.WA IGG.L SAGA-B.ST REC.MI".split())
REJECT = {("LING.DE", "LIN.DE")}  # Linde AG no es Linde plc
# Mismo formato que FIXES en build_extra_universes.py. En las escisiones y ampliaciones Yahoo ajusta solo
# los últimos días anteriores, así que el salto falso aparece unas sesiones antes de la fecha real
b.FIXES += """HOLN.SW|level|2025-06-16|escisión de Amrize
HIAB.HE|level|2024-06-24|escisión de Kalmar
ORSTED.CO|level|2025-09-08|ampliación de capital con derechos
PTEC.L|level|2025-05-08|dividendo extraordinario de 5,73 euros
LIN.DE|start|2018-10-31|serie anterior incoherente
ROSE.L|start|2025-03-03|serie anterior incoherente
ABVX.PA|ok|2026-06-02|resultados clínicos
AVOL.SW|ok|2020-03-12|covid
BMPS.MI|ok|2016-01-21|crisis bancaria italiana
CPI.L|ok|2018-01-31|aviso de resultados
EMBRAC-B.ST|ok|2023-05-24|ruptura de un acuerdo
ETE.AT|ok|2015-12-04|recapitalización
GLJ.DE|ok|2020-09-16|informe de un bajista
HFG.DE|ok|2024-03-08|aviso de resultados
OCDO.L|ok|2018-05-17|acuerdo con Kroger
ROR.L|ok|2026-07-16|opa de ABB
RR.L|ok|2020-11-09|vacuna del covid
SBB-B.ST|ok|2023-06-02|crisis de deuda
TLW.L|ok|2019-12-09|aviso de producción
VANQ.L|ok|2017-08-22|aviso de resultados
WLN.PA|ok|2023-10-25|aviso de resultados
"""
# Última fecha fiable de una serie.  Yahoo: fecha
END = {"ATO.PA": "2024-11-11"}  # después, ampliación masiva y agrupación de acciones
CURRENCY = {"L": "GBp", "SW": "CHF", "ST": "SEK", "CO": "DKK", "OL": "NOK", "WA": "PLN", "PR": "CZK"}


def code_of(symbol):
    return symbol.replace("=", "_").replace(".", "_").replace("-", "_").upper()


def next_weekday(d):
    return d + pd.offsets.BDay(1)


def spans(present, dates):
    """[(entrada, salida)] a partir de las listas en que aparece.

    Un cambio cuenta desde el día laborable siguiente a la lista que lo muestra: nunca antes de saberse.
    """
    out, start = [], None
    for d in dates:
        if d in present and start is None:
            start = next_weekday(d)
        elif d not in present and start is not None:
            out.append((start, next_weekday(d) - pd.Timedelta(days=1)))
            start = None
    if start is not None:
        out.append((start, pd.Timestamp(b.FOREVER)))
    return out


def load_symbols():
    """(símbolo de Yahoo -> listas en que fue miembro), listas, tabla larga y empresas sin precios."""
    long = pd.read_csv(m.OUT / "miembros.csv", parse_dates=["date"], dtype={"key": str})
    res = pd.read_csv(m.OUT / "prueba_yahoo.csv", dtype={"key": str})
    dates = sorted(long["date"].unique())
    current = set(long[long["date"] == dates[-1]]["key"])
    relisted = dict(x.split("|") for x in RELISTED.split())
    symbol, doubtful = {}, []
    for r in res.itertuples():
        good = r.estado in ("ok", "parcial")
        if good and r.via == "ISIN":
            symbol[r.key] = r.yahoo
        elif good and ((r.key in current and r.via == "nombre") or r.yahoo in ACCEPT) and (r.ric, r.yahoo) not in REJECT:
            symbol[r.key] = r.yahoo
            doubtful.append(f"{r.empresa} -> {r.yahoo} ({r.nombre_yahoo})")
        elif r.ric in relisted:
            symbol[r.key] = relisted[r.ric]
    members = {}
    for key, d in long.groupby("key")["date"]:
        if key in symbol:
            members.setdefault(symbol[key], set()).update(d)
    names = long.sort_values("date").groupby("key")["name"].last()
    return members, dates, long, doubtful, sorted(names[~names.index.isin(symbol)])


def currencies(symbols):
    """Divisa de cada símbolo según Yahoo; si no responde, la habitual de su bolsa."""
    from yahooquery import Ticker

    out = {}
    for i in range(0, len(symbols), 100):
        part = symbols[i : i + 100]
        try:
            info = Ticker(part).price
        except Exception:
            info = {}
        for s in part:
            p = info.get(s) if isinstance(info, dict) else None
            cur = p.get("currency") if isinstance(p, dict) else None
            tail = s.rpartition(".")[2] if "." in s else "US"
            out[s] = cur or CURRENCY.get(tail, "USD" if tail == "US" else "EUR")
        time.sleep(1)
    return out


def autofix(df):
    """Errores típicos de Yahoo: precios disparados unos pocos días y cambios de escala de 100 (peniques y libras)."""
    df, notes = df.copy(), []
    ref = df["close"].rolling(11, center=True, min_periods=6).median()
    bad = (df["close"] > 3 * ref) | (df["close"] < ref / 3)
    if bad.any():
        notes.append(f"{int(bad.sum())} precios disparados quitados")
        df = df[~bad].reset_index(drop=True)
    step = df["close"] / df["close"].shift()
    for i in df.index[(step.between(60, 160)) | (step.between(1 / 160, 1 / 60))]:
        k = 100.0 if step[i] > 1 else 0.01
        df.loc[df.index < i, ["open", "high", "low", "close"]] *= k
        notes.append(f"{df['date'][i]:%Y-%m-%d} cambio de escala x100")
    df["change"] = df["close"].pct_change()
    return df, notes


def fix(df, symbol):
    """Todas las correcciones. Se puede repetir sin efecto."""
    df, notes = b.repair(df, symbol)
    df = df[df["date"] <= END.get(symbol, b.FOREVER)].reset_index(drop=True)
    df, more = autofix(df)
    return df, notes + more


def prices(symbol, currency, cached=False):
    """Serie en euros desde START. Usa la copia de hoy (o cualquiera, con cached), y la anterior si falla la descarga."""
    path = PRICES / f"{code_of(symbol)}.csv"
    old = pd.read_csv(path, parse_dates=["date"]) if path.exists() else None
    if old is not None:
        fresh = cached or date.fromtimestamp(path.stat().st_mtime) == date.today()
        old, notes = fix(old, symbol)
        if fresh:
            return old, notes
    try:
        df, _ = b.clean(b.fetch(symbol))
        if df.empty:
            raise RuntimeError("sin sesiones válidas")
        df, notes = fix(df, symbol)
        if currency != "EUR":
            cur, div = {"GBp": ("GBP", 100), "GBX": ("GBP", 100)}.get(currency, (currency, 1))
            df = b.to_eur(df, cur, div)
        df = df[df["date"] >= START].reset_index(drop=True)
        if df.empty:
            raise RuntimeError(f"sin datos desde {START}")
        if old is not None and len(df) < 0.9 * len(old):
            raise RuntimeError(f"histórico recortado ({len(df)} filas, antes {len(old)})")
    except Exception as e:
        print(f"  AVISO {symbol}: {type(e).__name__} {e}" + ("; uso la copia anterior" if old is not None else "; se omite"), flush=True)
        return old, []
    df.to_csv(path, index=False)
    time.sleep(0.3)
    return df, notes


def liquid_spans(data, members, dates):
    """Los LIQUID miembros más negociados en cada lista, con datos anteriores a ella (mediana de 63 sesiones)."""
    value = pd.DataFrame({s: (df.set_index("date")["close"] * df.set_index("date")["volume"]) for s, df in data.items()}).sort_index()
    top = {}
    for d in dates:
        ms = [s for s in data if d in members.get(s, ())]
        med = value.loc[value.index < d, ms].tail(63).median()
        for s in med.dropna().nlargest(LIQUID).index:
            top.setdefault(s, set()).add(d)
    return {s: spans(ds, dates) for s, ds in top.items()}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only-data", action="store_true", help="no actualiza listas ni símbolos")
    ap.add_argument("--cached", action="store_true", help="como --only-data, pero sin bajar los precios que ya tenga")
    a = ap.parse_args()
    if not (a.only_data or a.cached):
        m.lists()
        m.yahoo(0)
    PRICES.mkdir(parents=True, exist_ok=True)
    members, dates, long, doubtful, missing = load_symbols()
    symbols = sorted(members)
    print(f"\n=== Precios: {len(symbols)} símbolos, en euros desde {START}", flush=True)
    cur = currencies(symbols)
    print("Divisas:", pd.Series(cur).value_counts().to_dict(), flush=True)
    data, fixed = {}, []
    for i, s in enumerate([*symbols, BENCHMARK], 1):
        df, notes = prices(s, cur.get(s, "EUR"), a.cached)
        if df is not None:
            data[s] = df
        if notes:
            fixed.append(f"{s}: " + "; ".join(notes))
        if i % 50 == 0:
            print(f"  {i} de {len(symbols) + 1}", flush=True)
    if BENCHMARK not in data or len(data) < 0.9 * len(symbols):
        raise SystemExit(f"ERROR: solo {len(data)} de {len(symbols) + 1} símbolos tienen datos. No se toca {OUT}")

    # Calendario: días en que abre al menos el 30 % de los valores que cotizan entonces
    has = pd.DataFrame({s: df.set_index("date")["close"].notna() for s, df in data.items()}).sort_index()
    alive = pd.DataFrame({s: (has.index >= df["date"].iloc[0]) & (has.index <= df["date"].iloc[-1]) for s, df in data.items()}, index=has.index)
    share = has.eq(True).sum(axis=1) / alive.sum(axis=1)
    days = set(share.index[share >= 0.3])
    for s, df in data.items():
        df = df[df["date"].isin(days)].reset_index(drop=True)
        df["change"] = df["close"].pct_change()
        data[s] = df

    stocks = {s: df for s, df in data.items() if s != BENCHMARK or s in members}
    liquid = liquid_spans(stocks, members, dates)
    recs = []
    for s in stocks:
        groups = {"stoxx600_ever": b.ALWAYS, "stoxx600_pit": spans(members[s], dates)}
        if s in liquid:
            groups["stoxx600_liquid"] = liquid[s]
        if dates[-1] in members[s]:
            groups["stoxx600"] = b.ALWAYS
        recs.append(dict(yahoo=s, code=code_of(s), groups=groups))
    recs.append(dict(yahoo=BENCHMARK, code=code_of(BENCHMARK), groups={"benchmark": b.ALWAYS}))
    codes = [r["code"] for r in recs]
    assert len(codes) == len(set(codes)), "Hay códigos repetidos"
    cal, lists = b.write_dataset({code_of(s): df for s, df in data.items()}, recs, OUT)
    path = OUT / "instruments/all.txt"  # el benchmark no es un valor: fuera de «all»
    path.write_text("".join(x for x in path.read_text().splitlines(True) if not x.startswith(code_of(BENCHMARK) + "\t")))

    print(f"\nDataset: {OUT}  ({cal[0]:%Y-%m-%d} a {cal[-1]:%Y-%m-%d})")
    for name in ("stoxx600_pit", "stoxx600_liquid", "stoxx600_ever", "stoxx600"):
        print(f"  {name:<16}{len({c for c, _, _ in lists[name]}):>4} instrumentos")
    print("\nMiembros con precios en la última lista de cada año:")
    size = long.groupby("date")["key"].nunique()
    pit = pd.DataFrame(lists["stoxx600_pit"], columns=["code", "a", "b"])
    for _, d in pd.Series(dates).groupby(pd.DatetimeIndex(dates).year).max().items():
        t = min(next_weekday(d), cal[-1])
        n = pit[(pit["a"] <= t + pd.Timedelta(days=4)) & (pit["b"] >= t)]["code"].nunique()
        print(f"  {d:%Y-%m-%d}  {n} de {size[d]}  ({100 * n / size[d]:.0f} %)")
    own = set(symbols)
    lost = [r["yahoo"] for r in b.load_universe("stocks") if "eurostoxx50" in r["groups"] and r["yahoo"] not in own]
    print("Control: miembros actuales del EURO STOXX 50 que no aparecen aquí:", ", ".join(lost) or "ninguno")
    print(f"\nEncontradas por nombre, a revisar ({len(doubtful)}):", *doubtful, sep="\n  ")
    print(f"\nCorrecciones automáticas ({len(fixed)}):", *fixed, sep="\n  ")
    print("\nSaltos de más del 40 % mientras eran miembros, a revisar:")
    real = {(sym, day) for sym, kind, day, _ in b._rows(b.FIXES, 4) if kind == "ok"}
    for s, df in stocks.items():
        for i in df.index[df["change"].abs() > 0.4]:
            d = df["date"][i]
            if (s, f"{d:%Y-%m-%d}") not in real and any(x <= d <= y for x, y in spans(members[s], dates)):
                near = " ".join(f"{x:.2f}" for x in df["close"][max(i - 2, 0) : i + 3])
                print(f"  {s:<12}{d:%Y-%m-%d}  {df['change'][i]:+.0%}  {near}")
    print(f"\nSin precios ({len(missing)}):", ", ".join(missing))


if __name__ == "__main__":
    sys.exit(main())
