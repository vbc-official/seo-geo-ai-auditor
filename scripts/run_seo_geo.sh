#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
TARGET="${1:-${REPO_ROOT}/templates/sample-page.html}"

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  echo "Usage: $0 [html-file-or-url]"
  echo "Runs Technical SEO + GEO audit, JSON-LD validation, and llms.txt generation."
  exit 0
fi

PYTHON_BIN="${PYTHON_BIN:-python3}"
if ! command -v "${PYTHON_BIN}" >/dev/null 2>&1; then
  PYTHON_BIN="python"
fi

echo "==> Running SEO + GEO Audit on: ${TARGET}"
"${PYTHON_BIN}" "${SCRIPT_DIR}/seo_geo_audit.py" "${TARGET}"

echo ""
echo "==> Validating JSON-LD Schema.org blocks"
node "${SCRIPT_DIR}/schema_validator.js" "${TARGET}"

if [[ -f "${TARGET}" ]]; then
  echo ""
  echo "==> Generating llms.txt and JSON-LD snippets from HTML"
  node "${SCRIPT_DIR}/llms_txt_generator.ts" --html "${TARGET}"
fi
