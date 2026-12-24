#!/usr/bin/env python
"""Universos extra para Qlib: futuros, ETFs europeos/globales y EURO STOXX 50 (con histórico).

Uso (con el entorno qlib activado):
    python scripts/build_extra_universes.py check            # comprueba los símbolos en Yahoo
    python scripts/build_extra_universes.py futures          # construye un dataset
    python scripts/build_extra_universes.py etf stocks       # o varios
    python scripts/build_extra_universes.py all              # los tres

Cada dataset va en su propia carpeta, separada de us_data, porque cambian el
calendario y la divisa. Para añadir o quitar símbolos, edita las tablas.
"""
import argparse
import shutil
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
CC=F|agri|Cacao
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
EUNL.DE|global|MSCI World
XDWD.DE|global|MSCI World (Xtrackers)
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
# Composición documentada (fecha = primer día efectivo):
#   2000-01-01 a 2009-12-31: tesis SSE 2010 (tablas XII y XIII) e IESE DI-0583-E (tabla 8)
#   2025-09-22 en adelante:  composición de ese día y revisión del 2026-09-21
# El tramo 2010-01-01 a 2025-09-21 NO está documentado: para completarlo, añade
# a PERIODS sus cambios. Se comprueba que haya 50 miembros tras cada uno.
PERIODS = [
    dict(
        start="2000-01-01",
        end="2009-12-31",
        members="""ABN*,AD.AS,AGN.AS,AI.PA,Alcatel*,ALV.DE,AXA=CS.PA,Aventis*,BAS.DE,BAYN.DE,BBVA.MC,
            BNP.PA,CA.PA,DBK.DE,Dresdner*,DTE.DE,ELE.MC,Electrabel*,ENI.MI,EOAN.DE,Fortis=AGS.BR,G.MI,
            GLE.PA,HypoVereinsbank*,INGA.AS,KPN.AS,Kering=KER.PA,Mannesmann*,Daimler=MBG.DE,MC.PA,Metro*,
            MUV2.DE,NOKIA.HE,OR.PA,Orange=ORA.PA,PHIA.AS,REP.MC,RoyalDutch*,RWE.DE,SAN.MC,SAN.PA,SGO.PA,
            SIE.DE,Suez*,TEF.MC,TIT.MI,TTE.PA,UCG.MI,UNA.AS,VIV.PA""",
        changes="""
            2000-02-14|Mannesmann*|CanalPlus*
            2000-03-20|SGO.PA|ENEL.MI
            2000-09-18|Electrabel*,Metro*|BN.PA,SanPaoloIMI*
            2000-12-11|CanalPlus*|VOW.DE
            2001-07-23|Dresdner*|TIM*
            2001-09-24|KPN.AS|SGO.PA
            2002-09-23|KER.PA|Lafarge*
            2003-09-22|HypoVereinsbank*|IBE.MC
            2004-07-28|Aventis*|SAP.DE
            2004-09-20|VOW.DE|ACA.PA
            2005-06-30|TIM*|A5G.IR
            2005-07-20|RoyalDutch*|RNO.PA
            2007-01-02|SanPaoloIMI*|ISP.MI
            2007-09-24|Lafarge*,AD.AS,A5G.IR|MT.AS,DG.PA,SU.PA
            2007-10-10|ELE.MC|VOW.DE
            2007-10-15|ABN*|DB1.DE
            2008-07-22|Suez*|ENGI.PA
            2008-09-22|Alcatel*|ALO.PA
            2009-09-21|RNO.PA,AGS.BR|CRH*,ABI.BR""",
    ),
    dict(
        start="2025-09-22",
        end=FOREVER,
        members="""ADS.DE,ADYEN.AS,AD.AS,AI.PA,AIR.PA,ALV.DE,ABI.BR,ARGX.BR,ASML.AS,CS.PA,BAS.DE,BAYN.DE,
            BBVA.MC,SAN.MC,BMW.DE,BNP.PA,BN.PA,DBK.DE,DB1.DE,DHL.DE,DTE.DE,ENEL.MI,ENI.MI,EL.PA,RACE.MI,
            RMS.PA,IBE.MC,ITX.MC,IFX.DE,INGA.AS,ISP.MI,OR.PA,MC.PA,MBG.DE,MUV2.DE,NDA-FI.HE,PRX.AS,RHM.DE,
            SAF.PA,SGO.PA,SAN.PA,SAP.DE,SU.PA,SIE.DE,ENR.DE,TTE.PA,DG.PA,UCG.MI,VOW3.DE,WKL.AS""",
        changes="""
            2026-09-21|VOW3.DE,WKL.AS|NOKIA.HE,ENGI.PA""",
    ),
]
# Exmiembros de 2010-2025 conocidos, sin fechas documentadas (lista incompleta)
EX_MEMBERS = "AMS.MC,FRE.DE,VNA.DE,KNEBV.HE,STLAM.MI,RI.PA"


def _names(text):
    return [t.strip().split("=")[-1] for t in text.split(",") if t.strip()]


def stoxx_history():
    """{símbolo: [(entrada, salida), ...]} según PERIODS."""
    hist = {}
    for p in PERIODS:
        now = {m: p["start"] for m in _names(p["members"])}
        assert len(now) == 50, f"{p['start']}: {len(now)} miembros"
        for line in p["changes"].strip().splitlines():
            day, out, new = [x.strip() for x in line.split("|")]
            eve = str((pd.Timestamp(day) - pd.Timedelta(days=1)).date())
            for m in _names(out):
                hist.setdefault(m, []).append((now.pop(m), eve))
            for m in _names(new):
                assert m not in now, f"{day}: {m} ya estaba"
                now[m] = day
            assert len(now) == 50, f"{day}: {len(now)} miembros"
        for m, start in now.items():
            hist.setdefault(m, []).append((start, p["end"]))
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
        for y in dict.fromkeys(list(hist) + _names(EX_MEMBERS)):
            if y.endswith("*"):
                continue
            groups = {"eurostoxx50_ever": ALWAYS}
            if y in hist:
                groups["eurostoxx50_pit"] = hist[y]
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


def get_data(rec, cache_dir):
    """Descarga un símbolo. Si falla o llega recortado, usa la última copia local."""
    path = cache_dir / f"{rec['code']}.csv"
    old = pd.read_csv(path, parse_dates=["date"]) if path.exists() else None
    try:
        new, n_bad = clean(fetch(rec["yahoo"]))
        if new.empty:
            raise RuntimeError("sin sesiones válidas")
        if old is not None and len(new) < 0.9 * len(old):
            raise RuntimeError(f"histórico recortado ({len(new)} filas, antes {len(old)})")
    except Exception as e:
        print(f"  AVISO {rec['yahoo']}: {e}" + ("; uso la copia anterior" if old is not None else "; se omite"))
        return old
    if n_bad:
        print(f"  AVISO {rec['yahoo']}: {n_bad} sesiones con precio <= 0 descartadas")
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
    if len(data) < 0.8 * len(recs):
        print(f"ERROR: solo {len(data)} de {len(recs)} símbolos tienen datos. No se toca {cfg['dir']}")
        return False
    cal, lists = write_dataset(data, recs, cfg["dir"])

    print(f"Dataset: {cfg['dir']}  ({cal[0]:%Y-%m-%d} a {cal[-1]:%Y-%m-%d})")
    for name, rows in sorted(lists.items()):
        print(f"  {name:<18}{len({c for c, _, _ in rows}):>4} instrumentos")
    if kind == "stocks":
        print("  Miembros del índice con datos (de 50), a cierre de año:")
        years = [pd.Timestamp(y, 12, 31) for y in range(2000, cal[-1].year) if not 2010 <= y <= 2024]
        for d in years + [cal[-1]]:
            print(f"    {d:%Y-%m-%d}: {sum(a <= d <= b + pd.Timedelta(days=4) for _, a, b in lists['eurostoxx50_pit'])}")
    for r in recs:
        df = data.get(r["code"])
        if df is None:
            continue
        if (cal[-1] - df["date"].iloc[-1]).days > 7:
            print(f"  REVISAR {r['yahoo']}: su última sesión es {df['date'].iloc[-1]:%Y-%m-%d}")
        jumps = df.loc[df["change"].abs() > 0.4, "date"]
        if len(jumps):
            print(f"  REVISAR {r['yahoo']}: {len(jumps)} saltos de más del 40 % (último {jumps.iloc[-1]:%Y-%m-%d})")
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
            bad = cfg["currency"] and cur != cfg["currency"]
            ok &= not bad
            yname = p.get("longName") or p.get("shortName")
            print(f"{'DIVISA    ' if bad else 'ok        '} {r['yahoo']:<11}{r['name']:<32}{cur}  {yname}")
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", nargs="+", choices=[*DATASETS, "all", "check"])
    what = ap.parse_args().what
    if "check" in what:
        return 0 if check() else 1
    kinds = list(DATASETS) if "all" in what else list(dict.fromkeys(what))
    return 0 if all([build(k) for k in kinds]) else 1


if __name__ == "__main__":
    sys.exit(main())
