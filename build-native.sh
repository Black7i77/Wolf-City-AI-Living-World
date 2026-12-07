#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
if command -v g++ >/dev/null; then
  g++ -O3 -std=c++17 -fPIC -shared native/lighting.cpp -o native/libwolf_lighting.so.tmp
  mv native/libwolf_lighting.so.tmp native/libwolf_lighting.so
else echo 'C++ compiler not found; Python lighting fallback.'; fi
if command -v rustc >/dev/null; then
  rustc --edition=2021 --crate-type cdylib -C opt-level=3 native/graphics.rs -o native/libwolf_graphics.so.tmp
  mv native/libwolf_graphics.so.tmp native/libwolf_graphics.so
else echo 'Rust compiler not found; Pillow graphics fallback.'; fi
