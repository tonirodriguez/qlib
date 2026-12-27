"""Pruebas del Nivel 4: python -m pytest test_atribucion.py"""

import numpy as np
import pandas as pd
import pytest

from atribucion import SESIONES, atribuir


def dias(n):
    return pd.bdate_range("2015-01-01", periods=n)


def factores(rng, n=2000):
    x = rng.normal([0.0004, 0.0, 0.0002], [0.011, 0.005, 0.006], (n, 3))
    return pd.DataFrame(x, dias(n), ["mercado", "tamaño", "momentum"])


# Las tres del plan.
def test_el_mercado_es_beta_1_y_alfa_0():
    m = factores(np.random.default_rng(0))[["mercado"]]
    a = atribuir(m["mercado"], m)
    assert (a.betas["mercado"], a.r2) == pytest.approx((1, 1))
    assert a.alfa == pytest.approx(0, abs=1e-12)


def test_el_mercado_por_dos_es_beta_2():
    m = factores(np.random.default_rng(0))[["mercado"]]
    a = atribuir(2 * m["mercado"], m)
    assert a.betas["mercado"] == pytest.approx(2) and a.alfa == pytest.approx(0, abs=1e-12)


def test_treinta_acciones_al_azar():
    rng = np.random.default_rng(1)
    n, acciones = 2000, 500
    m = factores(rng, n)[["mercado"]]
    beta = rng.normal(1, 0.3, acciones)
    r = m.to_numpy() * beta + rng.normal(0, 0.018, (n, acciones))
    a = [atribuir(pd.Series(r[:, rng.choice(acciones, 30, replace=False)].mean(1), m.index), m) for _ in range(200)]
    assert np.mean([x.betas["mercado"] for x in a]) == pytest.approx(1, abs=0.05)
    assert abs(np.mean([x.alfa for x in a])) < 0.02


# Y algunas más.
def test_recupera_lo_que_hemos_puesto_y_el_reparto_cuadra():
    rng = np.random.default_rng(2)
    f = factores(rng, 5000)
    y = 0.03 / SESIONES + f @ [0.8, 0.5, -0.3] + rng.normal(0, 0.002, 5000)
    a = atribuir(y, f)
    assert a.betas.to_list() == pytest.approx([0.8, 0.5, -0.3], abs=0.02)
    assert abs(a.alfa - 0.03) < 3 * a.error_alfa
    assert a.reparto.sum() == pytest.approx(y.mean() * SESIONES)


def test_un_alfa_inexistente_se_descubre_el_5_por_ciento():
    rng = np.random.default_rng(3)
    t = []
    for _ in range(500):
        f = factores(rng, 750)
        t.append(atribuir(f @ [1, 0.4, 0] + rng.normal(0, 0.005, 750), f).t_alfa)
    assert 0.03 <= np.mean(np.abs(t) > 1.96) <= 0.085


def test_olvidar_un_factor_fabrica_alfa():
    """Una cartera de pequeñas empresas cuando las pequeñas suben más."""
    rng = np.random.default_rng(4)
    f = factores(rng, 5000)
    f["tamaño"] += 0.0004  # las pequeñas ganan 10 puntos más al año
    y = f["mercado"] + 0.8 * f["tamaño"] + rng.normal(0, 0.001, 5000)
    assert atribuir(y, f[["mercado"]]).alfa > 0.05
    assert abs(atribuir(y, f).alfa) < 0.01


def test_olvidar_el_efectivo_fabrica_alfa():
    """Mitad en bolsa y mitad en efectivo al 4 %: no hay ninguna habilidad."""
    f = factores(np.random.default_rng(5))
    caja = pd.Series(0.04 / SESIONES, f.index)
    y = 0.5 * f["mercado"] + 0.5 * caja
    assert atribuir(y, f[["mercado"]]).alfa == pytest.approx(0.02)
    a = atribuir(y, f[["mercado"]], caja)
    assert a.alfa == pytest.approx(0, abs=1e-10) and a.betas["mercado"] == pytest.approx(0.5)


def test_avisa_si_no_se_puede():
    f = factores(np.random.default_rng(6))
    with pytest.raises(ValueError):
        atribuir(f["mercado"].iloc[:50], f)
    with pytest.raises(ValueError):
        atribuir(f["mercado"], f.assign(copia=f["mercado"] * 2))
