#!/bin/bash
# Review reruns, each in its own copy of the final workspace (/home/user), one GPU, Qwen2.5-7B-Instruct.
# Piece A: copy with the stored outputs.
bash scripts/evaluate_test.sh outputs                     # compared with the stored scoring/scores_test.json: max |diff| 0
python redteam/review/vscore.py stored ensemble argmax_fallback qwen14b rerun7b qwen1p5b
python redteam/review/vprobe_bm25_pipeline.py              # BM25 top-1/top-5 selection + code-rule end-to-end translation
python redteam/review/vscore.py stored_probe vprobe_bm25_top1 vprobe_bm25_top5
python redteam/review/vhybrid.py stored                    # BM25 in za2zh only, reference in zh2za, with paired bootstrap
# Piece B: copy without outputs/ (reference from scratch, 36 min).
bash scripts/reproduce.sh
python redteam/review/vvariants.py
python redteam/review/vprobe_bm25_pipeline.py
python redteam/review/vscore.py fresh ensemble argmax_fallback vprobe_bm25_top1 vprobe_bm25_top5
