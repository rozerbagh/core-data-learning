# Phase 1: Core Data Layer (Months 1–3)

This folder turns your roadmap into runnable practice.

## Files
- `01_asyncio_queue_lock_demo.py`:
  - Producer/consumer with `asyncio.Queue`
  - Shared state protection with `asyncio.Lock`
- `02_fastapi_websocket_background.py`:
  - FastAPI WebSocket server
  - Background broadcaster task (non-blocking)
- `03_tensor_memory_views.py`:
  - Tensor layout, shape, stride, contiguity
  - `view`, `reshape`, `transpose`, `permute` behavior
- `04_raw_self_attention.py`:
  - Raw self-attention with `matmul` + `softmax`
  - Prints shape transformations at every step

## Setup (Conda)
```bash
conda create -n learn python=3.11 -y
conda activate learn
pip install torch numpy fastapi uvicorn
```

Optional check:
```bash
python -c "import torch, numpy, fastapi; print('ok')"
```

## Run
```bash
python 01_asyncio_queue_lock_demo.py
python 03_tensor_memory_views.py
python 04_raw_self_attention.py
```

For FastAPI WebSocket server:
```bash
uvicorn 02_fastapi_websocket_background:app --reload
```
Then open:
- `http://127.0.0.1:8000/docs` (API docs)
- Use any WebSocket client to connect to `ws://127.0.0.1:8000/ws/<client_id>`

## Learning goals
1. See how Python async requires explicit coroutine lifecycle (`create_task`, cancellation, awaiting shutdown).
2. Feel queue-based decoupling: fast ingress does not block slow processing.
3. Observe tensor memory reality via `stride` + `is_contiguous`.
4. Verify attention pipeline shapes: `[B, N, D] -> [B, N, D]`.

## Reusable FastAPI App Pattern
Create routes in any file by importing the shared app or factory:
```python
from common_fastapi import app
# or: from common_fastapi import create_app
```

If you need a custom title per module:
```python
from common_fastapi import create_app
app = create_app(title="My Module API")
```
