"""Pruebas de glide_path.py con datos sintéticos: validan la lógica, no son resultados.

Uso:
    pytest work/estrategias/test_glide_path.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import glide_path as gp  # noqa: E402
from permanent_portfolio import commission  # noqa: E402


def synthetic(start="2007-05-30", end="2018-12-31", seed=0, mu=(0.0004, 0.0001), sd=(0.012, 0.009)):
    dates = pd.bdate_range(start, end)
    rng = np.random.default_rng(seed)
    ret = pd.DataFrame(rng.normal(mu, sd, (len(dates), 2)), index=dates, columns=["SPY", "TLT"])
    price = 100 * (1 + ret).cumprod()
    ret.iloc[0] = np.nan                       # como pct_change
    return ret, price


def flat_cpi(value=100.0):
    return pd.Series(value, index=pd.date_range("2007-01-01", "2030-01-01", freq="MS"))


def test_pesos_siguen_la_tabla_del_documento():
    w = dict(zip(range(58, 68), gp.glide_weights()))
    assert [w[a] for a in (58, 62, 65, 67)] == pytest.approx([0.60, 0.52, 0.46, 0.40])
    assert w[60] == pytest.approx(0.56)
    assert w[66] == pytest.approx(0.43)
    assert (np.diff(list(w.values())) < 0).all()


def test_un_rebalanceo_calculado_a_mano():
    dates = pd.bdate_range("2020-01-01", periods=3)
    ret = pd.DataFrame({"SPY": [np.nan, 0.10, 0.10], "TLT": [np.nan, 0.0, -0.10]}, index=dates)
    price = pd.DataFrame({"SPY": [10.0, 11.0, 12.1], "TLT": [10.0, 10.0, 9.0]}, index=dates)
    eq, fees = gp.simulate_window(ret, price, [0.6, 0.5], [1], "fixed", 100_000.0)
    # día 1: 66.000 + 40.000 = 106.000; al 50 % son 53.000 por pata: 13.000 USD por orden
    fee = 0.005 * 13_000 / 11 + 0.005 * 13_000 / 10
    assert fees == pytest.approx(fee)
    assert eq == pytest.approx([100_000, 106_000 - fee, (106_000 - fee) * (0.5 * 1.1 + 0.5 * 0.9)])


def test_coincide_con_un_bucle_diario_independiente():
    ret, price = synthetic()
    i0, i1, anniv = next(gp.windows(ret.index))
    r, p, w = ret.iloc[i0:i1 + 1], price.iloc[i0:i1 + 1], gp.glide_weights()
    s, b, expected = 30_000.0, 20_000.0, [50_000.0]
    for i in range(1, len(r)):
        s, b = s * (1 + r["SPY"].iloc[i]), b * (1 + r["TLT"].iloc[i])
        if i in anniv:
            tot, k = s + b, anniv.index(i) + 1
            c = (commission("tiered", abs(tot * w[k] - s) / p["SPY"].iloc[i], p["SPY"].iloc[i])
                 + commission("tiered", abs(tot * (1 - w[k]) - b) / p["TLT"].iloc[i], p["TLT"].iloc[i]))
            s, b = (tot - c) * w[k], (tot - c) * (1 - w[k])
        expected.append(s + b)
    eq, _ = gp.simulate_window(r, p, w, anniv, "tiered")
    np.testing.assert_allclose(eq, expected, rtol=1e-10)


def test_si_los_dos_activos_rinden_igual_el_glide_path_no_cambia_nada():
    ret, price = synthetic()
    ret["TLT"], price["TLT"] = ret["SPY"], price["SPY"]
    res = gp.rolling(ret, price, flat_cpi(), cost="lite")
    assert gp.paired(res, "final").abs().max() < 1e-6
    assert gp.paired(res, "MaxDD %").abs().max() < 1e-9


def test_el_signo_de_la_diferencia_es_el_esperado():
    # bolsa siempre por encima de bonos: quitar bolsa resta; al revés, suma
    for mu, sign in (((0.0005, 0.0), -1), ((0.0, 0.0005), 1)):
        ret, price = synthetic(mu=mu, sd=(0, 0))
        assert (sign * gp.paired(gp.rolling(ret, price, flat_cpi()), "final") > 0).all()


def test_ventanas_completas_de_nueve_anios():
    dates = pd.bdate_range("2007-05-30", "2018-12-31")
    wins = list(gp.windows(dates))
    assert len(wins) == 32                     # entradas de 2007-05 a 2009-12
    for i0, i1, anniv in wins:
        end = dates[i0] + pd.DateOffset(years=9)
        assert end - pd.Timedelta(days=4) <= dates[i1] <= end
        assert len(anniv) == 8 and 0 < anniv[0] and anniv[-1] < i1 - i0
        for k, a in enumerate(anniv, 1):
            lag = dates[i0 + a] - (dates[i0] + pd.DateOffset(years=k))
            assert pd.Timedelta(0) <= lag <= pd.Timedelta(days=4)


def test_no_usa_datos_fuera_de_la_ventana():
    ret, price = synthetic()
    base = gp.rolling(ret, price, flat_cpi()).iloc[:2]
    _, i1, _ = next(gp.windows(ret.index))
    ret.iloc[i1 + 1:] = -0.05
    price.iloc[i1 + 1:] = 1.0
    pd.testing.assert_frame_equal(base, gp.rolling(ret, price, flat_cpi()).iloc[:2])


def test_caida_maxima_cuenta_desde_el_capital_inicial():
    assert gp.max_drawdown(np.array([100.0, 80.0, 90.0])) == pytest.approx(-0.20)
    assert gp.max_drawdown(np.array([100.0, 101.0, 102.0])) == 0.0


def test_capital_real_descuenta_el_cpi_y_tolera_meses_sin_dato():
    ret, price = synthetic(end="2016-07-29")
    cpi = flat_cpi()
    cpi.loc["2016-01-01":] = 125.0
    cpi.loc["2016-05-01"] = np.nan             # hueco como el de FRED en 2025-10
    first = gp.rolling(ret, price, cpi).iloc[0]
    assert first["final real"] == pytest.approx(first["final"] / 1.25)


def test_solape():
    ret, price = synthetic(end="2026-12-16")
    info = gp.overlap_info(gp.rolling(ret, price, flat_cpi()))
    assert info["ventanas"] == 128
    assert info["sin solape"] == 2
    assert info["solape entre consecutivas %"] > 98


def test_prepare_descarta_dias_sin_precio_y_rechaza_huecos():
    ret, price = synthetic(end="2007-12-31")
    price.iloc[-1, 0] = np.nan                 # última sesión aún sin cierre
    r, p = gp.prepare(ret, price)
    assert len(r) == len(p) == len(ret) - 1
    ret.iloc[50, 1] = np.nan
    with pytest.raises(ValueError, match="Faltan retornos"):
        gp.prepare(ret, price)


def test_error_claro_si_no_hay_ventanas():
    ret, price = synthetic(end="2010-12-31")
    with pytest.raises(ValueError, match="ventana completa"):
        gp.rolling(ret, price, flat_cpi())
