#!/usr/bin/env bash
# Uso: run_us_cron.sh daily|rebuild
# Lanza una actualización de us_data, guarda un log y avisa si no termina bien.
set -u
MODE="${1:-}"
case "$MODE" in daily|rebuild) ;; *) echo "Uso: $0 daily|rebuild"; exit 2;; esac

cd "$(dirname "$(readlink -f "$0")")/.." || exit 1
mkdir -p scripts/logs
LOG="scripts/logs/cron_${MODE}_$(date +%Y%m%d_%H%M%S).log"
exec >> "$LOG" 2>&1 < /dev/null
echo "INICIO $(date)"

fin() {
  echo "FIN rc=$1 $(date)"
  # 99 = saltado porque ya había otra en marcha: no es un fallo
  if [ "$1" -ne 0 ] && [ "$1" -ne 99 ]; then
    "${PY:-python3}" scripts/check_us_cron.py --message "La actualización $MODE de us_data ha fallado (rc=$1): $2. Log: $LOG" || true
  fi
  exit "$1"
}

ENV_DIR="${QLIB_ENV_DIR:-$HOME/anaconda3/envs/qlib}"
PY="$ENV_DIR/bin/python"
if [ ! -x "$PY" ]; then
  echo "No encuentro el entorno: $ENV_DIR"
  PY=python3
  fin 1 "no encuentro el entorno $ENV_DIR"
fi
export PATH="$ENV_DIR/bin:$PATH"
export PYTHON_BIN="$PY"
export US_ALL_UNIVERSE_MODE="${US_ALL_UNIVERSE_MODE:-known}"
export NORMALIZE_MAX_WORKERS="${NORMALIZE_MAX_WORKERS:-1}"

if pgrep -f "update_us_all.py update_data_to_bin" >/dev/null; then
  echo "SALTADO: ya hay una actualización en marcha"
  fin 99 ""
fi
flock -n -E 99 /tmp/qlib_us_cron.lock \
  timeout -k 5m 20h "./scripts/update_us_qlib_${MODE}.sh"
rc=$?
why="mira el final del log"
case $rc in
  99)  echo "SALTADO: ya hay otra actualización en marcha";;
  124) why="cortada tras 20 horas";;
  137) why="terminada a la fuerza, posible falta de memoria";;
esac
[ $rc -eq 0 ] || [ $rc -eq 99 ] || echo "FALLO: $why"
fin $rc "$why"
