#!/usr/bin/env bash
set -eu
SKILL="$(cd "$(dirname "$0")/../.." && pwd)"
cp -R "$SKILL/examples/maison-lumen/probe.json" "$SKILL/examples/maison-lumen/content.json" .
