#!/usr/bin/env bash
set -euo pipefail

# Verifie que le console script 'taskmajor' est installé par pip install -e .
# N'affiche rien sur succès.

python -m pip install -e . --quiet

if command -v taskmajor >/dev/null 2>&1; then
  echo "taskmajor entrypoint available: $(which taskmajor)"
else
  echo "taskmajor not found in PATH" >&2
  exit 2
fi

# Quick smoke: ensure --help runs and exits
if taskmajor --help >/dev/null 2>&1; then
  echo "taskmajor --help OK"
else
  echo "taskmajor --help failed" >&2
  exit 3
fi

# End
