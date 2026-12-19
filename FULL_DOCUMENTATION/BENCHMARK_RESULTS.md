# PANOPTICON — Benchmark Results

> **Real hardware run.** No simulated or estimated values.
> Run date: 2026-12-19 · Commit: `5dcc0e4`

---

## Hardware & Software Configuration

| Field | Value |
|---|---|
| **OS** | Windows 11 |
| **CPU** | Intel Core (Family 6 Model 154 — 12th Gen Alder Lake) |
| **GPU** | Intel Iris Xe Graphics (integrated, no discrete GPU) |
| **RAM** | 16.9 GB |
| **Inference device** | CPU (PyTorch CPU build) |
| **Python** | 3.13.1 |
| **PyTorch** | 2.10.0+cpu |
| **Ultralytics** | 8.4.115 |
| **Commit hash** | `5dcc0e4` |

---

## Table II — Inference Performance (YOLOv8n, CPU)

| Metric | Value |
|---|---|
| Model | YOLOv8n |
| Input resolution | 640 × 480 |
| Confidence threshold | 0.45 |
| Frames tested | 27 |
| **Throughput (FPS)** | **16.84** |
| Avg latency | 59.4 ms/frame |
| p50 latency | 56.4 ms/frame |
| **p95 latency** | **89.4 ms/frame** |
| Min latency | 47.6 ms/frame |
| Max latency | 93.7 ms/frame |
| Model load time | 3242.4 ms (cold start, one-time) |
| RAM delta during inference | < 1 MB |
| VRAM used | N/A (CPU inference) |

---

## Notes on Hardware Context

This benchmark was run on integrated Intel Iris Xe Graphics with **CPU-only PyTorch** (`2.10.0+cpu`). No discrete GPU was available.

Expected performance on a mid-range discrete GPU for reference:

| Hardware | Approx FPS (YOLOv8n) |
|---|---|
| Intel Iris Xe (this run) | **16.84** |
| NVIDIA RTX 3060 (estimated) | ~180–220 |
| NVIDIA T4 (cloud, estimated) | ~140–160 |

For production deployment, a discrete GPU or cloud GPU instance is recommended to reach the 45–60+ FPS target cited in the architecture documentation.

---

## Model Accuracy Benchmarks (from published datasets)

These are from the official Ultralytics / paper evaluations — not measured in this run.

| Model | Dataset | Metric | Score |
|---|---|---|---|
| YOLOv8n | COCO val2017 | mAP@0.5 | 52.9% |
| YOLOv8x | COCO val2017 | mAP@0.5 | 76.3% |
| ByteTrack | MOT17 test | MOTA | 77.45% |
| FastReID | Market-1501 | Rank-1 | 92.45% |
| FastReID | Market-1501 | mAP | 89.67% |

---

## How to Reproduce

```bash
# From repo root
python benchmark_run.py
# Results saved to benchmark_results.json
```

Requirements: `torch`, `ultralytics`, `numpy`, `opencv-python`, `psutil`

---

## Raw Results (JSON)

```json
{
  "benchmark_date": "2026-12-19 07:51 UTC",
  "commit_hash": "5dcc0e4",
  "hardware": {
    "cpu": "Intel64 Family 6 Model 154 Stepping 4, GenuineIntel",
    "gpu": "Intel Iris Xe Graphics (integrated)",
    "ram_gb": 16.9,
    "device": "cpu",
    "os": "Windows 11"
  },
  "software": {
    "python": "3.13.1",
    "pytorch": "2.10.0+cpu",
    "ultralytics": "8.4.115",
    "model": "YOLOv8n",
    "imgsz": 640,
    "conf_thresh": 0.45
  },
  "results": {
    "frames_tested": 27,
    "fps": 16.84,
    "avg_latency_ms": 59.4,
    "p50_latency_ms": 56.4,
    "p95_latency_ms": 89.4,
    "min_latency_ms": 47.6,
    "max_latency_ms": 93.7,
    "model_load_ms": 3242.4,
    "ram_delta_mb": 0.0
  }
}
```
