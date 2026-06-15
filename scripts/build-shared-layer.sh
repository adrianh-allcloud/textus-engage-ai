#!/usr/bin/env bash
# ============================================================================
# Build the shared Lambda Layer zip for lib/schemas.
#
# What it does:
#   1. Cleans the staging directory.
#   2. uv pip installs pynamodb (and only its required runtime deps) using
#      Linux wheels (so the zip works on Lambda regardless of host platform).
#   3. Copies src/lib/ into the staging python/ directory.
#   4. Zips staging/ to terraform/.terraform/shared-schemas-layer.zip.
#
# Output (consumed by terraform/shared_layer.tf):
#   terraform/.terraform/shared-schemas-layer.zip
#
# Re-run whenever any of the following change:
#   - src/lib/**/*.py
#   - pynamodb pin (in root pyproject.toml)
#   - the PyJWT/cryptography pin (used by enrich_lead for ZoomInfo PKI auth)
# ============================================================================

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LIB_DIR="$REPO_ROOT/src/lib"
STAGING_DIR="$REPO_ROOT/terraform/.terraform/shared-layer-build"
OUTPUT_ZIP="$REPO_ROOT/terraform/.terraform/shared-schemas-layer.zip"

echo "==> Cleaning staging dir: $STAGING_DIR"
rm -rf "$STAGING_DIR"
mkdir -p "$STAGING_DIR/python"

# pynamodb: DynamoDB models used by every lambda (via src/lib/schemas).
# pyjwt[crypto]: RS256 signing for enrich_lead's ZoomInfo PKI auth. Carried in
#   the shared layer (rather than a dedicated one) to keep the layer wiring
#   uniform — every event lambda already attaches this layer.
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
