#!/usr/bin/env bash
set -euo pipefail
: "${CHECK_INTERVAL_SECONDS:=7200}"  # por defecto, 2 horas
echo "Iniciando loop: ejecutando run.py cada $CHECK_INTERVAL_SECONDS segundo(s)..."
while true; do
  python run.py || true
  sleep "$CHECK_INTERVAL_SECONDS"
done
