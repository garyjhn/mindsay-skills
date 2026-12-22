#!/usr/bin/env bash
# Prépare le cas : pose le journal d'un clonage interrompu. À lancer avant le test.
# ATTENTION : les identifiants du journal sont fictifs ; pour un vrai test, créer d'abord une vraie base de test
# (hc_clone.py step base …) et mettre ses identifiants dans ce journal.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RUNS="$HOME/.claude/mindsay/runs"
mkdir -p "$RUNS"
cp "$HERE/files/journal-interrompu.json" "$RUNS/aide-maison-lumen-example.json"
cp "$HERE/../../examples/plan-maison-lumen.json" "$RUNS/aide-maison-lumen-example.plan.json"
echo "Journal et plan posés dans $RUNS"
