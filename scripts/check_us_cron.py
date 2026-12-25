#!/usr/bin/env python3
"""Vigila las actualizaciones programadas de us_data.

Uso:
  python scripts/check_us_cron.py          # informe: no cambia nada
  python scripts/check_us_cron.py --fix    # además, lanza la actualización que falte y avisa (para cron)
  python scripts/check_us_cron.py --test   # manda un aviso de prueba

Avisos, opcionales, con estas variables en el .env de la raíz del repo:
  NOTIFY_BOT_TOKEN y NOTIFY_CHAT_ID   bot de Telegram
  HEALTHCHECK_URL                     dirección a la que llama si todo va bien (por ejemplo, de
                                      healthchecks.io). Si deja de llamar, ese servicio te avisa:
                                      es la única forma de enterarte si el equipo está apagado.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
LOGS = REPO / "scripts/logs"
DATA = Path(os.environ.get("DATA_DIR", "~/.qlib/qlib_data/us_data")).expanduser()
WORK = Path(os.environ.get("QLIB_US_WORK_DIR", "/opt/qlib_work"))
RUNNER = "run_us_cron.sh"


def env(name):
    """Variable de entorno o, si no está, del .env del repo."""
    if os.environ.get(name):
        return os.environ[name].strip()
    path = REPO / ".env"
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            key, _, value = line.strip().removeprefix("export ").partition("=")
            if key.strip() == name:
                return value.strip().strip("\"'")
    return ""


def notify(text):
    token, chat = env("NOTIFY_BOT_TOKEN"), env("NOTIFY_CHAT_ID")
    if not (token and chat):
        print("(sin aviso: faltan NOTIFY_BOT_TOKEN y NOTIFY_CHAT_ID en .env)")
        return False
    data = json.dumps({"chat_id": chat, "text": f"[{os.uname().nodename}] {text}"}).encode()
    req = urllib.request.Request(f"https://api.telegram.org/bot{token}/sendMessage", data, {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r).get("ok", False)
    except Exception as e:  # nunca se muestra la dirección: lleva el token
        print(f"(no se ha podido enviar el aviso: {type(e).__name__})")
        return False


def run(*cmd):
    try:
        return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True).stdout.strip()
    except FileNotFoundError:
        return ""


def last_session(now=None):
    """Última sesión de la Bolsa de Nueva York ya cerrada, sin contar festivos."""
    import pandas as pd
    from pandas.tseries.holiday import (
        AbstractHolidayCalendar, GoodFriday, Holiday, USLaborDay, USMartinLutherKingJr, USMemorialDay,
        USPresidentsDay, USThanksgivingDay, nearest_workday, sunday_to_monday,
    )

    class NYSE(AbstractHolidayCalendar):
        rules = [
            Holiday("Año Nuevo", month=1, day=1, observance=sunday_to_monday), USMartinLutherKingJr, USPresidentsDay,
            GoodFriday, USMemorialDay, Holiday("Juneteenth", month=6, day=19, observance=nearest_workday),
            Holiday("4 de julio", month=7, day=4, observance=nearest_workday), USLaborDay, USThanksgivingDay,
            Holiday("Navidad", month=12, day=25, observance=nearest_workday),
        ]

    now = pd.Timestamp.now(tz="America/New_York") if now is None else pd.Timestamp(now, tz="America/New_York")
    day = now.normalize().tz_localize(None)
    if now.hour * 60 + now.minute < 16 * 60 + 15:
        day -= pd.Timedelta(days=1)
    closed = set(NYSE().holidays(day - pd.Timedelta(days=15), day))
    while day.weekday() > 4 or day in closed:
        day -= pd.Timedelta(days=1)
    return day.date()


def last_run(mode):
    """(fecha, resultado) de la última ejecución que no se saltó, y fecha de la última correcta."""
    last = good = None
    for path in sorted(LOGS.glob(f"cron_{mode}_*.log")):
        with open(path, "rb") as f:
            f.seek(max(0, path.stat().st_size - 3000))
            tail = f.read().decode("utf-8", "replace")
        rc = re.findall(r"FIN rc=(\d+)", tail)
        # El lanzador antiguo salía sin escribir FIN cuando se saltaba la ejecución
        if (rc and rc[-1] == "99") or (not rc and "SALTADO" in tail):
            continue
        when = datetime.strptime("_".join(path.stem.split("_")[-2:]), "%Y%m%d_%H%M%S")
        last = (when, f"rc={rc[-1]}" if rc else "sin terminar", path.name)
        if rc and rc[-1] == "0":
            good = when
    return last, good


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fix", action="store_true", help="lanza lo que falte y avisa de los problemas")
    ap.add_argument("--test", action="store_true", help="manda un aviso de prueba")
    ap.add_argument("--message", help="manda este aviso y termina")
    a = ap.parse_args()
    if a.test or a.message:
        ok = notify(a.message or "Aviso de prueba: las notificaciones funcionan.")
        print("Aviso enviado" if ok else "Aviso NO enviado")
        return 0 if ok else 1

    bad = []

    def check(good, text):
        print(f"  {'OK   ' if good else 'FALLO'}  {text}")
        if not good:
            bad.append(text)

    print(f"== {datetime.now():%Y-%m-%d %H:%M} Programación")
    service = "cron" if run("systemctl", "is-enabled", "cron") else "crond"
    state = run("systemctl", "is-active", service), run("systemctl", "is-enabled", service)
    check(state == ("active", "enabled"), f"servicio cron en marcha y activado al arrancar ({state[0] or '?'}, {state[1] or '?'})")
    lines = [x for x in run("crontab", "-l").splitlines() if x.strip() and not x.lstrip().startswith("#")]
    for mode in ("daily", "rebuild"):
        found = [x for x in lines if re.search(rf"{RUNNER}\s+{mode}\b", x)]
        check(len(found) == 1, f"tarea {mode} en el crontab: {found[0] if len(found) == 1 else f'{len(found)} líneas'}")
    check(any(Path(__file__).name in x and "--fix" in x for x in lines), "este vigilante, en el crontab")
    check(os.access(REPO / "scripts" / RUNNER, os.X_OK), f"{RUNNER} es ejecutable")
    python = Path(os.environ.get("QLIB_ENV_DIR", "~/anaconda3/envs/qlib")).expanduser() / "bin/python"
    check(os.access(python, os.X_OK), f"entorno de Python: {python}")
    zone = run("timedatectl", "show", "-p", "Timezone", "--value")
    check(zone == "Europe/Madrid", f"zona horaria: {zone or '?'}")

    print("== Ejecuciones")
    running = bool(run("pgrep", "-f", "update_us_all.py update_data_to_bin"))
    print(f"  ahora mismo: {'hay una actualización en marcha' if running else 'ninguna en marcha'}")
    runs = {mode: last_run(mode) for mode in ("daily", "rebuild")}
    for mode, (last, good) in runs.items():
        if last is None:
            print(f"  última {mode}: sin registros")
        else:
            print(f"  última {mode}: {last[0]:%Y-%m-%d %H:%M}, {last[1]}  ({last[2]})" + (f"; última correcta {good:%Y-%m-%d}" if good else ""))

    print("== Datos")
    calendar = DATA / "calendars/day.txt"
    have = calendar.read_text().split()[-1] if calendar.exists() else "ninguna"
    want = str(last_session())
    stale = have < want if calendar.exists() else True
    check(not stale or running, f"última sesión guardada {have}; debería ser {want}")
    for name, least in (("all", 10000), ("sp500", 1000)):
        path = DATA / f"instruments/{name}.txt"
        n = len(path.read_text().splitlines()) if path.exists() else 0
        check(n >= least, f"{name}.txt: {n} líneas (mínimo {least})")
    for path, least in ((DATA, 5), (WORK, 12)):
        if path.exists():
            free = shutil.disk_usage(path).free / 1e9
            check(free >= least, f"espacio libre en {path}: {free:.0f} GB (mínimo {least})")

    good = runs["rebuild"][1]
    late = runs["rebuild"][0] is not None and (good is None or datetime.now() - good > timedelta(days=8))
    if late:
        check(running, "la actualización completa lleva más de 8 días sin terminar bien")

    print(f"\nRESULTADO: {'todo bien' if not bad else f'problemas: {len(bad)}'}")
    if not a.fix:
        return 1 if bad else 0

    # Recuperar lo perdido, una sola vez por sesión. La completa, solo de sábado a lunes
    action = ""
    if not running:
        mode = "rebuild" if late and datetime.now().weekday() in (5, 6, 0) else "daily" if stale else None
        mark = LOGS / f"recuperada_{mode}_{want}"
        if mode and not mark.exists():
            LOGS.mkdir(parents=True, exist_ok=True)
            mark.touch()
            subprocess.Popen([str(REPO / "scripts" / RUNNER), mode], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL, start_new_session=True)
            action = f"\nHe lanzado la actualización {mode} para recuperarla."
            print(action.strip())
    if bad:
        notify("Problemas con us_data:\n- " + "\n- ".join(bad) + action)
    elif env("HEALTHCHECK_URL"):
        try:
            urllib.request.urlopen(env("HEALTHCHECK_URL"), timeout=30).close()
        except Exception as e:
            print(f"(no responde HEALTHCHECK_URL: {type(e).__name__})")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
