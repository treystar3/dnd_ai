#!/usr/bin/env bash
# (c210) The relief bench on a rented card: build a current llama.cpp, fetch each candidate model, serve it, ask the bench, stop it.
# Run from the unpacked bench folder: (setsid nohup bash relief_bench_pod.sh > run.log 2>&1 < /dev/null &)
# (f871) A row whose url field is game:<role> takes that model's source from server.yaml (a copy of data/runtime/server.yaml) beside models.txt.
set -u
HERE=$(pwd)
MODELS=$HERE/models
mkdir -p "$MODELS" results
log() { echo "[$(date +%H:%M:%S)] $*"; }

log "card: $(nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader)"
command -v cmake >/dev/null || { apt-get update -qq && apt-get install -y -qq cmake >/dev/null; }
if [ ! -x llama.cpp/build/bin/llama-server ]; then
  git clone -q --depth 1 https://github.com/ggml-org/llama.cpp
  (cd llama.cpp && cmake -B build -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=120 -DLLAMA_CURL=OFF -DCMAKE_BUILD_TYPE=Release > ../cmake.log 2>&1 \
     && cmake --build build -j"$(nproc)" --target llama-server >> ../cmake.log 2>&1) || { log "BUILD FAILED"; tail -30 cmake.log; exit 1; }
fi
log "llama.cpp $(cd llama.cpp && git rev-parse --short HEAD)"
(cd llama.cpp && git rev-parse HEAD) > results/llama_cpp_commit.txt

# label | file | url | sha256 (empty: none published to check against)
while IFS='|' read -r label file url sha; do
  [ -z "$label" ] && continue
  if [ ! -s "$MODELS/$file" ]; then
    log "fetch $label"
    if [ "${url#game:}" != "$url" ]; then
      url=$(python3 - "${url#game:}" <<'PY'
import sys
role, inside, found = sys.argv[1], False, False
for line in open("server.yaml", encoding="utf-8"):
    if not line.strip() or line.lstrip().startswith("#"):
        continue
    if not line.startswith(" "):
        inside, found = line.strip() == "models:", False
    elif inside and line.startswith("  ") and not line.startswith("   "):
        found = line.strip() == role + ":"
    elif inside and found and line.startswith("    source:"):
        print(line.split(":", 1)[1].strip())
        break
PY
      )
      [ -n "$url" ] || { log "FETCH FAILED $label"; continue; }
    fi
    curl -sSL --retry 3 -o "$MODELS/$file" "$url" || { log "FETCH FAILED $label"; continue; }
  fi
  got=$(sha256sum "$MODELS/$file" | cut -d' ' -f1)
  echo "$label $file $got" >> results/model_files.txt
  if [ -n "$sha" ] && [ "$sha" != "$got" ]; then log "SHA MISMATCH $label"; continue; fi
  log "serve $label"
  ./llama.cpp/build/bin/llama-server -m "$MODELS/$file" -ngl 999 -c 16384 -np 8 --reasoning off --port 8080 --jinja > "results/server_$label.log" 2>&1 &
  pid=$!
  for i in $(seq 1 180); do curl -s localhost:8080/health | grep -q '"ok"' && break; sleep 2; done
  if ! curl -s localhost:8080/health | grep -q '"ok"'; then log "SERVER FAILED $label"; kill $pid; tail -20 "results/server_$label.log"; continue; fi
  python3 relief_bench.py --lines lines.json --model "$label" --out "results/$label" || log "BENCH FAILED $label"
  nvidia-smi --query-gpu=memory.used --format=csv,noheader > "results/$label/vram.txt"
  kill $pid; wait $pid 2>/dev/null
  log "done $label"
done < models.txt
tar czf results.tar.gz results
log "ALL DONE $(sha256sum results.tar.gz)"
