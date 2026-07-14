#!/usr/bin/env bash
# 为 D2 reset 安全演练生成可再生的测试产物；不要用于真实数据。
set -euo pipefail

echo "🎬 准备 D2 灾难现场..."
mkdir -p data/raw/precious_dataset/{images,labels}
for i in $(seq 1 200); do
  echo "fake image $i" > "data/raw/precious_dataset/images/img_${i}.jpg"
  echo "0 0.5 0.5 0.3 0.4" > "data/raw/precious_dataset/labels/img_${i}.txt"
done

mkdir -p data/processed/demo/{train,val,test}
for i in $(seq 1 120); do echo "img $i" > "data/processed/demo/train/img_${i}.txt"; done
for i in $(seq 1 20); do echo "img $i" > "data/processed/demo/val/img_${i}.txt"; done
for i in $(seq 1 20); do echo "img $i" > "data/processed/demo/test/img_${i}.txt"; done

mkdir -p runs/exp_2026_05_10/tb_logs
dd if=/dev/zero of=runs/exp_2026_05_10/best.pt bs=1 count=0 seek=2G 2>/dev/null
for i in $(seq 1 5000); do echo "step $i loss" > "runs/exp_2026_05_10/tb_logs/event.${i}"; done

mkdir -p models/trained apps/platform/logging/training/2026-05-10
for i in $(seq 1 3); do echo "fake weights $i" > "models/trained/model_v${i}.pt"; done
for i in $(seq 1 50); do echo "training run $i" > "apps/platform/logging/training/2026-05-10/run-${i}.log"; done

echo "✅ 灾难现场已生成：raw 数据受保护；processed/runs/trained/logging 可由 odp-reset 清理。"
