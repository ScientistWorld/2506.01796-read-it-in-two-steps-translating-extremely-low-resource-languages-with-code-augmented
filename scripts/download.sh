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
# Estimated total download size: 3.5 GB
# Estimated disk usage after extraction: 3.6 GB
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
