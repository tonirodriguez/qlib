#!/usr/bin/env python3
"""Pertenencia histórica al STOXX Europe 600, desde octubre de 2015.

Fuente: listas de selección que STOXX publica en https://www.stoxx.com/selection-lists
(PDF hasta octubre de 2023, CSV después). Cada lista marca los 600 miembros como Large,
Mid o Small. En los meses de revisión (marzo, junio, septiembre y diciembre) esa marca
no se publica, así que esos meses no se usan.

Uso:
  pip install pdfplumber yahooquery
  python scripts/stoxx600_members.py lists              # descarga y altas/bajas
  python scripts/stoxx600_members.py yahoo              # prueba 50 bajas y 40 miembros actuales
  python scripts/stoxx600_members.py lists yahoo --n 0        # prueba todas las empresas
"""
import argparse
import datetime as dt
import io
import re
import subprocess
import sys
import time
from pathlib import Path

import pandas as pd

URL = "https://www.stoxx.com/documents/stoxxnet/Documents/Reports"
CACHE = Path("~/.qlib/extra_source/stoxx600").expanduser()
OUT = CACHE / "resultado"
FIRST = (2015, 10)
SIZES = ("Large", "Mid", "Small")
MONTHS = ("January February March April May June July August September October November December").split()
# Bolsa en el RIC -> sufijo de Yahoo
SUFFIX = {"L": "L", "PA": "PA", "DE": "DE", "MI": "MI", "MC": "MC", "AS": "AS", "BR": "BR", "ST": "ST", "HE": "HE", "CO": "CO",
          "OL": "OL", "LS": "LS", "VI": "VI", "WA": "WA", "PR": "PR", "AT": "AT", "LU": "LU", "I": "IR", "S": "SW", "VX": "SW"}
COUNTRIES = set("AT BE CH CZ DE DK ES FI FR GB GR IE IS IT LU NL NO PL PT SE".split())
# ISIN [SEDOL] RIC clave nombre país divisa [tamaño] capitalización puesto [puesto anterior]
# En los PDF de 2020 a 2023 algunas columnas salen pegadas y en los de 2023 falta el SEDOL
_SEDOL = "[B-DF-HJ-NP-TV-Z0-9]"
ROW = re.compile(
    r"^(?P<isin>[A-Z]{2}[A-Z0-9]{9}\d) ?"
    rf"(?:(?=[A-Z]*\d)(?:{_SEDOL}{{6,7}} |{_SEDOL}{{7}}))?"
    rf"(?P<ric>[A-Za-z0-9_]+\.(?:{'|'.join(sorted(SUFFIX, key=len, reverse=True))})) ?"
    r"(?P<key>[A-Z0-9]{6}(?= ?)|[A-Z0-9]{3,5}(?= )) ?(?P<name>.+?) ?"
    r"(?P<country>[A-Z]{2}) (?P<currency>[A-Z]{3})(?: ?(?P<size>Large|Mid|Small))?(?: ?[\d.,]+)?(?: \d+){0,2}$"
)


def get(url, path):
    """Descarga con curl (Python no siempre reconoce el certificado de stoxx.com). None si no existe."""
    tmp = path.with_suffix(path.suffix + ".tmp")
    for wait in (3, 10, 0):
        r = subprocess.run(["curl", "-sS", "-L", "-m", "90", "-o", str(tmp), "-w", "%{http_code} %{content_type}", url],
                           stdout=subprocess.PIPE, text=True)
        code, _, kind = r.stdout.partition(" ")
        if r.returncode == 0 and code == "200" and "html" not in kind:
            tmp.replace(path)
            return path
        if code in ("200", "404"):  # la web devuelve una página HTML cuando no hay fichero
            break
        time.sleep(wait)
    else:
        raise SystemExit(f"ERROR: no se puede descargar {url} (respuesta {code}). Vuelve a lanzarlo: sigue donde iba.")
    tmp.unlink(missing_ok=True)
    return None


def download():
    CACHE.mkdir(parents=True, exist_ok=True)
    today, (y, m) = dt.date.today(), FIRST
    while (y, m) <= (today.year, today.month):
        ym = f"{y}{m:02d}"
        if m % 3 and not list(CACHE.glob(f"{ym}*.csv")) and not (CACHE / f"{ym}.pdf").exists():
            found = None
            if ym >= "202311":
                for d in range(1, 8):
                    day = dt.date(y, m, d)
                    if day.weekday() < 5 and day <= today:
                        name = f"{ym}{d:02d}"
                        found = get(f"{URL}/STOXXSelectionList/{y}/{MONTHS[m - 1]}/slpublic_sxxp_{name}.csv", CACHE / f"{name}.csv")
                        if found:
                            break
            else:
                found = get(f"{URL}/SelectionList/{y}/{MONTHS[m - 1]}/sl_sxxp_{ym}.pdf", CACHE / f"{ym}.pdf")
            print(f"  {ym}  {'descargada' if found else 'no publicada'}", flush=True)
            time.sleep(0.3)
        y, m = (y, m + 1) if m < 12 else (y + 1, 1)


def parse_csv(path):
    df = pd.read_csv(io.StringIO(path.read_text(encoding="utf-8", errors="replace")), sep=";", dtype=str)
    df = df.rename(columns={"ISIN": "isin", "RIC": "ric", "Internal_Key": "key", "Instrument_Name": "name",
                            "Country": "country", "Currency": "currency", "Index Membership": "size"})
    return pd.Timestamp(path.stem), df[df["size"].isin(SIZES)]


def parse_pdf(path):
    import pdfplumber

    rows, date, lost = [], None, []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            for line in (page.extract_text() or "").splitlines():
                line = " ".join(line.replace("(cid:13)", " ").split())
                hit = re.search(r"Last Updated: ?(\d{2})\.(\d{2})\.(\d{4})|Last Updated: ?(\d{4})(\d{2})(\d{2})", line)
                if hit and date is None:
                    g = hit.groups()
                    date = pd.Timestamp(int(g[2] or g[3]), int(g[1] or g[4]), int(g[0] or g[5]))
                row = ROW.match(line)
                if row:
                    rows.append(row.groupdict())
                elif re.search(r"\b(Large|Mid|Small)\b", line):
                    lost.append(line)
    df = pd.DataFrame(rows)
    df = df[df["size"].isin(SIZES)] if len(df) else df
    if len(df) not in range(598, 604):
        print(f"  REVISAR {path.name}: {len(df)} miembros. Líneas no leídas:", *lost[:5], sep="\n    ")
    return date if date is not None else pd.Timestamp(path.stem + "01"), df


def lists():
    print("=== Descarga de listas de STOXX")
    download()
    print("=== Lectura")
    cols = ["key", "isin", "ric", "name", "country", "currency", "size"]
    snaps = {}
    for path in sorted([*CACHE.glob("20*.pdf"), *CACHE.glob("20*.csv")]):
        date, df = (parse_csv if path.suffix == ".csv" else parse_pdf)(path)
        if len(df) < 500:
            print(f"  {path.name}: {len(df)} miembros, NO SE USA")
            continue
        snaps[date] = df[cols].drop_duplicates("key")
    if not snaps:
        raise SystemExit("ERROR: no hay ninguna lista válida")
    long = pd.concat([d.assign(date=k) for k, d in sorted(snaps.items())], ignore_index=True)
    # Desde mayo de 2026 las listas no traen ISIN: se toma de las anteriores por la clave interna
    long["isin"] = long["isin"].where(long["isin"].fillna("").str.len() == 12)
    for fill in ("ffill", "bfill"):
        long["isin"] = getattr(long.groupby("key")["isin"], fill)()

    dates, changes, prev = sorted(snaps), [], None
    for d in dates:
        now = set(snaps[d]["key"])
        n_in, n_out = (len(now - prev), len(prev - now)) if prev is not None else (0, 0)
        if prev is not None:
            changes += [(d, "alta", k) for k in sorted(now - prev)] + [(d, "baja", k) for k in sorted(prev - now)]
        note = "" if len(now) == 600 else "  REVISAR"
        gap = (d - dates[dates.index(d) - 1]).days if prev is not None else 0
        print(f"  {d:%Y-%m-%d}  {len(now)} miembros  +{n_in} -{n_out}{note}" + (f"  (sin listas {gap} días)" if gap > 70 else ""))
        prev = now
    long["country"] = long["country"].where(long["country"].isin(COUNTRIES))
    last = long.sort_values("date").groupby("key").last()
    ch = pd.DataFrame(changes, columns=["date", "tipo", "key"]).join(last[["isin", "ric", "name", "country"]], on="key")
    OUT.mkdir(parents=True, exist_ok=True)
    long.to_csv(OUT / "miembros.csv", index=False)
    ch.to_csv(OUT / "cambios.csv", index=False)
    gone = last[last["date"] < dates[-1]]
    print(f"=== {len(dates)} listas, de {dates[0]:%Y-%m-%d} a {dates[-1]:%Y-%m-%d}")
    print(f"Empresas distintas: {len(last)}. Siguen: {len(last) - len(gone)}. Salieron: {len(gone)}. Sin ISIN: {int(last['isin'].isna().sum())}")
    print("Salidas por año:", gone["date"].dt.year.value_counts().sort_index().to_dict())
    print("Países:", last["country"].value_counts().to_dict())
    print(f"Tablas en {OUT}")


def words(name):
    """Palabras significativas de un nombre, para comprobar que es la misma empresa."""
    skip = {"GROUP", "GRP", "HLDG", "HOLDING", "HOLDINGS", "THE", "PLC", "AND", "SOCIETE", "BANK", "BCO", "BANCO", "SOFTWARE", "INTERNATIONAL"}
    return {w[:5] for w in re.findall(r"[A-Z0-9]{3,}", str(name).upper()) if w not in skip}


def candidates(row):
    """Símbolos de Yahoo posibles: (vía, símbolo, nombre). Busca por ISIN, por nombre y deduce uno del RIC."""
    from yahooquery import search

    base, _, market = row["ric"].rpartition(".")
    home, out = "." + SUFFIX.get(market, market), []
    for how, text in (("ISIN", row["isin"]), ("nombre", row["name"])):
        if not isinstance(text, str):
            continue
        for wait in (2, 15, 60):
            try:
                quotes = search(text, quotes_count=8, news_count=0).get("quotes", [])
                break
            except Exception:  # límite de peticiones u otro fallo de red
                time.sleep(wait)
        else:
            return None
        for q in quotes:
            sym, nm = q.get("symbol") or "", q.get("longname") or q.get("shortname") or ""
            # Solo la bolsa original: los ADR y las cotizaciones secundarias tienen otra divisa o poco volumen.
            # Si se llega por nombre, tiene que parecerse
            if q.get("quoteType") == "EQUITY" and sym.endswith(home) and (how == "ISIN" or words(nm) & words(row["name"])):
                out.append((how, sym, nm))
        if out:
            return out[:3]
    # Yahoo no busca las empresas que ya no cotizan, pero a veces conserva sus precios
    m = re.match(r"^([A-Z0-9]+?)(?:_?([a-z]))?$", base)
    if m:
        tick, cls = m.groups()
        guess = [f"{tick}-{cls.upper()}" if cls in ("a", "b", "c") else tick]
        if market in ("DE", "S", "PA", "MI") and len(tick) > 3:
            guess.append(tick[:-1])
        out += [("RIC", g + home, "") for g in guess]
    return out


def coverage(symbol, start, end):
    """Días con cierre entre dos fechas; -1 si falla la petición."""
    from yahooquery import Ticker

    try:
        h = Ticker(symbol).history(start=f"{start:%Y-%m-%d}", end=f"{end:%Y-%m-%d}", interval="1d")
    except Exception:
        return -1
    return int(h["close"].notna().sum()) if isinstance(h, pd.DataFrame) and "close" in h else 0


def yahoo(n):
    path = OUT / "miembros.csv"
    if not path.exists():
        raise SystemExit("ERROR: lanza antes «lists»")
    long = pd.read_csv(path, parse_dates=["date"], dtype={"key": str})
    g = long.sort_values("date").groupby("key")
    last = g.last().assign(entrada=g["date"].min()).reset_index()
    end = last["date"].max()
    gone, stay = last[last["date"] < end], last[last["date"] == end]
    # Lo ya probado no se repite
    cols = ["grupo", "key", "ultima_lista", "empresa", "ric", "isin", "via", "yahoo", "nombre_yahoo", "cobertura", "estado"]
    saved = OUT / "prueba_yahoo.csv"
    old = pd.read_csv(saved, dtype={"key": str}) if saved.exists() else pd.DataFrame(columns=cols)
    if "key" not in old:
        old = pd.DataFrame(columns=cols)
    retry = (old["estado"] == "ERROR") | (old["key"].isin(stay["key"]) & (old["estado"] == "SIN PRECIOS"))
    old = old[~retry & old["key"].isin(last["key"])]
    out = [tuple(x) for x in old[cols].itertuples(index=False)]
    done = set(old["key"])
    for label, group, size in (("baja", gone, n or len(gone)), ("actual", stay, 40 if n else len(stay))):
        sample = group.sample(min(size, len(group)), random_state=1).sort_values("date")
        todo = sample[~sample["key"].isin(done)]
        print(f"\n=== {label}: {len(sample)} de {len(group)} ({len(sample) - len(todo)} ya probadas)")
        for _, r in todo.iterrows():
            # Se piden precios del último año (o menos) en que fue miembro
            start = max(r["entrada"], r["date"] - pd.Timedelta(days=365)) - pd.Timedelta(days=30)
            want = max(1, len(pd.bdate_range(start, r["date"])))
            cands = candidates(r)
            scored = [(coverage(sym, start, r["date"]), how, sym, nm) for how, sym, nm in cands or []]
            days, how, sym, nm = max(scored, default=(0, "", "", ""), key=lambda x: x[0])
            if days == 0:
                how = sym = nm = ""
            pct = 100 * max(days, 0) / want
            state = "ERROR" if cands is None or days < 0 else "ok" if pct >= 90 else "parcial" if days else "SIN PRECIOS"
            out.append((label, r["key"], r["date"].date(), r["name"], r["ric"], r["isin"], how, sym, nm, round(pct), state))
            print(f"  {r['date']:%Y-%m}  {str(r['name'])[:26]:<27}{str(r['ric']):<12}{how:<8}{sym:<12}{nm[:26]:<27}{pct:4.0f} %  {state}", flush=True)
            time.sleep(0.5)
    res = pd.DataFrame(out, columns=cols)
    res.to_csv(saved, index=False)
    print("\n=== Resumen")
    print(res.fillna({"via": ""}).groupby(["grupo", "estado", "via"]).size().to_string())
    print("Las encontradas por nombre o por RIC hay que revisarlas a mano: puede ser otra empresa.")
    res = res[res["key"].isin(gone["key"])]
    if len(res) == len(gone):
        print("\n=== Miembros con precios en la última lista de cada año (los actuales se dan por buenos)")
        print("        seguros (por ISIN)   contando los dudosos (por nombre o RIC)")
        found = res[res["estado"].isin(["ok", "parcial"])]
        sure, maybe = set(stay["key"]) | set(found[found["via"] == "ISIN"]["key"]), set(stay["key"]) | set(found["key"])
        for year, d in long.groupby(long["date"].dt.year)["date"].max().items():
            keys = set(long[long["date"] == d]["key"])
            print(f"  {year}  {len(keys & sure):>4} de {len(keys)} ({100 * len(keys & sure) / len(keys):.0f} %)"
                  f"   {len(keys & maybe):>6} ({100 * len(keys & maybe) / len(keys):.0f} %)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", nargs="+", choices=["lists", "yahoo"])
    ap.add_argument("--n", type=int, default=50, help="bajas que se prueban en Yahoo; 0 = todas las empresas")
    a = ap.parse_args()
    if "lists" in a.what:
        lists()
    if "yahoo" in a.what:
        yahoo(a.n)


if __name__ == "__main__":
    sys.exit(main())
