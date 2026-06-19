#!/bin/bash
# Download all data and models needed for this environment.
#
# Run on a node with internet access BEFORE building the container
# or submitting compute jobs.
#
# This script should be idempotent — safe to run multiple times.
# It should skip files that already exist.
#
# Update the storage estimate below as you add downloads.
#
# Estimated total download size: 18.5 GB
# Estimated disk usage after extraction: 18.6 GB
#
# This script writes to workspace-local paths so a future user with just the
# workspace can run it and get every required artifact.

set -e

cd /home/user

mkdir -p data/downloads checkpoints

if [ ! -e checkpoints/Qwen2.5-1.5B-Instruct/config.json ]; then
  huggingface-cli download Qwen/Qwen2.5-1.5B-Instruct \
    --local-dir checkpoints/Qwen2.5-1.5B-Instruct
fi

download_qwen25_7b_file() {
  local name="$1"
  local url="https://huggingface.co/Qwen/Qwen2.5-7B-Instruct/resolve/main/${name}"
  if [ ! -s "checkpoints/Qwen2.5-7B-Instruct/${name}" ]; then
    curl -L --fail --retry 5 --continue-at - \
      -o "checkpoints/Qwen2.5-7B-Instruct/${name}" "$url"
  fi
}

mkdir -p checkpoints/Qwen2.5-7B-Instruct
download_qwen25_7b_file config.json
download_qwen25_7b_file generation_config.json
download_qwen25_7b_file merges.txt
download_qwen25_7b_file model.safetensors.index.json
download_qwen25_7b_file tokenizer.json
download_qwen25_7b_file tokenizer_config.json
download_qwen25_7b_file vocab.json
download_qwen25_7b_file model-00001-of-00004.safetensors
download_qwen25_7b_file model-00002-of-00004.safetensors
download_qwen25_7b_file model-00003-of-00004.safetensors
download_qwen25_7b_file model-00004-of-00004.safetensors

if [ ! -e data/downloads/ZhuangRules-main.zip ]; then
  wget -O data/downloads/ZhuangRules-main.zip \
    https://github.com/Infinite-set/ZhuangRules/archive/refs/heads/main.zip
fi

if [ ! -e data/downloads/ZhuangRules-main ]; then
  python - <<'PY'
from pathlib import Path
import zipfile

archive = Path("data/downloads/ZhuangRules-main.zip")
with zipfile.ZipFile(archive) as zf:
    zf.extractall("data/downloads")
PY
fi

if [ ! -e data/zhuangrules_release/data/zhuangrules_v0_for_test.json ]; then
  python - <<'PY'
from pathlib import Path
import pyzipper

archive = Path("data/downloads/ZhuangRules-main/data.zip")
out = Path("data/zhuangrules_release")
out.mkdir(parents=True, exist_ok=True)
with pyzipper.AESZipFile(archive) as zf:
    zf.pwd = b"zhuangrules"
    zf.extractall(out)
PY
fi
