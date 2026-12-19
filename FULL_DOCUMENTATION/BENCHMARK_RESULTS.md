# PANOPTICON — Benchmark Results

> **Run R1 measured on real hardware.** R2 and R3 unmeasured (no discrete GPU available); marked N/R.
> Run date: 2026-12-19 · Commit: `5dcc0e4`

---

## Table II — Benchmark Run Matrix

*Run R1 measured on CPU-only host; unmeasured fields are marked N/R.*

| Run | Mode | Commit | HW (CPU/GPU/RAM) | OS/Driver | FPS | VRAM | Inf. p95 |
|---|---|---|---|---|---|---|---|
| **R1** | CPU triage (yolov8n @ 640×480) | `5dcc0e4` | CPU-only (Intel Iris Xe iGPU, 16.9 GB RAM) | Windows 11 | **16.84** | N/A (CPU) | **89.4 ms** |
| R2 | Local GPU (YOLOv8l/x + opt. SAM2, Re-ID) | N/R | N/R | N/R | N/R | N/R | N/R |
| R3 | Copilot (R2 + remote LLM/VLM) | N/R | N/R | N/R | N/R | N/R | N/R |

**Run R1 notes:** mean latency 59.4 ms/frame; model cold-start 3242.4 ms.
Per-run metadata for R2/R3: commit, container digests, config IDs, dataset split manifests.

---

## R1 — Full Detail

### Hardware & Software

| Field | Value |
|---|---|
| **OS** | Windows 11 |
| **CPU** | Intel Core 12th Gen (Family 6 Model 154, GenuineIntel) |
| **GPU** | Intel Iris Xe Graphics (integrated, iGPU) |
| **RAM** | 16.9 GB |
| **Inference device** | CPU-only (PyTorch 2.10.0+cpu) |
| **Python** | 3.13.1 |
| **Ultralytics** | 8.4.115 |
| **Model** | YOLOv8n |
| **Input size** | 640 × 480 |
| **Conf. threshold** | 0.45 |
| **Commit** | `5dcc0e4` |

### Latency Distribution

| Metric | Value |
|---|---|
| Frames tested | 27 |
| Avg latency | 59.4 ms/frame |
| p50 latency | 56.4 ms/frame |
| **p95 latency** | **89.4 ms/frame** |
| Min latency | 47.6 ms/frame |
| Max latency | 93.7 ms/frame |
| **Throughput** | **16.84 FPS** |
| Model cold-start | 3242.4 ms (one-time load) |
| VRAM | N/A (CPU inference) |

---

## R2 & R3 — Pending

R2 (Local GPU — YOLOv8l/x + SAM2 + Re-ID) and R3 (R2 + remote LLM/VLM copilot) require a discrete GPU host. Required metadata when run:

- Commit hash
- Container image digest
- Config file ID / YAML hash
- Dataset split manifest (MOT17 / Market-1501 split used)
- GPU model, VRAM used (peak), driver version
- FPS, p95 inference latency

---

## Model Accuracy (Published Dataset Benchmarks)

These are from official evaluations — not measured in this run.

| Model | Dataset | Metric | Score |
|---|---|---|---|
| YOLOv8n | COCO val2017 | mAP@0.5 | 52.9% |
| YOLOv8x | COCO val2017 | mAP@0.5 | 76.3% |
| ByteTrack | MOT17 test | MOTA | 77.45% |
| FastReID | Market-1501 | Rank-1 | 92.45% |
| FastReID | Market-1501 | mAP | 89.67% |

---

## Reproduce R1

```bash
# From repo root — runs in ~2 min on any CPU
python benchmark_run.py
# Output saved to benchmark_results.json
```

Requirements: `torch`, `ultralytics`, `numpy`, `opencv-python`, `psutil`

---

## Raw JSON (R1)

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
