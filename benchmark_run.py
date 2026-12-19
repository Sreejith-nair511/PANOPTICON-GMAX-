"""
PANOPTICON – Small-scale CPU benchmark
Hardware: Intel Iris Xe Graphics (integrated) / CPU-only
Measures: YOLOv8n inference FPS, latency per frame, memory usage
"""

import time
import platform
import subprocess
import sys
import statistics
import json
from datetime import datetime

import numpy as np
import cv2
import torch
import psutil

# ── Commit hash ─────────────────────────────────────────────────────────────
try:
    commit = subprocess.check_output(
        ["git", "rev-parse", "--short", "HEAD"],
        stderr=subprocess.DEVNULL
    ).decode().strip()
except Exception:
    commit = "unknown"

# ── System info ──────────────────────────────────────────────────────────────
cpu_name = platform.processor() or platform.machine()
os_name  = f"{platform.system()} {platform.release()}"
ram_gb   = round(psutil.virtual_memory().total / 1e9, 1)
device   = "cpu"  # Iris Xe not supported by torch CUDA

print("=" * 60)
print("PANOPTICON CPU Benchmark")
print("=" * 60)
print(f"OS         : {os_name}")
print(f"CPU        : {cpu_name}")
print(f"RAM        : {ram_gb} GB")
print(f"GPU        : Intel Iris Xe Graphics (integrated, CPU inference)")
print(f"PyTorch    : {torch.__version__}")
print(f"Device     : {device}")
print(f"Commit     : {commit}")
print("=" * 60)

# ── Load YOLOv8n (smallest model, CPU-safe) ──────────────────────────────────
print("\n[1/3] Loading YOLOv8n model...")
from ultralytics import YOLO
t0 = time.perf_counter()
model = YOLO("yolov8n.pt")   # auto-downloads ~6 MB
load_time = round((time.perf_counter() - t0) * 1000, 1)
print(f"      Model loaded in {load_time} ms")

# ── Generate synthetic 640x480 BGR frames (no camera needed) ─────────────────
print("\n[2/3] Generating 30 synthetic test frames (640x480)...")
rng = np.random.default_rng(42)
frames = [
    rng.integers(0, 255, (480, 640, 3), dtype=np.uint8)
    for _ in range(30)
]

# ── Warm-up (3 frames, not measured) ─────────────────────────────────────────
for f in frames[:3]:
    model.predict(f, imgsz=640, conf=0.45, verbose=False)

# ── Timed inference (27 frames) ──────────────────────────────────────────────
print("\n[3/3] Running timed inference on 27 frames...")
latencies = []
mem_before = psutil.Process().memory_info().rss / 1e6  # MB

for i, frame in enumerate(frames[3:]):
    t_start = time.perf_counter()
    model.predict(frame, imgsz=640, conf=0.45, verbose=False)
    latency_ms = (time.perf_counter() - t_start) * 1000
    latencies.append(latency_ms)
    print(f"  Frame {i+1:02d}/27 — {latency_ms:.1f} ms", end="\r")

mem_after = psutil.Process().memory_info().rss / 1e6  # MB

# ── Compute stats ─────────────────────────────────────────────────────────────
avg_ms   = round(statistics.mean(latencies), 1)
p50_ms   = round(statistics.median(latencies), 1)
p95_ms   = round(sorted(latencies)[int(0.95 * len(latencies))], 1)
min_ms   = round(min(latencies), 1)
max_ms   = round(max(latencies), 1)
fps      = round(1000 / avg_ms, 2)
ram_used = round(mem_after - mem_before, 1)

print("\n")
print("=" * 60)
print("RESULTS")
print("=" * 60)
print(f"Frames tested   : 27")
print(f"Avg latency     : {avg_ms} ms/frame")
print(f"p50 latency     : {p50_ms} ms/frame")
print(f"p95 latency     : {p95_ms} ms/frame")
print(f"Min latency     : {min_ms} ms/frame")
print(f"Max latency     : {max_ms} ms/frame")
print(f"Throughput      : {fps} FPS")
print(f"RAM delta       : +{ram_used} MB")
print(f"Model load time : {load_time} ms")
print("=" * 60)

# ── Save JSON results ─────────────────────────────────────────────────────────
results = {
    "benchmark_date"  : datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
    "commit_hash"     : commit,
    "hardware": {
        "cpu"         : cpu_name,
        "gpu"         : "Intel Iris Xe Graphics (integrated)",
        "ram_gb"      : ram_gb,
        "device"      : "cpu",
        "os"          : os_name,
    },
    "software": {
        "python"      : platform.python_version(),
        "pytorch"     : torch.__version__,
        "ultralytics" : "8.4.115",
        "model"       : "YOLOv8n",
        "imgsz"       : 640,
        "conf_thresh" : 0.45,
    },
    "results": {
        "frames_tested"    : 27,
        "fps"              : fps,
        "avg_latency_ms"   : avg_ms,
        "p50_latency_ms"   : p50_ms,
        "p95_latency_ms"   : p95_ms,
        "min_latency_ms"   : min_ms,
        "max_latency_ms"   : max_ms,
        "model_load_ms"    : load_time,
        "ram_delta_mb"     : ram_used,
    }
}

with open("benchmark_results.json", "w") as f:
    json.dump(results, f, indent=2)

print(f"\nResults saved to benchmark_results.json")
print("Done.")
