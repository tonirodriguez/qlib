"""Nivel 4 del plan de aprendizaje: ¿de dónde sale lo que gano?

    from atribucion import atribuir
    print(atribuir(cartera, factores))

    python atribucion.py        # ejemplos con ETFs de us_data (solo lee)

rentabilidad = alfa + beta1 · factor1 + beta2 · factor2 + ... + ruido

- Beta: cuánto te mueves cuando el factor se mueve un 1 %. Se compra barata: con un ETF.
- Alfa: lo que sobra. Es lo único que puede llamarse habilidad, y también incluye la suerte.
- R²: qué parte de tus subidas y bajadas explican los factores.

Decisiones de diseño, y por qué:

1. CARTERA Y MERCADO, POR ENCIMA DEL EFECTIVO. Se les resta lo que da el dinero
   parado. Sin eso, una cartera con poca bolsa parece tener alfa cuando solo cobra intereses.
2. TAMAÑO Y MOMENTUM SON DIFERENCIAS entre dos carteras (pequeñas menos grandes).
   Así miden solo ese rasgo, y no otra vez la subida del mercado.
3. EL ERROR DEL ALFA admite que un día influya en los siguientes (Newey-West),
   por la misma razón que en el Nivel 2.
4. TODO CON DIVIDENDOS O TODO SIN ELLOS. Con ^GSPC sin dividendos aparecería un
   alfa falso de casi 2 puntos al año (Nivel 0).
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

SESIONES = 252


@dataclass
class Atribucion:
    alfa: float  # anual, en tanto por uno
    error_alfa: float
    t_alfa: float
    betas: pd.Series
    t_betas: pd.Series
    r2: float
    reparto: pd.Series  # cuánto aporta cada parte a la rentabilidad media anual
    dias: int

    def __str__(self):
        lineas = [f"{'':14s}{'beta':>8s}{'t':>8s}{'aporta/año':>13s}"]
        for f in self.betas.index:
            lineas.append(f"{f:14s}{self.betas[f]:8.2f}{self.t_betas[f]:8.1f}{self.reparto[f]:13.2%}")
        lineas.append(f"{'alfa':14s}{'':8s}{self.t_alfa:8.1f}{self.alfa:13.2%}")
        lineas.append(f"{'TOTAL':14s}{'':16s}{self.reparto.sum():13.2%}")
        margen = stats.norm.ppf(0.975) * self.error_alfa
        lineas.append(f"R² {self.r2:.2f} · {self.dias} días · alfa entre {self.alfa - margen:.2%} y {self.alfa + margen:.2%}")
        return "\n".join(lineas)


def atribuir(cartera: pd.Series, factores: pd.DataFrame, efectivo: pd.Series | None = None,
             mercado: str = "mercado", retardos: int = 10) -> Atribucion:
    """Regresión de una cartera sobre sus factores. Todo, rentabilidades diarias.

    efectivo: lo que da el dinero parado; se resta a la cartera y a la columna
    `mercado`. Si no se da, se supone que es cero.
    """
    d = pd.concat([cartera.rename("cartera"), factores], axis=1, join="inner")
    if efectivo is not None:
        d = d.join(efectivo.rename("efectivo"), how="inner").dropna()
        restar = ["cartera"] + ([mercado] if mercado in factores else [])
        d[restar] = d[restar].sub(d.pop("efectivo"), axis=0)
    d = d.dropna()
    n, k = len(d), factores.shape[1]
    if n < 30 * (k + 1):
        raise ValueError(f"solo hay {n} días comunes: muy pocos para {k} factores")
    y, x = d["cartera"].to_numpy(), np.column_stack([np.ones(n), d[factores.columns]])
    if np.linalg.matrix_rank(x) < k + 1:
        raise ValueError("hay factores repetidos: uno se puede construir con los otros")
    coef = np.linalg.lstsq(x, y, rcond=None)[0]
    resto = y - x @ coef

    # Error de los coeficientes, contando la relación entre días cercanos.
    u = x * resto[:, None]
    s = u.T @ u
    for q in range(1, retardos + 1):
        g = u[q:].T @ u[:-q]
        s += (1 - q / (retardos + 1)) * (g + g.T)
    inv = np.linalg.inv(x.T @ x)
    error = np.sqrt(np.diag(inv @ s @ inv) * n / (n - k - 1))
    with np.errstate(divide="ignore", invalid="ignore"):
        t = coef / error
    nombres = list(factores.columns)
    reparto = pd.Series(np.r_[coef[1:] * x[:, 1:].mean(0), coef[0]] * SESIONES, nombres + ["alfa"])
    return Atribucion(alfa=coef[0] * SESIONES, error_alfa=error[0] * SESIONES, t_alfa=t[0],
                      betas=pd.Series(coef[1:], nombres), t_betas=pd.Series(t[1:], nombres),
                      r2=1 - resto.var() / y.var(), reparto=reparto, dias=n)


def factores_de_etfs(r: pd.DataFrame) -> pd.DataFrame:
    """Factores aproximados con ETFs: SPY (mercado), IWM (pequeñas) y MTUM (momentum)."""
    return pd.DataFrame({"mercado": r["SPY"], "tamaño": r["IWM"] - r["SPY"], "momentum": r["MTUM"] - r["SPY"]})


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--datos", type=Path, default=Path("~/.qlib/qlib_data/us_data"))
    ap.add_argument("--inicio", default="2018-01-01")
    a = ap.parse_args()
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "nivel0"))
    from nivel0_auditoria_datos import Dataset

    ds = Dataset(a.datos.expanduser())
    nombres = ["SPY", "IWM", "MTUM", "BIL", "RSP", "QQQ", "^GSPC"]
    r = ds.matriz(nombres, "close").loc[a.inicio:].astype(float).pct_change(fill_method=None)
    faltan = [s for s in nombres if r[s].notna().mean() < 0.95]
    if faltan:
        print("AVISO: sin datos suficientes de", ", ".join(faltan))
    if set(faltan) & {"SPY", "IWM", "MTUM"}:
        return 1
    efectivo = None if "BIL" in faltan else r["BIL"]
    f = factores_de_etfs(r)
    m = ds.pertenencia(ds.lista("sp500"))
    c = ds.matriz(m.columns, "close").astype(float)
    c = c.drop(columns=[s for s in ("PARA", "CBE", "TIE", "EP") if s in c])  # rotas (Nivel 0)
    todas = c.pct_change(fill_method=None)
    dentro = m[c.columns].shift(1, fill_value=False)
    hoy = m.columns[m.iloc[-1]].intersection(c.columns)
    carteras = {
        "RSP: S&P 500 a partes iguales": r["RSP"],
        "QQQ: Nasdaq 100": r["QQQ"],
        "^GSPC: el mismo índice, SIN dividendos": r["^GSPC"],
        "Miembros del S&P 500 de cada día, a partes iguales": todas.where(dentro).mean(axis=1).loc[a.inicio:],
        "Miembros de HOY aplicados hacia atrás (trampa)": todas[hoy].mean(axis=1).loc[a.inicio:],
    }
    for nombre, x in carteras.items():
        if x.notna().mean() < 0.9:
            continue
        print(f"\n== {nombre}\n{atribuir(x, f[['mercado']], efectivo)}\n-- con tres factores\n{atribuir(x, f, efectivo)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
