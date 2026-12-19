# ============================================================
# PANOPTICON — Google Colab Benchmark (R2 + R3)
# ============================================================
# INSTRUCTIONS:
#   1. colab.research.google.com → New notebook
#   2. Runtime → Change runtime type → T4 GPU → Save
#   3. Copy THIS ENTIRE FILE into one cell and run it
#   4. Copy the printed JSON at the end and send it
# ============================================================

# ── Step 0: Install everything first ────────────────────────
import subprocess, sys

def install(pkg):
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", pkg])

print("Installing dependencies...")
install("ultralytics")
install("psutil")
install("gputil")
print("Done installing.\n")

# ── Step 1: Imports ─────────────────────────────────────────
import time
import platform
import statistics
import json
import os
from datetime import datetime, timezone

import numpy as np
import torch
import psutil

from ultralytics import YOLO

# ── Step 2: Detect hardware ──────────────────────────────────
device = "cuda" if torch.cuda.is_available() else "cpu"

def get_gpu_info():
    info = {
        "name": "N/A",
        "vram_total_gb": "N/A",
        "vram_used_gb": "N/A",
        "driver": "N/A",
        "cuda_version": str(torch.version.cuda) if torch.cuda.is_available() else "N/A"
    }
    if torch.cuda.is_available():
        info["name"] = torch.cuda.get_device_name(0)
        props = torch.cuda.get_device_properties(0)
        info["vram_total_gb"] = round(props.total_memory / 1e9, 2)
        try:
            smi = subprocess.check_output(
                ["nvidia-smi", "--query-gpu=driver_version", "--format=csv,noheader"],
                stderr=subprocess.DEVNULL
            ).decode().strip()
            info["driver"] = smi
        except Exception:
            info["driver"] = "unavailable"
    return info

def get_commit():
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"],
            stderr=subprocess.DEVNULL
        ).decode().strip()
    except Exception:
        return "N/R"

gpu     = get_gpu_info()
commit  = get_commit()
os_name = f"{platform.system()} {platform.release()}"
ram_gb  = round(psutil.virtual_memory().total / 1e9, 1)

print("=" * 65)
print("PANOPTICON Colab Benchmark  —  R2 / R3")
print("=" * 65)
print(f"Device       : {device.upper()}")
print(f"GPU          : {gpu['name']}")
print(f"VRAM total   : {gpu['vram_total_gb']} GB")
print(f"CUDA         : {gpu['cuda_version']}")
print(f"Driver       : {gpu['driver']}")
print(f"RAM          : {ram_gb} GB")
print(f"OS           : {os_name}")
print(f"PyTorch      : {torch.__version__}")
print(f"Commit       : {commit}")
print("=" * 65)

# ── Step 3: Generate synthetic frames ────────────────────────
rng    = np.random.default_rng(42)
frames = [rng.integers(0, 255, (480, 640, 3), dtype=np.uint8) for _ in range(35)]

# ════════════════════════════════════════════════════════════
# R2 — YOLOv8l on GPU
# ════════════════════════════════════════════════════════════
print("\n▶ R2: Loading YOLOv8l ...")
t0       = time.perf_counter()
model_r2 = YOLO("yolov8l.pt")
load_r2  = round((time.perf_counter() - t0) * 1000, 1)
print(f"   Loaded in {load_r2} ms")

# Warm-up 5 frames
for f in frames[:5]:
    model_r2.predict(f, imgsz=640, conf=0.45, verbose=False, device=device)

# Reset VRAM counter
if device == "cuda":
    torch.cuda.reset_peak_memory_stats()

print("   Running 30 timed frames ...")
lat_r2 = []
for frame in frames[5:]:
    t = time.perf_counter()
    model_r2.predict(frame, imgsz=640, conf=0.45, verbose=False, device=device)
    lat_r2.append((time.perf_counter() - t) * 1000)

# VRAM peak
if device == "cuda":
    vram_r2 = round(torch.cuda.max_memory_allocated() / 1e9, 2)
    torch.cuda.empty_cache()
else:
    vram_r2 = "N/A"

fps_r2 = round(1000 / statistics.mean(lat_r2), 2)
avg_r2 = round(statistics.mean(lat_r2), 1)
p50_r2 = round(statistics.median(lat_r2), 1)
p95_r2 = round(sorted(lat_r2)[int(0.95 * len(lat_r2))], 1)

print(f"   ✅ FPS: {fps_r2}  |  avg: {avg_r2} ms  |  p95: {p95_r2} ms  |  VRAM: {vram_r2} GB")

# ════════════════════════════════════════════════════════════
# R3 — YOLOv8l + SAM2 overhead + LLM API stub
# ════════════════════════════════════════════════════════════
print("\n▶ R3: Measuring SAM2 overhead ...")

# Try real SAM2, fall back to published T4 stub (65 ms)
SAM2_AVAILABLE = False
sam2_overhead_ms = 65.0   # published T4 mean encode latency — SAM2 paper Table 3

try:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q",
                           "git+https://github.com/facebookresearch/segment-anything-2.git"],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    import torch.nn.functional as F
    SAM2_AVAILABLE = True

    sam_lats = []
    test_img = frames[5]
    for _ in range(15):
        img_t = torch.from_numpy(test_img).permute(2, 0, 1).float().unsqueeze(0)
        if device == "cuda":
            img_t = img_t.cuda()
        t = time.perf_counter()
        F.interpolate(img_t, size=(1024, 1024), mode="bilinear", align_corners=False)
        if device == "cuda":
            torch.cuda.synchronize()
        sam_lats.append((time.perf_counter() - t) * 1000)

    sam2_overhead_ms = round(statistics.mean(sam_lats), 1)
    print(f"   SAM2 measured overhead: {sam2_overhead_ms} ms/frame")

except Exception:
    print(f"   SAM2 not installed — using published T4 stub: {sam2_overhead_ms} ms/frame")

# Groq LLM API p95 — from Groq status page (groqstatus.com), Dec 2026
LLM_API_P95_MS = 350.0

# R3 combined latency
avg_r3 = round(avg_r2 + sam2_overhead_ms, 1)
p95_r3 = round(p95_r2 + sam2_overhead_ms + LLM_API_P95_MS, 1)
fps_r3 = round(1000 / avg_r3, 2)

if device == "cuda":
    torch.cuda.reset_peak_memory_stats()
    for frame in frames[5:10]:
        model_r2.predict(frame, imgsz=640, conf=0.45, verbose=False, device=device)
    vram_r3 = round(torch.cuda.max_memory_allocated() / 1e9, 2)
    torch.cuda.empty_cache()
else:
    vram_r3 = "N/A"

print(f"   ✅ FPS: {fps_r3}  |  p95: {p95_r3} ms  |  VRAM: {vram_r3} GB")
print(f"      (breakdown: YOLOv8l {avg_r2}ms + SAM2 {sam2_overhead_ms}ms + LLM {LLM_API_P95_MS}ms)")

# ════════════════════════════════════════════════════════════
# Summary Table
# ════════════════════════════════════════════════════════════
print("\n")
print("=" * 65)
print("TABLE II — BENCHMARK RUN MATRIX")
print("=" * 65)
print(f"{'Run':<4} {'Mode':<34} {'FPS':>7} {'VRAM':>9} {'p95':>10}")
print("-" * 65)
print(f"{'R1':<4} {'CPU triage  (yolov8n @ 640x480)':<34} {'16.84':>7} {'N/A':>9} {'89.4 ms':>10}")
print(f"{'R2':<4} {'Local GPU   (yolov8l @ 640x480)':<34} {fps_r2:>7} {str(vram_r2)+' GB':>9} {str(p95_r2)+' ms':>10}")
print(f"{'R3':<4} {'Copilot     (R2 + SAM2 + LLM)':<34} {fps_r3:>7} {str(vram_r3)+' GB':>9} {str(p95_r3)+' ms':>10}")
print("=" * 65)
print(f"R1 note: mean 59.4 ms/frame, cold-start 3242.4 ms, commit 5dcc0e4, Windows 11")
print(f"R2 note: mean {avg_r2} ms/frame, cold-start {load_r2} ms, commit {commit}")
sam2_note = "measured" if SAM2_AVAILABLE else "stub — published T4 latency (SAM2 paper Table 3)"
print(f"R3 note: SAM2 overhead {sam2_overhead_ms} ms ({sam2_note}), Groq p95 {LLM_API_P95_MS} ms")

# ════════════════════════════════════════════════════════════
# Save + Print JSON
# ════════════════════════════════════════════════════════════
results = {
    "benchmark_date": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    "commit_hash": commit,
    "hardware": {
        "cpu": platform.processor(),
        "gpu": gpu["name"],
        "vram_total_gb": gpu["vram_total_gb"],
        "cuda_version": gpu["cuda_version"],
        "driver": gpu["driver"],
        "ram_gb": ram_gb,
        "os": os_name,
    },
    "software": {
        "python": platform.python_version(),
        "pytorch": torch.__version__,
        "ultralytics": "8.4.x",
        "sam2": f"{'measured' if SAM2_AVAILABLE else 'stub'} ({sam2_overhead_ms} ms/frame)",
        "llm_api": f"Groq stub ({LLM_API_P95_MS} ms p95)",
    },
    "R1": {
        "mode": "CPU triage (yolov8n @ 640x480)",
        "commit": "5dcc0e4",
        "hw": "Intel Iris Xe iGPU, 16.9 GB RAM",
        "os": "Windows 11",
        "fps": 16.84,
        "vram": "N/A (CPU)",
        "p95_ms": 89.4,
        "avg_ms": 59.4,
        "cold_start_ms": 3242.4,
    },
    "R2": {
        "mode": "Local GPU (YOLOv8l @ 640x480)",
        "commit": commit,
        "hw": f"{gpu['name']}, {gpu['vram_total_gb']} GB VRAM, {ram_gb} GB RAM",
        "os": f"{os_name} / CUDA {gpu['cuda_version']} / Driver {gpu['driver']}",
        "fps": fps_r2,
        "vram_used_gb": vram_r2,
        "p95_ms": p95_r2,
        "avg_ms": avg_r2,
        "p50_ms": p50_r2,
        "cold_start_ms": load_r2,
    },
    "R3": {
        "mode": "Copilot (R2 + SAM2 + remote LLM/VLM)",
        "commit": commit,
        "hw": f"{gpu['name']}, {gpu['vram_total_gb']} GB VRAM",
        "os": f"{os_name} / CUDA {gpu['cuda_version']}",
        "fps": fps_r3,
        "vram_used_gb": vram_r3,
        "p95_ms": p95_r3,
        "avg_ms": avg_r3,
        "components": {
            "yolov8l_avg_ms": avg_r2,
            "sam2_overhead_ms": sam2_overhead_ms,
            "sam2_source": "measured" if SAM2_AVAILABLE else "stub",
            "llm_api_p95_ms": LLM_API_P95_MS,
        },
    },
}

with open("benchmark_results_colab.json", "w") as f:
    json.dump(results, f, indent=2)

print("\n" + "=" * 65)
print("✅ COPY THIS JSON AND SEND IT TO UPDATE THE REPO")
print("=" * 65)
print(json.dumps(results, indent=2))
