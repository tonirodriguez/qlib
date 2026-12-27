"""Hipótesis 001: ¿sube más la bolsa en el cambio de mes?

El plan está en hipotesis/001_cambio_de_mes.md y se escribió antes que el resultado.

    python hipotesis_001.py --simulacro   # con datos inventados, para probar el código
    python hipotesis_001.py               # el experimento. Una sola vez

Guarda el resultado en hipotesis/001_resultado.json. Si el fichero ya existe, se
niega a repetirlo.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
for nivel in ("nivel0", "nivel1", "nivel2"):
    sys.path.insert(0, str(AQUI.parent / nivel))

from estadistica import medir_media  # noqa: E402
from motor_bt import backtest, resumen  # noqa: E402

INICIO = "2006-01-01"
PUBLICADO = 0.15  # puntos por día, McConnell y Xu (2008)
COSTE_BPS = 5
SALIDA = AQUI / "hipotesis/001_resultado.json"


def ultimos_de_mes(fechas: pd.DatetimeIndex) -> np.ndarray:
    """Posición de la última sesión de cada mes. El último mes de los datos no cuenta:
    puede estar a medias."""
    mes = fechas.year * 12 + fechas.month
    return np.flatnonzero(mes[1:] != mes[:-1])


def diferencias(ret: pd.Series) -> pd.Series:
    """Por cada cambio de mes: media de sus 4 días menos media del resto del ciclo, en puntos."""
    u = ultimos_de_mes(ret.index)
    r = ret.to_numpy() * 100
    return pd.Series({ret.index[a]: r[a : a + 4].mean() - r[a + 4 : b].mean() for a, b in zip(u, u[1:])})


def solo_cambio_de_mes(precio: pd.Series) -> tuple[dict, dict]:
    """Con el motor del Nivel 1: se compra al cierre de la penúltima sesión del mes y se
    vende al cierre de la tercera del siguiente. El calendario se conoce de antemano."""
    p = precio.to_frame("SPY")
    u = [i for i in ultimos_de_mes(p.index) if i >= 2 and i + 3 < len(p)]
    pesos = pd.concat([pd.Series(1.0, p.index[[i - 2 for i in u]]), pd.Series(0.0, p.index[[i + 2 for i in u]])]).sort_index()
    siempre = pd.DataFrame({"SPY": [1.0]}, p.index[:1])
    return resumen(backtest(p, pesos.to_frame("SPY"), COSTE_BPS)), resumen(backtest(p, siempre, COSTE_BPS))


def veredicto(m, sharpe_estrategia: float, sharpe_siempre: float) -> str:
    """El criterio, tal como se escribió antes de ver los datos."""
    if m.abajo > 0 and sharpe_estrategia > sharpe_siempre:
        return "éxito"
    if m.media <= 0 or m.arriba < PUBLICADO:
        return "abandono"
    return "no concluyente"


def experimento(precio: pd.Series) -> dict:
    d = diferencias(precio.pct_change().iloc[1:])
    m = medir_media(d)
    estrategia, siempre = solo_cambio_de_mes(precio)
    s1, s0 = (x["rentabilidad_anual"] / x["volatilidad_anual"] for x in (estrategia, siempre))
    return {
        "desde": str(precio.index[0].date()), "hasta": str(precio.index[-1].date()), "cambios_de_mes": len(d),
        "diferencia_media": m.media, "intervalo_95": [m.abajo, m.arriba], "error": m.error, "t": m.t, "p": m.p,
        "minimo_detectable": m.minimo_detectable, "publicado": PUBLICADO,
        "solo_cambio_de_mes": estrategia | {"sharpe": s1}, "siempre_invertido": siempre | {"sharpe": s0},
        "veredicto": veredicto(m, s1, s0),
    }


def inventar(efecto=0.0, n=5200, semilla=0) -> pd.Series:
    """Precio al azar con un `efecto` (en puntos por día) puesto en los días del cambio de mes."""
    f = pd.bdate_range(INICIO, periods=n)
    r = np.random.default_rng(semilla).normal(0.0003, 0.012, n)
    for i in ultimos_de_mes(f):
        r[i : i + 4] += efecto / 100
    return pd.Series(100 * np.cumprod(1 + r), f)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--simulacro", action="store_true")
    ap.add_argument("--datos", type=Path, default=Path("~/.qlib/qlib_data/us_data"))
    a = ap.parse_args()
    if a.simulacro:
        print(json.dumps(experimento(inventar(0.15)), ensure_ascii=False, indent=1))
        return 0
    if SALIDA.exists():
        print(f"Este experimento ya se ejecutó: {SALIDA}\nRepetirlo hasta que guste es justo lo que se quiere evitar.")
        return 1
    from nivel0_auditoria_datos import Dataset

    ds = Dataset(a.datos.expanduser())
    spy = pd.Series(ds.serie("SPY", "close"), ds.cal).astype(float).loc[INICIO:]
    if spy.isna().any():
        print("SPY tiene huecos: el plan no lo preveía. No se ejecuta.")
        return 1
    r = experimento(spy) | {"ejecutado": datetime.now().isoformat(timespec="seconds")}
    SALIDA.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    print(SALIDA.read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
