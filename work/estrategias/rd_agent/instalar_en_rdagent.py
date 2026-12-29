#!/usr/bin/env python3
"""Instala las plantillas US de RD-Agent dentro del paquete instalado (site-packages).

Copia:
    conf_baseline_us.yaml          -> rdagent/scenarios/qlib/experiment/factor_template/conf_baseline.yaml
    conf_combined_factors_us.yaml  -> rdagent/scenarios/qlib/experiment/factor_template/conf_combined_factors.yaml
    read_exp_res_us.py             -> rdagent/scenarios/qlib/experiment/factor_template/read_exp_res.py
    generate_data_us.py            -> rdagent/scenarios/qlib/experiment/factor_data_template/generate.py
y en rdagent/scenarios/qlib/experiment/prompts.yaml cambia la fila del dataset
("| CSI300  | LGBModel | Alpha158 Plus |" -> "| S&P 500 | LGBModel | Alpha158 Plus |").

Los originales se guardan como `*.orig` la primera vez (para poder volver con --restore).

Uso (con el Python del entorno donde esté instalado rdagent):
    python instalar_en_rdagent.py            # instala
    python instalar_en_rdagent.py --dry-run  # enseña lo que haría
    python instalar_en_rdagent.py --restore  # devuelve los originales
"""
from __future__ import annotations

import argparse
import importlib.util
import shutil
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent

FICHEROS = {
    "conf_baseline_us.yaml": "scenarios/qlib/experiment/factor_template/conf_baseline.yaml",
    "conf_combined_factors_us.yaml": "scenarios/qlib/experiment/factor_template/conf_combined_factors.yaml",
    "read_exp_res_us.py": "scenarios/qlib/experiment/factor_template/read_exp_res.py",
    "generate_data_us.py": "scenarios/qlib/experiment/factor_data_template/generate.py",
}
PROMPTS = "scenarios/qlib/experiment/prompts.yaml"
VIEJO = "| CSI300  | LGBModel | Alpha158 Plus |"
NUEVO = "| S&P 500 | LGBModel | Alpha158 Plus |"

# Parche de la validación de features: rdagent/utils/qlib.py usa qlib.init() (cn_data) y SH600000
UTILS = "utils/qlib.py"
PARES = (
    ("qlib.init()", 'qlib.init(provider_uri="~/.qlib/qlib_data/us_data", region="us")'),
    ('["SH600000"]', '["AAPL"]'),
)


def paquete_rdagent() -> Path:
    spec = importlib.util.find_spec("rdagent")
    if spec is None or not spec.submodule_search_locations:
        sys.exit("rdagent no está instalado en este Python. Activa el entorno del agente primero.")
    return Path(list(spec.submodule_search_locations)[0])


def main() -> None:
    ap = argparse.ArgumentParser(description="Instala las plantillas US de RD-Agent en site-packages")
    ap.add_argument("--dry-run", action="store_true", help="enseña lo que haría sin tocar nada")
    ap.add_argument("--restore", action="store_true", help="devuelve los ficheros originales (*.orig)")
    args = ap.parse_args()

    base = paquete_rdagent()
    print(f"paquete rdagent: {base}")

    if args.restore:
        for dst_rel in list(FICHEROS.values()) + [PROMPTS, UTILS]:
            dst = base / dst_rel
            orig = dst.with_suffix(dst.suffix + ".orig")
            if orig.exists():
                if not args.dry_run:
                    shutil.copy2(orig, dst)
                print(f"restaurado  {dst_rel}")
            else:
                print(f"sin .orig   {dst_rel}")
        return

    for src_name, dst_rel in FICHEROS.items():
        src, dst = SRC / src_name, base / dst_rel
        if not src.exists():
            sys.exit(f"falta {src}")
        orig = dst.with_suffix(dst.suffix + ".orig")
        if not orig.exists():
            if not args.dry_run:
                shutil.copy2(dst, orig)
            print(f"backup      {dst_rel} -> {orig.name}")
        if not args.dry_run:
            shutil.copy2(src, dst)
        print(f"copiado     {src_name} -> {dst_rel}")

    prompts = base / PROMPTS
    texto = prompts.read_text(encoding="utf-8")
    if NUEVO in texto:
        print("prompts     ya tiene 'S&P 500'; no se toca")
    elif VIEJO in texto:
        orig = prompts.with_suffix(prompts.suffix + ".orig")
        if not orig.exists() and not args.dry_run:
            shutil.copy2(prompts, orig)
        if not args.dry_run:
            prompts.write_text(texto.replace(VIEJO, NUEVO, 1), encoding="utf-8")
        print("prompts     CSI300 -> S&P 500")
    else:
        print("prompts     no se encontró la fila del dataset; revísalo a mano")

    utils = base / UTILS
    texto = utils.read_text(encoding="utf-8")
    cambios = [(v, n) for v, n in PARES if v in texto]
    if not cambios:
        print("utils/qlib  ya parcheado o sin los textos esperados; revísalo a mano")
    else:
        orig = utils.with_suffix(utils.suffix + ".orig")
        if not orig.exists() and not args.dry_run:
            shutil.copy2(utils, orig)
        if not args.dry_run:
            for v, n in cambios:
                texto = texto.replace(v, n, 1)
            utils.write_text(texto, encoding="utf-8")
        print("utils/qlib  validación de features -> us_data y AAPL")

    print("hecho" if not args.dry_run else "dry-run: no se ha tocado nada")


if __name__ == "__main__":
    main()
