"""Lanza el experimento formal (D1 de «Estado Crypto.md») de forma reanudable.

Ejecuta de una en una las 9 combinaciones universo-seed con el presupuesto `formal_budget` de
`experiment_protocol.json`. Si se corta, basta con repetir el mismo comando: las combinaciones
terminadas se conservan y solo se repite la que estaba a medias. Al acabar genera
`comparison.json` (con baselines y DSR) y `gate_evaluation.json`. Nunca evalúa el holdout.

La fecha final es fija y los datos salen de una copia propia. Sin eso, una actualización de los
datos a mitad del experimento movería los folds y el holdout entre combinaciones.

Uso (Ubuntu, entorno conda `crypto`, desde la raíz del repositorio):
    python work/crypto/run_formal_experiment.py --dry-run
    python work/crypto/run_formal_experiment.py
"""

from __future__ import annotations

import argparse
from datetime import datetime
import fcntl
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

from run_universe_comparison import NESTED_RUNNER, PROJECT_ROOT, UNIVERSES, comparison_plan

END_DATE = "2026-12-23"
OUTPUT = PROJECT_ROOT / "work/crypto/output/universe_comparison_formal"
SOURCE_DATA = Path("~/.qlib/qlib_data/crypto_data").expanduser()
DATA = SOURCE_DATA.with_name(f"crypto_data_formal_{END_DATE}")
HERE = Path(__file__).resolve().parent


def formal_settings() -> dict[str, str]:
    protocol = json.loads((HERE / "experiment_protocol.json").read_text(encoding="utf-8"))
    if {k: list(v) for k, v in UNIVERSES.items()} != protocol["universes"]:
        raise SystemExit("Los universos del código no coinciden con experiment_protocol.json")
    budget, data = protocol["formal_budget"], protocol["data"]
    return {
        "CRYPTO_COMPARISON_SEEDS": ",".join(map(str, budget["seeds"])),
        "CRYPTO_COMPARISON_OUTPUT_DIR": str(OUTPUT),
        "CRYPTO_NESTED_FOLDS": str(budget["nested_folds"]),
        "CRYPTO_NESTED_TRIALS": str(budget["trials_per_fold"]),
        "CRYPTO_TRIAL_EPOCHS": str(budget["trial_epochs"]),
        "CRYPTO_NESTED_FINAL_EPOCHS": str(budget["final_epochs"]),
        "CRYPTO_NESTED_PATIENCE": str(budget["patience"]),
        "CRYPTO_ORDER_NOTIONAL": str(data["order_notional"]),
        "CRYPTO_FINAL_HOLDOUT_FRACTION": str(data["final_holdout_fraction"]),
        "CRYPTO_COST_MODEL": "proxy",
        "CRYPTO_START_DATE": "2023-08-11",
        "CRYPTO_END_DATE": END_DATE,
        "CRYPTO_QLIB_OUTPUT_DIR": str(DATA),
        "QLIB_KERNELS": "1",
    }


def is_complete(run_dir: Path, config: dict[str, str]) -> bool:
    """Terminada con esta misma configuración. Si la configuración es otra, se detiene."""
    try:
        report = json.loads((run_dir / "nested_results.json").read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return False
    try:
        saved = json.loads((run_dir / "run_config.json").read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        saved = None
    if saved != config:
        raise SystemExit(f"{run_dir} tiene resultados de otra configuración; no los toco")
    holdout = report["final_holdout"]
    if holdout["evaluated"] is not False or not holdout["end"].startswith(END_DATE):
        raise SystemExit(f"Holdout inesperado en {run_dir}: {holdout}")
    folds = report["folds"]
    return len(folds) == int(config["CRYPTO_NESTED_FOLDS"]) and all(
        "baseline_comparison" in fold and "out_of_sample_returns" in fold for fold in folds
    )


def prepare_data() -> None:
    if DATA.exists():
        return
    last = (SOURCE_DATA / "calendars/day.txt").read_text().split()[-1]
    if last < END_DATE:
        raise SystemExit(f"Los datos llegan a {last} y hacen falta hasta {END_DATE}")
    partial = DATA.with_name(DATA.name + ".partial")
    shutil.copytree(SOURCE_DATA, partial, dirs_exist_ok=True)
    partial.rename(DATA)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dry-run", action="store_true", help="muestra el plan sin entrenar")
    args = parser.parse_args()

    settings = formal_settings()
    # Se descartan los CRYPTO_* de la terminal para que no alteren el presupuesto formal.
    base = {k: v for k, v in os.environ.items() if not k.startswith("CRYPTO_")}
    environment = {**base, **settings}
    seeds = tuple(int(s) for s in settings["CRYPTO_COMPARISON_SEEDS"].split(","))
    jobs = []
    for item in comparison_plan(seeds):
        config = {
            **{k: v for k, v in settings.items() if not k.startswith("CRYPTO_COMPARISON")},
            "CRYPTO_INSTRUMENTS": ",".join(item["instruments"]),
            "CRYPTO_SEED": str(item["seed"]),
        }
        name = f"{item['universe']}_seed_{item['seed']}"
        jobs.append((name, OUTPUT / name, config))
    done = {name for name, run_dir, config in jobs if is_complete(run_dir, config)}

    for key, value in settings.items():
        print(f"{key}={value}")
    print()
    for number, (name, _, config) in enumerate(jobs, 1):
        print(f"{number}/{len(jobs)} {name:26s} {'hecha' if name in done else 'pendiente':9s} "
              f"{config['CRYPTO_INSTRUMENTS']}")
    if args.dry_run:
        print("\nDry-run: no se ha entrenado ni escrito nada.")
        return

    OUTPUT.mkdir(parents=True, exist_ok=True)
    lock = (OUTPUT / ".lock").open("w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        raise SystemExit("El experimento formal ya está en marcha en otra terminal") from None
    prepare_data()

    for number, (name, run_dir, config) in enumerate(jobs, 1):
        if name in done:
            continue
        run_dir.mkdir(parents=True, exist_ok=True)
        (run_dir / "run_config.json").write_text(json.dumps(config, indent=2) + "\n")
        print(f"\n[{datetime.now():%d/%m %H:%M}] {number}/{len(jobs)} {name}: empieza", flush=True)
        start = time.monotonic()
        with (run_dir / "run.log").open("w", encoding="utf-8") as log:
            code = subprocess.run(
                [sys.executable, str(NESTED_RUNNER)],
                cwd=PROJECT_ROOT,
                env={**base, **config, "CRYPTO_NESTED_OUTPUT_DIR": str(run_dir)},
                stdout=log,
                stderr=subprocess.STDOUT,
                check=False,
            ).returncode
        if code != 0 or not is_complete(run_dir, config):
            raise SystemExit(f"{name} ha fallado (código {code}); mira {run_dir / 'run.log'}")
        print(f"[{datetime.now():%d/%m %H:%M}] {name}: terminada en "
              f"{(time.monotonic() - start) / 60:.0f} min", flush=True)

    for script, extra in (
        ("run_universe_comparison.py", {"CRYPTO_COMPARISON_REBUILD_ONLY": "true"}),
        ("evaluate_experiment_gates.py",
         {"CRYPTO_COMPARISON_RESULT": str(OUTPUT / "comparison.json")}),
    ):
        subprocess.run([sys.executable, str(HERE / script)], cwd=PROJECT_ROOT, check=True,
                       env={**environment, **extra}, stdout=subprocess.DEVNULL)
    print(f"\nTerminado. Resultados en {OUTPUT}: comparison.json y gate_evaluation.json")


if __name__ == "__main__":
    main()
