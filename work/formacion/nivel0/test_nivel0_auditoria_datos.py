"""Pruebas del Nivel 0: python -m pytest test_nivel0_auditoria_datos.py"""

import numpy as np
import pandas as pd
import pytest

import nivel0_auditoria_datos as n0


@pytest.mark.parametrize("semilla", range(5))
def test_dos_caminos_recuperan_lo_impuesto(semilla):
    t, real = n0.mercado_sintetico(semilla=semilla)
    assert n0.total_contando_acciones(t) == pytest.approx(real, rel=1e-10)
    assert n0.total_con_factor(t)[0] == pytest.approx(real, rel=1e-10)


def test_sin_dividendos_los_dos_retornos_coinciden():
    t, _ = n0.mercado_sintetico(dividendo=0.0)
    total, precio = n0.total_con_factor(t)
    assert total == pytest.approx(precio, rel=1e-12)


@pytest.fixture
def dataset(tmp_path):
    """Dataset diminuto con fallos puestos a propósito."""
    cal = pd.bdate_range("2017-12-01", "2020-12-31")
    n = len(cal)
    (tmp_path / "calendars").mkdir()
    (tmp_path / "instruments").mkdir()
    (tmp_path / "calendars/day.txt").write_text("\n".join(str(d.date()) for d in cal))
    fin = cal[-1].date()
    (tmp_path / "instruments/sp500.txt").write_text(
        f"BIEN\t2017-12-01\t{fin}\nROTO\t2017-12-01\t{fin}\nVACIO\t2017-12-01\t2019-06-28\n")
    # Lista propia, para que la prueba no lea la real de work/estrategias.
    (tmp_path / "instruments/sp500_liquid.txt").write_text(f"BIEN\t2017-12-01\t{fin}\n")

    def pon(s, campo, x, ini=0):
        d = tmp_path / "features" / s.lower()
        d.mkdir(parents=True, exist_ok=True)
        np.r_[ini, x].astype("<f4").tofile(d / f"{campo}.day.bin")

    factor = np.cumprod(np.where(np.arange(n) % 63 == 62, 1.005, 1.0))  # ~2 % anual
    base = 10 * 1.0002 ** np.arange(n)
    for s in ("BIEN", "ROTO"):
        c = base * factor
        if s == "ROTO":
            c = c.copy()
            c[300:310] = np.nan  # hueco
        ch = pd.Series(c / factor).pct_change(fill_method=None)  # como en us_data: sin dividendos
        for k, v in dict(open=c, high=c, low=c, close=c, factor=factor, change=ch).items():
            pon(s, k, v)
    return n0.Dataset(tmp_path)


def test_auditoria_detecta_los_fallos_puestos(dataset):
    ds = dataset
    li = ds.lista("sp500")
    m = ds.pertenencia(li)
    c, f = ds.matriz(m.columns, "close"), ds.matriz(m.columns, "factor")
    todo = ds.matriz([s.upper() for s in ds.dirs], "close").loc[n0.INICIO : n0.FIN]
    r = {}
    n0.p2_historia(ds, r, todo, m)
    n0.p3_huecos(ds, r, todo, m, c)
    n0.p4_supervivencia(ds, r, li, m, c)
    n0.p5_dividendos(ds, r, m, c, f)
    n0.extra_calidad(ds, r, m, c)
    assert r["p4"]["miembros_desde_2018_sin_ningun_precio"] == ["VACIO"]
    vacio = int(m.loc[n0.INICIO:, "VACIO"].sum())
    assert r["p3"]["2018-2026"]["celdas_nan"] == vacio + 10
    sp = r["p2"]["sp500 (miembros 2018-2026)"]
    assert (sp["tickers"], sp["sin_datos_en_el_periodo"], sp["historia_completa"]) == (3, 1, 1)
    assert sp["de_principio_a_fin_pero_con_huecos"] == 1
    assert r["calidad"]["change_en_dias_con_dividendo"]["igual_al_precio_%"] == 100
    assert r["p2"]["bajas_en_sp500"] == 1
    assert r["p5"]["media_2018_2026_%"] == pytest.approx(2.0, abs=0.1)
    assert r["p5"]["sp500_liquid"]["dividendo_implicito_%"] == pytest.approx(2.0, abs=0.1)
    assert r["calidad"]["ohlc_incoherentes"]["n"] == 0


def test_serie_respeta_la_posicion_inicial(tmp_path):
    (tmp_path / "calendars").mkdir()
    (tmp_path / "calendars/day.txt").write_text("2020-01-02\n2020-01-03\n2020-01-06")
    d = tmp_path / "features/x"
    d.mkdir(parents=True)
    np.array([1, 5, 6], "<f4").tofile(d / "close.day.bin")
    s = n0.Dataset(tmp_path).serie("X", "close")
    assert np.isnan(s[0]) and list(s[1:]) == [5, 6]
