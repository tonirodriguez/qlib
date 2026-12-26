"""Pruebas de retirada_eur.py con datos sintéticos: validan la lógica, no son resultados.

Uso:
    pytest work/estrategias/test_retirada_eur.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import retirada_eur as re_  # noqa: E402
from permanent_portfolio import commission  # noqa: E402


def by_hand(ret, weights, rate, index, capital=100_000.0):
    """La misma retirada, escrita aparte: mes a mes y pata a pata, con `commission`."""
    legs, history = [capital * w for w in weights], []
    for t, month in enumerate(ret):
        total, pay = sum(legs), capital * rate / 12 * index[t]
        orders = [pay * v / total for v in legs]
        cost = sum(commission("xetra", o, 1.0) for o in orders if o > 0)
        if total < pay + cost:
            return history, t
        legs = [(v - (pay + cost) * v / total) * (1 + r) for v, r in zip(legs, month)]
        if t and t % 12 == 0:
            total = sum(legs)
            cost = sum(commission("xetra", abs(total * w - v), 1.0) for v, w in zip(legs, weights)
                       if abs(total * w - v) > 1e-9)
            legs = [(total - cost) * w for w in weights]
        history.append(sum(legs))
    return history, -1


@pytest.mark.parametrize("rate", [0.04, 0.12])                # una que aguanta y otra que se agota
def test_coincide_con_un_calculo_independiente(rate):
    rng = np.random.default_rng(1)
    ret = rng.normal([0.006, 0.001], [0.04, 0.005], (3, 180, 2))
    index = 1.002 ** np.arange(180)
    curve, out, _ = re_.simulate(ret, [0.6, 0.4], rate, index)
    for k in range(3):
        history, end = by_hand(ret[k], [0.6, 0.4], rate, index)
        assert out[k] == end
        assert curve[k, :len(history)] == pytest.approx(history)
        assert (curve[k, len(history):] == 0).all()
    assert (out >= 0).all() == (rate == 0.12)


def test_sin_rentabilidad_solo_salen_retiradas_y_comisiones():
    curve, out, fees = re_.simulate(np.zeros((1, 24, 1)), [1.0], 0.06)
    assert curve[0, -1] == pytest.approx(100_000 - 24 * (500 + 3))
    assert fees[0] == pytest.approx(24 * 3) and out[0] == -1


def test_se_agota_cuando_toca():
    # 100.000 / (1.000 + 3) = 99,7: se pagan 99 meses completos
    _, out, _ = re_.simulate(np.zeros((1, 120, 1)), [1.0], 0.12)
    assert out[0] == 99


def test_comision_vectorizada():
    amounts = np.array([0.0, 333.0, 6_000.0, 20_000.0])
    assert re_.order_fee(amounts) == pytest.approx([0, *(commission("xetra", a, 1.0) for a in amounts[1:])])


def test_tasa_maxima():
    ret, index = np.zeros((1, 120, 1)), np.ones(120)
    assert re_.max_rate(ret, [1.0], index) == pytest.approx((100_000 / 120 - 3) * 12 / 100_000, abs=1e-6)


def test_bloques_seguidos_y_repetibles():
    idx = re_.block_index(50, 200, 25)
    assert idx.shape == (200, 300)
    blocks = idx.reshape(-1, 12)
    assert ((np.diff(blocks, axis=1) % 50) == 1).all()
    assert (idx == re_.block_index(50, 200, 25)).all()


def test_versiones_prudentes():
    rng = np.random.default_rng(2)
    real = pd.DataFrame(rng.normal([0.009, -0.001, 0.002], [0.04, 0.003, 0.01], (200, 3)), columns=["B", "corta", "larga"])
    a = re_.annual(re_.adjust(real, "B", "prudente").to_numpy())
    assert a == pytest.approx([0.04, 0, 0], abs=1e-9)
    s = re_.annual(re_.adjust(real, "B", "prudente estricta").to_numpy())
    assert s == pytest.approx(np.minimum(re_.annual(real.to_numpy()), [0.04, 0, 0]), abs=1e-9)
    diff = real - re_.adjust(real, "B", "prudente")           # la constante no cambia la forma
    assert diff.std().max() < 1e-12


def test_rentabilidad_real_y_meses_incompletos():
    dates = pd.bdate_range("2020-01-15", "2020-04-10")
    ret = pd.DataFrame({"A": 0.0}, index=dates)
    ret.loc["2020-02-10", "A"] = 0.10
    cpi = pd.Series([100, 110, 110.0], index=pd.date_range("2020-01-01", periods=3, freq="MS"))
    ret_m, level = re_.monthly(ret, cpi)
    assert level.tolist() == [100, 110, 110, 110]              # abril aún no está publicado
    real = re_.real_months(ret_m, level)
    assert [str(m) for m in real.index] == ["2020-02", "2020-03"]
    assert real["A"].tolist() == pytest.approx([0.0, 0.0])
