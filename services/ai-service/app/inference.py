"""
Pembungkus paket produksi WrapSihedaf (ECGPredictor + model_export v3.1).

- signal_type "ecg": jalur resmi `ECGPredictor.predict_ecg` (tidak diubah).
- signal_type "ppg": detak dari `ppg.detect_pulse_peaks`, lalu window, cek kualitas,
  sekuens, normalisasi, bias kelas, dan ringkasan yang sama dengan predict_ecg.
- ibi_ms: jalur resmi `ECGPredictor.predict_ibi`.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Literal, Optional

import numpy as np

SIHEDAF_DIR = Path(__file__).resolve().parent.parent / "sihedaf"
if str(SIHEDAF_DIR) not in sys.path:
    sys.path.insert(0, str(SIHEDAF_DIR))

import hrv_core  # noqa: E402  (paket WrapSihedaf)
from predictor import ECGPredictor  # noqa: E402

from .ppg import detect_pulse_peaks, window_sqi  # noqa: E402

SignalType = Literal["ppg", "ecg"]

# Batasan produksi yang terdokumentasi di WrapSihedaf (BACKEND.md bagian 6):
# ritme teratur mulai ±115 bpm cenderung dilaporkan AFIB/AFL.
TACHY_BPM = 115.0
REGULAR_CV = 0.06


class Analyzer:
    def __init__(self, model_dir: str | Path, name: str = "sihedaf_v3_1", min_valid_fraction: float = 0.2):
        self.predictor = ECGPredictor(str(model_dir), name=name, device="cpu")
        self.name = name
        self.min_valid_fraction = min_valid_fraction

    @property
    def model_info(self) -> dict:
        meta = self.predictor.meta
        return {
            "name": self.name,
            "architecture": meta["model_name"],
            "version": meta.get("version"),
            "weights_sha256": meta["weights_sha256"],
            "class_bias": meta.get("class_bias"),
            "labels": {int(k): v for k, v in meta["labels_map"].items()},
            "fs_device": meta["preprocessing"]["fs_device"],
        }

    # ── sinyal mentah → window → prediksi ─────────────────────────────
    def _windows_from_peaks(self, n_samples: int, peaks: np.ndarray, stride_sec: float = 5.0, sqi=None):
        """Sama dengan hrv_core.signal_to_windows, tetapi detaknya diberikan dari luar.
        `sqi(start_sec)` opsional menambah syarat kualitas (jalur PPG)."""
        fs = hrv_core.FS_DEVICE
        t_end, ibi = hrv_core.peaks_to_ibi(peaks, fs)
        dur = n_samples / fs
        out = []
        starts = np.arange(0.0, max(dur - hrv_core.WINDOW_SEC, 0.0) + 1e-9, stride_sec)
        for s in starts:
            i0, i1 = np.searchsorted(t_end, [s, s + hrv_core.WINDOW_SEC], side="left")
            w_ibi = ibi[i0:i1]
            ok, reason = hrv_core.window_quality(w_ibi)
            if ok and sqi is not None:
                ok, reason = sqi(float(s))
            out.append({"start_sec": float(s), "ibi_ms": w_ibi, "ok": ok, "reason": reason})
        return out

    def _predict_windows(self, windows: list[dict], peaks: np.ndarray, duration_sec: float) -> dict:
        P = self.predictor
        valid = [w for w in windows if w["ok"]]
        per_window = []
        probs = None
        if valid:
            seqs = [hrv_core.build_sequence(w["ibi_ms"]) for w in valid]
            X = np.stack([s[0] for s in seqs])
            M = np.stack([s[1] for s in seqs])
            probs = P.predict_proba_sequences(X, M)
            for w, p in zip(valid, probs):
                r = P._format(p)
                r["start_sec"] = w["start_sec"]
                per_window.append(r)
        for w in windows:
            if not w["ok"]:
                per_window.append({"status": "tidak_terbaca", "start_sec": w["start_sec"], "reason": w["reason"]})
        per_window.sort(key=lambda r: r["start_sec"])

        fs = hrv_core.FS_DEVICE
        hr = 60.0 * (len(peaks) - 1) / ((peaks[-1] - peaks[0]) / fs) if len(peaks) > 2 else None
        summary = {"status": "tidak_terbaca", "reason": "tidak ada window valid"}
        if valid:
            summary = P._format(np.mean(probs, axis=0))
        summary.update({
            "duration_sec": round(duration_sec, 1), "n_rpeaks": int(len(peaks)),
            "heart_rate_bpm": round(hr, 1) if hr else None,
            "n_windows": len(windows), "n_windows_valid": len(valid),
        })
        return {"summary": summary, "windows": per_window}

    def analyze_signal(self, signal, fs: float, signal_type: SignalType) -> dict:
        x = np.asarray(signal, dtype=np.float64)
        if signal_type == "ecg":
            result = self.predictor.predict_ecg(x, fs)
            peaks_ibi = None
        else:
            x50 = hrv_core.resample_signal(x, fs, hrv_core.FS_DEVICE)
            peaks = detect_pulse_peaks(x50, hrv_core.FS_DEVICE)
            sqi = window_sqi(x50, peaks, hrv_core.FS_DEVICE, hrv_core.WINDOW_SEC)
            windows = self._windows_from_peaks(x50.size, peaks, sqi=sqi)
            result = self._predict_windows(windows, peaks, x.size / fs)
            self._require_valid_fraction(result["summary"])
            peaks_ibi = np.diff(peaks) / hrv_core.FS_DEVICE * 1000.0 if peaks.size > 1 else None
        return self._finish(result, signal_type, peaks_ibi)

    def _require_valid_fraction(self, summary: dict) -> None:
        """PPG: satu window bersih di tengah rekaman yang rusak tidak cukup untuk alarm."""
        n, valid = summary["n_windows"], summary["n_windows_valid"]
        need = max(1, int(np.ceil(self.min_valid_fraction * n)))
        if summary["status"] == "ok" and valid < need:
            keep = {k: summary[k] for k in ("duration_sec", "n_rpeaks", "heart_rate_bpm", "n_windows", "n_windows_valid")}
            summary.clear()
            summary.update({"status": "tidak_terbaca",
                            "reason": f"hanya {valid} dari {n} window yang terbaca (minimal {need})", **keep})

    def analyze_ibi(self, ibi_ms) -> dict:
        r = self.predictor.predict_ibi(ibi_ms)
        ibi = np.asarray(ibi_ms, dtype=np.float64)
        hr = round(60000.0 / float(np.mean(ibi)), 1) if ibi.size else None
        summary = dict(r)
        summary.update({"duration_sec": round(float(ibi.sum()) / 1000.0, 1), "n_rpeaks": int(ibi.size + 1),
                        "heart_rate_bpm": hr, "n_windows": 1, "n_windows_valid": int(r["status"] == "ok")})
        return self._finish({"summary": summary, "windows": [dict(r, start_sec=0.0)]}, "ibi", ibi)

    # ── keluaran untuk measurement-service ─────────────────────────────
    def _finish(self, result: dict, signal_type: str, ibi: Optional[np.ndarray]) -> dict:
        s = result["summary"]
        windows = result["windows"]
        ok_windows = [w for w in windows if w.get("status") == "ok"]
        alarm = sum(1 for w in ok_windows if w["class_id"] in (1, 2))
        warnings = []
        if s.get("status") == "ok" and ibi is not None and ibi.size >= 4:
            cv = float(np.std(ibi) / np.mean(ibi)) if np.mean(ibi) > 0 else 1.0
            hr = s.get("heart_rate_bpm") or 0
            if hr >= TACHY_BPM and cv < REGULAR_CV:
                warnings.append("takikardia_teratur")
        out = {
            "status": s["status"],
            "signal_type": signal_type,
            "class_id": s.get("class_id"),
            "class_name": s.get("class_name"),
            "confidence": s.get("confidence"),
            "probabilities": s.get("probabilities"),
            "reason": s.get("reason"),
            "heart_rate_bpm": s.get("heart_rate_bpm"),
            "duration_sec": s.get("duration_sec"),
            "n_beats": s.get("n_rpeaks"),
            "n_windows": s.get("n_windows"),
            "n_windows_valid": s.get("n_windows_valid"),
            "alarm_window_fraction": round(alarm / len(ok_windows), 4) if ok_windows else None,
            "warnings": warnings,
            "windows": [
                {k: v for k, v in w.items() if k in ("status", "start_sec", "class_id", "class_name",
                                                       "confidence", "reason")}
                for w in windows
            ],
            "model": {k: v for k, v in self.model_info.items() if k in ("name", "version", "weights_sha256")},
        }
        return out
