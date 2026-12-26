#!/usr/bin/env python
"""Universos extra para Qlib: futuros, ETFs europeos/globales y EURO STOXX 50 (con histórico) y criptomonedas.

Uso (con el entorno qlib activado):
    python scripts/build_extra_universes.py check            # comprueba los símbolos en Yahoo
    python scripts/build_extra_universes.py futures          # construye un dataset
    python scripts/build_extra_universes.py etf stocks       # o varios
    python scripts/build_extra_universes.py crypto           # criptomonedas (ver build_crypto)
    python scripts/build_extra_universes.py all              # los cuatro

Cada dataset va en su propia carpeta, separada de us_data, porque cambian el
calendario y la divisa. Para añadir o quitar símbolos, edita las tablas.
"""
import argparse
import os
import shutil
import subprocess
import sys
import time
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

BASE = Path("~/.qlib/qlib_data").expanduser()
CACHE = Path("~/.qlib/extra_source").expanduser()
FIELDS = ["open", "high", "low", "close", "volume", "factor", "change"]
FOREVER = "2099-12-31"
ALWAYS = [(None, FOREVER)]

# Futuros: contrato continuo de Yahoo.  símbolo | grupo | nombre
# El cacao es un ETC (COCO.L, desde 2009): Yahoo no da histórico de CC=F.
FUTURES = """
ES=F|equity|E-mini S&P 500
NQ=F|equity|E-mini Nasdaq 100
YM=F|equity|Mini Dow
RTY=F|equity|E-mini Russell 2000
ZT=F|rates|Treasury 2 años
ZF=F|rates|Treasury 5 años
ZN=F|rates|Treasury 10 años
ZB=F|rates|Treasury Bond
UB=F|rates|Ultra Treasury Bond
CL=F|energy|Petróleo WTI
BZ=F|energy|Petróleo Brent
NG=F|energy|Gas natural
HO=F|energy|Gasóleo (ULSD)
RB=F|energy|Gasolina RBOB
GC=F|metals|Oro
SI=F|metals|Plata
HG=F|metals|Cobre
PL=F|metals|Platino
PA=F|metals|Paladio
ZC=F|agri|Maíz
ZW=F|agri|Trigo de Chicago
KE=F|agri|Trigo de Kansas
ZS=F|agri|Soja
ZM=F|agri|Harina de soja
ZL=F|agri|Aceite de soja
CT=F|agri|Algodón
KC=F|agri|Café
SB=F|agri|Azúcar
COCO.L|agri|Cacao (ETC WisdomTree)
LE=F|agri|Ganado vivo
GF=F|agri|Ganado de engorde
HE=F|agri|Cerdo magro
6E=F|fx|Euro
6B=F|fx|Libra
6J=F|fx|Yen
6S=F|fx|Franco suizo
6A=F|fx|Dólar australiano
6C=F|fx|Dólar canadiense
"""

# ETFs UCITS en Xetra, todos en EUR.  símbolo | grupo | nombre
ETFS = """
EXSA.DE|europe|STOXX Europe 600
XSX6.DE|europe|STOXX Europe 600 (Xtrackers)
LYP6.DE|europe|STOXX Europe 600 (Amundi)
EUNK.DE|europe|MSCI Europe
VGEU.DE|europe|FTSE Developed Europe
SXR7.DE|europe|MSCI EMU
SXRT.DE|europe|EURO STOXX 50
EXS1.DE|europe|DAX
EXS3.DE|europe|MDAX
ZPRX.DE|europe|MSCI Europe Small Cap Value
EXV1.DE|europe|Europe 600 Bancos
EXV3.DE|europe|Europe 600 Tecnología
EXV4.DE|europe|Europe 600 Salud
EXV5.DE|europe|Europe 600 Automóviles
EXV6.DE|europe|Europe 600 Recursos básicos
EXH1.DE|europe|Europe 600 Petróleo y gas
EXH3.DE|europe|Europe 600 Alimentación y bebidas
EXH4.DE|europe|Europe 600 Industria
EXH9.DE|europe|Europe 600 Utilities
EUNH.DE|europe|Deuda pública euro
EUN5.DE|europe|Deuda corporativa euro
XGLE.DE|europe|Deuda pública euro (Xtrackers)
DBXP.DE|europe|Deuda pública euro 1-3 años
DBXG.DE|europe|Deuda pública euro 25+ años
XEON.DE|europe|Monetario euro (tipo a un día)
EUNL.DE|global|MSCI World
XDWD.DE|global|MSCI World (Xtrackers)
DBXW.DE|global|MSCI World (Xtrackers Swap)
IBCH.DE|global|MSCI World (cubierto a EUR)
VWCE.DE|global|FTSE All-World
IUSQ.DE|global|MSCI ACWI
IUSN.DE|global|MSCI World Small Cap
IS3Q.DE|global|World Quality
IS3R.DE|global|World Momentum
IS3S.DE|global|World Value
IQQ0.DE|global|World Minimum Volatility
XDWT.DE|global|World Tecnología
XDWH.DE|global|World Salud
IQQH.DE|global|Energía limpia
IS3N.DE|global|Emergentes IMI
EUNM.DE|global|Emergentes
SXR8.DE|global|S&P 500
SXRV.DE|global|Nasdaq 100
EUNN.DE|global|Japón IMI
SXR1.DE|global|Pacífico sin Japón
EUNA.DE|global|Bonos globales (cubierto a EUR)
4GLD.DE|global|Xetra-Gold (oro, es un ETC)
"""

# EURO STOXX 50.  Símbolos de Yahoo; los que empiezan por * ya no cotizan y no
# tienen datos en Yahoo, pero se guardan para saber qué falta en cada fecha.
#
# Composición documentada desde el 2000-01-01 (fecha = primer día efectivo).
# Fuentes, cambio a cambio: papers/README.md
# En cada revisión (septiembre, a veces antes) añade aquí la línea: fecha|salen|entran
STOXX_START = "2000-01-01"
STOXX_MEMBERS = """ABN*,AD.AS,AGN.AS,AI.PA,Alcatel*,ALV.DE,AXA=CS.PA,Aventis*,BAS.DE,BAYN.DE,BBVA.MC,
    BNP.PA,CA.PA,DBK.DE,Dresdner*,DTE.DE,ELE.MC,Electrabel*,ENI.MI,EOAN.DE,Fortis=AGS.BR,G.MI,
    GLE.PA,HypoVereinsbank*,INGA.AS,KPN.AS,Kering=KER.PA,Mannesmann*,Daimler=MBG.DE,MC.PA,Metro=CEC.DE,
    MUV2.DE,NOKIA.HE,OR.PA,Orange=ORA.PA,PHIA.AS,REP.MC,RoyalDutch=SHEL,RWE.DE,SAN.MC,SAN.PA,SGO.PA,
    SIE.DE,Suez*,TEF.MC,TIT.MI,TTE.PA,UCG.MI,UNA.AS,VIV.PA"""
STOXX_CHANGES = """
    2000-02-14|Mannesmann*|CanalPlus*
    2000-03-20|SGO.PA|ENEL.MI
    2000-09-18|Electrabel*,Metro=CEC.DE|BN.PA,SanPaoloIMI*
    2000-12-11|CanalPlus*|VOW.DE
    2001-07-23|Dresdner*|TIM*
    2001-09-24|KPN.AS|SGO.PA
    2002-09-23|KER.PA|Lafarge*
    2003-09-22|HypoVereinsbank*|IBE.MC
    2004-07-28|Aventis*|SAP.DE
    2004-09-20|VOW.DE|ACA.PA
    2005-06-30|TIM*|A5G.IR
    2005-07-20|RoyalDutch=SHEL|RNO.PA
    2007-01-02|SanPaoloIMI*|ISP.MI
    2007-09-24|Lafarge*,AD.AS,A5G.IR|MT.AS,DG.PA,SU.PA
    2007-10-10|ELE.MC|VOW.DE
    2007-10-15|ABN*|DB1.DE
    2008-07-22|Suez*|ENGI.PA
    2008-09-22|Alcatel*|ALO.PA
    2009-09-21|RNO.PA,AGS.BR|CRH,ABI.BR
    2010-02-08|VOW.DE|URW.PA
    2010-09-20|AGN.AS|BMW.DE
    2011-09-19|ALO.PA,ACA.PA|VOW3.DE,ITX.MC
    2012-06-18|DB1.DE,TIT.MI|ASML.AS,EL.PA
    2013-03-18|NOKIA.HE|AIR.PA
    2013-09-23|MT.AS|DHL.DE
    2014-09-22|CRH|NOKIA.HE
    2015-09-21|REP.MC,RWE.DE|FRE.DE,SAF.PA
    2016-09-19|G.MI,UCG.MI,CA.PA|ADS.DE,AD.AS,CRH
    2018-09-24|SGO.PA,EOAN.DE,DBK.DE|AMS.MC,KER.PA,Linde=LIN
    2019-09-23|URW.PA|DB1.DE
    2020-09-21|TEF.MC,BBVA.MC,ORA.PA,GLE.PA,FRE.DE|ADYEN.AS,PRX.AS,VNA.DE,KNEBV.HE,RI.PA
    2020-11-30|UNA.AS|Flutter=FLUT
    2021-03-22|NOKIA.HE|IFX.DE
    2021-09-20|AMS.MC,ENGI.PA|BBVA.MC,STLAM.MI
    2021-09-21|VIV.PA|UMG.AS
    2021-12-20|UMG.AS|RMS.PA
    2022-09-19|KNEBV.HE,PHIA.AS|NDA-FI.HE,NOKIA.HE
    2023-02-27|Linde=LIN|UCG.MI
    2023-09-18|VNA.DE,CRH|RACE.MI,SGO.PA
    2023-12-18|Flutter=FLUT|WKL.AS
    2025-06-23|KER.PA|RHM.DE
    2025-09-22|NOKIA.HE,RI.PA,STLAM.MI|ARGX.BR,DBK.DE,ENR.DE
    2026-09-21|VOW3.DE,WKL.AS|NOKIA.HE,ENGI.PA
"""


# Correcciones a datos de Yahoo, revisadas una a una el 2026-12-24.  símbolo | tipo | fecha | motivo
#   start: descarta lo anterior a esa fecha        drop: descarta esa sesión
#   half:  split 2:1 sin aplicar antes de la fecha level: anula el salto de esa fecha
#   double: precios anteriores a la mitad, con los dividendos sin dividir
#   usd:   tramo inicio/fin que viene en dólares: se pasa a euros con el cambio del BCE
#   ok:    movimiento real, no se avisa de él
# drop, half, double, level y usd solo actúan si el salto sigue ahí, por si Yahoo lo corrige.
FIXES = """
6J=F|drop|2001-12-17|cierre diez veces menor, un solo día
PL=F|start|2000-04-27|precios incoherentes en las primeras sesiones
KPN.AS|drop|1999-12-31|cierre a la mitad, un solo día
FRE.DE|start|2001-06-11|serie anterior incoherente
ASML.AS|start|2000-01-03|serie anterior a otra escala
LIN|start|2018-10-31|antes era Praxair, no Linde
FLUT|start|2015-12-11|cotización previa poco fiable
ULVR.L|start|1999-05-05|saltos en los primeros meses
PHIA.AS|start|1995-08-01|serie anterior a otra escala
DB1.DE|start|2001-06-01|serie anterior a otra escala
1BR1.F|double|2013-05-03|precios anteriores a la mitad
DB1.DE|half|2007-06-11|split 2:1 sin aplicar
VIV.PA|level|2024-12-09|escisión de Canal+, Havas y Louis Hachette
VIV.PA|level|2024-12-16|escisión de Canal+, Havas y Louis Hachette
DBXW.DE|usd|2008-01-02/2008-12-31|precios en dólares
DBXW.DE|usd|2014-11-06/2014-12-03|precios en dólares
DBXW.DE|usd|2025-10-24/2025-10-24|precios en dólares
CL=F|ok|2020-04-21|tras el precio negativo del día 20
NG=F|ok|2022-01-27|vencimiento
NG=F|ok|2026-01-29|vencimiento
VOW.DE|ok|2008-10-27|compra de Porsche
EXV5.DE|ok|2008-10-27|arrastrado por Volkswagen
EXV5.DE|ok|2008-10-28|arrastrado por Volkswagen
AGS.BR|ok|2008-10-14|vuelta a cotizar de Fortis
A5G.IR|ok|2009-01-19|crisis bancaria irlandesa
A5G.IR|ok|2011-04-05|crisis bancaria irlandesa
AD.AS|ok|2003-02-24|escándalo contable de Ahold
ARGX.BR|ok|2017-12-11|resultados clínicos
"""


# Histórico anterior tomado de otro listado de la misma empresa, reescalado para empalmar.
# símbolo | listado alternativo | divisa del alternativo, si no es EUR
# El volumen de ese tramo queda vacío: el de otra bolsa no es comparable.
BACKFILL = """
AD.AS|AHOD.F|
AD.AS|ADRNY|USD
URW.PA|1BR1.F|
UNA.AS|ULVR.L|GBP
"""


# Empresas del EURO STOXX 50 que ya no cotizan en euros: se convierten a EUR.
# símbolo | divisa | divisor (100 si cotiza en peniques)
FX = """
CRH|USD|1
LIN|USD|1
SHEL|USD|1
FLUT|USD|1
"""


def _names(text):
    return [t.strip().split("=")[-1] for t in text.split(",") if t.strip()]


def stoxx_history():
    """{símbolo: [(entrada, salida), ...]}. Comprueba que siempre haya 50 miembros."""
    hist = {}
    now = {m: STOXX_START for m in _names(STOXX_MEMBERS)}
    assert len(now) == 50, f"{STOXX_START}: {len(now)} miembros"
    for line in STOXX_CHANGES.strip().splitlines():
        day, out, new = [x.strip() for x in line.split("|")]
        eve = str((pd.Timestamp(day) - pd.Timedelta(days=1)).date())
        for m in _names(out):
            assert m in now, f"{day}: {m} no estaba"
            hist.setdefault(m, []).append((now.pop(m), eve))
        for m in _names(new):
            assert m not in now, f"{day}: {m} ya estaba"
            now[m] = day
        assert len(now) == 50, f"{day}: {len(now)} miembros"
    for m, start in now.items():
        hist.setdefault(m, []).append((start, FOREVER))
    return hist


def _rows(text, n):
    for line in text.strip().splitlines():
        parts = [p.strip() for p in line.split("|")]
        yield parts + [""] * (n - len(parts))


def load_universe(kind):
    """Devuelve una lista de dicts: yahoo, code, name y sus listas de instrumentos."""
    out = []
    if kind == "stocks":
        hist = stoxx_history()
        for y in hist:
            if y.endswith("*"):
                continue
            groups = {"eurostoxx50_ever": ALWAYS, "eurostoxx50_pit": hist[y]}
            if hist[y][-1][1] == FOREVER:
                groups["eurostoxx50"] = ALWAYS
            out.append(dict(yahoo=y, name="", groups=groups))
    else:
        text, prefix = (FUTURES, "fut_") if kind == "futures" else (ETFS, "etf_")
        for y, group, name in _rows(text, 3):
            out.append(dict(yahoo=y, name=name, groups={prefix + group: ALWAYS}))
    for r in out:
        r["code"] = r["yahoo"].replace("=", "_").replace(".", "_").replace("-", "_").upper()
    codes = [r["code"] for r in out]
    assert len(codes) == len(set(codes)), "Hay símbolos repetidos"
    return out


DATASETS = {
    "futures": dict(dir=BASE / "futures_data", currency=None),
    "etf": dict(dir=BASE / "eu_etf_data", currency="EUR"),
    "stocks": dict(dir=BASE / "eu_stock_data", currency="EUR"),
}


# Criptomonedas: los datos no vienen de Yahoo, sino de los CSV que bajan los scripts de work/crypto
REPO = Path(__file__).resolve().parents[1]
CRYPTO_DIR = BASE / "crypto_data"
CRYPTO_CSV = REPO / "scripts/crypto/csv_data/crypto_cryptocompare/ohlcv"
COINS = ["btc", "eth", "sol", "xlm", "ada", "xrp", "doge", "link", "ltc"]


# ---------------------------------------------------------------- descarga
def fetch(symbol, retries=3):
    from yahooquery import Ticker

    err = "sin datos"
    for i in range(retries):
        try:
            df = Ticker(symbol).history(period="max", interval="1d", adj_ohlc=False)
            if isinstance(df, pd.DataFrame) and not df.empty and "close" in df:
                return df.reset_index()
        except Exception as e:  # red, límite de peticiones, etc.
            err = f"{type(e).__name__}: {e}"
        time.sleep(3 * (i + 1))
    raise RuntimeError(err)


def clean(df, today=None):
    """Datos de Yahoo -> campos de Qlib. Precios ajustados por dividendos y splits."""
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"].astype(str).str[:10])
    df = df.drop_duplicates("date", keep="last").sort_values("date")
    # Solo sesiones cerradas y laborables
    df = df[(df["date"] < pd.Timestamp(today or date.today())) & (df["date"].dt.weekday < 5)]
    cols = ["open", "high", "low", "close", "volume"]
    df[cols] = df[cols].apply(pd.to_numeric, errors="coerce")
    n_bad = int((df["close"] <= 0).sum())
    df = df[df["close"] > 0]
    df[["open", "high", "low"]] = df[["open", "high", "low"]].where(df[["open", "high", "low"]] > 0)
    if "adjclose" in df:
        factor = pd.to_numeric(df["adjclose"], errors="coerce") / df["close"]
        df["factor"] = factor.where(factor > 0).ffill().bfill().fillna(1.0)
    else:
        df["factor"] = 1.0
    for c in ["open", "high", "low", "close"]:
        df[c] = df[c] * df["factor"]
    df["volume"] = df["volume"] / df["factor"]
    df["change"] = df["close"].pct_change()
    return df[["date"] + FIELDS].reset_index(drop=True), n_bad


def _rescale(df, i, k):
    """Multiplica por k los precios anteriores a la fila i."""
    before = df.index < i
    df.loc[before, ["open", "high", "low", "close", "factor"]] *= k
    df.loc[before, "volume"] /= k


def _undouble(df, i):
    """Dobla los precios anteriores a la fila i y reduce a la mitad el peso de sus dividendos."""
    f = df["factor"].to_numpy(float)
    keep = np.ones(len(f))
    keep[1 : i + 1] = 1 - (1 - f[:i] / f[1 : i + 1]) / 2
    new = f.copy()
    new[:i] = f[i] * np.cumprod(keep[1 : i + 1][::-1])[::-1]
    scale = 2 * new / f
    scale[i:] = 1
    for c in ["open", "high", "low", "close"]:
        df[c] = df[c] * scale
    df["volume"] = df["volume"] / scale
    df["factor"] = new


_RATES = {}


def _ecb(currency):
    """Cambio diario del BCE: unidades de la divisa por euro."""
    if "ecb" not in _RATES:
        url = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip"
        _RATES["ecb"] = pd.read_csv(url, index_col="Date", parse_dates=True, na_values="N/A").sort_index()
    return _RATES["ecb"][currency].dropna()


def _usd_to_eur(df, start, end):
    """Pasa a euros las sesiones de [start, end] que vengan en dólares. Devuelve si ha cambiado algo."""
    rows = df.index[df["date"].between(start, end)]
    if not len(rows) or rows[-1] + 1 not in df.index:
        return False
    k = _ecb("USD").reindex(df["date"][rows], method="ffill").to_numpy()
    # Si al acabar el tramo el precio no salta lo que vale el dólar, ya está en euros
    jump = df["close"][rows[-1]] / df["close"][rows[-1] + 1]
    if abs(jump / k[-1] - 1) >= abs(jump - 1):
        return False
    # Sesiones sueltas del tramo que ya venían en euros: cotizan muy por debajo de sus vecinas
    near = df["close"][rows].rolling(5, center=True, min_periods=1).median()
    k = np.where(df["close"][rows] < 0.8 * near, 1.0, k)
    for c in ["open", "high", "low", "close"]:
        df.loc[rows, c] = df.loc[rows, c] / k
    return True


def repair(df, symbol):
    """Corrige dividendos falsos (automático) y los casos de FIXES. Se puede repetir sin efecto."""
    df, notes = df.copy(), []
    # Dividendo falso: el factor salta, pero el precio sin ajustar apenas se mueve
    step = df["factor"] / df["factor"].shift()
    raw = (df["close"] / df["factor"]).pct_change()
    for i in df.index[((step > 1.25) | (step < 0.8)) & (raw.abs() < 0.2)]:
        _rescale(df, i, step[i])
        notes.append(f"{df['date'][i]:%Y-%m-%d} dividendo falso")
    for sym, kind, day, why in _rows(FIXES, 4):
        if sym != symbol or kind == "ok":
            continue
        if kind == "start":
            if df["date"].iloc[0] < pd.Timestamp(day):
                df = df[df["date"] >= day].reset_index(drop=True)
                notes.append(f"{day} inicio: {why}")
            continue
        if kind == "usd":
            if _usd_to_eur(df, *day.split("/")):
                notes.append(f"{day} {why}")
            continue
        hit = df.index[df["date"] == day]
        if not len(hit) or hit[0] == 0:
            continue
        i = hit[0]
        ratio = df["close"][i] / df["close"][i - 1]
        if abs(ratio - 1) < 0.35:
            continue
        if kind == "drop":
            df = df.drop(index=i).reset_index(drop=True)
        elif kind == "double":
            _undouble(df, i)
        else:
            _rescale(df, i, 0.5 if kind == "half" else ratio)
        notes.append(f"{day} {why}")
    df["change"] = df["close"].pct_change()
    return df, notes


def to_eur(df, currency, divisor=1):
    """Convierte a euros con el cambio diario del BCE (desde 1999)."""
    rate = _ecb(currency)
    df = df[df["date"] >= rate.index[0]].reset_index(drop=True)
    k = rate.reindex(df["date"], method="ffill").to_numpy() * float(divisor)
    for c in ["open", "high", "low", "close"]:
        df[c] = df[c] / k
    df["change"] = df["close"].pct_change()
    return df


def backfill(df, alt_symbol, currency):
    """Añade a df el tramo anterior de otro listado, empalmado en las primeras sesiones comunes."""
    alt = repair(clean(fetch(alt_symbol))[0], alt_symbol)[0]
    if currency:
        alt = to_eur(alt, currency)
    alt = alt.set_index("date")
    alt["raw"] = alt["close"] / alt["factor"]
    main = df.set_index("date")
    common = main.index.intersection(alt.index)[:20]
    if len(common) < 10:
        raise RuntimeError("no hay sesiones comunes suficientes")
    k = (main["close"] / alt["close"])[common].median()
    k_raw = (main["close"] / main["factor"] / alt["raw"])[common].median()
    old = alt[alt.index < main.index[0]].copy()
    old[["open", "high", "low", "close"]] *= k
    old["factor"] = old["close"] / (old["raw"] * k_raw)
    old["volume"] = np.nan
    out = pd.concat([old[FIELDS], main[FIELDS]]).reset_index()
    out["change"] = out["close"].pct_change()
    return out


def get_data(rec, cache_dir):
    """Descarga un símbolo. Si falla o llega recortado, usa la última copia local."""
    path = cache_dir / f"{rec['code']}.csv"
    old = repair(pd.read_csv(path, parse_dates=["date"]), rec["yahoo"])[0] if path.exists() else None
    try:
        new, n_bad = clean(fetch(rec["yahoo"]))
        if new.empty:
            raise RuntimeError("sin sesiones válidas")
        new, notes = repair(new, rec["yahoo"])
        for sym, currency, divisor in _rows(FX, 3):
            if sym == rec["yahoo"]:
                new = to_eur(new, currency, divisor)
                notes.append(f"convertido de {currency} a EUR, desde {new['date'].iloc[0]:%Y-%m-%d}")
        for sym, alt, currency in _rows(BACKFILL, 3):
            if sym == rec["yahoo"]:
                first = new["date"].iloc[0]
                new = backfill(new, alt, currency)
                notes.append(f"antes de {first:%Y-%m-%d}, datos de {alt} desde {new['date'].iloc[0]:%Y-%m-%d}")
        if old is not None and len(new) < 0.9 * len(old):
            raise RuntimeError(f"histórico recortado ({len(new)} filas, antes {len(old)})")
    except Exception as e:
        print(f"  AVISO {rec['yahoo']}: {e}" + ("; uso la copia anterior" if old is not None else "; se omite"))
        return old
    if n_bad:
        print(f"  AVISO {rec['yahoo']}: {n_bad} sesiones con precio <= 0 descartadas")
    if notes:
        print(f"  CORREGIDO {rec['yahoo']}: " + "; ".join(notes))
    new.to_csv(path, index=False)
    return new


# ---------------------------------------------------------------- escritura
def write_dataset(data, recs, out):
    """Escribe el dataset en una carpeta temporal y lo intercambia al final."""
    tmp, prev = Path(f"{out}.tmp"), Path(f"{out}.prev")
    shutil.rmtree(tmp, ignore_errors=True)
    for d in ("calendars", "instruments", "features"):
        (tmp / d).mkdir(parents=True)

    cal = pd.DatetimeIndex(sorted(set().union(*[set(df["date"]) for df in data.values()])))
    (tmp / "calendars/day.txt").write_text("\n".join(cal.strftime("%Y-%m-%d")) + "\n")

    lists = {"all": []}
    for r in recs:
        df = data.get(r["code"])
        if df is None:
            continue
        code, first, last = r["code"], df["date"].iloc[0], df["date"].iloc[-1]
        lists["all"].append((code, first, last))
        for g, spans in r["groups"].items():
            for start, end in spans:
                a = max(first, pd.Timestamp(start)) if start else first
                b = min(last, pd.Timestamp(end))
                if a <= b:
                    lists.setdefault(g, []).append((code, a, b))
        i0 = cal.get_loc(first)
        full = df.set_index("date").reindex(cal[i0 : cal.get_loc(last) + 1])
        fdir = tmp / "features" / code.lower()
        fdir.mkdir()
        for f in FIELDS:
            np.hstack([i0, full[f].to_numpy(float)]).astype("<f4").tofile(fdir / f"{f}.day.bin")
    for name, rows in lists.items():
        text = "".join(f"{c}\t{a:%Y-%m-%d}\t{b:%Y-%m-%d}\n" for c, a, b in rows)
        (tmp / "instruments" / f"{name}.txt").write_text(text)

    shutil.rmtree(prev, ignore_errors=True)
    if out.exists():
        out.rename(prev)
    tmp.rename(out)
    return cal, lists


def build(kind):
    cfg, recs = DATASETS[kind], load_universe(kind)
    cache_dir = CACHE / kind
    cache_dir.mkdir(parents=True, exist_ok=True)
    print(f"\n=== {kind}: {len(recs)} símbolos")
    data = {}
    for r in recs:
        df = get_data(r, cache_dir)
        if df is not None:
            data[r["code"]] = df
        time.sleep(0.5)
    if kind == "futures":
        # Los sustitutos (sin "=F") no añaden sesiones: usan el calendario de los futuros
        days = set().union(*[set(data[r["code"]]["date"]) for r in recs if r["yahoo"].endswith("=F") and r["code"] in data])
        for r in recs:
            if not r["yahoo"].endswith("=F") and r["code"] in data:
                df = data[r["code"]]
                df = df[df["date"].isin(days)].reset_index(drop=True)
                df["change"] = df["close"].pct_change()
                data[r["code"]] = df
    if len(data) < 0.8 * len(recs):
        print(f"ERROR: solo {len(data)} de {len(recs)} símbolos tienen datos. No se toca {cfg['dir']}")
        return False
    cal, lists = write_dataset(data, recs, cfg["dir"])

    print(f"Dataset: {cfg['dir']}  ({cal[0]:%Y-%m-%d} a {cal[-1]:%Y-%m-%d})")
    for name, rows in sorted(lists.items()):
        print(f"  {name:<18}{len({c for c, _, _ in rows}):>4} instrumentos")
    if kind == "stocks":
        print("  Miembros del índice con datos (de 50), a cierre de año:")
        years = [pd.Timestamp(y, 12, 31) for y in range(2000, cal[-1].year)]
        for d in years + [cal[-1]]:
            print(f"    {d:%Y-%m-%d}: {sum(a <= d <= b + pd.Timedelta(days=4) for _, a, b in lists['eurostoxx50_pit'])}")
    for r in recs:
        df = data.get(r["code"])
        if df is None:
            continue
        if (cal[-1] - df["date"].iloc[-1]).days > 7:
            print(f"  REVISAR {r['yahoo']}: su última sesión es {df['date'].iloc[-1]:%Y-%m-%d}")
        known = [pd.Timestamp(d) for sym, k, d, _ in _rows(FIXES, 4) if sym == r["yahoo"] and k == "ok"]
        jumps = df.loc[(df["change"].abs() > 0.4) & ~df["date"].isin(known), "date"]
        if len(jumps):
            print(f"  REVISAR {r['yahoo']}: {len(jumps)} saltos de más del 40 % (último {jumps.iloc[-1]:%Y-%m-%d})")
    return True


def build_crypto():
    """Añade los días nuevos a los CSV (Coinbase) y los convierte a Qlib en crypto_data.

    El histórico se recupera antes, una sola vez, con scripts/restore_crypto_history.py.
    """
    print(f"\n=== crypto: {len(COINS)} monedas")

    def lengths():
        files = {c: CRYPTO_CSV / f"{c}.csv" for c in COINS}
        return {c: len(pd.read_csv(f)) if f.exists() else 0 for c, f in files.items()}

    # Sin histórico no se sigue: se crearía un dataset de unos pocos días
    short = {c: n for c, n in lengths().items() if n < 1000}
    if short:
        print("ERROR: falta el histórico de " + ", ".join(f"{c} ({n} días)" for c, n in short.items()))
        print("  Recupéralo con: python scripts/restore_crypto_history.py")
        print(f"  No se toca {CRYPTO_DIR}")
        return False
    env = {
        **os.environ,
        "CRYPTO_OHLCV_DIR": str(CRYPTO_CSV),
        "CRYPTO_OHLCV_FILE_PATTERN": "{instrument_lower}.csv",
        "CRYPTO_QLIB_OUTPUT_DIR": str(CRYPTO_DIR),
    }
    run = lambda name: subprocess.run([sys.executable, str(REPO / "work/crypto" / name)], env=env, cwd=REPO).returncode
    if run("update_crypto_daily_coinbase.py"):
        print("  AVISO: ha fallado la actualización de Coinbase; se usan los CSV que hay")
    if run("convert_crypto_qlib.py"):
        print("ERROR: ha fallado la conversión a Qlib")
        return False
    print(f"Dataset: {CRYPTO_DIR}")
    for c in COINS:
        days = pd.to_datetime(pd.read_csv(CRYPTO_CSV / f"{c}.csv", usecols=["date"])["date"], utc=True).dt.normalize()
        gaps = (days.max() - days.min()).days + 1 - days.nunique()
        old = (pd.Timestamp.now(tz="UTC").normalize() - days.max()).days
        note = (f"  REVISAR: faltan {gaps} días" if gaps else "") + (f"  REVISAR: {old} días de retraso" if old > 2 else "")
        print(f"  {c:<6}{days.min():%Y-%m-%d} a {days.max():%Y-%m-%d}  {len(days):>5} días{note}")
    return True


def check():
    """Compara el nombre esperado con el de Yahoo, y la divisa. No escribe nada."""
    from yahooquery import Ticker

    ok = True
    for kind, cfg in DATASETS.items():
        recs = load_universe(kind)
        info = Ticker([r["yahoo"] for r in recs]).price
        print(f"\n=== {kind}")
        for r in recs:
            p = info.get(r["yahoo"]) if isinstance(info, dict) else None
            if not isinstance(p, dict):
                print(f"NO EXISTE  {r['yahoo']:<11}{r['name']}")
                ok = False
                continue
            cur = p.get("currency")
            fx = {row[0] for row in _rows(FX, 3)}
            bad = cfg["currency"] and cur != cfg["currency"] and r["yahoo"] not in fx
            ok &= not bad
            yname = p.get("longName") or p.get("shortName")
            print(f"{'DIVISA    ' if bad else 'ok        '} {r['yahoo']:<11}{r['name']:<32}{cur}  {yname}")
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", nargs="+", choices=[*DATASETS, "crypto", "all", "check"])
    what = ap.parse_args().what
    if "check" in what:
        return 0 if check() else 1
    kinds = [*DATASETS, "crypto"] if "all" in what else list(dict.fromkeys(what))
    return 0 if all([build_crypto() if k == "crypto" else build(k) for k in kinds]) else 1


if __name__ == "__main__":
    sys.exit(main())
