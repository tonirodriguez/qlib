"""Pruebas de comparar_estrategias.py con datos sintéticos: validan la lógica, no son resultados.

Uso:
    pytest work/estrategias/test_comparar_estrategias.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import comparar_estrategias as ce  # noqa: E402
import glide_path as gp  # noqa: E402
import permanent_portfolio as pp  # noqa: E402

COLS = ["SPY", "TLT", "BIL", "GLD"]


def synthetic(end="2017-12-29"):
    dates = pd.bdate_range("2007-05-30", end)
    rng = np.random.default_rng(3)
    ret = pd.DataFrame(rng.normal([4e-4, 1e-4, 5e-5, 3e-4], [0.012, 0.009, 1e-4, 0.011],
                                  (len(dates), 4)), index=dates, columns=COLS)
    price = 100 * (1 + ret).cumprod()
    ret.iloc[0] = np.nan
    return ret, price


def cpi():
    return pd.Series(100.0, index=pd.date_range("2007-01-01", "2030-01-01", freq="MS"))


def test_60_40_y_glide_path_coinciden_con_glide_path_py():
    ret, price = synthetic()
    res = ce.compare(ret, price, cpi()).set_index(["cartera", "inicio"])
    for bond in ("TLT", "BIL"):
        ref = gp.rolling(ret[["SPY", bond]], price[["SPY", bond]], cpi())
        for name in (gp.GLIDE, gp.FIXED):
            a = res.loc[f"{name} ({bond})", ["final", "MaxDD %", "comisiones"]]
            b = ref[ref["cartera"] == name].set_index("inicio")[["final", "MaxDD %", "comisiones"]]
            pd.testing.assert_frame_equal(a, b)


def test_spy_y_capital_real():
    ret, price = synthetic()
    level = cpi()
    level.loc["2016-01-01":] = 125.0
    first = ce.compare(ret, price, level).set_index("cartera").loc[ce.SPY].iloc[0]
    growth = (1 + ret["SPY"].loc[:first["fin"]].iloc[1:]).prod()
    assert first["final"] == pytest.approx(50_000 * growth)
    assert first["final real"] == pytest.approx(first["final"] / 1.25)
    assert first["CAGR real %"] == pytest.approx(100 * ((growth / 1.25) ** (1 / 9) - 1))


def test_pp_rebalancea_por_banda_y_por_aniversario():
    dates = pd.bdate_range("2020-01-01", periods=4)
    ret = pd.DataFrame(0.0, index=dates, columns=COLS)
    ret.loc[dates[1], "SPY"] = 1.0            # SPY pasa al 40 %: salta la banda
    ret.loc[dates[2], "GLD"] = 0.10           # dentro de banda: solo actúa el aniversario
    price = pd.DataFrame(10.0, index=dates, columns=COLS)
    eq, fees = ce.simulate_pp(ret, price, [], "lite", 100.0)
    assert fees == 0
    assert eq == pytest.approx([100, 125, 128.125, 128.125])
    _, con_banda = ce.simulate_pp(ret, price, [], "fixed", 100.0)
    _, con_ambas = ce.simulate_pp(ret, price, [2], "fixed", 100.0)
    assert con_banda == pytest.approx(4)      # cuatro órdenes al mínimo de 1 USD
    assert con_ambas == pytest.approx(8)


def test_caida_del_tramo_final_no_supera_la_de_la_ventana():
    ret, price = synthetic()
    res = ce.compare(ret, price, cpi())
    assert (res["MaxDD final %"] >= res["MaxDD %"] - 1e-9).all()
    # una caída solo en el primer año no cuenta en el tramo final
    ret.loc[:, :], price.loc[:, :] = 0.0, 100.0
    ret.loc[ret.index[50], "SPY"] = -0.5
    first = ce.compare(ret, price, cpi()).set_index("cartera").loc[ce.SPY].iloc[0]
    assert first["MaxDD %"] == pytest.approx(-50)
    assert first["MaxDD final %"] == 0


def test_rechaza_huecos():
    ret, price = synthetic()
    ret.iloc[100, 3] = np.nan
    with pytest.raises(ValueError, match="Faltan retornos"):
        ce.compare(ret, price, cpi())


def test_media_horquilla_solo_encarece_el_rebalanceo(monkeypatch):
    base = pp.commission("fixed", 100, 50)
    assert base == pytest.approx(1.0)
    monkeypatch.setattr(pp, "SPREAD_BP", 5.0)
    assert pp.commission("fixed", 100, 50) == pytest.approx(base + 2.5)      # 5 pb de 5.000
    assert pp.commission("lite", 100, 50) == pytest.approx(2.5)
