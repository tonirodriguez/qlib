#!/usr/bin/env python3
"""Glide path 60/40 -> 40/60 frente a un 60/40 fijo, en ventanas móviles de 9 años.

Reproduce el caso de Plan_Jubilación.md (§4): entrar a los 58 y llegar a los 67. Las dos
carteras empiezan igual (60 % SPY / 40 % bonos) y se rebalancean el mismo día, en cada
aniversario de la entrada; solo cambia el peso objetivo. Así la diferencia entre ellas se
debe al glide path y no al calendario de rebalanceo.

Datos, comisiones de IBKR y CPI salen de `permanent_portfolio.py`: retorno total con
`pct_change($close)`, no con `$change`. No incluye horquilla, impuestos ni aportaciones, y
la compra inicial (idéntica en ambas) no paga comisión, como en `permanent_portfolio.py`.

AVISO: hay una ventana por mes de entrada, así que dos ventanas seguidas comparten ~99 % de
los días. No son observaciones independientes; `overlap_info` dice cuántas caben sin solaparse.

Uso:
    python work/estrategias/glide_path.py
    python work/estrategias/glide_path.py --cost fixed --capital 50000 --bond TLT
"""
from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

from permanent_portfolio import commission, load_cpi, load_data

AGE_START, AGE_END = 58, 67
YEARS = AGE_END - AGE_START
GLIDE_TABLE = {58: 0.60, 62: 0.52, 65: 0.46, 67: 0.40}   # peso en bolsa, Plan_Jubilación.md §4
FIXED_WEIGHT = 0.60
CAPITAL = 50_000.0
STOCK = "SPY"
GLIDE, FIXED = "Glide path", "60/40 fijo"


def glide_weights() -> np.ndarray:
    """Peso en bolsa a cada edad (58, 59, ..., 67), interpolando la tabla del documento."""
    ages = np.arange(AGE_START, AGE_END + 1)
    return np.interp(ages, list(GLIDE_TABLE), list(GLIDE_TABLE.values()))


def prepare(ret: pd.DataFrame, price: pd.DataFrame, bond: str = "TLT"):
    """Se queda con bolsa y bonos y comprueba que no falte ningún retorno por el medio."""
    cols = [STOCK, bond]
    ok = price[cols].notna().all(axis=1)
    ret, price = ret.loc[ok, cols], price.loc[ok, cols]
    # el primer día no tiene retorno; un hueco posterior falsearía la rentabilidad en silencio
    if ret.iloc[1:].isna().any().any():
        bad = ret.iloc[1:].isna().any(axis=1)
        raise ValueError(f"Faltan retornos de {cols}; primera fecha: {bad.idxmax():%Y-%m-%d}")
    return ret, price


def simulate_window(ret: pd.DataFrame, price: pd.DataFrame, weights, rebal_idx, cost: str,
                    capital: float = CAPITAL) -> tuple[np.ndarray, float]:
    """Simula una ventana. Devuelve (capital diario con el día de entrada, comisiones en USD).

    Se compra al cierre de la primera fila con `weights[0]` en bolsa. En la fila
    `rebal_idx[k]`, al cierre, se pasa a `weights[k + 1]` y se descuentan las comisiones.
    """
    r, p = ret.to_numpy(), price.to_numpy()
    equity = np.empty(len(r))
    equity[0] = capital
    value = capital * np.array([weights[0], 1 - weights[0]])
    fees, prev = 0.0, 0
    for k, stop in enumerate([*rebal_idx, len(r) - 1]):
        path = value * np.cumprod(1 + r[prev + 1:stop + 1], axis=0)
        equity[prev + 1:stop + 1] = path.sum(axis=1)
        value = path[-1]
        if k < len(rebal_idx):
            target = np.array([weights[k + 1], 1 - weights[k + 1]])
            shares = np.abs(equity[stop] * target - value) / p[stop]
            fee = sum(commission(cost, s, q) for s, q in zip(shares, p[stop]) if s > 0)
            fees += fee
            equity[stop] -= fee
            value = equity[stop] * target
        prev = stop
    return equity, fees


def max_drawdown(equity: np.ndarray) -> float:
    return float((equity / np.maximum.accumulate(equity) - 1).min())


def windows(dates: pd.DatetimeIndex):
    """Ventanas completas de 9 años, una por mes: (fila inicial, fila final, aniversarios)."""
    first_of_month = np.flatnonzero(~dates.to_period("M").duplicated())
    for i0 in first_of_month:
        start = dates[i0]
        end = start + pd.DateOffset(years=YEARS)
        if end > dates[-1]:
            break
        i1 = dates.searchsorted(end, side="right") - 1           # última sesión <= aniversario 9
        anniv = [dates.searchsorted(start + pd.DateOffset(years=k)) for k in range(1, YEARS)]
        yield i0, i1, [a - i0 for a in anniv]


def rolling(ret: pd.DataFrame, price: pd.DataFrame, cpi: pd.Series, cost: str = "fixed",
            capital: float = CAPITAL) -> pd.DataFrame:
    """Una fila por ventana y cartera: capital final (nominal y real), CAGR y caída máxima.

    `ret` y `price` vienen de `prepare`. El capital real está en USD del mes de entrada.
    """
    cpi = cpi.dropna()                                           # FRED no publicó 2025-10
    month = ret.index.to_period("M").to_timestamp()
    level = cpi.reindex(month, method="ffill").to_numpy()
    paths = {GLIDE: glide_weights(), FIXED: np.full(YEARS + 1, FIXED_WEIGHT)}
    rows = []
    for i0, i1, anniv in windows(ret.index):
        win = slice(i0, i1 + 1)
        for name, w in paths.items():
            eq, fees = simulate_window(ret.iloc[win], price.iloc[win], w, anniv, cost, capital)
            rows.append({
                "inicio": ret.index[i0], "fin": ret.index[i1], "cartera": name,
                "final": eq[-1], "final real": eq[-1] * level[i0] / level[i1],
                "CAGR %": 100 * ((eq[-1] / capital) ** (1 / YEARS) - 1),
                "MaxDD %": 100 * max_drawdown(eq), "comisiones": fees,
            })
    if not rows:
        raise ValueError(f"No hay ninguna ventana completa de {YEARS} años en los datos")
    return pd.DataFrame(rows)


def summary(res: pd.DataFrame, metric: str) -> pd.DataFrame:
    """Distribución de una métrica entre ventanas (en todas, más alto es mejor)."""
    g = res.groupby("cartera", sort=False)[metric]
    return pd.DataFrame({"Peor": g.min(), "P10": g.quantile(0.10), "Mediana": g.median(),
                         "P90": g.quantile(0.90), "Mejor": g.max()})


def paired(res: pd.DataFrame, metric: str) -> pd.Series:
    """Glide path menos 60/40 fijo, ventana a ventana."""
    t = res.pivot(index="inicio", columns="cartera", values=metric)
    return t[GLIDE] - t[FIXED]


def overlap_info(res: pd.DataFrame) -> dict:
    """Cuánto se solapan las ventanas y cuántas cabrían sin compartir ningún tramo."""
    w = res.drop_duplicates("inicio").sort_values("inicio")
    start, end = w["inicio"].to_numpy(), w["fin"].to_numpy()
    n_disjoint, last_end = 0, None
    for s, e in zip(start, end):
        if last_end is None or s >= last_end:
            n_disjoint, last_end = n_disjoint + 1, e
    shared = (end[:-1] - start[1:]) / (end[:-1] - start[:-1])
    return {"ventanas": len(w), "sin solape": n_disjoint,
            "solape entre consecutivas %": 100 * float(shared.mean()) if len(w) > 1 else 0.0}


def main():
    ap = argparse.ArgumentParser(description="Glide path 60/40 -> 40/60 frente a 60/40 fijo")
    ap.add_argument("--cost", default="fixed", choices=["fixed", "tiered", "lite"])
    ap.add_argument("--capital", type=float, default=CAPITAL, help="capital inicial en USD")
    ap.add_argument("--bond", default="TLT", choices=["TLT", "BIL"], help="pata de bonos/liquidez")
    args = ap.parse_args()

    ret, price = prepare(*load_data(), bond=args.bond)
    res = rolling(ret, price, load_cpi(), args.cost, args.capital)
    info = overlap_info(res)

    print(f"Glide path frente a 60/40 fijo — {STOCK}/{args.bond}, "
          f"{ret.index[0]:%Y-%m-%d} a {ret.index[-1]:%Y-%m-%d}")
    print(f"Capital inicial: {args.capital:,.0f} USD | Costes: IBKR {args.cost}")
    print("Peso en bolsa por edad:", ", ".join(
        f"{a}: {100 * w:.0f} %" for a, w in zip(range(AGE_START, AGE_END + 1), glide_weights())))
    print(f"\n{info['ventanas']} ventanas de {YEARS} años; dos consecutivas comparten el "
          f"{info['solape entre consecutivas %']:.0f} % del tiempo.\n"
          f"Sin solaparse solo caben {info['sin solape']}: los percentiles describen este "
          "periodo, no son probabilidades.")

    for title, metric, dec in (("Capital final nominal (USD)", "final", 0),
                               ("Capital final real (USD del mes de entrada)", "final real", 0),
                               ("Rentabilidad anual (CAGR, %)", "CAGR %", 2),
                               ("Caída máxima dentro de la ventana (%)", "MaxDD %", 2)):
        print(f"\n{title}:")
        print(summary(res, metric).round(dec).to_string())

    d_final, d_dd = paired(res, "final"), paired(res, "MaxDD %")
    print("\nGlide path menos 60/40 fijo, ventana a ventana:")
    print(f"  Capital final: mediana {d_final.median():+,.0f} USD "
          f"(de {d_final.min():+,.0f} a {d_final.max():+,.0f}); "
          f"mayor en el {100 * (d_final > 0).mean():.0f} % de las ventanas")
    print(f"  Caída máxima: mediana {d_dd.median():+.2f} pp "
          f"(de {d_dd.min():+.2f} a {d_dd.max():+.2f}; positivo = cae menos); "
          f"menor en el {100 * (d_dd > 0).mean():.0f} % de las ventanas")


if __name__ == "__main__":
    main()
