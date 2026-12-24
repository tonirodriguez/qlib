#!/usr/bin/env python
"""Diagnóstico de los universos extra. Solo lee: no modifica ningún dato.

Uso: python scripts/check_extra_universes.py
Muestra los saltos de más del 40 %, los miembros del EURO STOXX 50 sin datos
en cada año y listados alternativos para las series incompletas.
"""
import pandas as pd

import build_extra_universes as b

KNOWN = {(r[0], r[2]) for r in b._rows(b.FIXES, 4) if r[1] == "ok"}
CODES = {r["code"]: r["yahoo"] for k in b.DATASETS for r in b.load_universe(k)}

print("== Saltos sin explicar (dos sesiones antes y después)")
for kind in b.DATASETS:
    for f in sorted((b.CACHE / kind).glob("*.csv")):
        d = pd.read_csv(f)
        for i in d.index[d["change"].abs() > 0.4]:
            if (CODES.get(f.stem), d.date[i][:10]) in KNOWN:
                continue
            w = d.loc[max(i - 2, 0) : i + 2]
            print(
                f"{f.stem:<8} {d.date[i]} {d.change[i]:+.0%}  factor {d.factor[i - 1]:.3f}->{d.factor[i]:.3f}  cierres",
                *w["close"].round(2),
            )

print("== Miembros sin datos a cierre de año")
hist = b.stoxx_history()
for y in range(2000, 2026):
    day, out = f"{y}-12-31", []
    for m, spans in hist.items():
        if m.endswith("*") or not any(s <= day <= e for s, e in spans):
            continue
        f = b.CACHE / "stocks" / (m.replace(".", "_").replace("-", "_") + ".csv")
        dates = pd.read_csv(f)["date"] if f.exists() else None
        if dates is None:
            out.append(f"{m} (sin fichero)")
        elif dates.iloc[0] > day or dates.iloc[-1] < f"{y}-12-20":
            out.append(f"{m} (de {dates.iloc[0]} a {dates.iloc[-1]})")
    print(y, out)

print("== Listados alternativos en Yahoo (primera sesión y divisa)")
from yahooquery import Ticker, search

for query in ("Ahold Delhaize", "Unilever", "Unibail-Rodamco-Westfield", "Cocoa"):
    try:
        quotes = search(query, quotes_count=30, news_count=0).get("quotes", [])
    except Exception as e:
        print(f"{query}: ERROR {type(e).__name__} {e}")
        continue
    print(query)
    for q in quotes:
        sym = q.get("symbol", "")
        if q.get("quoteType") not in ("EQUITY", "FUTURE"):
            continue
        try:
            t = Ticker(sym)
            r = t.history(period="max", interval="1d")
            if not isinstance(r, pd.DataFrame) or not len(r):
                raise ValueError("sin datos")
            dates = r.reset_index()["date"].astype(str).str[:10]
            info = t.price.get(sym, {})
            print(f"  {sym:<12}{dates.iloc[0]}  {len(r):>6} sesiones  {info.get('currency')}  {info.get('longName') or info.get('shortName')}")
        except Exception as e:
            print(f"  {sym:<12}{type(e).__name__}: {e}")
