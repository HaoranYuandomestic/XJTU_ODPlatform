# 为 D2 reset 安全演练生成可再生的测试产物；不要用于真实数据。
Write-Host "🎬 准备 D2 灾难现场..."

New-Item -ItemType Directory -Force -Path "data/raw/precious_dataset/images" | Out-Null
New-Item -ItemType Directory -Force -Path "data/raw/precious_dataset/labels" | Out-Null
1..200 | ForEach-Object {
    "fake image $_" | Set-Content "data/raw/precious_dataset/images/img_$_.jpg"
    "0 0.5 0.5 0.3 0.4" | Set-Content "data/raw/precious_dataset/labels/img_$_.txt"
}

New-Item -ItemType Directory -Force -Path "data/processed/demo/train", "data/processed/demo/val", "data/processed/demo/test" | Out-Null
1..120 | ForEach-Object { "img $_" | Set-Content "data/processed/demo/train/img_$_.txt" }
1..20 | ForEach-Object { "img $_" | Set-Content "data/processed/demo/val/img_$_.txt" }
1..20 | ForEach-Object { "img $_" | Set-Content "data/processed/demo/test/img_$_.txt" }

New-Item -ItemType Directory -Force -Path "runs/exp_2026_05_10/tb_logs" | Out-Null
# 逻辑大小为 2 GiB 的测试文件；只在 D2 演练时运行本脚本。
$sparseFile = Join-Path $PWD "runs/exp_2026_05_10/best.pt"
fsutil file createnew $sparseFile 2147483648 | Out-Null
fsutil sparse setflag $sparseFile | Out-Null
1..5000 | ForEach-Object { "step $_ loss" | Set-Content "runs/exp_2026_05_10/tb_logs/event.$_" }

New-Item -ItemType Directory -Force -Path "models/trained" | Out-Null
1..3 | ForEach-Object { "fake weights $_" | Set-Content "models/trained/model_v$_.pt" }

New-Item -ItemType Directory -Force -Path "apps/platform/logging/training/2026-05-10" | Out-Null
1..50 | ForEach-Object { "training run $_" | Set-Content "apps/platform/logging/training/2026-05-10/run-$_.log" }

Write-Host "✅ 灾难现场已生成：raw 数据受保护；processed/runs/trained/logging 可由 odp-reset 清理。"
