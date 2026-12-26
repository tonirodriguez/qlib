#!/usr/bin/env bash
# Smoke test del modelo de costes v2 (B2) dentro del nested walk-forward.
# Lanza UNA combinacion pequena (1 trial, 1 epoca, 2 folds) solo para validar el
# circuito -- NO produce metricas de investigacion -- y comprueba el resultado.
#
# Uso:
#   conda activate crypto
#   cd <RAIZ_DEL_REPO>
#   bash work/crypto/run_v2_smoke.sh
#
# Opcional: para probar el paso 4 (fuentes orderbook en vez de proxy), exporta
# antes CRYPTO_QUOTES_DIR y CRYPTO_DEPTH_DIR con ficheros <ACTIVO>.csv.

set -euo pipefail

OUT="work/crypto/output/nested_v2_smoke"
mkdir -p "$OUT"

echo "==> Lanzando nested con CRYPTO_COST_MODEL=v2 (smoke)"
CRYPTO_COST_MODEL=v2 \
CRYPTO_INSTRUMENTS="BTC,ETH,SOL,ADA,XRP,DOGE,LINK,LTC" \
CRYPTO_SEED=43 \
CRYPTO_NESTED_OUTPUT_DIR="$OUT" \
CRYPTO_NESTED_FOLDS=2 \
CRYPTO_NESTED_TRIALS=1 \
CRYPTO_NESTED_FINAL_EPOCHS=1 \
CRYPTO_NESTED_PATIENCE=1 \
CRYPTO_ORDER_NOTIONAL=10000 \
CRYPTO_TAKER_FRACTION=1.0 \
CRYPTO_IMPACT_COEFFICIENT=1.0 \
CRYPTO_MAX_PARTICIPATION=0.1 \
QLIB_KERNELS=1 \
python work/crypto/run_nested_walk_forward.py 2>&1 | tee "$OUT/run.log" >/dev/null || {
  echo "ERROR: el entrenamiento fallo. Revisa $OUT/run.log"; exit 1;
}

echo "==> Comprobando el resultado"
python - "$OUT/nested_results.json" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
ok = True
print("cost_model:", d.get("cost_model"))
if d.get("cost_model") != "v2":
    ok = False; print("  !! esperado 'v2'")
print("holdout evaluated:", d["final_holdout"]["evaluated"])
if d["final_holdout"]["evaluated"] is not False:
    ok = False; print("  !! el holdout NO debe evaluarse")
for i, fold in enumerate(d["folds"], 1):
    c = fold["cost_calibration"]
    print(f"fold {i}: model={c.get('model')} source={c.get('source')} rejected={c.get('rejected_assets')}")
    if c.get("model") != "v2_maker_taker_orderbook":
        ok = False; print("  !! modelo de coste inesperado")
print("\nRESULTADO:", "OK" if ok else "FALLO")
sys.exit(0 if ok else 2)
PY

echo "==> Smoke v2 completado. Salida en $OUT"
