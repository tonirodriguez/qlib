# Pone vendor/microsoft-qlib en la última versión de la rama main de microsoft/qlib.
# Equivalente PowerShell de scripts/actualizar_vendor_qlib.sh (para Windows).
#
# Uso (desde la raíz del repo qlib, E:\src\agent_qlib\qlib):
#   .\scripts\actualizar_vendor_qlib.ps1            # actualiza y muestra el estado
#   .\scripts\actualizar_vendor_qlib.ps1 -Commit    # además comitea el puntero
#
# Nota: el submódulo sigue la rama main (.gitmodules -> branch = main), así que
# `git submodule update --remote` lo mueve al último commit de upstream.

param([switch]$Commit)

$ErrorActionPreference = "Stop"
Push-Location (Join-Path $PSScriptRoot "..")
try {
    git submodule init vendor/microsoft-qlib | Out-Null
    git -C vendor/microsoft-qlib config core.fileMode false

    $dirty = git -C vendor/microsoft-qlib status --porcelain
    if ($dirty) {
        Write-Host "AVISO: vendor/microsoft-qlib tiene cambios locales; limpiando (es copia de upstream)"
        git -C vendor/microsoft-qlib checkout -- .
    }

    $antes = (git -C vendor/microsoft-qlib rev-parse --short HEAD).Trim()
    git submodule update --remote vendor/microsoft-qlib
    $despues = (git -C vendor/microsoft-qlib rev-parse --short HEAD).Trim()
    Write-Host "vendor/microsoft-qlib: $antes -> $despues"
    git -C vendor/microsoft-qlib log -1 --format="  %h %ci %s"

    if ($antes -eq $despues) {
        Write-Host "Ya estaba en la última."
        return
    }

    if ($Commit) {
        git add vendor/microsoft-qlib .gitmodules
        git commit -q -m "chore: vendor/microsoft-qlib a $despues (última main de microsoft/qlib)"
        Write-Host "Comiteado el puntero ($despues). Falta push."
    } else {
        Write-Host "Puntero nuevo sin comitear. Comitéalo con:"
        Write-Host "  git add vendor/microsoft-qlib .gitmodules"
        Write-Host "  git commit -m 'chore: vendor/microsoft-qlib a $despues'"
    }
}
finally {
    Pop-Location
}
