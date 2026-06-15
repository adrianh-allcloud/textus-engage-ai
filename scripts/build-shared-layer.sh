#!/usr/bin/env bash
# Build the shared Lambda Layer zip (pynamodb + pyjwt[crypto] + src/lib) → terraform/shared_layer.tf.
# Re-run when src/lib/**, the pynamodb pin, or the pyjwt/cryptography pin changes.

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LIB_DIR="$REPO_ROOT/src/lib"
STAGING_DIR="$REPO_ROOT/terraform/.terraform/shared-layer-build"
OUTPUT_ZIP="$REPO_ROOT/terraform/.terraform/shared-schemas-layer.zip"

echo "==> Cleaning staging dir: $STAGING_DIR"
rm -rf "$STAGING_DIR"
mkdir -p "$STAGING_DIR/python"

# pyjwt[crypto] rides the shared layer (used by enrich_lead's PKI auth); see docs/implementation-notes.md.
echo "==> Installing pynamodb + pyjwt[crypto] (linux wheels, py3.12) into staging"
uv pip install pynamodb 'pyjwt[crypto]' \
  --target "$STAGING_DIR/python" \
  --python-platform x86_64-manylinux2014 \
  --python-version 3.12 \
  --no-cache

echo "==> Copying src/lib/ into staging/python/"
cp -r "$LIB_DIR" "$STAGING_DIR/python/lib"

echo "==> Creating zip: $OUTPUT_ZIP"
rm -f "$OUTPUT_ZIP"
cd "$STAGING_DIR" && zip -qr "$OUTPUT_ZIP" python

echo "==> Built layer:"
ls -lh "$OUTPUT_ZIP"
echo "==> Size: $(du -sh "$STAGING_DIR/python" | cut -f1) (extracted)"
echo "==> Done."
