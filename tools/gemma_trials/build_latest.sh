#!/usr/bin/env bash
# Changes
# 2026-12-12 19:14 -0800 | codex | Pin the current release to its full revision and reproduce the CUDA server-only build on the pod.
set -euo pipefail
cd /opt/meravia-trials/builds
if ! test -d latest/.git; then
    git clone --quiet --depth 1 --branch b13171 https://github.com/ggml-org/llama.cpp latest
fi
test "$(git -C latest rev-parse HEAD)" = "88405c1afe4557e6e90e078650d94d61a3a568aa"
cmake -S latest -B latest/build -DCMAKE_BUILD_TYPE=Release -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=89 -DLLAMA_CURL=OFF -DLLAMA_BUILD_NUMBER=13171 -DLLAMA_BUILD_UI=OFF -DLLAMA_USE_PREBUILT_UI=OFF '-DCMAKE_INSTALL_RPATH=$ORIGIN' -DCMAKE_BUILD_WITH_INSTALL_RPATH=ON
cmake --build latest/build --target llama-server -j 6
latest/build/bin/llama-server --version
touch latest.OK
