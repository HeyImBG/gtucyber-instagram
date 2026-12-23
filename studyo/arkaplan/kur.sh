#!/usr/bin/env bash
# Arka plan silme için model ve çalıştırıcıyı indirir (sabit sürüm + sağlama). Depoya eklenmezler.
set -euo pipefail
cd "$(dirname "$0")"
HF=https://huggingface.co/Xenova/modnet/resolve/fa2fa546052fba4c08921230a26cc69a333fca12/onnx/model_fp16.onnx
ORT=https://registry.npmjs.org/onnxruntime-web/-/onnxruntime-web-1.31.1.tgz
SAGLAMA='25f165da9bfd30830a575f1f0490f1acd995975cb349bc02f3d79332e1fe5cf6  modnet.onnx
c21d9c326d453a4a61398270c804d5979e118540597cb0c07f7b3d64e6098234  ort.wasm.min.mjs
30ed0b5cd1182ede931fea448afb567d4dc705ec957af09f108a2be5f770dac3  ort-wasm-simd-threaded.mjs
4b884c203b0fa48d057be3332c65513ff85aa3c5bddd6946acc0fab7ecda001d  ort-wasm-simd-threaded.wasm'
if sha256sum -c --status <<<"$SAGLAMA" 2>/dev/null; then echo "Dosyalar hazır."; exit 0; fi
curl -fsSL --retry 3 -o modnet.onnx "$HF"
curl -fsSL --retry 3 "$ORT" | tar xz --strip-components=2 package/dist/ort.wasm.min.mjs package/dist/ort-wasm-simd-threaded.mjs package/dist/ort-wasm-simd-threaded.wasm
sha256sum -c <<<"$SAGLAMA"
