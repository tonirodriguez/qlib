"""Pruebas de la comparación en euros con datos sintéticos: validan la lógica, no son resultados.

Uso:
    pytest work/estrategias/test_comparar_estrategias_eur.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "scripts")]

import build_extra_universes as beu  # noqa: E402
import comparar_estrategias as ce  # noqa: E402
import comparar_estrategias_eur as eur  # noqa: E402
from permanent_portfolio import commission  # noqa: E402
from test_comparar_estrategias import cpi, synthetic  # noqa: E402

EUR_COLS = ["EUNL_DE", "XGLE_DE", "XEON_DE", "4GLD_DE"]


def test_comision_de_xetra():
    assert commission("xetra", 75, 80) == pytest.approx(3.00)          # ejemplo de la web de IBKR
    assert commission("xetra", 60, 100) == pytest.approx(3.00)         # justo en el mínimo
    assert commission("xetra", 200, 100) == pytest.approx(10.00)       # 0,05 %


def test_con_otros_etfs_da_lo_mismo_que_en_usd():
    ret, price = synthetic()
    usd = ce.compare(ret, price, cpi(), "xetra")
    names = dict(zip(ret.columns, EUR_COLS))                           # SPY, TLT, BIL, GLD
    res = ce.compare(ret.rename(columns=names), price.rename(columns=names), cpi(), "xetra",
                     stock="EUNL_DE", bonds=("XGLE_DE", "XEON_DE"), pp=EUR_COLS)
    num = usd.select_dtypes("number").columns
    np.testing.assert_allclose(res[num], usd[num])
    assert list(res["cartera"].unique()) == ["100 % EUNL_DE", "60/40 fijo (XGLE_DE)", "Glide path (XGLE_DE)",
                                             "60/40 fijo (XEON_DE)", "Glide path (XEON_DE)", "PP"]


def test_sin_pp_no_hace_falta_el_oro():
    ret, price = synthetic()
    res = ce.compare(ret[["SPY", "TLT", "BIL"]], price[["SPY", "TLT", "BIL"]], cpi(), pp=())
    full = ce.compare(ret, price, cpi())
    pd.testing.assert_frame_equal(res, full[full["cartera"] != ce.PP].reset_index(drop=True))


def test_un_dia_sin_precio_no_pierde_la_rentabilidad_de_los_demas():
    close = pd.DataFrame({"A": [10.0, 11.0, 12.0], "B": [10.0, np.nan, 5.0]}, index=pd.bdate_range("2020-01-01", periods=3))
    ret, price = eur.returns(close)
    assert len(price) == 2
    assert ret.iloc[1].tolist() == pytest.approx([0.2, -0.5])


def test_tramo_en_dolares_pasa_a_euros_una_sola_vez(monkeypatch):
    dates = pd.bdate_range("2008-01-01", periods=12)
    monkeypatch.setitem(beu._RATES, "ecb", pd.DataFrame({"USD": 1.5}, index=dates))
    raw = np.full(12, 100.0)
    raw[:9] *= 1.5                      # nueve sesiones en dólares...
    raw[4] = 100.0                      # ...menos una, que ya venía en euros
    df = pd.DataFrame({c: raw for c in ["open", "high", "low", "close"]}).assign(date=dates)
    span = (str(dates[0].date()), str(dates[8].date()))
    assert beu._usd_to_eur(df, *span)
    assert df["close"].tolist() == pytest.approx([100.0] * 12)
    assert not beu._usd_to_eur(df, *span)
    assert df["close"].tolist() == pytest.approx([100.0] * 12)


def test_divisa_usa_las_mismas_ventanas_y_solo_cambia_la_bolsa():
    ret, price = synthetic()
    names = {"SPY": eur.UNHEDGED, "TLT": eur.HEDGED, "BIL": eur.SHORT}
    ret, price = (x.rename(columns=names)[list(names.values())] for x in (ret, price))
    res = eur.compare_hedge(ret, price, cpi(), 50_000)
    assert res["cartera"].nunique() == 6
    assert res.groupby("cartera")["inicio"].apply(tuple).nunique() == 1
    first = res[res["inicio"] == res["inicio"].min()].set_index("cartera")["final"]
    growth = (1 + ret.loc[:res["fin"].min(), eur.HEDGED].iloc[1:]).prod()
    assert first["100 % bolsa, cubierta"] == pytest.approx(50_000 * growth)
    # con el mismo ETF en los dos papeles, el resultado es el mismo
    ret[eur.HEDGED], price[eur.HEDGED] = ret[eur.UNHEDGED], price[eur.UNHEDGED]
    t = eur.compare_hedge(ret, price, cpi(), 50_000).pivot(index="inicio", columns="cartera", values="final")
    assert t["60/40 fijo, cubierta"].tolist() == t["60/40 fijo, sin cubrir"].tolist()
