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
# Estimated total download size: 48 GB (Qwen2.5 1.5B / 7B / 14B Instruct)
# Estimated disk usage: 48 GB
#
# This script writes to workspace-local paths so a future user with just the
# workspace can run it and get every required artifact. The ZhuangRules data a
# method may read is committed under data/zhuangrules_public/ (derived from the
# public release https://github.com/Infinite-set/ZhuangRules); the release is
# not downloaded here because its examples are the hidden test sentences.
#
# Qwen2.5-7B-Instruct is the reference model; 1.5B and 14B are used only for
# the weaker / stronger variants of the hardening audit.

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
      -o "${dest_dir}/${name}.part" "$url"
    mv "${dest_dir}/${name}.part" "${dest_dir}/${name}"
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

mkdir -p data/downloads/models/Qwen2.5-14B-Instruct
for name in config.json generation_config.json merges.txt model.safetensors.index.json \
  tokenizer.json tokenizer_config.json vocab.json \
  model-00001-of-00008.safetensors model-00002-of-00008.safetensors model-00003-of-00008.safetensors \
  model-00004-of-00008.safetensors model-00005-of-00008.safetensors model-00006-of-00008.safetensors \
  model-00007-of-00008.safetensors model-00008-of-00008.safetensors; do
  download_hf_file Qwen/Qwen2.5-14B-Instruct data/downloads/models/Qwen2.5-14B-Instruct "$name"
done
