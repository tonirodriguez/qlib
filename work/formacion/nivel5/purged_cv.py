"""Nivel 5 del plan de aprendizaje: validar sin que el futuro se cuele en el pasado.

    from purged_cv import cv_purgada, avance_temporal, revisar

    python purged_cv.py      # el experimento: una señal inútil y cuatro formas de validarla

Un dato del día t con rentabilidad a 20 días no «ocurre» el día t: ocupa desde t
hasta t+21. Si ese tramo pisa el de un dato de prueba, el modelo ya ha visto
parte de la respuesta.

Decisiones de diseño, y por qué:

1. SE CORTA POR FECHAS, nunca por filas. Con 500 acciones, cortar por filas deja
   el mismo día repartido entre el entrenamiento y la prueba.
2. PURGA: se quitan del entrenamiento los datos cuyo tramo pisa el de la prueba.
3. EMBARGO: se deja además un hueco DESPUÉS de la prueba. Las señales cambian
   despacio, y el día siguiente se parece demasiado al último de la prueba.
4. `revisar` NO SE FÍA de cómo se han hecho los cortes: mira los índices que
   recibe. Sirve también para particiones hechas con otro programa.
"""

from __future__ import annotations

from collections.abc import Iterator

import numpy as np
from scipy.spatial import cKDTree
from scipy.stats import rankdata

Particion = tuple[np.ndarray, np.ndarray]


def _dias(fechas) -> tuple[np.ndarray, int]:
    """Convierte las fechas de cada fila en números de sesión: 0, 1, 2..."""
    unicas, dia = np.unique(np.asarray(fechas), return_inverse=True)
    return dia, len(unicas)


def cv_purgada(fechas, horizonte: int, partes: int = 5, embargo: int = 0, retraso: int = 1) -> Iterator[Particion]:
    """Cada parte se prueba una vez y se entrena con el resto, purgado.

    fechas: la fecha de CADA FILA. horizonte, retraso y embargo: en sesiones.
    El tramo que ocupa un dato es [t, t + retraso + horizonte].
    """
    dia, n = _dias(fechas)
    largo = retraso + horizonte
    for prueba in np.array_split(np.arange(n), partes):
        a, b = prueba[0], prueba[-1]
        entrena = (dia + largo < a) | (dia > b + largo + embargo)
        if not entrena.any():
            raise ValueError("no queda nada para entrenar: menos partes, horizonte más corto o más datos")
        yield np.flatnonzero(entrena), np.flatnonzero((dia >= a) & (dia <= b))


def avance_temporal(fechas, horizonte: int, partes: int = 5, minimo: int = 252, retraso: int = 1) -> Iterator[Particion]:
    """Walk-forward: entrena siempre con el pasado y prueba en lo que viene después."""
    dia, n = _dias(fechas)
    if n <= minimo + partes:
        raise ValueError("hay menos fechas que el mínimo para entrenar")
    for prueba in np.array_split(np.arange(minimo, n), partes):
        entrena = dia + retraso + horizonte < prueba[0]
        yield np.flatnonzero(entrena), np.flatnonzero((dia >= prueba[0]) & (dia <= prueba[-1]))


def kfold_ingenuo(filas: int, partes: int = 5, semilla: int = 0) -> Iterator[Particion]:
    """El de los manuales: reparte las filas al azar. Aquí está para ver cómo falla."""
    orden = np.random.default_rng(semilla).permutation(filas)
    for prueba in np.array_split(orden, partes):
        yield np.setdiff1d(orden, prueba), np.sort(prueba)


def kfold_seguido(filas: int, partes: int = 5) -> Iterator[Particion]:
    """Trozos seguidos, sin purga: mejor, pero con fuga en los bordes."""
    for prueba in np.array_split(np.arange(filas), partes):
        yield np.setdiff1d(np.arange(filas), prueba), prueba


def revisar(fechas, particiones, horizonte: int, retraso: int = 1) -> dict:
    """¿Purga de verdad? Cuenta los datos de entrenamiento cuyo tramo pisa el de la prueba."""
    dia, n = _dias(fechas)
    largo = retraso + horizonte
    pisan = total = futuro = 0
    for entrena, prueba in particiones:
        usados = np.zeros(n + 2 * largo + 1, int)
        usados[np.unique(dia[prueba]) + largo] = 1
        acum = np.r_[0, usados.cumsum()]
        d = dia[entrena] + largo
        pisan += int((acum[d + largo + 1] - acum[d - largo] > 0).sum())  # hay prueba a menos de `largo` días
        futuro += int((dia[entrena] > dia[prueba].min()).sum())
        total += len(entrena)
    return {"contaminados_%": 100 * pisan / total, "entrena_con_futuro": futuro > 0, "purga": pisan == 0}


# --------------------------------------------------------------------- experimento
def mercado_sin_senal(rng, dias=1000, acciones=20, senales=3, horizonte=20):
    """Señales que cambian despacio y rentabilidades al azar. Entre ellas no hay relación."""
    x = np.zeros((dias, acciones, senales))
    x[0] = rng.normal(size=(acciones, senales))
    for t in range(1, dias):
        x[t] = 0.99 * x[t - 1] + (1 - 0.99**2) ** 0.5 * rng.normal(size=(acciones, senales))
    c = np.cumsum(rng.normal(0, 0.02, (dias + horizonte + 2, acciones)), axis=0)
    y = c[1 + horizonte : 1 + horizonte + dias] - c[1 : 1 + dias]
    fecha = np.repeat(np.arange(dias), acciones)
    return fecha, x.reshape(-1, senales), y.ravel()


def vecinos(x_entrena, y_entrena, x_prueba, k: int = 10) -> np.ndarray:
    """Modelo sencillo y con mucha memoria: la media de los k casos más parecidos."""
    return y_entrena[cKDTree(x_entrena).query(x_prueba, k)[1]].mean(1)


def ic_medio(fecha, prediccion, y) -> float:
    """Media de la correlación de rangos de cada fecha (el IC del Nivel 2)."""
    out = []
    for d in np.unique(fecha):
        i = fecha == d
        if i.sum() >= 5:
            out.append(np.corrcoef(rankdata(prediccion[i]), rankdata(y[i]))[0, 1])
    return float(np.mean(out))


def ic_validado(fecha, x, y, particiones) -> float:
    pred = np.full(len(y), np.nan)
    for entrena, prueba in particiones:
        pred[prueba] = vecinos(x[entrena], y[entrena], x[prueba])
    hay = ~np.isnan(pred)
    return ic_medio(fecha[hay], pred[hay], y[hay])


def metodos(fecha, horizonte=20) -> dict[str, list[Particion]]:
    n = len(fecha)
    return {
        "k-fold al azar": list(kfold_ingenuo(n)),
        "trozos seguidos, sin purga": list(kfold_seguido(n)),
        "purgada con embargo": list(cv_purgada(fecha, horizonte, embargo=20)),
        "avance temporal": list(avance_temporal(fecha, horizonte)),
    }


def main(mercados: int = 20) -> None:
    ics: dict[str, list[float]] = {}
    for s in range(mercados):
        fecha, x, y = mercado_sin_senal(np.random.default_rng(s))
        for nombre, p in metodos(fecha).items():
            ics.setdefault(nombre, []).append(ic_validado(fecha, x, y, p))
    print(f"{mercados} mercados donde la señal no predice nada (IC real = 0)\n")
    print(f"{'':30s}{'IC medio':>10s}{'± error':>10s}{'contaminados':>15s}")
    for nombre, p in metodos(fecha).items():
        v = np.array(ics[nombre])
        print(f"{nombre:30s}{v.mean():10.3f}{v.std(ddof=1) / len(v)**0.5:10.3f}{revisar(fecha, p, 20)['contaminados_%']:14.1f}%")


if __name__ == "__main__":
    main()
