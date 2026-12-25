"""STOXX 600: LightGBM reentrenado cada año, en dos versiones decididas de antemano.

  A  los factores de Alpha158, como el modelo de referencia
  B  los mismos más el momentum a 6 y a 12 meses (sin el último mes)

Uso, desde la raíz del repo:
    python work/auto_trading_system/walkforward_stoxx600.py

Para cada año de prueba (2020-2026) se entrena desde octubre de 2015 hasta dos años antes, se valida
con el año anterior y se predice el año entero. Entre tramos se dejan sin usar las sesiones que hacen
falta para que ningún objetivo use precios del tramo siguiente. Los parámetros son los del modelo de
referencia, sin tocar, y la predicción es la media de 5 semillas.

CRITERIO, fijado antes de ver resultados. Una versión pasa solo si, después de costes:
  1. rinde más que la cartera de momentum en todo el periodo,
  2. la supera en al menos 4 de los 7 años,
  3. y rinde más que el universo a partes iguales.
Si no pasa ninguna, se cierra LightGBM con estos factores en este universo.
"""
import gc
import logging
from pathlib import Path
from types import SimpleNamespace

import lightgbm as lgb
import numpy as np
import pandas as pd
import qlib
import yaml
from qlib.contrib.data.handler import Alpha158
from qlib.contrib.model import gbdt
from qlib.data import D
from qlib.data.dataset import DatasetH
from qlib.workflow import R

import evaluar_stoxx600 as ev

CONF = Path(__file__).resolve().parent / "conf/workflow_baseline_lightgbm_alpha158_stoxx600_eu.yaml"
YEARS = range(2020, 2027)
SEEDS = (42, 43, 44, 45, 46)
GAP = 21  # el objetivo del día t usa precios hasta t+21
EXTRA = {
    "MOM6": "Ref($close, 21)/Ref($close, 126)-1",
    "MOM12": "Ref($close, 21)/Ref($close, 252)-1",
}


class Alpha158Mom(Alpha158):
    def get_feature_config(self):
        fields, names = super().get_feature_config()
        return list(fields) + list(EXTRA.values()), list(names) + list(EXTRA)


def segments(cal, year, first):
    """Tramos de entrenamiento, validación y prueba, con el hueco contado en sesiones."""
    start = {y: cal.searchsorted(pd.Timestamp(y, 1, 1)) for y in (year - 1, year)}
    end = cal[cal.year == year][-1]
    return {
        "train": (first, cal[start[year - 1] - GAP - 1]),
        "valid": (cal[start[year - 1]], cal[start[year] - GAP - 1]),
        "test": (cal[start[year]], end),
    }


def walk(name, handler_class, handler_kwargs, model_kwargs, cal):
    """Predicciones de todos los años de prueba, por semilla."""
    print(f"\n=== Versión {name}: preparando factores", flush=True)
    handler = handler_class(**handler_kwargs)
    first = pd.Timestamp(handler_kwargs["start_time"])
    out, gain = {s: [] for s in SEEDS}, []
    for year in YEARS:
        seg = segments(cal, year, first)
        dataset = DatasetH(handler=handler, segments=seg)
        rounds = []
        for seed in SEEDS:
            model = gbdt.LGBModel(**{**model_kwargs, "seed": seed})
            model.fit(dataset, verbose_eval=0)
            out[seed].append(model.predict(dataset, segment="test"))
            rounds.append(model.model.best_iteration)
            gain.append(pd.Series(model.model.feature_importance("gain")))
        print(
            f"  {year}: entrena hasta {seg['train'][1]:%Y-%m-%d}, valida {seg['valid'][0]:%Y-%m-%d} a {seg['valid'][1]:%Y-%m-%d}, árboles {rounds}",
            flush=True,
        )
    names = handler_class.get_feature_config(handler)[1]
    gain = pd.concat(gain, axis=1).mean(axis=1)
    gain.index = names
    share = (100 * gain / gain.sum()).sort_values(ascending=False)
    print("  Factores que más pesan (%):", share.head(8).round(1).to_dict())
    if set(EXTRA) <= set(names):
        print("  Peso del momentum añadido (%):", share[list(EXTRA)].round(1).to_dict())
    return {s: pd.concat(p).unstack("instrument").sort_index() for s, p in out.items()}


def main():
    conf = yaml.safe_load(CONF.read_text(encoding="utf-8"))
    qlib.init(provider_uri=ev.URI, region="us", kernels=conf["qlib_init"]["kernels"])
    handler_kwargs = conf["task"]["dataset"]["kwargs"]["handler"]["kwargs"]
    model_kwargs = conf["task"]["model"]["kwargs"]
    cal = pd.DatetimeIndex(D.calendar())
    # Sin el detalle de cada árbol: son 70 entrenamientos y ralentiza mucho
    gbdt.R = SimpleNamespace(log_metrics=lambda **_: None)
    quiet = logging.getLogger("lightgbm_silencioso")
    quiet.setLevel(logging.ERROR)
    lgb.register_logger(quiet)
    # Hasta el final de los datos, aunque la configuración tenga una fecha anterior
    handler_kwargs = {**handler_kwargs, "end_time": cal[-1]}

    runs = {}
    with R.start(experiment_name="stoxx600_walkforward"):
        for name, cls in (("A", Alpha158), ("B", Alpha158Mom)):
            runs[name] = walk(name, cls, handler_kwargs, model_kwargs, cal)
            gc.collect()
        scores = {n: sum(p.values()) / len(SEEDS) for n, p in runs.items()}
        R.save_objects(**{f"pred_{n}.pkl": s for n, s in scores.items()})

        base = scores["A"]
        start, end = base.index[0], base.index[-1]
        raw = D.features(list(base.columns), ["$change", "Ref($close, -21)/Ref($close, -1)-1", EXTRA["MOM12"]], start, end)
        raw.columns = ["ret", "label", "mom"]
        ret, label, mom = (raw[c].unstack("instrument").sort_index() for c in raw)
        scores["momentum"] = mom.reindex(index=base.index, columns=base.columns).where(base.notna())

        print("\n=== Señal (Rank IC a 20 sesiones)")
        ics = {}
        for n, s in scores.items():
            ic, t = ev.rank_ic(s, label)
            ics[n] = ic.groupby(ic.index.year).mean()
            print(f"  {n:<9} media {ic.mean():+.4f}   días positivos {100 * (ic > 0).mean():.0f} %   t {t:+.2f}")
        print(pd.DataFrame(ics).round(4).to_string())

        cut = ev.HOLD + 2  # desde que la cartera está invertida del todo
        table, buys = {}, {}
        for n, s in scores.items():
            _, net, b = ev.portfolio(s, ret)
            table[n], buys[n] = net, b.iloc[cut:].mean() * ev.YEAR
        member = base.notna().reindex(ret.index, fill_value=False).shift(1, fill_value=False)
        table["universo"] = ret.where(member).mean(axis=1).fillna(0.0)
        etf = D.features([ev.BENCHMARK], ["$change"], start, end)["$change"].droplevel("instrument")
        table["ETF"] = etf.reindex(ret.index).fillna(0.0)
        table = pd.DataFrame(table).iloc[cut:]
        R.save_objects(**{"rentabilidades.pkl": table})

        print("\n=== Cartera, después de costes (el universo y el ETF no los llevan)")
        res = pd.DataFrame({c: ev.stats(table[c]) for c in table}).T
        show = res.copy()
        for c in ("anual", "volatilidad", "peor caída"):
            show[c] = (100 * res[c]).map("{:.1f} %".format)
        show["Sharpe"] = res["Sharpe"].round(2)
        show["rotación"] = pd.Series(buys).round(1)
        print(show.to_string())

        print("\n=== Rentabilidad anual por semilla (%), para ver cuánto es azar")
        for n in ("A", "B"):
            by_seed = [100 * ev.stats(ev.portfolio(p, ret)[1].iloc[cut:])["anual"] for p in runs[n].values()]
            print(f"  {n}: " + "  ".join(f"{x:.1f}" for x in by_seed))

        print("\n=== Por años (%)")
        yearly = 100 * table.groupby(table.index.year).apply(lambda x: (1 + x).prod() - 1)
        print(yearly.round(1).to_string())

        print("\n=== Criterio")
        for n in ("A", "B"):
            wins = int((yearly[n] > yearly["momentum"]).sum())
            checks = {
                "rinde más que el momentum": res["anual"][n] > res["anual"]["momentum"],
                f"lo supera en 4 años o más ({wins} de {len(yearly)})": wins >= 4,
                "rinde más que el universo": res["anual"][n] > res["anual"]["universo"],
            }
            print(f"  Versión {n}: {'PASA' if all(checks.values()) else 'NO PASA'}")
            for text, good in checks.items():
                print(f"    {'sí' if good else 'no'}  {text}")
            for ref in ("momentum", "universo", "ETF"):
                d = table[n] - table[ref]
                print(f"        ventaja frente a {ref:<9}{100 * d.mean() * ev.YEAR:+.1f} % anual   t {d.mean() / d.std() * np.sqrt(len(d)):+.2f}")
        print("\nAunque pase, una ventaja con t menor que 2 no se distingue del azar.")


if __name__ == "__main__":
    main()
