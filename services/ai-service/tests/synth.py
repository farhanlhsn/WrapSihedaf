"""Sinyal sintetis untuk uji: PPG dan EKG 50 Hz dengan ritme yang diketahui."""
import numpy as np


def rr_series(rhythm: str, duration_sec: float, rng: np.random.Generator) -> np.ndarray:
    rr, t = [], 0.0
    while t < duration_sec + 2:
        if rhythm == "normal":      # sinus 72 bpm + aritmia sinus respirasi
            v = 0.833 + 0.04 * np.sin(2 * np.pi * 0.25 * t) + rng.normal(0, 0.015)
        elif rhythm == "af":        # tidak teratur total
            v = float(np.clip(rng.gamma(9.0, 0.7 / 9.0), 0.33, 1.5))
        elif rhythm == "tachy":     # sinus takikardia teratur 130 bpm
            v = 0.4615 + rng.normal(0, 0.004)
        elif rhythm == "fast":      # ritme teratur 175 bpm (mis. AFL 2:1 cepat)
            v = 0.343 + rng.normal(0, 0.003)
        elif rhythm == "brady":     # 50 bpm
            v = 1.2 + rng.normal(0, 0.02)
        else:
            raise ValueError(rhythm)
        rr.append(v)
        t += v
    return np.asarray(rr)


def beat_times(rhythm: str, duration_sec: float, seed: int = 0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    return np.cumsum(rr_series(rhythm, duration_sec, rng)) - 0.5


def ppg(rhythm: str, duration_sec: float = 180, fs: float = 50, seed: int = 0,
        invert: bool = False, noise: float = 0.03):
    rng = np.random.default_rng(seed + 1000)
    beats = beat_times(rhythm, duration_sec, seed)
    t = np.arange(int(duration_sec * fs)) / fs
    x = np.zeros_like(t)
    prev = None
    for b in beats:
        rr = 0.8 if prev is None else b - prev
        prev = b
        s = np.sqrt(min(1.0, rr / 0.8))
        amp = 0.55 + 0.45 * min(1.0, rr / 0.8)
        x += amp * np.exp(-0.5 * ((t - b - 0.16 * s) / (0.065 * s)) ** 2)
        x += 0.4 * amp * np.exp(-0.5 * ((t - b - 0.40 * s) / (0.11 * s)) ** 2)
    x += 0.3 * np.sin(2 * np.pi * 0.2 * t) + rng.normal(0, noise, t.size)
    adc = 30000 + 1500 * x
    if invert:
        adc = 60000 - adc
    beats_in = beats[(beats >= 0) & (beats < duration_sec)]
    return np.round(adc).astype(float), beats_in


def ecg(rhythm: str, duration_sec: float = 180, fs: float = 50, seed: int = 0):
    rng = np.random.default_rng(seed + 2000)
    beats = beat_times(rhythm, duration_sec, seed)
    t = np.arange(int(duration_sec * fs)) / fs
    x = np.zeros_like(t)
    for b in beats:
        if rhythm != "af":
            x += 0.15 * np.exp(-0.5 * ((t - b + 0.16) / 0.025) ** 2)          # P
        x += 1.0 * np.exp(-0.5 * ((t - b) / 0.012) ** 2)                      # R
        x -= 0.2 * np.exp(-0.5 * ((t - b - 0.03) / 0.012) ** 2)               # S
        x += 0.3 * np.exp(-0.5 * ((t - b - 0.28) / 0.05) ** 2)                # T
    if rhythm == "af":
        x += 0.05 * np.sin(2 * np.pi * 6.5 * t + rng.uniform(0, 6))           # gelombang f
    x += 0.1 * np.sin(2 * np.pi * 0.3 * t) + rng.normal(0, 0.02, t.size)
    return x, beats[(beats >= 0) & (beats < duration_sec)]
