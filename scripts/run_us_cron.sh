#!/usr/bin/env bash
# Uso: run_us_cron.sh daily|rebuild
set -u
MODE="${1:-}"
case "$MODE" in daily|rebuild) ;; *) echo "Uso: $0 daily|rebuild"; exit 2;; esac

export PATH="$HOME/anaconda3/envs/qlib/bin:$PATH"
export US_ALL_UNIVERSE_MODE="${US_ALL_UNIVERSE_MODE:-known}"
export NORMALIZE_MAX_WORKERS="${NORMALIZE_MAX_WORKERS:-1}"

cd /opt/src/qlib || exit 1
mkdir -p scripts/logs
exec >> "scripts/logs/cron_${MODE}_$(date +%Y%m%d_%H%M%S).log" 2>&1 < /dev/null
echo "INICIO $(date)"
if pgrep -f "update_us_all.py update_data_to_bin" >/dev/null; then
  echo "SALTADO: ya hay una actualización en marcha"; exit 99
fi
flock -n -E 99 /tmp/qlib_us_cron.lock \
  timeout -k 5m 20h "./scripts/update_us_qlib_${MODE}.sh"
rc=$?
[ $rc -eq 99 ] && echo "SALTADO: ya hay otro run"
[ $rc -eq 124 ] && echo "CORTADO: límite de 20 h"
echo "FIN rc=$rc $(date)"
exit $rc
