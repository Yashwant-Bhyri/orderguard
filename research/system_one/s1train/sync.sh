#!/usr/bin/env bash
# Copy the s1train code, staged inputs and eval sources to the GPU host (inputs/s1train). Run from research/system_one.
set -euo pipefail
H=wilson-gpu
W=/data_ft_7/wilson/wan2.1_robotics_research/workspaces/claude_unrelated_test_20261119/orderguard_s1
T=$W/inputs/s1train
ssh -o BatchMode=yes $H "mkdir -p $T/src/convfinqa $T/src/tat-qa $T/src/harness-is-the-model $W/outputs/s1train && ln -sfn $W/data/public/finqa $T/src/finqa"
scp -q s1train/*.py $(find s1train/stage -maxdepth 1 -type f) $H:$T/
scp -q data/external/convfinqa/dev.json $H:$T/src/convfinqa/
scp -q data/external/tat-qa/tatqa_dataset_dev.json $H:$T/src/tat-qa/
scp -q data/external/harness-is-the-model/{cases.jsonl,deepseek-v4-flash__H0.jsonl,politika.md} $H:$T/src/harness-is-the-model/
echo synced
