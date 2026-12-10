#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python menu.py --diagnostic
echo "Démarrage : .venv/bin/python menu.py"
