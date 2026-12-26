"""Nivel 1 del plan de aprendizaje: motor de backtest propio, sin qlib.

    from motor_bt import backtest
    r = backtest(precios, pesos, coste_bps=10)
    r.retornos   # rentabilidad diaria neta de costes

Decisiones de diseño, y por qué:

1. RETRASO DE UN DÍA. Los pesos con fecha t se deciden con el cierre de t y se
   ejecutan al cierre de t+1 (`retraso=1`). Empiezan a ganar o perder en t+2.
   No se puede ver un cierre y comprar a ese mismo precio. `retraso=0` se
   permite solo para medir cuánto depende la estrategia de esa trampa.
2. LOS PESOS SE MUEVEN SOLOS. Entre rebalanceos no se toca nada: lo que sube
   pesa más. Suponer pesos fijos a diario sería rebalancear gratis cada día.
3. ROTACIÓN Y COSTE. Rotación = 0,5·Σ|nuevo − viejo|, la convención habitual.
   El coste se cobra sobre todo lo negociado, Σ|nuevo − viejo|: vender 10 y
   comprar 10 son dos operaciones. `coste_bps` reúne comisión, medio spread y
   deslizamiento. No hay impacto: con carteras grandes el resultado es optimista.
4. EL COSTE SALE DE TODA LA CARTERA el día de la ejecución. Los pesos
   objetivo se cumplen sobre lo que queda después de pagarlo.
5. LO NO INVERTIDO ES EFECTIVO al 0 %. Se rechazan pesos negativos o que sumen
   más de 1: sin cortos ni deuda, que tendrían costes que aquí no se modelan.
6. HUECOS. Si falta un precio, la posición vale el último conocido y no se puede
   comprar ni vender. Nunca se rellena hacia atrás: eso usaría el futuro.
7. BAJAS. Tras `max_sin_precio` sesiones seguidas sin precio, la posición se
   liquida al último conocido menos `perdida_baja`. No se liquida el último día
   con datos porque ese día nadie sabía que era el último. Con el 0 % por
   defecto se supone que se recupera todo: en una quiebra es muy optimista.
8. PRECIOS TAL COMO LLEGAN. Con `$close` el resultado incluye dividendos y con
   `$close/$factor`, no (ver Nivel 0). El motor no puede saber cuál recibe.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass
class Resultado:
    retornos: pd.Series  # netos de costes
    rotacion: pd.Series  # 0,5·Σ|nuevo − viejo|, solo los días con operaciones
    costes: pd.Series  # fracción de la cartera pagada cada día
    pesos: pd.DataFrame  # al cierre de cada día, después de operar


def comprobar(precios: pd.DataFrame, pesos: pd.DataFrame) -> None:
    """Mejor parar que dar un número plausible con datos mal formados."""
    if not (precios.index.is_monotonic_increasing and precios.index.is_unique):
        raise ValueError("las fechas de los precios deben ir en orden y sin repetir")
    if (precios <= 0).any().any():
        raise ValueError("hay precios cero o negativos")
    if not pesos.index.isin(precios.index).all():
        raise ValueError("hay pesos en fechas sin sesión")
    if not (pesos.index.is_monotonic_increasing and pesos.index.is_unique):
        raise ValueError("las fechas de los pesos deben ir en orden y sin repetir")
    if not pesos.columns.isin(precios.columns).all():
        raise ValueError("hay pesos de activos sin precios")
    if pesos.isna().any().any():
        raise ValueError("hay pesos vacíos: usa 0 para no tener un activo")
    if (pesos < 0).any().any() or (pesos.sum(axis=1) > 1 + 1e-9).any():
        raise ValueError("los pesos deben ser >= 0 y sumar 1 como máximo")


def ajustar_objetivo(objetivo, actual, hay_precio):
    """Lo que de verdad se puede ejecutar hoy: sin precio no se compra ni se vende."""
    nuevo = np.where(hay_precio, objetivo, actual)
    bloqueado, libre = nuevo[~hay_precio].sum(), nuevo[hay_precio].sum()
    if libre > 0 and bloqueado + libre > 1:
        nuevo[hay_precio] *= (1 - bloqueado) / libre
    return nuevo


def backtest(precios: pd.DataFrame, pesos: pd.DataFrame, coste_bps: float = 0.0,
             retraso: int = 1, max_sin_precio: int = 10, perdida_baja: float = 0.0) -> Resultado:
    """precios: fechas × activos. pesos: fechas de decisión × activos."""
    comprobar(precios, pesos)
    objetivos = pesos.reindex(columns=precios.columns, fill_value=0.0).to_numpy(float)
    # Sesión en la que se ejecuta cada decisión -> fila de `objetivos`.
    agenda = {i + retraso: k for k, i in enumerate(precios.index.get_indexer(pesos.index))}

    hay_precio = precios.notna().to_numpy()
    valor = precios.ffill().to_numpy(float)  # solo hacia delante: último precio conocido
    n, m = valor.shape
    w = np.zeros(m)  # empieza todo en efectivo
    sin_precio = np.zeros(m, int)
    ret, rot, cos, hist = np.zeros(n), np.zeros(n), np.zeros(n), np.zeros((n, m))

    for i in range(n):
        # 1) El mercado mueve lo que ya teníamos desde ayer.
        if i:
            r = np.where(w > 0, valor[i] / valor[i - 1] - 1, 0.0)
            ret[i] = w @ r
            w = w * (1 + r) / (1 + ret[i])

        # 2) Lo que lleva demasiado sin cotizar se da de baja.
        sin_precio = np.where(hay_precio[i], 0, sin_precio + 1)
        baja = (w > 0) & (sin_precio >= max_sin_precio)
        if baja.any():
            perdida = perdida_baja * w[baja].sum()
            w[baja] = 0.0
            w = w / (1 - perdida) if perdida < 1 else w
            ret[i] = (1 + ret[i]) * (1 - perdida) - 1

        # 3) Al cierre, se ejecuta lo decidido hace `retraso` sesiones.
        if i in agenda:
            nuevo = ajustar_objetivo(objetivos[agenda[i]], w, hay_precio[i])
            negociado = np.abs(nuevo - w).sum()
            rot[i], cos[i] = 0.5 * negociado, negociado * coste_bps / 1e4
            ret[i] = (1 + ret[i]) * (1 - cos[i]) - 1
            w = nuevo
        hist[i] = w

    f = precios.index
    return Resultado(pd.Series(ret, f), pd.Series(rot, f), pd.Series(cos, f), pd.DataFrame(hist, f, precios.columns))


def resumen(r: Resultado, sesiones: int = 252) -> dict:
    valor = (1 + r.retornos).cumprod()
    maximo = valor.cummax().clip(lower=1.0)
    return {
        "rentabilidad_anual": float(valor.iloc[-1] ** (sesiones / len(valor)) - 1),
        "volatilidad_anual": float(r.retornos.std() * sesiones**0.5),
        "peor_caida": float((valor / maximo - 1).min()),
        "rotacion_anual": float(r.rotacion.sum() * sesiones / len(valor)),
        "coste_anual": float(r.costes.sum() * sesiones / len(valor)),
    }
