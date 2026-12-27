"""Pruebas del Nivel 3: python -m pytest test_calibracion_nula.py"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import calibracion_nula as c


def ruido(rng, dias=300, acciones=60):
    return 0.01 * rng.normal(size=(dias, 1)) + 0.015 * rng.normal(size=(dias, acciones))


# La prueba del plan: con datos al azar, un contraste del 5 % rechaza el 5 %.
def test_la_permutacion_rechaza_el_5_por_ciento():
    rng = np.random.default_rng(0)
    p = []
    for _ in range(400):
        r = ruido(rng, 130, 40)
        p.append(c.p_permutacion(r, np.tile(rng.normal(size=40), (130, 1)), rng, veces=39, top=8))
    assert 0.025 <= np.mean(np.array(p) <= 0.05) <= 0.08


def test_la_permutacion_encuentra_una_senal_de_verdad():
    rng = np.random.default_rng(1)
    bueno = rng.normal(size=60)
    r = ruido(rng, 600) + 0.0015 * bueno
    assert c.p_permutacion(r, np.tile(bueno, (600, 1)), rng, veces=99, top=10) == 0.01


def test_probar_veinte_ideas_y_quedarse_la_mejor():
    """Con ideas independientes: la fórmula 1 − 0,95^k y el Sharpe deflactado."""
    rng = np.random.default_rng(2)
    dias, k = 1000, 20
    suerte = deflactado = 0
    maximos = []
    for _ in range(600):
        x = rng.normal(0, 0.01, (k, dias))
        s = x.mean(1) / x.std(1, ddof=1) * c.SESIONES**0.5
        mejor = s.argmax()
        maximos.append(s.max())
        suerte += s[mejor] / c.SESIONES**0.5 * dias**0.5 > 1.645
        deflactado += c.sharpe_deflactado(x[mejor], k, (c.SESIONES / dias) ** 0.5) > 0.95
    assert suerte / 600 == pytest.approx(c.riesgo_de_falso_hallazgo(k), abs=0.06)  # 64 %
    assert deflactado / 600 < 0.08
    assert np.mean(maximos) == pytest.approx(c.sharpe_maximo_esperado(k, (c.SESIONES / dias) ** 0.5), rel=0.05)


def test_barajar_no_quita_la_senal_si_no_se_igualan_las_medias():
    rng = np.random.default_rng(3)
    r = ruido(rng, 1000) + np.linspace(-0.001, 0.001, 60)  # unas suben siempre más que otras

    def ventaja(base):
        b = c.barajar_bloques(base, rng)
        acum = np.vstack([np.zeros(60), np.log1p(b).cumsum(0)])
        puntos = np.zeros(b.shape)
        puntos[119:] = acum[120:] - acum[:-120]
        return c.sharpe(c.ventaja_top(b, puntos, 10, desde=120))

    assert np.mean([ventaja(r) for _ in range(30)]) > 1
    assert abs(np.mean([ventaja(c.igualar_medias(r)) for _ in range(60)])) < 0.25


def test_barajar_conserva_lo_que_debe():
    rng = np.random.default_rng(4)
    r = ruido(rng, 500, 5)
    b = c.barajar_bloques(r, rng, 21)
    assert b.shape == r.shape
    filas = {tuple(x) for x in r}
    assert all(tuple(x) in filas for x in b)  # días enteros: las acciones siguen juntas
    assert any((b[:21] == r[i : i + 21]).all() for i in range(480)) or (b[0] == r[-21:]).all(1).any()


def test_misma_cuenta_que_el_motor_del_nivel_1():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "nivel1"))
    motor = pytest.importorskip("motor_bt")
    rng = np.random.default_rng(5)
    r = ruido(rng, 200, 12)
    r[0] = 0
    puntos = rng.normal(size=r.shape)
    f = pd.bdate_range("2020-01-01", periods=200)
    precios = pd.DataFrame(100 * np.cumprod(1 + r, 0), f)
    decision = f[0:198:21]
    w = pd.DataFrame(0.0, decision, precios.columns)
    for d in decision:
        w.loc[d, np.argsort(-puntos[f.get_loc(d)])[:4]] = 0.25
    iguales = pd.DataFrame(1 / 12, decision, precios.columns)
    # El motor cobra el coste al cierre de t+1; aquí se resta en t+2. Sin coste, idéntico.
    dif = motor.backtest(precios, w).retornos - motor.backtest(precios, iguales).retornos
    np.testing.assert_allclose(c.ventaja_top(r, puntos, 4), dif.iloc[2:], atol=1e-12)
