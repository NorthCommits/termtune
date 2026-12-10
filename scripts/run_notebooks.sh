#!/usr/bin/env bash
# Re-execute every notebook headlessly, in place. Heavy — cells pull models.
set -euo pipefail
cd "$(dirname "$0")/.."

shopt -s nullglob
notebooks=(notebooks/*.ipynb)
if [ ${#notebooks[@]} -eq 0 ]; then
  echo "[run] no notebooks under notebooks/"
  exit 0
fi

for nb in "${notebooks[@]}"; do
  echo "[run] executing $nb"
  uv run jupyter nbconvert \
    --to notebook \
    --execute \
    --inplace \
    --ExecutePreprocessor.timeout=1800 \
    "$nb"
done

echo "[run] all notebooks executed"
