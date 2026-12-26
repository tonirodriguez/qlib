"""Nivel 2 del plan de aprendizaje: ¿es real o es suerte?

    from estadistica import evaluar_senal, comparar
    evaluar_senal(senal, precios, horizonte=20)   # ¿predice algo esta señal?
    comparar(retornos_a, retornos_b)              # ¿gana A a B de verdad?

Vocabulario:

- IC: cada día se ordenan las acciones por la señal y por lo que ganaron después.
  El IC es la correlación entre los dos órdenes: 0 es azar y 1, adivinarlo todo.
- Error estándar: cuánto bailaría la media si se repitiera el experimento.
- Intervalo del 95 %: un rango hecho con un método que acierta 95 de cada 100 veces.
- t: la media dividida por su error estándar.

Decisiones de diseño, y por qué:

1. SE CUENTAN FECHAS, NO FILAS. Las acciones de un mismo día se mueven juntas:
   500 acciones en un día son una observación del IC, no 500.
2. SE CUENTAN BLOQUES, NO FECHAS. Con rentabilidades a 20 días, la de hoy y la de
   mañana comparten 19. Se parte el tiempo en bloques largos, se hace la media de
   cada uno y se mira cuánto varían esas medias entre sí.
3. LA t DEPENDE DE CUÁNTOS BLOQUES HAY. Con pocos, el intervalo se ensancha
   (distribución t de Student). Con menos de 5 no se da: no hay información.
4. LA RENTABILIDAD EMPIEZA UN DÍA DESPUÉS de la señal, como en el Nivel 1.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np
import pandas as pd
from scipy import stats

BLOQUE = 4  # longitud del bloque, en horizontes
MINIMO_BLOQUES = 5


@dataclass
class Medida:
    media: float
    error: float  # error estándar honesto
    abajo: float  # intervalo de confianza
    arriba: float
    t: float
    p: float  # probabilidad de ver algo así o más extremo si el efecto fuera cero
    n_aparente: int  # fechas
    n_efectivo: float  # fechas independientes que darían el mismo error
    bloques: int
    t_ingenuo: float  # el que saldría tratando cada fecha como independiente
    minimo_detectable: float  # efecto que se detectaría 8 de cada 10 veces

    def __str__(self):
        return "\n".join(f"{k:18s} {v:.4g}" for k, v in asdict(self).items())


def rentabilidad_futura(precios: pd.DataFrame, horizonte: int, retraso: int = 1) -> pd.DataFrame:
    """Lo que gana cada acción comprando `retraso` días después y esperando `horizonte`."""
    return precios.shift(-retraso - horizonte) / precios.shift(-retraso) - 1


def ic_por_fecha(senal: pd.DataFrame, futuro: pd.DataFrame, minimo: int = 10) -> pd.Series:
    """Correlación de rangos (Spearman) de cada fecha entre señal y rentabilidad futura."""
    futuro = futuro.reindex_like(senal)
    hay = senal.notna() & futuro.notna()
    a, b = senal.where(hay).rank(axis=1), futuro.where(hay).rank(axis=1)
    a, b = a.sub(a.mean(axis=1), axis=0), b.sub(b.mean(axis=1), axis=0)
    varianzas = (a**2).sum(axis=1) * (b**2).sum(axis=1)
    ic = (a * b).sum(axis=1) / np.sqrt(varianzas.where(varianzas > 0))
    return ic[hay.sum(axis=1) >= minimo].dropna()


def medir_media(x, horizonte: int = 1, confianza: float = 0.95) -> Medida:
    """Media de una serie temporal con un error que tiene en cuenta el solapamiento."""
    x = np.asarray(x, float)
    if np.isnan(x).any():
        raise ValueError("la serie tiene huecos")
    n = len(x)
    largo = 1 if horizonte == 1 else BLOQUE * horizonte
    k = n // largo
    if k < MINIMO_BLOQUES:
        raise ValueError(f"{n} fechas con horizonte {horizonte} dan solo {k} bloques: no se puede concluir nada")
    medias = np.array([b.mean() for b in np.array_split(x, k)])
    media, error = x.mean(), medias.std(ddof=1) / k**0.5
    ingenuo = x.std(ddof=1) / n**0.5
    critico = stats.t.ppf(0.5 + confianza / 2, k - 1)
    return Medida(
        media=media, error=error, abajo=media - critico * error, arriba=media + critico * error,
        t=media / error, p=2 * stats.t.sf(abs(media / error), k - 1),
        n_aparente=n, n_efectivo=min(n, n * (ingenuo / error) ** 2), bloques=k, t_ingenuo=media / ingenuo,
        minimo_detectable=(critico + stats.t.ppf(0.8, k - 1)) * error,
    )


def evaluar_senal(senal: pd.DataFrame, precios: pd.DataFrame, horizonte: int) -> Medida:
    """IC medio de una señal, con intervalo honesto. senal y precios: fechas × acciones."""
    return medir_media(ic_por_fecha(senal, rentabilidad_futura(precios, horizonte)), horizonte)


def comparar(a: pd.Series, b: pd.Series, bloque_dias: int = 21, sesiones: int = 252) -> Medida:
    """¿Gana A a B? Diferencia media anual de sus rentabilidades diarias (suma, sin componer)."""
    d = pd.concat([a, b], axis=1, join="inner").dropna()
    dif = (d.iloc[:, 0] - d.iloc[:, 1]) * sesiones
    return medir_media(dif, max(1, bloque_dias // BLOQUE))


def fechas_necesarias(efecto: float, dispersion: float, confianza: float = 0.95, potencia: float = 0.8) -> int:
    """Fechas INDEPENDIENTES que hacen falta para detectar un efecto. Se calcula antes de medir."""
    z = stats.norm.ppf(0.5 + confianza / 2) + stats.norm.ppf(potencia)
    return int(np.ceil((z * dispersion / efecto) ** 2))
