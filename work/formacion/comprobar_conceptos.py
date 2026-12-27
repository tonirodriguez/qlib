"""Repite los experimentos que citan los ficheros nivelN_conceptos.md.

    python comprobar_conceptos.py      # menos de un minuto, sin datos reales

Todo es azar inventado con semilla fija: aquí nunca hay nada que descubrir.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent / "nivel5"))
from purged_cv import ic_validado, kfold_ingenuo  # noqa: E402


def el_mejor_del_azar(rng):
    print("Nivel 3 · La mejor de k ideas inútiles, en errores estándar")
    z = rng.standard_normal((100_000, 100))
    for k in (1, 5, 20, 100):
        print(f"  {k:4d} ideas: {z[:, :k].max(1).mean():5.2f}")


def regresion_a_la_media(rng):
    merito = 0.30 * rng.standard_normal((100_000, 20))
    visto = merito + 0.334 * rng.standard_normal(merito.shape)  # azar de un Sharpe con 9 años
    fila, mejor = np.arange(len(visto)), visto.argmax(1)
    print("Nivel 3 · La mejor de 20 estrategias")
    print(f"  Sharpe visto {visto[fila, mejor].mean():.2f}, mérito verdadero {merito[fila, mejor].mean():.2f}")


def mercado(rng, memoria, horizonte, dias=1000, acciones=20, senales=3):
    x = np.zeros((dias, acciones, senales))
    x[0] = rng.normal(size=(acciones, senales))
    for t in range(1, dias):
        x[t] = memoria * x[t - 1] + (1 - memoria**2) ** 0.5 * rng.normal(size=(acciones, senales))
    c = np.cumsum(rng.normal(0, 0.02, (dias + horizonte + 2, acciones)), axis=0)
    y = c[1 + horizonte : 1 + horizonte + dias] - c[1 : 1 + dias]
    return np.repeat(np.arange(dias), acciones), x.reshape(-1, senales), y.ravel()


def las_dos_mitades_de_la_fuga(mercados=8):
    print("Nivel 5 · IC que «descubre» un k-fold al azar con una señal inútil")
    for memoria, nombre in ((0.99, "cambia despacio"), (0.0, "nueva cada día")):
        for h in (20, 1):
            ics = []
            for s in range(mercados):
                f, x, y = mercado(np.random.default_rng(s), memoria, h)
                ics.append(ic_validado(f, x, y, list(kfold_ingenuo(len(f)))))
            print(f"  {nombre}, a {h:2d} días: {np.mean(ics):6.3f} ± {np.std(ics, ddof=1) / mercados**0.5:.3f}")


def media_con_futuro(rng, mercados=4000, dias=2000):
    p = rng.standard_normal((mercados, dias)).cumsum(1)
    d = np.diff(p, axis=1)[:, 250:]
    medias = {"todo el periodo": p.mean(1, keepdims=True), "días ya pasados": p.cumsum(1) / np.arange(1, dias + 1)}
    print("Nivel 5 · Comprar por debajo de la media: ganancia por mercado")
    for nombre, m in medias.items():
        g = (d * (p < m)[:, 250:-1]).sum(1)
        print(f"  media de {nombre}: {g.mean():6.2f} ± {g.std() / mercados**0.5:.2f}")


def mirar_muchas_veces(rng):
    print("Nivel 6 · Falsas alarmas según cuántas veces miras")
    c = rng.standard_normal((40_000, 1000)).cumsum(1)
    for veces in (1, 10, 50):
        n = np.arange(1000 // veces, 1001, 1000 // veces)
        print(f"  {veces:3d} veces: {100 * (np.abs(c[:, n - 1] / np.sqrt(n)) > 1.96).any(1).mean():.0f} %")


if __name__ == "__main__":
    rng = np.random.default_rng(0)
    el_mejor_del_azar(rng)
    regresion_a_la_media(rng)
    las_dos_mitades_de_la_fuga()
    media_con_futuro(rng)
    mirar_muchas_veces(rng)
