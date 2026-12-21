"""
predictor_af.py — inferensi paket S1 (v16.10): deteksi AF 2 kelas dari EKG 1-lead.

  EKG mentah → 50 Hz (hrv_core) → window 10 s, langkah 5 s, cek kualitas (hrv_core)
  → 500 Hz → filter ECGFounder → z-score → Net1D 1-lead (ECGFounder, beku, zero-shot)
  → d1 = log((pAF + pAFL) / pN) → window AF bila d1 > ambang (D-1: −1)
  → alarm bila run window AF membentang ≥ 30 s (aturan episode v16.5).

Berkas ini mandiri (numpy, scipy, torch + hrv_core.py dari v2) supaya bisa disalin ke server tanpa modul riset. Praproses, skor,
dan aturan episode adalah salinan dari v13 `ecgfounder.py`, v16 `hierarki.tahap1`, dan v16.5 `episode.aturan`; kesamaannya
dibuktikan di `paket_af.ipynb` (uji paritas). Semua konstanta dibaca dari metadata JSON, bukan ditulis ulang di sini.

Tidak ada fallback diam-diam: berkas hilang, checksum salah, atau konstanta praproses berbeda → error saat dimuat.
ECGFounder (PKUDigitalHealth) berlisensi MIT; `net1d.py` dan bobotnya adalah komponen pihak ketiga (lihat BACKEND.md).
"""
import hashlib
import importlib.util
import json
from pathlib import Path
from typing import Optional

import numpy as np
import torch
from scipy.signal import butter, filtfilt, iirnotch, medfilt, resample_poly

import hrv_core

LABELS = ("NSR", "SR", "ST", "AF", "AFL")


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def sinyal_uji(pola: str, fs: int = 50, durasi: float = 60.0) -> np.ndarray:
    """EKG buatan yang deterministik (tanpa bilangan acak) untuk uji cepat setelah deploy. Bukan EKG fisiologis: hanya untuk
    memeriksa bahwa server mereproduksi angka `uji_cepat` di metadata."""
    t = np.arange(int(round(durasi * fs))) / fs
    if pola == "teratur_75":
        detak = np.arange(0.4, durasi, 0.8)
    elif pola == "tidak_teratur":
        rr = 0.42 + 0.5 * ((np.arange(400) * 0.6180339887498949) % 1.0)      # barisan seragam deterministik, 0,42–0,92 s
        detak = 0.4 + np.cumsum(rr)
        detak = detak[detak < durasi]
    else:
        raise ValueError(f"pola tidak dikenal: {pola}")
    x = np.zeros_like(t)
    for geser, lebar, tinggi in ((-0.20, 0.025, 0.12), (0.0, 0.012, 1.0), (0.03, 0.012, -0.18), (0.25, 0.045, 0.28)):
        if pola == "tidak_teratur" and geser == -0.20:
            continue                                                         # tanpa gelombang P
        for d in detak:
            x += tinggi * np.exp(-0.5 * ((t - d - geser) / lebar) ** 2)
    if pola == "tidak_teratur":
        x += 0.04 * np.sin(2 * np.pi * 6.3 * t) + 0.03 * np.sin(2 * np.pi * 7.9 * t + 1.0)
    return x


class AFPredictor:
    def __init__(self, model_dir: str = "model_export", name: str = "sihedaf_af_d1", device: Optional[str] = None):
        model_dir = Path(model_dir)
        meta_path = model_dir / f"{name}.json"
        if not meta_path.exists():
            raise FileNotFoundError(f"Butuh {meta_path}")
        self.meta = json.loads(meta_path.read_text())
        m = self.meta["model"]
        weight_path, kode_path = model_dir / m["weights_file"], model_dir / m["kode_file"]
        for p in (weight_path, kode_path):
            if not p.exists():
                raise FileNotFoundError(f"Butuh {p} (jalankan siapkan_paket.py; lihat BACKEND.md)")
        if _sha256(weight_path) != m["weights_sha256"]:
            raise ValueError("Checksum bobot ECGFounder tidak cocok dengan metadata — file tertukar/rusak.")
        if _sha256(kode_path) != m["kode_sha256"]:
            raise ValueError("Checksum net1d.py tidak cocok dengan metadata — file tertukar/berubah.")

        pre = self.meta["preprocessing"]
        if pre["hrv_core"] != hrv_core.preprocessing_config():
            raise ValueError("Konstanta hrv_core berbeda dari saat evaluasi. "
                             f"Paket: {pre['hrv_core']} | Sekarang: {hrv_core.preprocessing_config()}")
        self.pre = pre
        self.n50 = int(round(hrv_core.WINDOW_SEC * hrv_core.FS_DEVICE))
        kep = self.meta["keputusan"]
        self.ambang = float(kep["ambang_d1"])
        self.langkah = float(kep["langkah_sec"])
        self.min_span = float(kep["episode_min_sec"])
        self.toleransi = float(kep["toleransi_langkah_sec"])
        self.idx = {k: int(m["label_index"][k]) for k in LABELS}
        self.labels_map = {int(k): v for k, v in self.meta["labels_map"].items()}

        self.device = torch.device(device or ("cuda" if torch.cuda.is_available() else "cpu"))
        spec = importlib.util.spec_from_file_location("net1d_ecgfounder", kode_path)
        net1d = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(net1d)
        self.model = net1d.Net1D(**m["config"])
        inti = getattr(np, "_core", None) or np.core
        izin = [(inti.multiarray.scalar, "numpy.core.multiarray.scalar"), np.dtype, type(np.dtype(np.float64))]
        with torch.serialization.safe_globals(izin):
            z = torch.load(weight_path, map_location="cpu", weights_only=True)
        self.model.load_state_dict(z["state_dict"], strict=True)
        self.model.to(self.device).eval()

    # ── praproses (salinan ecgfounder.filter_ecgfounder + praproses v13; paritas di notebook) ──
    def praproses(self, win50: np.ndarray) -> np.ndarray:
        """Window 10 s pada 50 Hz (N, 500) → (N, 1, 5000) float32 siap Net1D."""
        p = self.pre
        fs, n = int(p["fs_model"]), int(p["n_model"])
        w = np.asarray(win50, np.float64)
        up = resample_poly(w, fs, int(hrv_core.FS_DEVICE), axis=-1)
        up = up[:, :n] if up.shape[1] >= n else np.pad(up, ((0, 0), (0, n - up.shape[1])))
        b, a = iirnotch(p["notch_hz"], p["notch_q"], fs)
        y = filtfilt(b, a, up, axis=-1)
        b, a = butter(N=int(p["bandpass_orde"]), Wn=list(p["bandpass_hz"]), btype="bandpass", fs=fs)
        y = filtfilt(b, a, y, axis=-1)
        k = int(p["median_baseline_sec"] * fs) + 1
        k += (k % 2 == 0)
        y = y - np.stack([medfilt(r, kernel_size=k) for r in y])
        y = (y - y.mean(1, keepdims=True)) / (y.std(1, keepdims=True) + p["zscore_eps"])
        return y[:, None, :].astype(np.float32)

    # ── level window ───────────────────────────────────────────────────
    @torch.no_grad()
    def logit(self, win50: np.ndarray, batch: int = 64) -> np.ndarray:
        """(N, 500) → logit ECGFounder (N, 150). CPU float32; GPU bfloat16 seperti cache evaluasi."""
        x = self.praproses(np.atleast_2d(win50))
        cuda = self.device.type == "cuda"
        out = []
        with torch.autocast(device_type="cuda", dtype=torch.bfloat16, enabled=cuda):
            for i in range(0, len(x), batch):
                o, _ = self.model(torch.from_numpy(x[i:i + batch]).to(self.device))
                out.append(o.float().cpu().numpy())
        return np.concatenate(out)

    def skor(self, logit: np.ndarray) -> np.ndarray:
        """Logit (N, 150) → d1 = log((pAF + pAFL) / pN); pN dari maks(NSR, SR, ST). Salinan skor_zero_shot v13 + tahap1 v16."""
        i = self.idx
        z = np.stack([logit[:, [i["NSR"], i["SR"], i["ST"]]].max(1), logit[:, i["AF"]], logit[:, i["AFL"]]], 1)
        z = z - z.max(1, keepdims=True)
        p = np.exp(z)
        pE = (p / p.sum(1, keepdims=True)).astype(np.float32).astype(np.float64)
        return np.log(np.clip(pE[:, 1] + pE[:, 2], 1e-30, 1)) - np.log(np.clip(pE[:, 0], 1e-30, 1))

    def predict_windows(self, win50: np.ndarray, batch: int = 64):
        """Window 10 s pada 50 Hz (N, 500) → (d1 (N,), AF (N,) bool). Tanpa aturan episode."""
        d1 = self.skor(self.logit(win50, batch))
        return d1, d1 > self.ambang

    # ── aturan episode (salinan episode.aturan v16.5 untuk satu rekaman; paritas di notebook) ──
    def episode(self, start: np.ndarray, af: np.ndarray):
        """start (detik, urut naik) dan keputusan per window yang LOLOS cek kualitas → (alarm per window, daftar [awal, akhir))."""
        start, af = np.asarray(start, float), np.asarray(af, bool)
        alarm, ep = np.zeros(af.size, bool), []
        W = hrv_core.WINDOW_SEC
        i = 0
        while i < af.size:
            if not af[i]:
                i += 1
                continue
            j = i
            while j + 1 < af.size and af[j + 1] and start[j + 1] - start[j] <= self.langkah + self.toleransi:
                j += 1
            if start[j] + W - start[i] >= self.min_span:
                alarm[i:j + 1] = True
                ep.append((float(start[i]), float(start[j] + W)))
            i = j + 1
        return alarm, ep

    def _rentang_terbaca(self, start: np.ndarray) -> float:
        """Rentang terpanjang (detik) dari window lolos cek yang berurutan."""
        if not len(start):
            return 0.0
        W, best, i0 = hrv_core.WINDOW_SEC, 0.0, 0
        for j in range(1, len(start) + 1):
            if j == len(start) or start[j] - start[j - 1] > self.langkah + self.toleransi:
                best = max(best, start[j - 1] + W - start[i0])
                i0 = j
        return float(best)

    # ── level sinyal EKG mentah ────────────────────────────────────────
    def predict_ecg(self, ecg, fs: float, batch: int = 64) -> dict:
        """EKG mentah 1-lead (fs = sampling rate ASLI) → keputusan per window, episode AF ≥ 30 s, dan ringkasan."""
        ecg = np.nan_to_num(np.asarray(ecg, np.float64))
        windows, peaks = hrv_core.signal_to_windows(ecg, fs, self.langkah)
        x50 = hrv_core.resample_signal(ecg, fs, hrv_core.FS_DEVICE)
        valid = [w for w in windows if w["ok"]]
        per_window = [{"status": "tidak_terbaca", "start_sec": w["start_sec"], "reason": w["reason"]}
                      for w in windows if not w["ok"]]
        start = np.array([w["start_sec"] for w in valid], float)
        episodes = []
        n_af = n_alarm = 0
        if valid:
            seg = np.zeros((len(valid), self.n50))
            for k, s in enumerate(start):
                e = x50[int(round(s * hrv_core.FS_DEVICE)):][:self.n50]
                seg[k, :e.size] = e
            d1, af = self.predict_windows(seg, batch)
            alarm, ep = self.episode(start, af)
            n_af, n_alarm = int(af.sum()), int(alarm.sum())
            for w, d, a, al in zip(valid, d1, af, alarm):
                ibi = np.asarray(w["ibi_ms"], np.float64)
                per_window.append({"status": "ok", "start_sec": w["start_sec"], "d1": float(d),
                                   "p_af": float(1.0 / (1.0 + np.exp(-d))), "af": bool(a), "alarm": bool(al),
                                   "heart_rate_bpm": round(60000.0 / ibi.mean(), 1)})
            for a0, a1 in ep:
                m = (start >= a0) & (start < a1)
                episodes.append({"start_sec": a0, "end_sec": a1, "duration_sec": a1 - a0, "n_windows": int(m.sum()),
                                 "d1_median": float(np.median(d1[m]))})
        per_window.sort(key=lambda r: r["start_sec"])

        dur = len(ecg) / fs
        hr = 60.0 * (len(peaks) - 1) / ((peaks[-1] - peaks[0]) / hrv_core.FS_DEVICE) if len(peaks) > 2 else None
        terbaca = self._rentang_terbaca(start)
        if not valid:
            summary = {"status": "tidak_terbaca", "reason": "tidak ada window valid"}
        elif dur < self.min_span:
            summary = {"status": "terlalu_pendek",
                       "reason": f"rekaman {dur:.0f} s; aturan episode butuh ≥ {self.min_span:.0f} s"}
        elif terbaca < self.min_span and not episodes:
            summary = {"status": "tidak_terbaca",
                       "reason": f"rentang sinyal terbaca terpanjang {terbaca:.0f} s; aturan episode butuh ≥ {self.min_span:.0f} s"}
        else:
            cid = int(bool(episodes))
            summary = {"status": "ok", "af_detected": bool(episodes), "class_id": cid, "class_name": self.labels_map[cid]}
        summary.update({
            "n_episodes": len(episodes), "af_duration_sec": float(sum(e["duration_sec"] for e in episodes)),
            "duration_sec": round(dur, 1), "n_rpeaks": int(len(peaks)), "heart_rate_bpm": round(hr, 1) if hr else None,
            "n_windows": len(windows), "n_windows_valid": len(valid), "n_windows_af": n_af, "n_windows_alarm": n_alarm,
            "longest_readable_sec": round(terbaca, 1),
        })
        return {"summary": summary, "episodes": episodes, "windows": per_window}

    # ── uji cepat setelah deploy ───────────────────────────────────────
    def uji_cepat(self) -> dict:
        """Hitung ulang d1 pada sinyal buatan dan bandingkan dengan nilai di metadata. Gagal → ValueError."""
        u = self.meta["uji_cepat"]
        tol = u["toleransi_cuda_bf16"] if self.device.type == "cuda" else u["toleransi_cpu"]
        hasil = {}
        for pola, harap in u["d1"].items():
            x = sinyal_uji(pola, hrv_core.FS_DEVICE, u["durasi_sec"])
            d1, _ = self.predict_windows(x[:self.n50 * (x.size // self.n50)].reshape(-1, self.n50))
            sel = float(np.max(np.abs(d1 - np.asarray(harap))))
            hasil[pola] = {"selisih_maks": sel, "lolos": sel <= tol}
            if sel > tol:
                raise ValueError(f"uji cepat gagal ({pola}): selisih d1 {sel:.4f} > {tol}")
        return {"lolos": True, "toleransi": tol, "device": self.device.type, "pola": hasil}
