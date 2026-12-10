#!/usr/bin/env bash
# Zależności testowe — jedno wywołanie, jedna komenda (wzorzec repo).
#
# package.json jest świadomie poza repo (patrz .gitignore: "test tooling is
# installed locally, never committed"), więc piny żyją tutaj i w krokach npm
# w .github/workflows/tests.yml. Trzymaj je zgodne przy zmianie wersji.
#
#   ./tests/setup-deps.sh        # instaluje jsdom + axe-core (do node_modules/)
#   node tests/run-all.mjs       # potem: wszystkie 18 suite'ów
set -euo pipefail
cd "$(dirname "$0")/.."

JSDOM="jsdom@26.1.0"
AXE="axe-core@4.14.1"
PUPPETEER="puppeteer-core@24"
CHROMIUM="@sparticuz/chromium@141"
PIXELMATCH="pixelmatch@7"
PNGJS="pngjs@7"

npm install --no-save --no-audit --no-fund \
  "$JSDOM" "$AXE" \
  "$PUPPETEER" "$CHROMIUM" "$PIXELMATCH" "$PNGJS"
echo "OK: $JSDOM + $AXE + $PUPPETEER + $CHROMIUM + $PIXELMATCH + $PNGJS — uruchom: node tests/run-all.mjs"
