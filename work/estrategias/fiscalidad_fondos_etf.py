#!/usr/bin/env python3
"""Fondos traspasables frente a ETFs, después de impuestos (IRPF, base del ahorro), de los 58 a los 67.

Las mismas rentabilidades simuladas para los dos vehículos; solo cambia el impuesto. Con ETFs, cada
venta para rebalancear tributa (FIFO) y el impuesto sale de la cartera. Con fondos, el rebalanceo es
un traspaso: no tributa y el dinero conserva su coste y su fecha. A los 67 se vende todo de golpe o
se retira poco a poco durante 20 años.

Supuestos, no previsiones: ver ESCENARIOS. Sin mínimo personal, tramos constantes, mismas
comisiones en los dos vehículos y sin comisiones de compraventa.

Uso: python work/estrategias/fiscalidad_fondos_etf.py [--escenario prudente|alto] [--paths 1000]
"""
from __future__ import annotations

import argparse

import numpy as np

TRAMOS = ((6_000, .19), (50_000, .21), (200_000, .23), (300_000, .27), (np.inf, .30))
CAPITAL, YEARS = 50_000.0, 9
FIJO = np.full(YEARS, .60)
GLIDE = np.array([.60, .58, .56, .54, .52, .50, .48, .46, .43])       # 58 a 66 años; a los 67 se vende
PESO_RETIRADA = .40
# rentabilidad media y volatilidad anuales de bolsa y renta fija corta
ESCENARIOS = {"prudente": ((.06, .16), (.02, .02)), "alto": ((.10, .16), (.02, .02))}


def impuesto(base: float) -> float:
    total, prev = 0.0, 0.0
    for top, rate in TRAMOS:
        if base <= prev:
            break
        total += (min(base, top) - prev) * rate
        prev = top
    return total


class Hacienda:
    """Tributa la ganancia neta de cada año; las pérdidas se guardan cuatro años."""

    def __init__(self, otras: float = 0.0):
        self.perdidas, self.otras = [], otras        # `otras`: ganancias del ahorro ajenas al plan

    def pagar(self, ganancia: float) -> float:
        self.perdidas = [(e - 1, p) for e, p in self.perdidas if e > 0]
        if ganancia < 0:
            self.perdidas.append((4, -ganancia))
            return 0.0
        resto = []
        for e, p in self.perdidas:
            uso = min(p, ganancia)
            ganancia -= uso
            if p > uso:
                resto.append((e, p - uso))
        self.perdidas = resto
        return impuesto(self.otras + ganancia) - impuesto(self.otras)


def sacar(lotes: list, importe: float) -> list:
    """Retira `importe` por FIFO. Lote = [fecha, coste, valor]. Devuelve los trozos retirados."""
    fuera = []
    while importe > 1e-9 and lotes:
        f, c, v = lotes[0]
        q = min(importe, v)
        fuera.append([f, c * q / v, q])
        if q >= v - 1e-9:
            lotes.pop(0)
        else:
            lotes[0] = [f, c * (1 - q / v), v - q]
        importe -= q
    return fuera


def ganancia(trozos: list) -> float:
    return sum(v - c for _, c, v in trozos)


def valor(lotes: list) -> float:
    return sum(x[2] for x in lotes)


def simular(ret: np.ndarray, pesos: np.ndarray, vehiculo: str, aporta: float = 0.0,
            retirada: int = 0, otras: float = 0.0) -> tuple[float, float]:
    """(dinero neto total cobrado, impuestos por rebalancear antes de los 67).

    `retirada` = 0: se vende todo a los 67. Si no, desde los 67 se retira cada año 1/r de lo que
    queda (r = años que faltan), con `PESO_RETIRADA` en bolsa y rebalanceo anual.
    """
    pat = [[[0, CAPITAL * w, CAPITAL * w]] for w in (pesos[0], 1 - pesos[0])]
    h, antes, neto = Hacienda(otras), 0.0, 0.0
    fin = YEARS + max(retirada - 1, 0)
    for t in range(1, fin + 1):
        for k in (0, 1):
            for x in pat[k]:
                x[2] *= 1 + ret[t - 1, k]
        g_venta, entra, w = 0.0, aporta if t < YEARS else 0.0, PESO_RETIRADA if t >= YEARS else pesos[t]
        if t >= YEARS:
            fuera = [x for p in pat for x in sacar(p, valor(p) / max(YEARS + retirada - t, 1))]
            neto += valor(fuera)
            g_venta = ganancia(fuera)
        if t == fin:
            neto -= h.pagar(g_venta)
            break
        vals = np.array([valor(p) for p in pat])
        obj = (vals.sum() + entra) * np.array([w, 1 - w])
        k = 0 if vals[0] > obj[0] else 1                         # pata que sobra
        otra, exceso = 1 - k, max(vals[k] - obj[k], 0.0)
        trozos = sacar(pat[k], exceso)
        compra = np.maximum(obj - vals, 0.0)
        if vehiculo == "fondos":
            neto -= h.pagar(g_venta) if t >= YEARS else 0.0
            pat[otra] = sorted(pat[otra] + trozos, key=lambda x: x[0])
            compra[otra] -= exceso
        elif t < YEARS:                                          # el impuesto sale de la compra
            tax = h.pagar(ganancia(trozos))
            antes += tax
            compra[otra] -= tax
        else:                                                    # el impuesto sale de lo retirado
            neto -= h.pagar(g_venta + ganancia(trozos))
        for j in (0, 1):
            if compra[j] > 1e-9:
                pat[j].append([t, compra[j], compra[j]])
    return neto, antes


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--paths", type=int, default=1000)
    ap.add_argument("--escenario", choices=list(ESCENARIOS), default="prudente")
    args = ap.parse_args()
    (n, mu_sd) = args.paths, np.array(ESCENARIOS[args.escenario])
    rng, (mu, sd) = np.random.default_rng(42), mu_sd.T
    s = np.sqrt(np.log(1 + (sd / (1 + mu)) ** 2))
    rets = np.exp(np.log(1 + mu) - s ** 2 / 2 + s * rng.standard_normal((n, YEARS + 20, 2))) - 1
    print("escenario cartera aporta retirada otras | neto fondos, neto ETF | fondos-ETF: mediana P10 P90 | impuestos ETF hasta 67")
    for nombre, w in (("60/40", FIJO), ("glide", GLIDE)):
        for aporta, ret, otras in ((0, 0, 0), (0, 0, 6000), (0, 20, 0), (0, 20, 6000), (3000, 0, 0), (3000, 20, 0)):
            f = np.array([simular(r, w, "fondos", aporta, ret, otras)[0] for r in rets])
            e = np.array([simular(r, w, "etf", aporta, ret, otras) for r in rets])
            d = f - e[:, 0]
            print(f"{args.escenario:8s} {nombre} {aporta:5d} {ret:2d} {otras:5d} | {np.median(f):8.0f} {np.median(e[:, 0]):8.0f} | "
                  f"{np.median(d):6.0f} {np.percentile(d, 10):6.0f} {np.percentile(d, 90):6.0f} | {np.median(e[:, 1]):6.0f}")
    # coste anual: 0,10 puntos menos de rentabilidad en todo, con fondos y venta total
    d = [simular(r, GLIDE, "fondos")[0] - simular(r - .001, GLIDE, "fondos")[0] for r in rets]
    print(f"{args.escenario} 0,10 puntos más de gastos al año (glide, venta total): {-np.median(d):.0f} EUR")


if __name__ == "__main__":
    main()
