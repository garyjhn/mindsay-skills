#!/usr/bin/env bash
set -eu
SKILL="$(cd "$(dirname "$0")/../.." && pwd)"
cp "$SKILL/examples/maison-lumen/content.json" .
python3 - "$SKILL/examples/maison-lumen/probe.json" <<'PY'
import json, sys
p = json.load(open(sys.argv[1], encoding="utf-8"))
p["brand"]["primary"] = p["brand"]["accent"] = "#F2A07B"
json.dump(p, open("probe.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
PY
