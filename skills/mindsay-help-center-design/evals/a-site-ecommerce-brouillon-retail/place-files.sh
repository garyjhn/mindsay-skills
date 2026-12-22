#!/usr/bin/env bash
# Copie les fichiers d'entrée du cas dans le dossier de travail de l'exécution.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cp -R "$HERE/files/." "${1:-.}/"
