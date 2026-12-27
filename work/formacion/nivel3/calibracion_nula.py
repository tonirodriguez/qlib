"""Nivel 3 del plan de aprendizaje: qué sale cuando NO hay nada que encontrar.

    python calibracion_nula.py --sintetico     # con precios inventados
    python calibracion_nula.py                 # con us_data (solo lee)

Fabrica 200 mercados sin señal, prueba en cada uno varias estrategias que
compran las 30 «mejores» acciones y mira qué Sharpes salen por azar.

Decisiones de diseño, y por qué:

1. SE BARAJAN BLOQUES DE DÍAS, no días sueltos. Las rachas de calma y de susto
   duran semanas; barajar día a día las borraría y el azar parecería más manso.
2. TODAS LAS ACCIONES SE BARAJAN CON LAS MISMAS FECHAS. Así siguen cayendo juntas.
3. ANTES SE IGUALA LA GANANCIA MEDIA DE TODAS. Es imprescindible: si no, la que
   más subió de verdad seguiría siendo la que más sube en cada mercado barajado, y
   elegir ganadoras funcionaría. Barajar no basta para quitar la señal.
4. SE MIDE LA VENTAJA sobre tener todas a partes iguales. El Sharpe a secas
   mezcla elegir bien con que la bolsa suba.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

SESIONES = 252
EULER = 0.5772156649


# ------------------------------------------------------------ mercados sin señal
def igualar_medias(ret: np.ndarray) -> np.ndarray:
    return ret - ret.mean(axis=0) + ret.mean()


def barajar_bloques(ret: np.ndarray, rng, bloque: int = 21) -> np.ndarray:
    """Remuestreo circular: trozos seguidos de `bloque` días, elegidos al azar."""
    n = len(ret)
    inicios = rng.integers(0, n, n // bloque + 1)
    dias = (inicios[:, None] + np.arange(bloque)).ravel()[:n] % n
    return ret[dias]


# ------------------------------------------------------------------- estrategia
def ventaja_top(ret: np.ndarray, puntos: np.ndarray, top: int = 30, cada: int = 21, desde: int = 0, coste_bps: float = 0.0) -> np.ndarray:
    """Rentabilidad diaria de las `top` con más puntos, menos la de tener todas.

    Se decide al cierre de t, se compra al cierre de t+1 y se gana desde t+2,
    igual que en el motor del Nivel 1. Entre rebalanceos los pesos se mueven solos.
    """
    n, m = ret.shape
    salida, antes = np.zeros(n), np.zeros(m)
    for t in range(desde, n - 2, cada):
        fin = min(t + 2 + cada, n)
        elegidas = np.argpartition(-puntos[t], top)[:top]
        crece = np.cumprod(1 + ret[t + 2 : fin], axis=0)
        valor, todas = crece[:, elegidas].mean(1), crece.mean(1)
        salida[t + 2 : fin] = valor / np.r_[1, valor[:-1]] - todas / np.r_[1, todas[:-1]]
        if coste_bps:
            w = np.zeros(m)
            w[elegidas] = 1 / top
            salida[t + 2] -= np.abs(w - antes).sum() * coste_bps / 1e4
            antes = np.zeros(m)
            antes[elegidas] = crece[-1, elegidas] / crece[-1, elegidas].sum()
    return salida[desde + 2 :]


def sharpe(x: np.ndarray) -> float:
    s = x.std(ddof=1)
    return float(x.mean() / s * SESIONES**0.5) if s > 0 else 0.0


def criterios(ret: np.ndarray) -> dict[str, np.ndarray]:
    """Veinte formas razonables de elegir acciones: diez ideas y sus contrarias."""
    acum = np.vstack([np.zeros(ret.shape[1]), np.log1p(ret).cumsum(0)])
    cuad = np.vstack([np.zeros(ret.shape[1]), (ret**2).cumsum(0)])

    def ventana(c, d):
        out = np.full(ret.shape, 0.0)
        out[d - 1 :] = c[d:] - c[:-d]
        return out

    ideas = {f"momentum {d}": ventana(acum, d) for d in (5, 10, 20, 60, 120, 250)}
    ideas |= {f"volatilidad {d}": ventana(cuad, d) for d in (20, 60, 120, 250)}
    return ideas | {f"{k} (al revés)": -v for k, v in ideas.items()}


def sharpes_de(ret: np.ndarray, top: int = 30) -> dict[str, float]:
    return {k: sharpe(ventaja_top(ret, p, top, desde=250)) for k, p in criterios(ret).items()}


# --------------------------------------------------------------------- contrastes
def p_valor(observado: float, nulos) -> float:
    """Fracción de resultados por azar iguales o mejores. El +1 evita un p de cero."""
    nulos = np.asarray(nulos)
    return float((1 + (nulos >= observado).sum()) / (1 + len(nulos)))


def p_permutacion(ret: np.ndarray, puntos: np.ndarray, rng, veces: int = 199, top: int = 30, cada: int = 21) -> float:
    """¿Importa a quién le toca cada puntuación? Se reparten las puntuaciones al azar
    entre acciones, con el mismo reparto en todas las fechas."""
    real = ventaja_top(ret, puntos, top, cada).mean()
    azar = [ventaja_top(ret, puntos[:, rng.permutation(ret.shape[1])], top, cada).mean() for _ in range(veces)]
    return p_valor(real, azar)


def riesgo_de_falso_hallazgo(intentos: int, alfa: float = 0.05) -> float:
    """Probabilidad de que al menos un intento inútil parezca bueno, si son independientes."""
    return 1 - (1 - alfa) ** intentos


def sharpe_maximo_esperado(intentos: int, dispersion: float) -> float:
    """El mejor Sharpe que cabe esperar de `intentos` ideas inútiles (Bailey y López de Prado, 2014)."""
    if intentos < 2:
        return 0.0
    z = stats.norm.ppf
    return dispersion * ((1 - EULER) * z(1 - 1 / intentos) + EULER * z(1 - 1 / (intentos * np.e)))


def sharpe_deflactado(x: np.ndarray, intentos: int, dispersion: float) -> float:
    """Probabilidad de que el Sharpe real supere lo que daría la suerte tras `intentos`.

    dispersion: desviación típica de los Sharpes anuales de todos los intentos.
    Tiene en cuenta que las rentabilidades tienen colas y asimetría. Por encima de
    0,95 se suele dar por bueno.
    """
    x = np.asarray(x, float)
    s, s0 = x.mean() / x.std(ddof=1), sharpe_maximo_esperado(intentos, dispersion) / SESIONES**0.5
    g3, g4 = stats.skew(x), stats.kurtosis(x, fisher=False)
    return float(stats.norm.cdf((s - s0) * (len(x) - 1) ** 0.5 / (1 - g3 * s + (g4 - 1) / 4 * s**2) ** 0.5))


# --------------------------------------------------------------------- experimento
def calibrar(ret: np.ndarray, mercados: int = 200, semilla: int = 0, top: int = 30, iguala: bool = True) -> pd.DataFrame:
    """Una fila por mercado sin señal y una columna por estrategia: su Sharpe de ventaja."""
    rng = np.random.default_rng(semilla)
    base = igualar_medias(ret) if iguala else ret
    return pd.DataFrame([sharpes_de(barajar_bloques(base, rng), top) for _ in range(mercados)])


def mercado_inventado(dias=2250, acciones=300, semilla=0) -> np.ndarray:
    """Un factor común con rachas de volatilidad, betas distintas y ruido con colas."""
    rng = np.random.default_rng(semilla)
    vol = np.exp(0.4 * np.convolve(rng.normal(size=dias + 59), np.ones(60) / 60**0.5, "valid"))
    comun = 0.0004 + 0.009 * vol * rng.standard_t(5, dias) / 1.29
    beta = rng.normal(1, 0.3, acciones)
    propio = rng.uniform(0.01, 0.025, acciones) * vol[:, None] ** 0.5 * rng.standard_t(5, (dias, acciones)) / 1.29
    return np.clip(comun[:, None] * beta + propio, -0.6, 1.5)


def cargar_us(raiz: Path, inicio="2018-01-01") -> np.ndarray:
    """Miembros del S&P 500 en el periodo, con historia completa, desde us_data (Nivel 0)."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "nivel0"))
    from nivel0_auditoria_datos import Dataset

    ds = Dataset(raiz)
    m = ds.pertenencia(ds.lista("sp500"))
    c = ds.matriz(m.columns[m.loc[inicio:].any()], "close").loc[inicio:].astype(float)
    c = c.loc[:, c.notna().all() & (c > 0).all()]
    r = c.pct_change(fill_method=None).iloc[1:]
    return r.loc[:, (r.abs() > 0.4).sum() <= 5].to_numpy()


def dibujar(nulos: pd.DataFrame, mejor_real: float, fichero: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    una, mejor = nulos.to_numpy().ravel(), nulos.max(axis=1).to_numpy()
    cajas = np.linspace(min(una.min(), -1.5), max(mejor.max(), mejor_real) + 0.1, 45)
    fig, ejes = plt.subplots(2, 1, figsize=(8, 5.6), sharex=True, facecolor="#ffffff")
    datos = [(una, "Una idea inútil cualquiera", "#257de0"), (mejor, f"La mejor de {nulos.shape[1]} ideas inútiles", "#f47230")]
    for eje, (x, titulo, color) in zip(ejes, datos):
        eje.set_facecolor("#ffffff")
        eje.hist(x, cajas, weights=np.full(len(x), 100 / len(x)), color=color, edgecolor="#ffffff", linewidth=1.5)
        eje.axvline(mejor_real, color="#191919", linewidth=1.5, linestyle="--")
        eje.set_title(titulo, loc="left", fontsize=11, color="#191919")
        eje.set_ylabel("% de los casos", color="#666666", fontsize=9)
        eje.tick_params(colors="#666666", labelsize=9, length=0)
        eje.grid(axis="y", color="#e1e0d9", linewidth=0.8)
        eje.set_axisbelow(True)
        for lado in ("top", "right", "left"):
            eje.spines[lado].set_visible(False)
        eje.spines["bottom"].set_color("#c3c2b7")
    alto = ejes[0].get_ylim()[1] * 1.3
    ejes[0].set_ylim(0, alto)  # sitio para la etiqueta
    ejes[0].annotate("La mejor con\nlos datos reales", (mejor_real, alto * 0.98), xytext=(-6, 0), textcoords="offset points", ha="right", va="top", fontsize=9, color="#191919")
    ejes[1].set_xlabel("Sharpe de la ventaja sobre tener todas a partes iguales", color="#666666", fontsize=9)
    fig.tight_layout()
    fig.savefig(fichero, dpi=150)
    plt.close(fig)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sintetico", action="store_true")
    ap.add_argument("--datos", type=Path, default=Path("~/.qlib/qlib_data/us_data"))
    ap.add_argument("--mercados", type=int, default=200)
    ap.add_argument("--grafico", type=Path, help="guarda el histograma (necesita matplotlib)")
    a = ap.parse_args()
    ret = mercado_inventado() if a.sintetico else cargar_us(a.datos.expanduser())
    reales = pd.Series(sharpes_de(ret))
    nulos = calibrar(ret, a.mercados)
    mejor = nulos.max(axis=1)
    cual = reales.idxmax()
    x = ventaja_top(ret, criterios(ret)[cual], desde=250)
    disp = float(nulos.to_numpy().std())
    r = {
        "dias": ret.shape[0], "acciones": ret.shape[1], "mercados": a.mercados, "ideas": len(reales),
        "azar_una_idea": {"media": float(nulos.to_numpy().mean()), "dispersion": disp, "percentil_95": float(np.quantile(nulos, 0.95))},
        "azar_mejor_idea": {"mediana": float(mejor.median()), "percentil_95": float(mejor.quantile(0.95))},
        "real": {"mejor_idea": cual, "sharpe_ventaja": float(reales[cual]), "ventaja_anual": float(x.mean() * SESIONES),
                 "p_si_fuera_la_unica": p_valor(reales[cual], nulos[cual]), "p_contando_todas": p_valor(reales[cual], mejor),
                 "sharpe_deflactado": sharpe_deflactado(x, len(reales), disp)},
        "todas_las_ideas": reales.sort_values(ascending=False).round(3).to_dict(),
        "sin_igualar_medias": {k: float(v) for k, v in calibrar(ret, min(50, a.mercados), 1, iguala=False).mean().nlargest(3).items()},
    }
    print(json.dumps(r, ensure_ascii=False, indent=1))
    if a.grafico:
        dibujar(nulos, float(reales[cual]), a.grafico)
    return 0


if __name__ == "__main__":
    sys.exit(main())
