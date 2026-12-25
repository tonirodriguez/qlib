"""Evalúa el modelo de referencia del STOXX 600: señal por años y cartera con costes.

Uso, desde la raíz del repo y después de qrun:
    python work/auto_trading_system/evaluar_stoxx600.py [id_del_recorder]

Cartera: cada día se invierte 1/20 del capital en las 50 empresas con mejor predicción, a partes
iguales, y se mantiene 20 sesiones. Se compra al cierre del día siguiente a la predicción.
Se compara con el universo entero a partes iguales, con el ETF del índice (EXSA_DE) y con una
cartera igual ordenada por momentum (rentabilidad de 12 meses sin el último).
"""
import sys

import numpy as np
import pandas as pd
import qlib
from qlib.data import D
from qlib.workflow import R

URI = "~/.qlib/qlib_data/eu600_data"
EXPERIMENT = "stoxx600_baseline"
BENCHMARK = "EXSA_DE"
TOPK, HOLD, YEAR = 50, 20, 252

# Costes aproximados: comisión y horquilla por operación, e impuesto sobre las compras según la bolsa.
# Hay excepciones por empresa. Compruébalos con tu bróker
TRADE_COST = 0.0005
BUY_TAX = {"L": 0.005, "IR": 0.01, "PA": 0.004, "MI": 0.002, "MC": 0.002}


def load_pred(rec_id):
    exp = R.get_exp(experiment_name=EXPERIMENT, create=False)
    if rec_id:
        rec = exp.get_recorder(recorder_id=rec_id)
    else:
        done = [r for r in exp.list_recorders().values() if r.status == "FINISHED"]
        if not done:
            raise SystemExit(f"No hay ejecuciones terminadas en {EXPERIMENT}. Lanza antes qrun")
        rec = max(done, key=lambda r: r.start_time)
    print(f"Ejecución: {rec.id}")
    return rec.load_object("pred.pkl")["score"].unstack("instrument").sort_index()


def weights(score, days):
    """Pesos al cierre de cada día: 20 carteras solapadas de 50 empresas."""
    top = (score.rank(axis=1, ascending=False, method="first") <= TOPK).astype(float) / TOPK
    # La predicción del día t se compra al cierre de t+1, así que gana desde t+2
    return top.reindex(days, fill_value=0.0).rolling(HOLD, min_periods=1).sum().div(HOLD).shift(2).fillna(0.0)


def portfolio(score, ret):
    """Rentabilidad diaria bruta, neta y rotación (compras diarias)."""
    w = weights(score, ret.index).reindex(columns=ret.columns, fill_value=0.0)
    gross = (w * ret.fillna(0.0)).sum(axis=1)  # sin precio (festivo o exclusión) no gana ni pierde
    trade = w.diff().fillna(0.0)
    buys, sells = trade.clip(lower=0), -trade.clip(upper=0)
    tax = pd.Series({c: BUY_TAX.get(c.rpartition("_")[2], 0.0) for c in w.columns})
    cost = (buys * (TRADE_COST + tax)).sum(axis=1) + sells.sum(axis=1) * TRADE_COST
    return gross, gross - cost, buys.sum(axis=1)


def stats(r):
    curve = (1 + r).cumprod()
    return {
        "anual": curve.iloc[-1] ** (YEAR / len(r)) - 1,
        "volatilidad": r.std() * YEAR**0.5,
        "Sharpe": r.mean() / r.std() * YEAR**0.5,
        "peor caída": (curve / curve.cummax().clip(lower=1) - 1).min(),
    }


def rank_ic(score, label):
    """Correlación de rangos diaria entre predicción y rentabilidad posterior, y su estadístico t sin solapes."""
    ic = score.corrwith(label.reindex(score.index), axis=1, method="spearman").dropna()
    alone = ic.iloc[::HOLD]
    return ic, alone.mean() / alone.std() * len(alone) ** 0.5


def main():
    qlib.init(provider_uri=URI, region="us", kernels=4)
    score = load_pred(sys.argv[1] if len(sys.argv) > 1 else None)
    codes, start, end = list(score.columns), score.index[0], score.index[-1]
    raw = D.features(codes, ["$change", "Ref($close, -21)/Ref($close, -1)-1", "Ref($close, 21)/Ref($close, 252)-1"], start, end)
    raw.columns = ["ret", "label", "mom"]
    ret, label, mom = (raw[c].unstack("instrument").sort_index() for c in raw)
    # Mismas empresas y días que el modelo
    mom = mom.reindex(index=score.index, columns=score.columns).where(score.notna())
    print(f"Prueba: {start:%Y-%m-%d} a {end:%Y-%m-%d}, {score.notna().sum(axis=1).median():.0f} empresas por día")

    print("\n=== Señal (Rank IC a 20 sesiones)")
    ics = {}
    for name, s in (("modelo", score), ("momentum", mom)):
        ic, t = rank_ic(s, label)
        ics[name] = ic.groupby(ic.index.year).mean()
        print(f"  {name:<9} media {ic.mean():+.4f}   días positivos {100 * (ic > 0).mean():.0f} %   t {t:+.2f}")
    print(pd.DataFrame(ics).round(4).to_string())

    gross, net, buys = portfolio(score, ret)
    _, net_mom, _ = portfolio(mom, ret)
    member = score.notna().reindex(ret.index, fill_value=False).shift(1, fill_value=False)
    equal = ret.where(member).mean(axis=1).fillna(0.0)
    etf = D.features([BENCHMARK], ["$change"], start, end)["$change"].droplevel("instrument").reindex(ret.index).fillna(0.0)
    table = pd.DataFrame({"modelo neto": net, "modelo bruto": gross, "momentum neto": net_mom, "universo a partes iguales": equal, "ETF del índice": etf})
    table = table.iloc[HOLD + 2 :]  # desde que la cartera está invertida del todo
    buys = buys.iloc[HOLD + 2 :]

    print("\n=== Cartera")
    res = pd.DataFrame({c: stats(table[c]) for c in table}).T
    for c in ("anual", "volatilidad", "peor caída"):
        res[c] = (100 * res[c]).map("{:.1f} %".format)
    res["Sharpe"] = res["Sharpe"].round(2)
    print(res.to_string())
    print(f"Rotación: compra {buys.mean() * YEAR:.1f} veces el capital al año. Costes: {100 * (table['modelo bruto'] - table['modelo neto']).mean() * YEAR:.1f} % anual")

    print("\n=== Ventaja anual del modelo neto")
    for c in ("universo a partes iguales", "ETF del índice", "momentum neto"):
        d = table["modelo neto"] - table[c]
        print(f"  frente a {c:<26}{100 * d.mean() * YEAR:+.1f} %   ratio de información {d.mean() / d.std() * YEAR**0.5:+.2f}   t {d.mean() / d.std() * len(d) ** 0.5:+.2f}")

    print("\n=== Por años (%)")
    print((100 * table.groupby(table.index.year).apply(lambda x: (1 + x).prod() - 1)).round(1).to_string())
    print("\nUna ventaja con t menor que 2 no se distingue del azar. El universo a partes iguales no lleva costes.")


if __name__ == "__main__":
    main()
