"""Pruebas del Nivel 1: python -m pytest test_motor_bt.py

Las cuatro primeras son las obligatorias del plan. En todas se conoce la respuesta.
"""

import numpy as np
import pandas as pd
import pytest

from motor_bt import backtest, resumen
from motor_bt_acciones import backtest_acciones


def mercado(n=500, m=6, semilla=0):
    rng = np.random.default_rng(semilla)
    f = pd.bdate_range("2020-01-01", periods=n)
    return pd.DataFrame(100 * np.exp(rng.normal(0.0003, 0.015, (n, m)).cumsum(0)), f, list("ABCDEF")[:m])


def pesos_al_azar(precios, cada=21, semilla=1, invertido=1.0):
    rng = np.random.default_rng(semilla)
    f = precios.index[::cada]
    w = rng.random((len(f), precios.shape[1]))
    return pd.DataFrame(invertido * w / w.sum(1, keepdims=True), f, precios.columns)


# 1. Un solo activo, sin costes: la rentabilidad es la del activo.
def test_1_un_solo_activo():
    p = mercado(m=1)
    r = backtest(p, pd.DataFrame({"A": [1.0]}, [p.index[0]]))
    assert r.retornos.iloc[:2].eq(0).all()  # se compra al cierre del segundo día
    assert np.prod(1 + r.retornos) == pytest.approx(p["A"].iloc[-1] / p["A"].iloc[1], rel=1e-12)


# 2. Pesos constantes, sin costes: coincide con la fórmula del rebalanceo periódico.
@pytest.mark.parametrize("cada", [1, 21])
def test_2_pesos_constantes(cada):
    p = mercado()
    w = np.array([0.3, 0.25, 0.2, 0.1, 0.1, 0.05])
    f = p.index[::cada]
    r = backtest(p, pd.DataFrame([w] * len(f), f, p.columns))
    x = p.to_numpy()
    cortes = [*range(1, len(p), cada)]
    cortes += [len(p) - 1] if cortes[-1] != len(p) - 1 else []
    formula = np.prod([w @ (x[b] / x[a]) for a, b in zip(cortes, cortes[1:])])
    assert np.prod(1 + r.retornos) == pytest.approx(formula, rel=1e-12)


# 3. Rotación: coincide con la suma hecha a mano.
def test_3_rotacion_a_mano():
    f = pd.bdate_range("2020-01-01", periods=4)
    p = pd.DataFrame({"A": [10, 10, 12, 12.0], "B": [10, 10, 10, 10.0]}, f)
    w = pd.DataFrame({"A": [0.5, 0.5], "B": [0.5, 0.5]}, f[:2])
    r = backtest(p, w, coste_bps=100)
    # Día 2: se compra todo. Día 3: A sube un 20 % y pesa 0,6/1,1.
    assert r.rotacion.iloc[1] == pytest.approx(0.5)
    a = 0.6 / 1.1
    assert r.rotacion.iloc[2] == pytest.approx(0.5 * (abs(0.5 - a) + abs(0.5 - (1 - a))))
    assert r.costes.iloc[1] == pytest.approx(0.01)  # se negocia el 100 % al 1 %


# 4. Truncamiento: añadir futuro no puede cambiar el pasado.
@pytest.mark.parametrize("corte", [100, 245, 302, 400])  # 245 y 302 caen dentro de un hueco
def test_4_truncamiento(corte):
    p = mercado()
    p.iloc[240:, 2] = np.nan  # una empresa desaparece
    p.iloc[300:304, 1] = np.nan  # y otra tiene un hueco
    w = pesos_al_azar(p)
    largo = backtest(p, w, 10, perdida_baja=0.5)
    corto = backtest(p.iloc[:corte], w[w.index <= p.index[corte - 1]], 10, perdida_baja=0.5)
    assert (largo.retornos.iloc[:corte] - corto.retornos).abs().max() < 1e-12


# 5. El adivino: el truncamiento NO detecta esta trampa, por eso hace falta otra prueba.
def pesos_del_adivino(p):
    """Compra cada día el activo que más ha subido ESE MISMO día."""
    r = p.pct_change(fill_method=None).fillna(0)
    return (r.eq(r.max(axis=1), axis=0)).astype(float).pipe(lambda x: x.div(x.sum(axis=1), axis=0))


def motor_tramposo(p, w):
    return (w * p.pct_change(fill_method=None).fillna(0)).sum(axis=1)  # pesos de t × retorno de t


def test_5_el_adivino_no_gana_con_nuestro_motor():
    p = mercado(n=2000)
    w = pesos_del_adivino(p)
    trampa = motor_tramposo(p, w)
    assert trampa.mean() * 252 > 3  # más del 300 % anual: imposible
    pd.testing.assert_series_equal(trampa.iloc[:900], motor_tramposo(p.iloc[:900], w.iloc[:900]))  # y supera el truncamiento
    for retraso in (0, 1):
        r = backtest(p, w, retraso=retraso).retornos - p.pct_change().mean(axis=1).fillna(0)
        assert abs(r.mean() / r.std() * len(r) ** 0.5) < 3  # sin ventaja apreciable


# 6. Dos versiones independientes dan lo mismo, con costes, huecos y bajas.
@pytest.mark.parametrize("semilla", range(5))
@pytest.mark.parametrize("retraso", [0, 1, 3])
def test_6_dos_versiones(semilla, retraso):
    p = mercado(semilla=semilla)
    rng = np.random.default_rng(semilla)
    p = p.mask(rng.random(p.shape) < 0.03)
    p.iloc[200:, 0] = np.nan
    p.iloc[:50, 3] = np.nan
    w = pesos_al_azar(p, cada=7, semilla=semilla, invertido=0.9 + 0.1 * (semilla % 2))
    a = (1 + backtest(p, w, 15, retraso, perdida_baja=0.3).retornos).cumprod()
    b = backtest_acciones(p, w, 15, retraso, perdida_baja=0.3)
    np.testing.assert_allclose(a, b, rtol=1e-10)


def test_7_baja_con_perdida_total_y_datos_malos():
    p = mercado(n=60, m=2)
    p.iloc[30:, 0] = np.nan
    w = pd.DataFrame({"A": [0.4], "B": [0.0]}, [p.index[0]])
    r = backtest(p, w, perdida_baja=1.0, max_sin_precio=5)
    v = (1 + r.retornos).cumprod()
    assert v.iloc[33] > 0.7 and v.iloc[-1] == pytest.approx(0.6)  # queda el efectivo
    for malo in (w * -1, w * 3, w * np.nan):
        with pytest.raises(ValueError):
            backtest(p, malo)
    with pytest.raises(ValueError):
        backtest(-p, w)


def test_8_resumen_cuenta_la_caida_desde_el_inicio():
    f = pd.bdate_range("2020-01-01", periods=4)
    p = pd.DataFrame({"A": [10, 10, 8, 9.0]}, f)
    r = backtest(p, pd.DataFrame({"A": [1.0]}, f[:1]))
    assert resumen(r)["peor_caida"] == pytest.approx(-0.2)
