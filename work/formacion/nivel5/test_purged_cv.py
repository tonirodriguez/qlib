"""Pruebas del Nivel 5: python -m pytest test_purged_cv.py"""

import numpy as np
import pandas as pd
import pytest

import purged_cv as p


# La del plan: con una señal inútil, el k-fold ingenuo la «descubre» y la purgada no.
def test_una_senal_inutil():
    ics = {}
    for s in range(12):
        fecha, x, y = p.mercado_sin_senal(np.random.default_rng(s))
        for nombre, partes in p.metodos(fecha).items():
            ics.setdefault(nombre, []).append(p.ic_validado(fecha, x, y, partes))
    media = {k: np.mean(v) for k, v in ics.items()}
    error = {k: np.std(v, ddof=1) / 12**0.5 for k, v in ics.items()}
    assert media["k-fold al azar"] > 0.3
    assert abs(media["purgada con embargo"]) < 3 * error["purgada con embargo"] < 0.06
    assert abs(media["avance temporal"]) < 3 * error["avance temporal"]


def test_una_senal_de_verdad_sobrevive_a_la_purga():
    fecha, x, y = p.mercado_sin_senal(np.random.default_rng(0))
    y = y + 0.05 * x[:, 0]
    assert p.ic_validado(fecha, x, y, p.cv_purgada(fecha, 20, embargo=20)) > 0.2


@pytest.mark.parametrize("horizonte,retraso,embargo", [(1, 0, 0), (20, 1, 0), (20, 1, 10), (60, 1, 20)])
def test_ningun_tramo_se_pisa(horizonte, retraso, embargo):
    fechas = np.repeat(pd.bdate_range("2020-01-01", periods=600).to_numpy(), 3)
    dia = np.repeat(np.arange(600), 3)
    probadas = []
    for tr, te in p.cv_purgada(fechas, horizonte, 5, embargo, retraso):
        # A la fuerza bruta: conjuntos de días que ocupa cada dato.
        ocupa = lambda i: {d + k for d in set(dia[i]) for k in range(retraso + horizonte + 1)}
        assert not ocupa(tr) & ocupa(te)
        despues = dia[tr][dia[tr] > dia[te].max()]
        assert len(despues) == 0 or despues.min() - dia[te].max() > retraso + horizonte + embargo
        probadas.append(te)
    assert sorted(np.concatenate(probadas)) == list(range(1800))  # todo se prueba una vez


def test_el_avance_temporal_no_mira_al_futuro():
    fechas = np.repeat(np.arange(800), 4)
    partes = list(p.avance_temporal(fechas, 20))
    assert all(fechas[tr].max() + 21 < fechas[te].min() for tr, te in partes)
    r = p.revisar(fechas, partes, 20)
    assert r["purga"] and not r["entrena_con_futuro"]


def test_revisar_pilla_a_los_que_no_purgan():
    fechas = np.repeat(np.arange(500), 10)
    assert p.revisar(fechas, p.kfold_ingenuo(5000), 20)["contaminados_%"] == 100
    assert 0 < p.revisar(fechas, p.kfold_seguido(5000), 20)["contaminados_%"] < 15
    assert p.revisar(fechas, p.cv_purgada(fechas, 20), 20)["purga"]
    # «Purgar» 20 FILAS cuando hay 10 por fecha son solo dos días: no purga.
    falso = [(tr[(tr < te[0] - 20) | (tr > te[-1] + 20)], te) for tr, te in p.kfold_seguido(5000)]
    assert not p.revisar(fechas, falso, 20)["purga"]


def test_avisa_si_no_queda_nada():
    with pytest.raises(ValueError):
        list(p.cv_purgada(np.arange(100), 120))
