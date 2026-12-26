"""Pruebas del Nivel 2: python -m pytest test_estadistica.py

Fabricamos muchos mercados en los que la respuesta la ponemos nosotros.
"""

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from estadistica import comparar, evaluar_senal, fechas_necesarias, ic_por_fecha, medir_media, rentabilidad_futura


def tabla(x):
    return pd.DataFrame(x, pd.bdate_range("2015-01-01", periods=len(x)), [f"S{i}" for i in range(x.shape[1])])


def senal_y_futuro(rng, ic, fechas=100, acciones=50):
    """Señal y rentabilidad con un IC de Spearman impuesto (relación exacta en la normal)."""
    rho = 2 * np.sin(np.pi * ic / 6)
    s = rng.normal(size=(fechas, acciones))
    mercado = rng.normal(size=(fechas, 1))  # mueve a todas a la vez: no altera el orden
    return tabla(s), tabla(rho * s + (1 - rho**2) ** 0.5 * rng.normal(size=s.shape) + mercado)


def mercado_sin_senal(rng, dias=800, acciones=40, sectores=4):
    """La señal es una manía fija por ciertos sectores. No predice nada."""
    sector = np.arange(acciones) % sectores
    r = 0.01 * rng.normal(size=(dias, sectores))[:, sector] + 0.01 * rng.normal(size=(dias, acciones))
    s = rng.normal(size=sectores)[sector] + 0.5 * rng.normal(size=acciones)
    return tabla(np.tile(s, (dias, 1))), tabla(100 * np.exp(r.cumsum(0)))


# 1 y 2 del plan: 1.000 mercados con un IC real de 0,05.
def test_recupera_el_ic_impuesto_y_el_intervalo_acierta_el_95():
    rng = np.random.default_rng(0)
    m = [medir_media(ic_por_fecha(*senal_y_futuro(rng, 0.05))) for _ in range(1000)]
    assert np.mean([x.media for x in m]) == pytest.approx(0.05, abs=0.002)
    assert 0.93 <= np.mean([x.abajo <= 0.05 <= x.arriba for x in m]) <= 0.97


# 3 del plan: con rentabilidades solapadas, el t clásico se infla y el nuestro no.
def test_solapamiento():
    rng = np.random.default_rng(1)
    m = [evaluar_senal(*mercado_sin_senal(rng), horizonte=20) for _ in range(300)]
    ingenuo = np.mean([abs(x.t_ingenuo) > 1.96 for x in m])
    honesto = np.mean([x.p < 0.05 for x in m])
    assert ingenuo > 0.4  # «descubre» algo inexistente casi la mitad de las veces
    assert honesto < 0.10  # debería ser 0,05; el margen es el ruido de 300 intentos


def test_n_efectivo_con_solapamiento_conocido():
    """Sumas móviles de h ruidos: la teoría dice n / (suma de autocorrelaciones)."""
    rng = np.random.default_rng(2)
    h, n = 20, 4000
    suma = 1 + 2 * sum((1 - k / h) for k in range(1, h))  # = h
    x = [np.convolve(rng.normal(size=n + h - 1), np.ones(h), "valid") for _ in range(200)]
    assert np.mean([medir_media(v, h).error ** 2 / v.var() for v in x]) == pytest.approx(suma / n, rel=0.1)


def test_coincide_con_la_t_de_toda_la_vida_si_no_hay_solapamiento():
    x = np.random.default_rng(3).normal(0.1, 1, 200)
    m, ref = medir_media(x), stats.ttest_1samp(x, 0)
    assert (m.t, m.p) == pytest.approx((ref.statistic, ref.pvalue))
    assert m.n_efectivo == pytest.approx(200)


def test_ic_igual_que_scipy_y_con_huecos():
    rng = np.random.default_rng(4)
    s, f = senal_y_futuro(rng, 0.3, fechas=5, acciones=30)
    s.iloc[0, :5] = np.nan
    f.iloc[1, 3:9] = np.nan
    s.iloc[2, 5:] = np.nan  # quedan 5 acciones: se descarta la fecha
    ic = ic_por_fecha(s, f)
    assert len(ic) == 4
    for d in ic.index:
        ok = s.loc[d].notna() & f.loc[d].notna()
        assert ic[d] == pytest.approx(stats.spearmanr(s.loc[d][ok], f.loc[d][ok]).statistic)


def test_la_rentabilidad_empieza_despues_de_la_senal():
    p = tabla(np.array([[10.0], [20.0], [30.0], [60.0]]))
    assert rentabilidad_futura(p, 1).iloc[0, 0] == pytest.approx(0.5)  # de 20 a 30, no de 10 a 20


def test_potencia():
    """Con las fechas que pide la fórmula, el efecto se detecta 8 de cada 10 veces."""
    n = fechas_necesarias(0.05, 0.2)
    x = np.random.default_rng(5).normal(0.05, 0.2, (4000, n))
    t = x.mean(1) / (x.std(1, ddof=1) / n**0.5)
    assert (t > stats.t.ppf(0.975, n - 1)).mean() == pytest.approx(0.8, abs=0.03)


def test_comparar_y_muestras_demasiado_cortas():
    f = pd.bdate_range("2015-01-01", periods=2000)
    rng = np.random.default_rng(6)
    base = pd.Series(rng.normal(0, 0.01, 2000), f)
    extra = pd.Series(rng.normal(0.2 / 252, 0.002, 2000), f)
    m = comparar(base + extra, base)
    assert m.abajo < 0.2 < m.arriba and m.p < 0.001
    with pytest.raises(ValueError):
        medir_media(np.zeros(2130), horizonte=120)
