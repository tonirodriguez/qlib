"""Pruebas del Nivel 6: python -m pytest test_hipotesis_001.py

Se prueba el código con datos inventados ANTES de tocar los de verdad.
"""

import numpy as np
import pandas as pd
import pytest

import hipotesis_001 as h


def test_los_cuatro_dias_son_los_que_dice_el_plan():
    f = pd.bdate_range("2020-01-01", "2020-04-15")
    r = pd.Series(0.0, f)
    r[["2020-01-31", "2020-02-03", "2020-02-04", "2020-02-05"]] = 0.01
    d = h.diferencias(r)
    assert list(d.index) == [pd.Timestamp("2020-01-31"), pd.Timestamp("2020-02-28")]
    assert d.to_list() == pytest.approx([1.0, 0.0])


def test_la_estrategia_cobra_justo_esos_dias():
    p = pd.Series(100.0, pd.bdate_range("2020-01-01", "2020-04-15"))
    p["2020-01-31":] *= 1.10  # sube el último día de enero
    p["2020-02-05":] *= 1.10  # y el tercero de febrero
    p["2020-02-06":] *= 0.50  # se hunde al día siguiente, ya fuera
    r = h.backtest(p.to_frame("SPY"), pd.DataFrame({"SPY": [1.0, 0.0]}, pd.to_datetime(["2020-01-29", "2020-02-04"])))
    assert np.prod(1 + r.retornos) == pytest.approx(1.21)
    estrategia, _ = h.solo_cambio_de_mes(p)
    assert (1 + estrategia["rentabilidad_anual"]) ** (len(p) / 252) == pytest.approx(1.21 * (1 - h.COSTE_BPS / 1e4) ** 6)  # tres cambios de mes


def test_recupera_el_efecto_puesto_y_no_inventa_si_no_lo_hay():
    con = [h.medir_media(h.diferencias(h.inventar(0.15, semilla=s).pct_change().iloc[1:])) for s in range(150)]
    sin = [h.medir_media(h.diferencias(h.inventar(0.0, semilla=s).pct_change().iloc[1:])) for s in range(150)]
    assert np.mean([m.media for m in con]) == pytest.approx(0.15, abs=0.015)
    assert np.mean([m.abajo > 0 for m in con]) > 0.85  # la potencia que promete el plan
    assert np.mean([m.p < 0.05 for m in sin]) < 0.10


def test_el_veredicto_sigue_el_criterio_escrito():
    class M:
        def __init__(self, abajo, media, arriba):
            self.abajo, self.media, self.arriba = abajo, media, arriba

    assert h.veredicto(M(0.02, 0.1, 0.18), 0.9, 0.5) == "éxito"
    assert h.veredicto(M(0.02, 0.1, 0.18), 0.4, 0.5) == "no concluyente"
    assert h.veredicto(M(-0.05, 0.05, 0.16), 0.9, 0.5) == "no concluyente"
    assert h.veredicto(M(-0.05, 0.03, 0.11), 0.9, 0.5) == "abandono"
    assert h.veredicto(M(-0.2, -0.01, 0.18), 0.9, 0.5) == "abandono"


def test_no_se_repite(monkeypatch, tmp_path, capsys):
    hecho = tmp_path / "r.json"
    hecho.write_text("{}")
    monkeypatch.setattr(h, "SALIDA", hecho)
    monkeypatch.setattr("sys.argv", ["x"])
    assert h.main() == 1 and hecho.read_text() == "{}"
