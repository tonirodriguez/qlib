#!/usr/bin/env bash
# Pone vendor/microsoft-qlib en la última versión de la rama main de microsoft/qlib.
#
# El submódulo sigue la rama `main` (.gitmodules -> branch = main), así que
# `git submodule update --remote` lo mueve al último commit de upstream.
# El commit que queda registrado en el repo padre NO cambia hasta que se comitea:
# este script avisa de ello y, con --commit, lo comitea él mismo.
#
# Uso:
#   scripts/actualizar_vendor_qlib.sh            # actualiza y enseña el estado
#   scripts/actualizar_vendor_qlib.sh --commit   # actualiza y comitea el puntero
set -euo pipefail

cd "$(dirname "$0")/.."
COMMIT=0
[ "${1:-}" = "--commit" ] && COMMIT=1

# 1) registrar el submódulo (si no lo estaba) y evitar el ruido de permisos (644->755)
git submodule init vendor/microsoft-qlib >/dev/null 2>&1 || true
git -C vendor/microsoft-qlib config core.fileMode false

# 2) si hay cambios locales en el vendor (no debería: es upstream puro), avisar
if [ -n "$(git -C vendor/microsoft-qlib status --porcelain)" ]; then
    echo "AVISO: vendor/microsoft-qlib tiene cambios locales; limpiando (es una copia de upstream)"
    git -C vendor/microsoft-qlib checkout -- .
fi

# 3) mover a la última main
ANTES=$(git -C vendor/microsoft-qlib rev-parse --short HEAD)
git submodule update --remote vendor/microsoft-qlib
DESPUES=$(git -C vendor/microsoft-qlib rev-parse --short HEAD)
echo "vendor/microsoft-qlib: $ANTES -> $DESPUES"
git -C vendor/microsoft-qlib log -1 --format='  %h %ci %s'

if [ "$ANTES" = "$DESPUES" ]; then
    echo "Ya estaba en la última."
    exit 0
fi

if [ "$COMMIT" = "1" ]; then
    git add vendor/microsoft-qlib .gitmodules
    git commit -q -m "chore: vendor/microsoft-qlib a $DESPUES (última main de microsoft/qlib)"
    echo "Comiteado el puntero ($DESPUES). Falta push."
else
    echo "El puntero nuevo está sin comitear. Comitéalo con:"
    echo "  git add vendor/microsoft-qlib .gitmodules && git commit -m 'chore: vendor/microsoft-qlib a $DESPUES'"
    echo "o vuelve a lanzar este script con --commit"
fi
