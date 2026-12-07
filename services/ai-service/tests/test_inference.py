import numpy as np
import pytest
from fastapi.testclient import TestClient

import hrv_core
from app.inference import Analyzer, SIHEDAF_DIR
from app.main import app
from app.ppg import detect_pulse_peaks
from tests import synth

MODEL_DIR = SIHEDAF_DIR / "model_export"


@pytest.fixture(scope="module")
def analyzer():
    return Analyzer(MODEL_DIR, "sihedaf_v3_1")


def test_model_loads_with_checksum_and_bias(analyzer):
    info = analyzer.model_info
    assert info["version"] == "3.1"
    assert info["class_bias"] == [0.0, -0.5, -4.5]
    assert info["weights_sha256"].startswith("1a602bb0")


def test_backend_md_quick_check(analyzer):
    # BACKEND.md bagian 4: uji cepat setelah deploy → Normal
    r = analyzer.predictor.predict_ibi([800, 810, 790, 805, 800, 795, 810])
    assert r["class_name"] == "Normal"


@pytest.mark.parametrize("rhythm", ["normal", "af", "tachy", "fast", "brady"])
@pytest.mark.parametrize("invert", [False, True])
def test_ppg_peak_detection_matches_truth(rhythm, invert):
    x, truth = synth.ppg(rhythm, 60, invert=invert, seed=3)
    peaks = detect_pulse_peaks(x, 50)
    assert abs(len(peaks) - len(truth)) <= max(2, 0.02 * len(truth))
    ibi = np.diff(peaks) / 50 * 1000
    true_ibi = np.diff(truth) * 1000
    n = min(len(ibi), len(true_ibi))
    # median absolute IBI error stays under one 50 Hz sample (20 ms)
    assert np.median(np.abs(ibi[:n] - true_ibi[:n])) < 20


@pytest.mark.parametrize("invert", [False, True])
def test_ppg_normal_rhythm_is_normal(analyzer, invert):
    x, _ = synth.ppg("normal", 180, invert=invert, seed=1)
    r = analyzer.analyze_signal(x, 50, "ppg")
    assert r["status"] == "ok"
    assert r["class_id"] == 0, r
    assert r["n_windows_valid"] >= 30
    assert 65 < r["heart_rate_bpm"] < 80


def test_ppg_af_rhythm_is_afib(analyzer):
    x, _ = synth.ppg("af", 180, seed=2)
    r = analyzer.analyze_signal(x, 50, "ppg")
    assert r["status"] == "ok"
    assert r["class_id"] == 1, r
    assert r["confidence"] > 0.5


def test_fast_regular_rhythm_passes_quality_gate(analyzer):
    x, _ = synth.ppg("fast", 60, seed=13)
    r = analyzer.analyze_signal(x, 50, "ppg")
    assert r["status"] == "ok" and r["n_windows_valid"] == r["n_windows"], r


def test_regular_tachycardia_is_flagged(analyzer):
    x, _ = synth.ppg("tachy", 60, seed=4)
    r = analyzer.analyze_signal(x, 50, "ppg")
    assert "takikardia_teratur" in r["warnings"]


def test_ecg_path_uses_official_predictor(analyzer):
    x, _ = synth.ecg("normal", 120, seed=5)
    assert analyzer.analyze_signal(x, 50, "ecg")["class_id"] == 0
    x, _ = synth.ecg("af", 120, seed=6)
    assert analyzer.analyze_signal(x, 50, "ecg")["class_id"] == 1


def test_window_logic_is_identical_to_predict_ecg(analyzer):
    # Jalur PPG memakai _windows_from_peaks; dengan detektor EKG resmi hasilnya
    # harus identik dengan ECGPredictor.predict_ecg (tidak ada skew logika window).
    x, _ = synth.ecg("af", 90, seed=7)
    official = analyzer.predictor.predict_ecg(x, 50)
    peaks = hrv_core.detect_rpeaks(x, 50)
    ours = analyzer._predict_windows(analyzer._windows_from_peaks(x.size, peaks), peaks, x.size / 50)
    assert ours["summary"] == official["summary"]
    assert ours["windows"] == official["windows"]


def test_resampled_input(analyzer):
    x, _ = synth.ppg("normal", 120, fs=100, seed=8)
    r = analyzer.analyze_signal(x, 100, "ppg")
    assert r["class_id"] == 0


def test_too_short_or_flat_is_unreadable(analyzer):
    assert analyzer.analyze_signal(np.full(100, 512.0), 50, "ppg")["status"] == "tidak_terbaca"
    assert analyzer.analyze_signal(np.full(9000, 512.0), 50, "ppg")["status"] == "tidak_terbaca"
    assert analyzer.analyze_signal(np.random.default_rng(0).normal(0, 1, 120), 50, "ppg")["status"] == "tidak_terbaca"


@pytest.mark.parametrize("seed", range(20))
def test_pure_noise_never_raises_an_alarm(analyzer, seed):
    rng = np.random.default_rng(seed)
    white = rng.normal(30000, 800, 9000)
    walk = 30000 + np.cumsum(rng.normal(0, 40, 9000))
    for x in (white, walk):
        r = analyzer.analyze_signal(x, 50, "ppg")
        assert r["status"] == "tidak_terbaca", r


@pytest.mark.parametrize("rhythm,expected", [("normal", 0), ("af", 1)])
def test_noisy_ppg_still_readable(analyzer, rhythm, expected):
    x, _ = synth.ppg(rhythm, 180, seed=11, noise=0.12)
    r = analyzer.analyze_signal(x, 50, "ppg")
    assert r["status"] == "ok" and r["class_id"] == expected, r
    assert r["n_windows_valid"] >= 25


def test_artifact_segment_only_drops_its_windows(analyzer):
    x, _ = synth.ppg("normal", 180, seed=12)
    rng = np.random.default_rng(12)
    x[3000:4500] = rng.normal(30000, 3000, 1500)   # 30 s gerakan tangan
    r = analyzer.analyze_signal(x, 50, "ppg")
    assert r["status"] == "ok" and r["class_id"] == 0
    bad = [w for w in r["windows"] if w["status"] != "ok"]
    assert 4 <= len(bad) <= 10
    assert all(45 <= w["start_sec"] <= 95 for w in bad)


def test_api_health_and_predict():
    with TestClient(app) as client:
        h = client.get("/health").json()
        assert h["status"] == "ok" and h["model"]["version"] == "3.1"

        x, _ = synth.ppg("af", 60, seed=9)
        r = client.post("/predict", json={"raw_ppg": x.tolist(), "sampling_rate": 50})
        assert r.status_code == 200
        body = r.json()
        assert body["status"] == "ok" and body["class_id"] == 1
        assert body["model"]["version"] == "3.1"

        r = client.post("/predict", json={"ibi_ms": [800, 810, 790, 805, 800, 795, 810]})
        assert r.json()["class_name"] == "Normal"

        assert client.post("/predict", json={"ibi_ms": [0.8, 0.81, 0.79, 0.8, 0.8]}).status_code == 422
        assert client.post("/predict", json={}).status_code == 422
