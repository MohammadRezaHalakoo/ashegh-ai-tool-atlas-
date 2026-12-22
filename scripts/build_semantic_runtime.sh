#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
npm ci --prefix semantic --ignore-scripts --no-audit --no-fund
NPM=semantic/node_modules
DIST="$NPM/@huggingface/transformers/dist"
mkdir -p semantic/runtime
"$NPM/.bin/esbuild" "$DIST/transformers.web.js" --bundle --platform=browser --format=esm --legal-comments=eof --outfile=semantic/runtime/transformers.web.js
for d in "$DIST" "$NPM/onnxruntime-web/dist";do
 if [ -d "$d" ];then
  find "$d" -maxdepth 1 -type f \( -name 'ort-wasm*.wasm' -o -name 'ort-wasm*.mjs' \) -exec cp '{}' semantic/runtime/ \;
 fi
done
# Preserve package license notices; no ONNX model weights inside Pages.
for pkg in '@huggingface/transformers' 'onnxruntime-web' 'onnxruntime-common'; do
 [ -d "$NPM/$pkg" ] || continue
 for licence in LICENSE LICENSE.txt LICENSE.md NOTICE NOTICE.txt NOTICE.md;do
  if [ -f "$NPM/$pkg/$licence" ];then cp "$NPM/$pkg/$licence" "semantic/runtime/$(echo "$pkg" | tr '/@' '_')-$licence";fi
 done
done
test -s semantic/runtime/transformers.web.js
find semantic/runtime -maxdepth 1 -type f -name '*.wasm' | grep -q .
