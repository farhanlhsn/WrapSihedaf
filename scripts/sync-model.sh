#!/bin/sh
# Salin ulang paket produksi dari WrapSihedaf ke services/ai-service/sihedaf/.
#   ./scripts/sync-model.sh                 # clone terbaru dari GitHub
#   ./scripts/sync-model.sh ../WrapSihedaf  # dari clone lokal
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="$ROOT/services/ai-service/sihedaf"
SRC="${1:-}"
if [ -z "$SRC" ]; then
  SRC="$(mktemp -d)"
  trap 'rm -rf "$SRC"' EXIT
  git clone --depth 1 https://github.com/farhanlhsn/WrapSihedaf.git "$SRC"
fi
for f in hrv_core.py sihedaf_models.py predictor.py; do cp "$SRC/v2_revisi/$f" "$DEST/$f"; done
cp "$SRC"/v3.1_kalibrasi_produksi/model_export/sihedaf_v3_1.pt "$SRC"/v3.1_kalibrasi_produksi/model_export/sihedaf_v3_1.json "$DEST/model_export/"
cp "$SRC"/v2_revisi/model_export/sihedaf_v2.pt "$SRC"/v2_revisi/model_export/sihedaf_v2.json "$DEST/model_export/"
echo "Paket disalin dari commit $(git -C "$SRC" rev-parse HEAD). Perbarui SOURCE.md, lalu:"
echo "  docker compose build ai-service && docker compose up -d ai-service"
