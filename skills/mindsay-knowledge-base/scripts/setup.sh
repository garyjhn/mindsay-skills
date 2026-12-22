#!/usr/bin/env bash
# Installe la seule dépendance nécessaire pour écrire depuis du markdown (create, update --file).
# Lire, publier, ranger et supprimer fonctionnent sans elle.
set -euo pipefail
cd "$(dirname "$0")"
command -v python3 >/dev/null || { echo "Python 3 est requis : https://www.python.org/downloads/"; exit 1; }
[ -d .venv ] || python3 -m venv .venv
./.venv/bin/pip install --quiet --upgrade pip markdown-it-py
echo "Prêt. Vérifiez la configuration avec : python3 \"$(pwd)/mindsay.py\" doctor"
