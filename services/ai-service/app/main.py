"""SiHEDAF AI service: klasifikasi ritme Normal / AFIB / AFL dengan paket WrapSihedaf v3.1."""
from __future__ import annotations

import logging
import os
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import List, Literal, Optional

import torch
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, model_validator

from .inference import SIHEDAF_DIR, Analyzer

logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"), format="%(asctime)s %(levelname)s %(name)s %(message)s")
log = logging.getLogger("ai-service")

MODEL_DIR = Path(os.getenv("MODEL_DIR", str(SIHEDAF_DIR / "model_export")))
MODEL_NAME = os.getenv("MODEL_NAME", "sihedaf_v3_1")
DEFAULT_SIGNAL_TYPE = os.getenv("AI_SIGNAL_TYPE", "ppg").lower()
if DEFAULT_SIGNAL_TYPE not in ("ppg", "ecg"):
    raise RuntimeError("AI_SIGNAL_TYPE harus 'ppg' atau 'ecg'")
MAX_SAMPLES = int(os.getenv("AI_MAX_SAMPLES", "500000"))
MIN_VALID_FRACTION = float(os.getenv("AI_MIN_VALID_FRACTION", "0.2"))

torch.set_num_threads(int(os.getenv("TORCH_THREADS", "1")))

state: dict = {}


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # Model wajib termuat dengan checksum benar; kalau tidak, service gagal start
    # (BACKEND.md: jangan pernah jalan dengan bobot acak).
    analyzer = Analyzer(MODEL_DIR, MODEL_NAME, MIN_VALID_FRACTION)
    sanity = analyzer.predictor.predict_ibi([800, 810, 790, 805, 800, 795, 810])
    if sanity.get("class_id") != 0:
        raise RuntimeError(f"Uji cepat model gagal (harus Normal): {sanity}")
    state["analyzer"] = analyzer
    info = analyzer.model_info
    log.info("Model %s v%s dimuat (sha256 %s…), sinyal default: %s",
             info["name"], info["version"], info["weights_sha256"][:12], DEFAULT_SIGNAL_TYPE)
    yield
    state.clear()


app = FastAPI(title="SiHEDAF AI Service", version="1.0.0", lifespan=lifespan)


class PredictRequest(BaseModel):
    signal: Optional[List[float]] = Field(None, description="Sinyal mentah (PPG atau EKG)")
    raw_ppg: Optional[List[float]] = Field(None, description="Alias lama untuk `signal`")
    ibi_ms: Optional[List[float]] = Field(None, description="Interval antar-detak dalam milidetik")
    sampling_rate: float = Field(50, gt=0, le=2000)
    signal_type: Optional[Literal["ppg", "ecg"]] = None

    @model_validator(mode="after")
    def _one_input(self):
        if self.signal is None and self.raw_ppg is not None:
            self.signal = self.raw_ppg
        if self.signal is None and self.ibi_ms is None:
            raise ValueError("Kirim `signal` (atau `raw_ppg`) atau `ibi_ms`.")
        if self.signal is not None and len(self.signal) > MAX_SAMPLES:
            raise ValueError(f"Sinyal terlalu panjang (maks {MAX_SAMPLES} sampel).")
        return self


@app.get("/health")
def health():
    analyzer: Analyzer | None = state.get("analyzer")
    if analyzer is None:
        raise HTTPException(503, "Model belum termuat")
    return {"status": "ok", "model": analyzer.model_info, "default_signal_type": DEFAULT_SIGNAL_TYPE}


@app.post("/predict")
def predict(req: PredictRequest):
    analyzer: Analyzer = state["analyzer"]
    t0 = time.perf_counter()
    try:
        if req.signal is not None:
            result = analyzer.analyze_signal(req.signal, req.sampling_rate, req.signal_type or DEFAULT_SIGNAL_TYPE)
        else:
            result = analyzer.analyze_ibi(req.ibi_ms)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    result["latency_ms"] = round((time.perf_counter() - t0) * 1000, 1)
    log.info("predict type=%s n=%s status=%s class=%s conf=%s valid=%s/%s %.1fms",
             result["signal_type"], len(req.signal or req.ibi_ms or []), result["status"],
             result["class_name"], result["confidence"], result["n_windows_valid"],
             result["n_windows"], result["latency_ms"])
    return result
