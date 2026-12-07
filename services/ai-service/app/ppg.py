"""
Detektor denyut untuk sinyal PPG (wristband SiHEDAF, 50 Hz).

Model WrapSihedaf v3.1 menerima urutan interval antar-detak (IBI, ms). Untuk EKG,
paket resminya memakai `hrv_core.detect_rpeaks` (Pan-Tompkins, mencari kompleks QRS).
Gelombang PPG tidak punya QRS, jadi di sini detak dicari dari bentuk gelombang
denyut, lalu IBI-nya diproses dengan aturan window/kualitas yang SAMA persis
dengan hrv_core (window 10 s, geser 5 s, cek fisiologis, sekuens 30 detak).

Langkah:
1. Clip artefak ekstrem, bandpass 0,5–4 Hz untuk menemukan tiap denyut
   (gelombang dikrotik teredam sehingga satu denyut = satu puncak).
2. Polaritas otomatis: naik sistolik lebih curam daripada turunnya. Sensor
   reflektansi yang mengirim nilai ADC terbalik tetap terbaca.
3. Ambang prominensi adaptif per potongan 10 s, jarak minimum 250 ms (240 bpm).
4. Titik acuan detak dipindah ke kemiringan naik maksimum (sinyal 0,5–8 Hz)
   sebelum puncak, + interpolasi parabolik sub-sampel. Titik ini paling stabil
   untuk pulse-rate variability.

Return: posisi detak dalam satuan SAMPEL (float), sama seperti detect_rpeaks.
"""
import numpy as np
from scipy import signal as sps

MIN_DISTANCE_SEC = 0.25


def _bandpass(x: np.ndarray, fs: float, low: float, high: float) -> np.ndarray:
    nyq = fs / 2.0
    high = min(high, 0.8 * nyq)
    b, a = sps.butter(2, [low / nyq, high / nyq], btype="band")
    return sps.filtfilt(b, a, x)


def _parabolic_offset(v: np.ndarray, p: int) -> float:
    if 0 < p < v.size - 1:
        y0, y1, y2 = v[p - 1], v[p], v[p + 1]
        den = y0 - 2 * y1 + y2
        off = 0.5 * (y0 - y2) / den if den != 0 else 0.0
        return float(np.clip(off, -0.5, 0.5))
    return 0.0


def detect_pulse_peaks(ppg, fs: float, chunk_sec: float = 10.0) -> np.ndarray:
    x = np.nan_to_num(np.asarray(ppg, dtype=np.float64).ravel())
    if x.size < int(2 * fs) or np.ptp(x) == 0:
        return np.array([], dtype=np.float64)

    lo, hi = np.percentile(x, [0.5, 99.5])
    x = np.clip(x, lo, hi)

    beat = _bandpass(x, fs, 0.5, 4.0)    # untuk menemukan denyut
    wide = _bandpass(x, fs, 0.5, 8.0)    # untuk titik acuan yang tajam
    slope = np.gradient(wide)

    # Polaritas: sisi naik denyut (sistolik) lebih curam daripada sisi turun.
    if abs(np.percentile(slope, 1)) > abs(np.percentile(slope, 99)):
        beat, wide, slope = -beat, -wide, -slope

    min_dist = max(1, int(round(MIN_DISTANCE_SEC * fs)))
    n_chunk = max(1, int(round(chunk_sec * fs)))
    prom_thr = np.empty_like(beat)
    for s in range(0, beat.size, n_chunk):
        seg = beat[s:s + n_chunk]
        amp = np.percentile(seg, 95) - np.percentile(seg, 5)
        prom_thr[s:s + n_chunk] = 0.25 * amp

    cand, props = sps.find_peaks(beat, distance=min_dist, prominence=0)
    if cand.size == 0:
        return np.array([], dtype=np.float64)
    cand = cand[props["prominences"] >= prom_thr[cand]]
    if cand.size == 0:
        return np.array([], dtype=np.float64)

    # Titik acuan: kemiringan naik maksimum dalam 300 ms sebelum puncak.
    back = max(1, int(round(0.30 * fs)))
    peaks = []
    for c in cand:
        s = max(0, c - back)
        seg = slope[s:c + 1]
        if seg.size == 0 or seg.max() <= 0:
            peaks.append(c + _parabolic_offset(beat, c))
            continue
        p = s + int(np.argmax(seg))
        peaks.append(p + _parabolic_offset(slope, p))

    peaks = np.unique(np.round(np.asarray(peaks), 3))
    keep = np.concatenate(([True], np.diff(peaks) >= MIN_DISTANCE_SEC * fs))
    return peaks[keep]


# ── Kualitas sinyal (hanya jalur PPG) ─────────────────────────────────
# Derau acak juga punya "puncak" dengan jarak fisiologis, dan urutan acak itu
# terlihat seperti AF bagi model. Window baru dinilai bila (1) energinya
# terkumpul di pita denyut 0,5–8 Hz dan (2) bentuk tiap denyut mirip templat
# denyut rekaman itu (ide sama dengan SQI templat QRS di WrapSihedaf v3.4/v16.8).
MIN_BAND_RATIO = 0.6
MIN_TEMPLATE_CORR = 0.8


def beat_template_corr(ppg, peaks: np.ndarray, fs: float) -> np.ndarray:
    """Korelasi Pearson tiap denyut (-0,2…+0,5 s dari titik acuan) ke templat median."""
    x = np.nan_to_num(np.asarray(ppg, dtype=np.float64).ravel())
    corr = np.zeros(len(peaks))
    if len(peaks) < 3 or x.size < int(2 * fs) or np.ptp(x) == 0:
        return corr
    wide = _bandpass(x, fs, 0.5, 8.0)
    if abs(np.percentile(np.gradient(wide), 1)) > abs(np.percentile(np.gradient(wide), 99)):
        wide = -wide
    pre, post = int(round(0.2 * fs)), int(round(0.5 * fs))
    segs, idx = [], []
    for i, p in enumerate(np.round(peaks).astype(int)):
        if p - pre >= 0 and p + post < wide.size:
            seg = wide[p - pre:p + post + 1]
            sd = seg.std()
            if sd > 0:
                segs.append((seg - seg.mean()) / sd)
                idx.append(i)
    if len(segs) < 3:
        return corr
    segs = np.asarray(segs)
    tpl = np.median(segs, axis=0)
    tpl = (tpl - tpl.mean()) / (tpl.std() or 1.0)
    corr[idx] = segs @ tpl / segs.shape[1]
    return corr


def band_ratio(ppg, fs: float) -> float:
    """Porsi daya spektrum di 0,5–8 Hz (denyut + harmoniknya) dibanding 0,5 Hz–(0,8 × Nyquist)."""
    x = np.nan_to_num(np.asarray(ppg, dtype=np.float64).ravel())
    if x.size < int(2 * fs) or np.ptp(x) == 0:
        return 0.0
    f, pxx = sps.welch(x - x.mean(), fs=fs, nperseg=min(x.size, int(4 * fs)))
    total = pxx[(f >= 0.5) & (f <= 0.8 * fs / 2)].sum()
    cardiac = pxx[(f >= 0.5) & (f <= 8.0)].sum()
    return float(cardiac / total) if total > 0 else 0.0


def window_sqi(ppg, peaks: np.ndarray, fs: float, window_sec: float):
    """Fungsi (start_sec) → (ok, alasan) untuk dipasang di atas window_quality hrv_core."""
    x = np.asarray(ppg, dtype=np.float64)
    corr = beat_template_corr(x, peaks, fs)
    t = np.asarray(peaks) / fs

    def check(start_sec: float):
        i0, i1 = int(round(start_sec * fs)), int(round((start_sec + window_sec) * fs))
        ratio = band_ratio(x[i0:i1], fs)
        if ratio < MIN_BAND_RATIO:
            return False, f"kualitas sinyal PPG rendah (energi denyut {ratio:.2f})"
        sel = corr[(t >= start_sec) & (t < start_sec + window_sec)]
        med = float(np.median(sel)) if sel.size else 0.0
        if med < MIN_TEMPLATE_CORR:
            return False, f"bentuk denyut PPG tidak konsisten (korelasi {med:.2f})"
        return True, "ok"

    return check
