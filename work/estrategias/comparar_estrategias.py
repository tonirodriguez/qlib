#!/usr/bin/env python3
"""Todas las estrategias de Plan_Jubilación.md con el mismo método, en ventanas de 9 años.

Mismo capital, mismas ventanas (una por mes de entrada), mismas comisiones y mismo CPI para:
100 % SPY, 60/40 fijo, glide path 60/40 -> 40/60 y Cartera Permanente (PP). El 60/40 y el
glide path se calculan dos veces: con bonos largos (TLT) y con letras del Tesoro (BIL).

60/40 y glide path salen de `glide_path.py`. El PP se revisa en cada aniversario de la
entrada, como ellos, y además cuando una pata sale de la banda 15-35 %. Las limitaciones son
las de `glide_path.py`: en USD, sin horquilla, impuestos ni aportaciones, y con ventanas muy
solapadas.

Con `--cash SHY`, la pata corta pasa de letras del Tesoro (BIL) a deuda a 1-3 años (SHY), con las
mismas ventanas. `--spread` añade media horquilla, en puntos básicos, a cada orden de rebalanceo.

Uso:
    python work/estrategias/comparar_estrategias.py
    python work/estrategias/comparar_estrategias.py --cost fixed --capital 50000
    python work/estrategias/comparar_estrategias.py --cash SHY --spread 5
"""
from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

import glide_path as gp
import permanent_portfolio as ppf
from permanent_portfolio import ASSETS, BAND_HIGH, BAND_LOW, TARGET, commission, load_cpi, load_data

SPY, PP = "100 % SPY", "PP"
BONDS = ("TLT", "BIL")
LAST_YEARS = 3          # tramo final (de los 64 a los 67) en el que se mide aparte la caída
METRICS = (("Rentabilidad nominal (% anual)", "CAGR %", 2),        # título ({} = divisa), columna y decimales
           ("Rentabilidad real (% anual)", "CAGR real %", 2),
           ("Capital final nominal ({})", "final", 0),
           ("Capital final real ({} del mes de entrada)", "final real", 0),
           ("Caída máxima dentro de la ventana (%)", "MaxDD %", 2),
           (f"Caída máxima en los últimos {LAST_YEARS} años (%)", "MaxDD final %", 2))


def simulate_pp(ret: pd.DataFrame, price: pd.DataFrame, rebal_idx, cost: str,
                capital: float) -> tuple[np.ndarray, float]:
    """PP en una ventana: 25 % por pata, bandas 15-35 % y revisión en cada aniversario."""
    r, p, review = ret.to_numpy(), price.to_numpy(), set(rebal_idx)
    equity = np.empty(len(r))
    equity[0] = capital
    value, fees = np.full(r.shape[1], capital * TARGET), 0.0
    for i in range(1, len(r)):
        value = value * (1 + r[i])
        total = value.sum()
        w = value / total
        if i in review or w.min() < BAND_LOW or w.max() > BAND_HIGH:
            shares = np.abs(total * TARGET - value) / p[i]
            fee = sum(commission(cost, s, q) for s, q in zip(shares, p[i]) if s > 0)
            fees += fee
            total -= fee
            value = np.full(len(value), total * TARGET)
        equity[i] = total
    return equity, fees


def compare(ret: pd.DataFrame, price: pd.DataFrame, cpi: pd.Series, cost: str = "fixed",
            capital: float = gp.CAPITAL, stock: str = gp.STOCK, bonds=BONDS, pp=tuple(ASSETS)) -> pd.DataFrame:
    """Una fila por ventana y estrategia, con las columnas de `glide_path.rolling` y dos más:
    el CAGR real y la caída máxima de los últimos `LAST_YEARS` años.

    `stock`, `bonds` y `pp` (las cuatro patas del PP, o vacío para omitirlo) permiten usar otros ETFs."""
    cols = list(dict.fromkeys([stock, *bonds, *pp]))
    ok = price[cols].notna().all(axis=1)
    ret, price = ret.loc[ok, cols], price.loc[ok, cols]
    if ret.iloc[1:].isna().any().any():
        raise ValueError(f"Faltan retornos de {cols}")

    month = ret.index.to_period("M").to_timestamp()
    level = cpi.dropna().reindex(month, method="ffill").to_numpy()       # FRED no publicó 2025-10
    paths = {"60/40 fijo": np.full(gp.YEARS + 1, gp.FIXED_WEIGHT), "Glide path": gp.glide_weights()}
    rows = []
    for i0, i1, anniv in gp.windows(ret.index):
        r, p = ret.iloc[i0:i1 + 1], price.iloc[i0:i1 + 1]
        curves = {f"100 % {stock}": (capital * np.cumprod(np.r_[1, 1 + r[stock].to_numpy()[1:]]), 0.0)}
        for bond in bonds:
            pair = [stock, bond]
            for name, w in paths.items():
                curves[f"{name} ({bond})"] = gp.simulate_window(r[pair], p[pair], w, anniv, cost, capital)
        if pp:
            curves[PP] = simulate_pp(r[list(pp)], p[list(pp)], anniv, cost, capital)
        for name, (eq, fees) in curves.items():
            real = eq[-1] * level[i0] / level[i1]
            rows.append({
                "inicio": ret.index[i0], "fin": ret.index[i1], "cartera": name,
                "final": eq[-1], "final real": real,
                "CAGR %": 100 * ((eq[-1] / capital) ** (1 / gp.YEARS) - 1),
                "CAGR real %": 100 * ((real / capital) ** (1 / gp.YEARS) - 1),
                "MaxDD %": 100 * gp.max_drawdown(eq),
                "MaxDD final %": 100 * gp.max_drawdown(eq[anniv[gp.YEARS - LAST_YEARS - 1]:]),
                "comisiones": fees,
            })
    return pd.DataFrame(rows)


def report(res: pd.DataFrame, bonds=BONDS, currency: str = "USD") -> None:
    """Tablas de resultados de `compare`."""
    for title, metric, dec in METRICS:
        print(f"\n{title.format(currency)}:")
        print(gp.summary(res, metric).round(dec).to_string())

    print("\nGlide path menos 60/40 fijo, con los mismos bonos (mediana; % de ventanas a favor):")
    for bond in bonds:
        for metric, unit in (("final", currency), ("MaxDD %", "pp"), ("MaxDD final %", "pp")):
            t = res.pivot(index="inicio", columns="cartera", values=metric)
            d = t[f"Glide path ({bond})"] - t[f"60/40 fijo ({bond})"]
            print(f"  {bond} {metric:14s} {d.median():+10,.2f} {unit:3s} ; {100 * (d > 1e-9).mean():.0f} %")


def main():
    ap = argparse.ArgumentParser(description="Compara todas las estrategias en ventanas de 9 años")
    ap.add_argument("--cost", default="fixed", choices=["fixed", "tiered", "lite"])
    ap.add_argument("--capital", type=float, default=gp.CAPITAL, help="capital inicial en USD")
    ap.add_argument("--cash", default="BIL", choices=["BIL", "SHY"], help="pata corta: letras del Tesoro o 1-3 años")
    ap.add_argument("--spread", type=float, default=0.0, help="media horquilla por orden, en puntos básicos (supuesto)")
    args = ap.parse_args()

    ppf.SPREAD_BP = args.spread
    pp = tuple(args.cash if a == "BIL" else a for a in ASSETS)
    bonds = ("TLT", args.cash)
    ret, price = load_data(pp)
    res = compare(ret, price, load_cpi(), args.cost, args.capital, bonds=bonds, pp=pp)
    first = res[res["cartera"] == SPY]
    print(f"{len(first)} ventanas de {gp.YEARS} años, {first['inicio'].min():%Y-%m-%d} a "
          f"{first['fin'].max():%Y-%m-%d} | {args.capital:,.0f} USD | IBKR {args.cost}"
          + (f" | media horquilla: {args.spread:g} pb por orden" if args.spread else ""))
    report(res, bonds)


if __name__ == "__main__":
    main()
