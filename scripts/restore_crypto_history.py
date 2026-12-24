#!/usr/bin/env python3
"""Recupera de git el histórico de criptomonedas y reconstruye sus CSV.

El dataset data/qlib (nueve monedas, de CryptoCompare, hasta el 2026-10-25) se borró en
el commit b8f49295, pero sigue en el historial. Este script lo lee de ahí y escribe los CSV
que usa build_extra_universes.py. No modifica git ni toca los CSV que ya tengan histórico.

Uso:
  python scripts/restore_crypto_history.py
  python scripts/build_extra_universes.py crypto   # añade los días nuevos y crea crypto_data
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
SOURCE = "6ddc4599:data/qlib"
OUT = REPO / "scripts/crypto/csv_data/crypto_cryptocompare/ohlcv"
COINS = ("btc", "eth", "sol", "xlm", "ada", "xrp", "doge", "link", "ltc")
FIELDS = ("open", "high", "low", "close", "volume", "adjclose", "change", "dividends", "factor", "splits")


def show(path):
    return subprocess.run(["git", "show", f"{SOURCE}/{path}"], cwd=REPO, check=True, stdout=subprocess.PIPE).stdout


def main():
    calendar = pd.to_datetime(show("calendars/day.txt").decode().split(), utc=True)
    OUT.mkdir(parents=True, exist_ok=True)
    for coin in COINS:
        path = OUT / f"{coin}.csv"
        if path.exists() and len(pd.read_csv(path)) >= 1000:
            print(f"{coin:<6}ya tiene histórico, no se toca")
            continue
        data = {}
        for field in FIELDS:
            raw = np.frombuffer(show(f"features/{coin}/{field}.day.bin"), dtype="<f4")
            start, data[field] = int(raw[0]), raw[1:]  # el primer valor es la posición en el calendario
        n = len(data["close"])
        df = pd.DataFrame(data)
        df.insert(0, "date", calendar[start:start + n])
        tmp = path.with_suffix(".csv.tmp")
        df.to_csv(tmp, index=False)
        tmp.replace(path)
        print(f"{coin:<6}{df['date'].iloc[0]:%Y-%m-%d} a {df['date'].iloc[-1]:%Y-%m-%d}  {n:>5} días")


if __name__ == "__main__":
    sys.exit(main())
