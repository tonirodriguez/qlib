#!/usr/bin/env python3
"""Cartera Permanente (Harry Browne) con ETFs: SPY / TLT / BIL / GLD al 25 %.

Reglas de Browne: 25 % en cada pata; rebalanceo cuando una pata sale de la banda
15 %-35 % y revisión anual. Aquí se compara con anual, con solo bandas y sin rebalancear.

Costes: comisión de Interactive Brokers, por orden (modelos 'fixed', 'tiered', 'lite').
  fixed  : 0.005 USD/acción, mínimo 1.00 USD por orden (todo incluido)
  tiered : 0.0035 USD/acción (volumen bajo), mínimo 0.35 USD + tasas regulatorias en ventas
  lite   : 0 USD (residentes EE. UU.)
No incluye horquilla ni impuestos. El retorno es de rentabilidad total: se calcula sobre el
cierre ajustado de Qlib (`pct_change($close)`), porque `$change` solo recoge el precio.

Uso:
    python work/estrategias/permanent_portfolio.py
    python work/estrategias/permanent_portfolio.py --cost fixed
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import qlib
from qlib.data import D

URI = "~/.qlib/qlib_data/us_data"
START, END = "2007-05-30", "2026-12-16"
ASSETS = {"SPY": "Acciones EE. UU.", "TLT": "Bonos 20+ años", "BIL": "Liquidez (T-bills)", "GLD": "Oro"}
TARGET = 0.25
BAND_LOW, BAND_HIGH = 0.15, 0.35
INIT = 100_000.0
SPREAD_BP = 0.0         # media horquilla que paga cada orden, en puntos básicos (supuesto; 0 = sin horquilla)
CPI_CSV = Path(__file__).resolve().parent / "data" / "CPIAUCSL.csv"


# ---------------------------------------------------------------- datos
def load_data(codes=tuple(ASSETS)):
    qlib.init(provider_uri=URI, region="us")
    codes = list(codes)
    df = D.features(codes, ["$close", "$change", "$factor"], start_time=START, end_time=END)
    close = df["$close"].unstack("instrument")[codes]
    chg = df["$change"].unstack("instrument")[codes]
    factor = df["$factor"].unstack("instrument")[codes]
    price = close / factor           # precio sin ajustar: acciones por dinero
    # OJO: `$change` sale de YahooNormalize.calc_change, que usa el cierre SIN ajustar
    # (solo precio, sin dividendos). El retorno total se obtiene del cierre ajustado.
    ret = close.pct_change()
    return ret, price


def load_cpi(series: str = "CPIAUCSL"):
    """Índice mensual de precios de FRED (por defecto, CPI de EE. UU.). Descarga si no está en caché."""
    path = CPI_CSV.with_name(f"{series}.csv")
    if not path.exists():
        from urllib.request import urlopen
        url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}"
        path.write_bytes(urlopen(url, timeout=60).read())
    c = pd.read_csv(path, parse_dates=["observation_date"]).set_index("observation_date")[series]
    return c


# ---------------------------------------------------------------- costes
def commission(model: str, shares: float, price: float) -> float:
    """Comisión de una orden de `shares` a `price`, en USD ('xetra', en EUR)."""
    notional = shares * price
    if SPREAD_BP:
        return SPREAD_BP / 1e4 * notional + _fee(model, shares, notional)
    return _fee(model, shares, notional)


def _fee(model: str, shares: float, notional: float) -> float:
    if model == "lite":
        return 0.0
    if model == "fixed":
        return max(1.00, 0.005 * shares)            # todo incluido
    if model == "tiered":
        base = max(0.35, 0.0035 * shares)
        reg = 0.0000278 * notional                   # SEC (ventas) ~0.278 pb
        return base + reg
    if model == "xetra":
        return max(3.00, 0.0005 * notional)         # Alemania, Fixed con SmartRouting: todo incluido
    raise ValueError(model)


# ---------------------------------------------------------------- simulación
def simulate(chg: pd.DataFrame, price: pd.DataFrame, rebalance: str, cost: str, spb: float = 0.0):
    """rebalance: 'bands' (15-35 %), 'annual', 'both' o 'never'."""
    dates = chg.index
    shares = INIT * TARGET / price.iloc[0]
    value = shares * price.iloc[0]
    port_val = float(value.sum())

    equity = []
    turnover_tot = 0.0
    n_rebal = 0
    for i in range(1, len(dates)):
        d = dates[i]
        # valor de cada pata al cierre de hoy (los cambios % de hoy sobre lo de ayer)
        value = value * (1.0 + chg.iloc[i])
        port_val = value.sum()
        equity.append((d, port_val))

        w = value / port_val
        do = False
        if rebalance in ("bands", "both") and ((w < BAND_LOW).any() or (w > BAND_HIGH).any()):
            do = True
        if rebalance in ("annual", "both") and dates[i - 1].year != d.year:
            do = True
        if do:
            target = port_val * TARGET
            cost_sum = 0.0
            new_shares = shares.copy()
            for a in ASSETS:
                delta = target - value[a]                    # >0 comprar, <0 vender
                sh = abs(delta) / price.iloc[i][a]
                if sh <= 0:
                    continue
                c = commission(cost, sh, price.iloc[i][a])
                cost_sum += c
                turnover_tot += abs(delta)
                new_shares[a] = target / price.iloc[i][a]
            # los costes salen del valor de la cartera
            scale = (port_val - cost_sum) / port_val
            shares = new_shares * scale
            value = shares * price.iloc[i]
            port_val = value.sum()
            equity[-1] = (d, port_val)
            n_rebal += 1

    eq = pd.Series(dict(equity)).sort_index()
    ret = eq.pct_change().fillna(eq.iloc[0] / INIT - 1)
    return eq, ret, n_rebal, turnover_tot


def buy_hold(chg: pd.DataFrame, weights: dict | None = None, rebalance_annual: bool = False):
    """Referencia: pesos fijos sin costes (100 % SPY, o 60/40 con rebalanceo anual)."""
    if weights is None:
        weights = {"SPY": 1.0}
    w = pd.Series(weights).reindex(chg.columns).fillna(0.0)
    r = (chg * w).sum(axis=1)
    if rebalance_annual:
        # rebalanceo anual: reusamos simulate con una cartera de 2 patas
        pass
    return (1 + r).cumprod() * INIT


# ---------------------------------------------------------------- métricas
def stats(ret: pd.Series) -> dict:
    eq = (1 + ret).cumprod()
    years = len(ret) / 252
    cagr = eq.iloc[-1] ** (1 / years) - 1
    vol = ret.std() * np.sqrt(252)
    dd = (eq / eq.cummax() - 1).min()
    yr = (1 + ret).groupby(ret.index.year).prod() - 1
    return {
        "CAGR %": 100 * cagr,
        "Vol %": 100 * vol,
        "Sharpe": ret.mean() / ret.std() * np.sqrt(252),
        "MaxDD %": 100 * dd,
        "Peor año %": 100 * yr.min(),
        "Mejor año %": 100 * yr.max(),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cost", default="fixed", choices=["fixed", "tiered", "lite"])
    args = ap.parse_args()

    chg, price = load_data()
    chg = chg.dropna()
    price = price.loc[chg.index]

    print(f"Permanent Portfolio — {START} a {chg.index[-1]:%Y-%m-%d}  ({len(chg)} sesiones)")
    print("Patas:", ", ".join(f"{k} ({v})" for k, v in ASSETS.items()))
    print(f"Costes: IBKR {args.cost}\n")

    rows = {}
    for name, reb in (("bandas+anual", "both"), ("solo bandas", "bands"),
                      ("solo anual", "annual"), ("sin rebalanceo", "never")):
        eq, ret, n, _ = simulate(chg, price, reb, args.cost)
        rows[f"PP {name}"] = stats(ret)
        if name == "bandas+anual":
            ret_pp = ret
            print(f"Rebalanceos con bandas+anual: {n}\n")

    # referencias
    rows["100 % SPY"] = stats(chg["SPY"])
    w6040 = {"SPY": 0.6, "TLT": 0.4}
    r6040 = (chg[["SPY", "TLT"]] * pd.Series(w6040)).sum(axis=1)
    rows["60/40 SPY-TLT"] = stats(r6040)
    rpp_nc = (chg * TARGET).sum(axis=1)
    rows["PP 25x4 sin costes"] = stats(rpp_nc)

    out = pd.DataFrame(rows).T.round(2)
    print(out.to_string())

    # correlación con SPY y por años
    print("\nCorrelación diaria con SPY:", round(float(ret_pp.corr(chg['SPY'])), 2))
    yr = pd.DataFrame({
        "PP": (1 + ret_pp).groupby(ret_pp.index.year).prod() - 1,
        "SPY": (1 + chg["SPY"]).groupby(chg.index.year).prod() - 1,
    }) * 100
    print("\nRetorno por año (nominal, %):")
    print(yr.round(1).to_string())

    # inflación (CPI FRED) y rentabilidad real
    cpi = load_cpi()
    def cpi_at(ts):
        m = pd.Timestamp(ts).to_period("M").to_timestamp()
        s = cpi[cpi.index <= m]
        return float(s.iloc[-1]) if len(s) else np.nan
    c0, c1 = cpi_at(chg.index[0]), cpi_at(chg.index[-1])
    years = len(chg) / 252
    infl_tot = c1 / c0 - 1
    infl_cagr = (1 + infl_tot) ** (1 / years) - 1
    nom_tot = (1 + ret_pp).prod() - 1
    cagr_nom = (1 + nom_tot) ** (1 / years) - 1
    real_tot = (1 + nom_tot) / (1 + infl_tot) - 1
    cagr_real = (1 + real_tot) ** (1 / years) - 1
    print(f"\nInflación (CPI): {100*infl_tot:.1f} % acumulada, {100*infl_cagr:.2f} % anual")
    print(f"PP nominal: {100*cagr_nom:.2f} % anual | PP real: {100*cagr_real:.2f} % anual")
    print(f"SPY nominal: {100*((1+chg['SPY']).prod()**(1/years)-1):.2f} % anual | "
          f"real: {100*((1+chg['SPY']).prod()/(1+infl_tot))**(1/years)-100:.2f} % anual")

    # drawdown del PP y de SPY en los años de crisis
    def yr_dd(ret):
        eq = (1 + ret).cumprod()
        return (eq / eq.cummax() - 1).groupby(eq.index.year).min()
    dd_pp, dd_spy = yr_dd(ret_pp), yr_dd(chg["SPY"])
    print("\nCaída máxima dentro del año (%):")
    for y in (2008, 2011, 2018, 2020, 2022, 2025):
        if y in dd_pp.index:
            print(f"  {y}: PP {100*dd_pp[y]:6.1f} | SPY {100*dd_spy[y]:6.1f}")


if __name__ == "__main__":
    main()
