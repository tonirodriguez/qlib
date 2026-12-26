#!/usr/bin/env python3
"""La comparación de `comparar_estrategias.py`, en euros y con ETFs UCITS de Xetra.

Mismo método: ventanas de 9 años, una por mes de entrada, y rebalanceo en cada aniversario.
Cambian los ETFs (dataset `eu_etf_data`), la comisión (IBKR en Xetra) y la inflación (IPCA).

Todos los ETFs son de acumulación, salvo el oro, que no reparte nada. No es un detalle: a los
de reparto (EXSA, EUNH, IBCA...) les faltan en Yahoo los dividendos anteriores a 2013-2014, y
su cierre ajustado infravalora la rentabilidad.

Muestras:
  principal : MSCI World (EUNL) y Cartera Permanente. Desde 2009-11-13, cuando empieza el oro
  crisis    : MSCI World (DBXW) desde 2008-01-02, con la crisis financiera. Sin PP: falta el oro
  europa    : STOXX Europe 600 (XSX6) desde 2009-01-20. Sin PP
  usd       : la comparación en USD, limitada a las fechas de entrada de la muestra principal
  divisa    : MSCI World sin cubrir (EUNL) y cubierto a euros (IBCH), en las mismas ventanas desde 2011-03-24

Uso (cada muestra, en su propio proceso: Qlib no admite dos datasets a la vez):
    python work/estrategias/comparar_estrategias_eur.py
    python work/estrategias/comparar_estrategias_eur.py --muestra crisis --ipc euro
"""
from __future__ import annotations

import argparse

import pandas as pd

import comparar_estrategias as ce
import glide_path as gp
from permanent_portfolio import load_cpi, load_data

URI = "~/.qlib/qlib_data/eu_etf_data"
END = "2026-12-16"                                    # el mismo final que la comparación en USD
BROAD, SHORT = "XGLE_DE", "DBXP_DE"                   # deuda pública euro: todos los plazos y 1-3 años
BONDS = (BROAD, SHORT)
PP = ("EUNL_DE", "DBXG_DE", "XEON_DE", "4GLD_DE")     # bolsa, bonos 25+ años, monetario y oro
SAMPLES = {                                           # muestra: (primera fecha, bolsa, patas del PP)
    "principal": ("2009-11-13", "EUNL_DE", PP),
    "crisis": ("2008-01-02", "DBXW_DE", ()),
    "europa": ("2009-01-20", "XSX6_DE", ()),
}
UNHEDGED, HEDGED, HEDGE_START = "EUNL_DE", "IBCH_DE", "2011-03-24"
CPI = {"es": "CP0000ESM086NEST", "euro": "CP0000EZCCM086NEST"}     # IPCA de España y de la zona euro


def returns(close: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Retornos y precios en las sesiones con precio de todos los ETFs.

    Primero se quitan las sesiones incompletas y después se calcula el retorno: así, si a un ETF
    le falta un día, no se pierde lo que rindieron ese día los demás.
    """
    close = close.dropna()
    return close.pct_change(), close


def load_eur(sample: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    start, stock, pp = SAMPLES[sample]
    return load_etfs([stock, *BONDS, *pp], start)


def load_etfs(codes, start: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    import qlib
    from qlib.data import D

    codes = list(dict.fromkeys(codes))
    qlib.init(provider_uri=URI, region="us")
    df = D.features(codes, ["$close", "$factor"], start_time=start, end_time=END)
    assert (df["$factor"].dropna().sub(1).abs() < 1e-6).all(), "ETF con dividendos: revisa que estén completos"
    return returns(df["$close"].unstack("instrument")[codes])


def effect_2022(res: pd.DataFrame, ret: pd.DataFrame, bonds) -> None:
    """Separa el efecto de la caída de los bonos de 2022, como en §3.6 del documento."""
    fall = (1 + ret.loc["2022-01-04":"2022-10-14"]).prod() - 1
    print("\nDel 2022-01-03 al 2022-10-14:", ", ".join(f"{c} {100 * x:+.1f} %" for c, x in fall.items()))
    print("Capital final nominal, mediana según cuándo termina la ventana:")
    group = res["fin"].map(lambda d: "antes de 2022" if d.year < 2022 else
                           "durante 2022" if d.year == 2022 else "después de 2022")
    t = res.groupby([group, "cartera"], sort=False)["final"].median().unstack(0)
    print(t.round(0).to_string())
    print("Ventanas:", (group[res["cartera"] == res["cartera"].iloc[0]]).value_counts(sort=False).to_dict())
    stock = ret.columns[0]
    for bond in bonds:
        a, b = ret.loc[:"2021-12-31", [stock, bond]], ret.loc["2022-01-01":, [stock, bond]]
        print(f"Correlación diaria {stock}-{bond}: {a.corr().iloc[0, 1]:+.2f} antes de 2022, "
              f"{b.corr().iloc[0, 1]:+.2f} desde 2022")


def compare_hedge(ret: pd.DataFrame, price: pd.DataFrame, cpi: pd.Series, capital: float) -> pd.DataFrame:
    """La comparación con cada ETF de bolsa mundial, sin cubrir y cubierto, y renta fija corta."""
    res = [ce.compare(ret, price, cpi, "xetra", capital, s, (SHORT,), ()) for s in (UNHEDGED, HEDGED)]
    for r, name in zip(res, ("sin cubrir", "cubierta")):
        r["cartera"] = r["cartera"].str.replace(r" \(.*\)", "", regex=True).str.replace(r"100 % .*", "100 % bolsa", regex=True)
        r["cartera"] += f", {name}"
    return pd.concat(res, ignore_index=True)


def report_hedge(res: pd.DataFrame, ret: pd.DataFrame) -> None:
    for title, metric, dec in ce.METRICS:
        print(f"\n{title.format('EUR')}:")
        print(gp.summary(res, metric).round(dec).to_string())
    print("\nCubierta menos sin cubrir, en la misma ventana (mediana; % de ventanas a favor de cubrir):")
    for name in ("100 % bolsa", "60/40 fijo", "Glide path"):
        for metric in ("final real", "MaxDD %", "MaxDD final %"):
            t = res.pivot(index="inicio", columns="cartera", values=metric)
            d = t[f"{name}, cubierta"] - t[f"{name}, sin cubrir"]
            print(f"  {name:12s} {metric:14s} {d.median():+10,.2f} ; {100 * (d > 1e-9).mean():.0f} %")
    print("\nRentabilidad por años (%) y volatilidad anual (%):")
    pair = ret[[UNHEDGED, HEDGED]]
    year = 100 * ((1 + pair.fillna(0)).groupby(pair.index.year).prod() - 1)
    print(year.assign(diferencia=year[HEDGED] - year[UNHEDGED]).round(1).to_string())
    print((100 * pair.std() * 252 ** 0.5).round(1).to_dict())


def main():
    ap = argparse.ArgumentParser(description="Compara las estrategias en euros, en ventanas de 9 años")
    ap.add_argument("--muestra", default="principal", choices=[*SAMPLES, "usd", "divisa"])
    ap.add_argument("--ipc", default="es", choices=list(CPI), help="IPCA de España o de la zona euro")
    ap.add_argument("--capital", type=float, default=gp.CAPITAL, help="capital inicial, en la divisa de la muestra")
    args = ap.parse_args()

    if args.muestra == "divisa":
        ret, price = load_etfs([UNHEDGED, HEDGED, SHORT], HEDGE_START)
        res = compare_hedge(ret, price, load_cpi(CPI[args.ipc]), args.capital)
        info = gp.overlap_info(res)
        print(f"Muestra divisa: {info['ventanas']} ventanas de {gp.YEARS} años ({info['sin solape']} sin solaparse), "
              f"{res['inicio'].min():%Y-%m-%d} a {res['fin'].max():%Y-%m-%d}; última entrada, "
              f"{res['inicio'].max():%Y-%m-%d} | {args.capital:,.0f} EUR | IPCA: {args.ipc}")
        report_hedge(res, ret)
        return

    if args.muestra == "usd":
        ret, price = load_data()
        ret, price = ret.loc[SAMPLES["principal"][0]:], price.loc[SAMPLES["principal"][0]:]
        bonds, currency, tariff = ce.BONDS, "USD", "IBKR Fixed (EE. UU.)"
        res = ce.compare(ret, price, load_cpi(), "fixed", args.capital)
    else:
        _, stock, pp = SAMPLES[args.muestra]
        ret, price = load_eur(args.muestra)
        bonds, currency, tariff = BONDS, "EUR", f"IBKR Fixed (Xetra) | IPCA: {args.ipc}"
        res = ce.compare(ret, price, load_cpi(CPI[args.ipc]), "xetra", args.capital, stock, bonds, pp)

    info = gp.overlap_info(res)
    print(f"Muestra {args.muestra}: {info['ventanas']} ventanas de {gp.YEARS} años, "
          f"{res['inicio'].min():%Y-%m-%d} a {res['fin'].max():%Y-%m-%d}; última entrada, "
          f"{res['inicio'].max():%Y-%m-%d} | {args.capital:,.0f} {currency} | {tariff}")
    print(f"Sin solaparse caben {info['sin solape']}; dos consecutivas comparten el "
          f"{info['solape entre consecutivas %']:.0f} %. Los porcentajes no son probabilidades.")
    ce.report(res, bonds, currency)
    print(f"\nComisiones por ventana ({currency}, mediana):",
          res.groupby("cartera", sort=False)["comisiones"].median().round(0).to_dict())
    effect_2022(res, ret, bonds)


if __name__ == "__main__":
    main()
