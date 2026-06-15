#!/usr/bin/env bash
# Build the api-runtime Lambda Layer zip (uv `api-runtime` group, linux wheels) → terraform/api_layer.tf.
# Re-run when the `api-runtime` group in pyproject.toml changes.

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
STAGING_DIR="$REPO_ROOT/terraform/.terraform/api-layer-build"
OUTPUT_ZIP="$REPO_ROOT/terraform/.terraform/api-runtime-layer.zip"

echo "==> Cleaning staging dir: $STAGING_DIR"
rm -rf "$STAGING_DIR"
mkdir -p "$STAGING_DIR/python"

echo "==> Installing api-runtime group (linux wheels, py3.12) into staging"
cd "$REPO_ROOT"
uv pip install \
  --group api-runtime \
  --target "$STAGING_DIR/python" \
  --python-platform x86_64-manylinux2014 \
  --python-version 3.12 \
  --no-cache

echo "==> Creating zip: $OUTPUT_ZIP"
rm -f "$OUTPUT_ZIP"
cd "$STAGING_DIR" && zip -qr "$OUTPUT_ZIP" python

echo "==> Built layer:"
ls -lh "$OUTPUT_ZIP"
echo "==> Size: $(du -sh "$STAGING_DIR/python" | cut -f1) (extracted)"
echo "==> Done."
