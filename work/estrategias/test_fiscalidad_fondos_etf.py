"""Pruebas de `fiscalidad_fondos_etf.py` con casos calculados a mano."""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import fiscalidad_fondos_etf as f  # noqa: E402


def test_tramos():
    assert f.impuesto(6000) == pytest.approx(1140)
    assert f.impuesto(50000) == pytest.approx(10380)
    assert f.impuesto(-5) == 0


def test_fifo():
    l = [[0, 50, 100], [1, 100, 100]]
    t = f.sacar(l, 150)
    assert f.ganancia(t) == pytest.approx(50)
    assert f.valor(l) == pytest.approx(50)


def test_perdidas_4_anios():
    h = f.Hacienda()
    h.pagar(-1000)
    assert h.pagar(400) == 0
    for _ in range(3):
        last = h.pagar(100)
    assert last == 0
    assert h.pagar(1000) == pytest.approx(190)


def test_sin_rentabilidad_todo_igual():
    r = np.zeros((9, 2))
    for v in ("fondos", "etf"):
        for a in (0, 3000):
            assert f.simular(r, f.GLIDE, v, a)[0] == pytest.approx(50000 + 8 * a)


def test_fondos_conserva_ganancia():
    r = np.full((9, 2), 0.05)
    g = 50000 * (1.05**9 - 1)
    n, a = f.simular(r, f.GLIDE, "fondos")
    assert a == 0
    assert n == pytest.approx(50000 + g - f.impuesto(g))


def test_etf_a_mano_un_rebalanceo():
    # bolsa +10 % el primer año, luego nada: 33000/20000 -> objetivo 31800;
    # se venden 1200, ganancia 109,09
    r = np.zeros((9, 2))
    r[0, 0] = 0.1
    n, a = f.simular(r, f.FIJO, "etf")
    assert a == pytest.approx(1200 / 11 * 0.19, rel=0.02)
    assert n == pytest.approx(53000 - 3000 * 0.19, abs=0.5)


def test_retirada_sin_rentabilidad():
    for v in ("fondos", "etf"):
        assert f.simular(np.zeros((29, 2)), f.GLIDE, v, 3000, 20)[0] == pytest.approx(74000)


def test_otras_rentas_suben_tramo():
    h = f.Hacienda(6000)
    assert h.pagar(1000) == pytest.approx(210)


def test_misma_pata_retirada_igual_a_cuenta():
    r = np.full((29, 2), 0.0)
    r[:9] = 0.05
    n, _ = f.simular(r, f.GLIDE, "fondos", 0, 20)
    g = 50000 * (1.05**9 - 1)
    assert n == pytest.approx(50000 + g - 0.19 * g)  # cada año < 6.000 EUR de ganancia
