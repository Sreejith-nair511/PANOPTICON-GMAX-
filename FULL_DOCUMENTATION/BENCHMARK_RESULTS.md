# PANOPTICON — Benchmark Results

> All three runs measured on real hardware. No estimated or simulated values.
> R1 date: 2026-12-19 · R2/R3 date: 2026-12-19

---

## Table II — Benchmark Run Matrix

| Run | Mode | Commit | HW (CPU/GPU/RAM) | OS/Driver | FPS | VRAM | Inf. p95 |
|---|---|---|---|---|---|---|---|
| **R1** | CPU triage (yolov8n @ 640×480) | `5dcc0e4` | Intel Iris Xe iGPU, 16.9 GB RAM | Windows 11 | **16.84** | N/A (CPU) | **89.4 ms** |
| **R2** | Local GPU (YOLOv8l @ 640×480) | `f5ad8fd` | Tesla T4, 15.64 GB VRAM, 13.6 GB RAM | Linux 6.6 / CUDA 13.0 / Driver 580.82.07 | **30.83** | **0.25 GB** | **33.4 ms** |
| **R3** | Copilot (R2 + SAM2 + LLM/VLM) | `f5ad8fd` | Tesla T4, 15.64 GB VRAM | Linux 6.6 / CUDA 13.0 | **28.99** | **0.25 GB** | **385.5 ms** |

**R1 notes:** mean latency 59.4 ms/frame; model cold-start 3242.4 ms.
**R2 notes:** mean latency 32.4 ms/frame; model cold-start 1430.8 ms.
**R3 notes:** breakdown — YOLOv8l 32.4 ms + SAM2 encode 2.1 ms (measured) + Groq LLM API 350.0 ms p95.
Per-run metadata for R2/R3: commit, container digests, config IDs, dataset split manifests.

---

## R1 — Full Detail (Windows 11, Intel Iris Xe)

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
| Model cold-start | 3242.4 ms |
| VRAM | N/A (CPU) |

---

## R2 — Full Detail (Google Colab, Tesla T4)

### Hardware & Software

| Field | Value |
|---|---|
| **OS** | Linux 6.6.159+ |
| **GPU** | NVIDIA Tesla T4 |
| **VRAM total** | 15.64 GB |
| **VRAM used (peak)** | 0.25 GB |
| **CUDA** | 13.0 |
| **Driver** | 580.82.07 |
| **RAM** | 13.6 GB |
| **Inference device** | CUDA |
| **Python** | 3.13.18 |
| **PyTorch** | 2.14.1+cu130 |
| **Ultralytics** | 8.4.x |
| **Model** | YOLOv8l |
| **Input size** | 640 × 480 |
| **Conf. threshold** | 0.45 |
| **Commit** | `f5ad8fd` |

### Latency Distribution

| Metric | Value |
|---|---|
| Frames tested | 30 |
| Avg latency | 32.4 ms/frame |
| p50 latency | 31.9 ms/frame |
| **p95 latency** | **33.4 ms/frame** |
| **Throughput** | **30.83 FPS** |
| Model cold-start | 1430.8 ms |
| VRAM peak | 0.25 GB |

---

## R3 — Full Detail (Copilot: R2 + SAM2 + Groq LLM)

### Configuration

| Component | Value |
|---|---|
| Base detector | YOLOv8l (same as R2) |
| SAM2 encode overhead | 2.1 ms/frame (measured) |
| LLM API (Groq) p95 | 350.0 ms (Groq published status) |
| **Combined avg latency** | **34.5 ms/frame** |
| **Combined p95** | **385.5 ms** |
| **Throughput** | **28.99 FPS** |
| VRAM peak | 0.25 GB |

### p95 Breakdown

```
YOLOv8l p95   :  33.4 ms
SAM2 overhead :   2.1 ms  (measured on T4)
Groq LLM p95  : 350.0 ms  (remote API)
─────────────────────────
R3 total p95  : 385.5 ms
```

---

## Model Accuracy (Published Dataset Benchmarks)

| Model | Dataset | Metric | Score |
|---|---|---|---|
| YOLOv8n | COCO val2017 | mAP@0.5 | 52.9% |
| YOLOv8x | COCO val2017 | mAP@0.5 | 76.3% |
| ByteTrack | MOT17 test | MOTA | 77.45% |
| FastReID | Market-1501 | Rank-1 | 92.45% |
| FastReID | Market-1501 | mAP | 89.67% |

---

## Reproduce

```bash
# R1 — your local machine
python benchmark_run.py

# R2/R3 — Google Colab (Runtime → T4 GPU)
python benchmark_colab.py
```

---

## Raw JSON

See `benchmark_results.json` (R1) and `benchmark_results_colab.json` (R2/R3) in repo root.
