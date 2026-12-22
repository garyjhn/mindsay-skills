#!/usr/bin/env bash
set -eu
SKILL="$(cd "$(dirname "$0")/../.." && pwd)"
cp "$SKILL/examples/page-avec-defauts.html" "$SKILL/examples/page-propre.html" .
