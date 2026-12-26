#!/usr/bin/env python3
"""La fase de retirada (de los 67 en adelante) en euros, con los ETFs UCITS de `comparar_estrategias_eur.py`.

Mismo método que la sección 12 de `permanent_portfolio.ipynb`: 100.000 EUR a los 67, cada mes se
retira 1/12 de la retirada anual ajustada por el IPCA de España, vendiendo de todas las patas en
proporción, y una vez al año se vuelve al peso objetivo. Cada orden paga la comisión de IBKR en
Xetra, también las ventas para retirar.

Dos cálculos:
  histórico  : lo que habría pasado empezando en 2008 (sin Cartera Permanente) o en 2009. Es una sola historia
  remuestreo : 25 años formados con bloques de 12 meses seguidos, elegidos al azar, de rentabilidades
               mensuales REALES. Los mismos meses para todas las patas. Tres versiones:
                 tal cual          : las rentabilidades del periodo
                 prudente          : se resta (o suma) una constante a cada pata para que la bolsa rinda
                                     un 4 % real anual y todo lo demás un 0 %
                 prudente estricta : igual, pero ninguna pata mejora su resultado histórico

El remuestreo es un modelo, no una probabilidad real: hereda un periodo bueno y con pocos bloques
independientes. Sin horquilla, impuestos ni otras rentas.

Uso:
    python work/estrategias/retirada_eur.py
    python work/estrategias/retirada_eur.py --paths 10000 --years 25 --capitales 77379 71203
"""
from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

import comparar_estrategias_eur as eur
from permanent_portfolio import load_cpi

CAPITAL_67 = 100_000.0
RATES = (0.03, 0.04, 0.05, 0.06)
BLOCK, SEED = 12, 42
REAL_STOCK, REAL_REST = 0.04, 0.0                      # rentabilidad real anual de las versiones prudentes
VERSIONS = ("tal cual", "prudente", "prudente estricta")
SAMPLES = {"2008": "crisis", "2009": "principal"}      # muestras de comparar_estrategias_eur.py


def portfolios(stock: str, pp=()) -> dict:
    """Carteras y pesos. La Cartera Permanente, solo si hay datos de sus cuatro patas."""
    out = {"100 % bolsa mundial": {stock: 1.0},
           "60/40 (renta fija corta)": {stock: 0.6, eur.SHORT: 0.4},
           "40/60 (renta fija corta)": {stock: 0.4, eur.SHORT: 0.6},
           "40/60 (todos los plazos)": {stock: 0.4, eur.BROAD: 0.6}}
    if pp:
        out["Cartera Permanente"] = {a: 0.25 for a in pp}
    return out


def order_fee(amount: np.ndarray) -> np.ndarray:
    """Comisión de cada orden: la de `commission("xetra")`, para muchas órdenes a la vez."""
    return np.where(amount > 1e-9, np.maximum(3.0, 0.0005 * amount), 0.0)


def simulate(ret: np.ndarray, weights, rate: float, index: np.ndarray | None = None,
             capital: float = CAPITAL_67) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Retirada en muchas trayectorias. `ret`: (trayectorias, meses, patas).

    `index`: nivel de precios de cada mes respecto al primero; sin él, todo está en euros reales.
    Devuelve el capital al cierre de cada mes, el mes en que se agota (-1 si aguanta) y las comisiones.
    Se agota el primer mes en que no se puede pagar la retirada completa y su comisión.
    """
    n, months, _ = ret.shape
    w = np.asarray(weights, float)
    index = np.ones(months) if index is None else index
    value = np.tile(w * capital, (n, 1))
    curve, out, fees = np.zeros((n, months)), np.full(n, -1), np.zeros(n)
    for t in range(months):
        total = value.sum(axis=1)
        pay = capital * rate / 12 * index[t]
        share = np.divide(value, total[:, None], out=np.zeros_like(value), where=total[:, None] > 0)
        fee = order_fee(pay * share).sum(axis=1)
        broke = (out < 0) & (total < pay + fee)
        out[broke] = t
        alive = out < 0
        fees += fee * alive
        value = share * (total - pay - fee)[:, None] * alive[:, None] * (1 + ret[:, t])
        if t > 0 and t % 12 == 0:                       # como en el notebook
            total = value.sum(axis=1)
            fee = order_fee(np.abs(total[:, None] * w - value)).sum(axis=1)
            fees += fee
            value = np.maximum(total - fee, 0)[:, None] * w
        curve[:, t] = value.sum(axis=1)
    return curve, out, fees


def max_rate(ret: np.ndarray, weights, index: np.ndarray) -> float:
    """Tasa más alta que no agota el capital en esa historia (bisección)."""
    lo, hi = 0.0, 0.30
    for _ in range(24):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if simulate(ret, weights, mid, index)[1][0] < 0 else (lo, mid)
    return lo


def monthly(ret: pd.DataFrame, cpi: pd.Series) -> tuple[pd.DataFrame, pd.Series]:
    """Rentabilidad nominal de cada mes natural e IPCA del mes (el último publicado, si aún falta)."""
    month = ret.index.to_period("M")
    ret_m = (1 + ret.fillna(0)).groupby(month).prod() - 1
    level = cpi.dropna()
    return ret_m, level.set_axis(level.index.to_period("M")).reindex(ret_m.index).ffill()


def real_months(ret_m: pd.DataFrame, level: pd.Series) -> pd.DataFrame:
    """Rentabilidad real mensual, sin el primer mes ni el último, que pueden estar incompletos."""
    return ((1 + ret_m).div(level / level.shift(), axis=0) - 1).iloc[1:-1]


def annual(x: np.ndarray) -> np.ndarray:
    return np.prod(1 + x, axis=0) ** (12 / len(x)) - 1


def shift_to(x: np.ndarray, target: float) -> float:
    """Constante mensual que hay que restar para que la rentabilidad anual compuesta sea `target`."""
    lo, hi = -0.05, 0.05
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if annual(x - mid) > target else (lo, mid)
    return (lo + hi) / 2


def adjust(real: pd.DataFrame, stock: str, version: str) -> pd.DataFrame:
    if version == "tal cual":
        return real
    cut = {c: shift_to(real[c].to_numpy(), REAL_STOCK if c == stock else REAL_REST) for c in real}
    if version == "prudente estricta":
        cut = {c: max(k, 0.0) for c, k in cut.items()}
    return real - pd.Series(cut)


def block_index(n_months: int, paths: int, years: int, seed: int = SEED) -> np.ndarray:
    """Meses de cada trayectoria: bloques de 12 seguidos. Circular: así todos los meses pesan lo mismo."""
    start = np.random.default_rng(seed).integers(0, n_months, (paths, years * 12 // BLOCK))
    return ((start[:, :, None] + np.arange(BLOCK)) % n_months).reshape(paths, -1)


def bootstrap(real: pd.DataFrame, carteras: dict, idx: np.ndarray) -> pd.DataFrame:
    rows = []
    for name, w in carteras.items():
        paths = real[list(w)].to_numpy()[idx]
        for rate in RATES:
            curve, out, _ = simulate(paths, list(w.values()), rate)
            rows.append({"cartera": name, "tasa %": 100 * rate, "se agota %": 100 * (out >= 0).mean(),
                         "P10 real": np.percentile(curve[:, -1], 10), "mediana real": np.median(curve[:, -1])})
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser(description="Fase de retirada en euros, desde los 67")
    ap.add_argument("--muestra", default="2008", choices=list(SAMPLES), help="año en que empiezan los datos")
    ap.add_argument("--paths", type=int, default=10_000, help="trayectorias del remuestreo")
    ap.add_argument("--years", type=int, default=25, help="años del remuestreo")
    ap.add_argument("--capitales", type=float, nargs="*", default=[77_379, 71_203],
                    help="capital real a los 67 para la tabla de rentas (medianas de §3.7: 60/40 y glide path)")
    args = ap.parse_args()

    _, stock, pp = eur.SAMPLES[SAMPLES[args.muestra]]
    ret, _ = eur.load_eur(SAMPLES[args.muestra])
    ret_m, level = monthly(ret, load_cpi(eur.CPI["es"]))
    carteras, index = portfolios(stock, pp), (level / level.iloc[0]).to_numpy()
    print(f"Histórico: {ret.index[0]:%Y-%m-%d} a {ret.index[-1]:%Y-%m-%d}, {len(ret_m)} meses "
          f"({len(ret_m) / 12:.1f} años), una sola historia | IPCA: +{100 * (index[-1] - 1):.1f} % | {CAPITAL_67:,.0f} EUR")
    rows = []
    for name, w in carteras.items():
        r = ret_m[list(w)].to_numpy()[None]
        for rate in RATES:
            curve, out, fees = simulate(r, list(w.values()), rate, index)
            rows.append({"cartera": name, "tasa %": 100 * rate, "final": curve[0, -1],
                         "final real": curve[0, -1] / index[-1], "mínimo real": (curve[0] / index).min(),
                         "mes del mínimo": str(ret_m.index[(curve[0] / index).argmin()]),
                         "se agota": "no" if out[0] < 0 else str(ret_m.index[out[0]]), "comisiones": fees[0]})
    print(pd.DataFrame(rows).round(0).to_string(index=False))
    print("Tasa máxima que aguantó (no sirve para planificar):",
          {k: f"{100 * max_rate(ret_m[list(w)].to_numpy()[None], list(w.values()), index):.1f} %" for k, w in carteras.items()})

    real = real_months(ret_m, level)
    idx = block_index(len(real), args.paths, args.years)
    print(f"\nRemuestreo: {args.paths:,} trayectorias de {args.years} años, bloques de {BLOCK} meses de "
          f"{real.index[0]} a {real.index[-1]} ({len(real)} meses, {len(real) / BLOCK:.0f} bloques independientes), semilla {SEED}")
    for version in VERSIONS:
        x = adjust(real, stock, version)
        print(f"\n{version}. Rentabilidad real anual de cada pata (%):",
              dict(zip(x.columns, (100 * annual(x.to_numpy())).round(2).tolist())))
        print(bootstrap(x, carteras, idx).round(1).to_string(index=False))

    print("\nRenta mensual bruta, en euros de hoy, según el capital real a los 67:")
    print(pd.DataFrame({f"{c:,.0f} EUR": {f"{100 * r:.0f} %": c * r / 12 for r in RATES} for c in args.capitales}).round(0).to_string())


if __name__ == "__main__":
    main()
