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

mkdir -p data/downloads/models

download_hf_file() {
  local repo="$1"
  local dest_dir="$2"
  local name="$3"
  local url="https://huggingface.co/${repo}/resolve/main/${name}"
  if [ ! -s "${dest_dir}/${name}" ]; then
    curl -L --fail --retry 5 --continue-at - \
      -o "${dest_dir}/${name}" "$url"
  fi
}

mkdir -p data/downloads/models/Qwen2.5-1.5B-Instruct
download_hf_file Qwen/Qwen2.5-1.5B-Instruct data/downloads/models/Qwen2.5-1.5B-Instruct config.json
download_hf_file Qwen/Qwen2.5-1.5B-Instruct data/downloads/models/Qwen2.5-1.5B-Instruct generation_config.json
download_hf_file Qwen/Qwen2.5-1.5B-Instruct data/downloads/models/Qwen2.5-1.5B-Instruct merges.txt
download_hf_file Qwen/Qwen2.5-1.5B-Instruct data/downloads/models/Qwen2.5-1.5B-Instruct model.safetensors
download_hf_file Qwen/Qwen2.5-1.5B-Instruct data/downloads/models/Qwen2.5-1.5B-Instruct tokenizer.json
download_hf_file Qwen/Qwen2.5-1.5B-Instruct data/downloads/models/Qwen2.5-1.5B-Instruct tokenizer_config.json
download_hf_file Qwen/Qwen2.5-1.5B-Instruct data/downloads/models/Qwen2.5-1.5B-Instruct vocab.json

mkdir -p data/downloads/models/Qwen2.5-7B-Instruct
download_hf_file Qwen/Qwen2.5-7B-Instruct data/downloads/models/Qwen2.5-7B-Instruct config.json
download_hf_file Qwen/Qwen2.5-7B-Instruct data/downloads/models/Qwen2.5-7B-Instruct generation_config.json
download_hf_file Qwen/Qwen2.5-7B-Instruct data/downloads/models/Qwen2.5-7B-Instruct merges.txt
download_hf_file Qwen/Qwen2.5-7B-Instruct data/downloads/models/Qwen2.5-7B-Instruct model.safetensors.index.json
download_hf_file Qwen/Qwen2.5-7B-Instruct data/downloads/models/Qwen2.5-7B-Instruct tokenizer.json
download_hf_file Qwen/Qwen2.5-7B-Instruct data/downloads/models/Qwen2.5-7B-Instruct tokenizer_config.json
download_hf_file Qwen/Qwen2.5-7B-Instruct data/downloads/models/Qwen2.5-7B-Instruct vocab.json
download_hf_file Qwen/Qwen2.5-7B-Instruct data/downloads/models/Qwen2.5-7B-Instruct model-00001-of-00004.safetensors
download_hf_file Qwen/Qwen2.5-7B-Instruct data/downloads/models/Qwen2.5-7B-Instruct model-00002-of-00004.safetensors
download_hf_file Qwen/Qwen2.5-7B-Instruct data/downloads/models/Qwen2.5-7B-Instruct model-00003-of-00004.safetensors
download_hf_file Qwen/Qwen2.5-7B-Instruct data/downloads/models/Qwen2.5-7B-Instruct model-00004-of-00004.safetensors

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
