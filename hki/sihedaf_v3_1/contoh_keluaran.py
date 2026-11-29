"""
contoh_keluaran.py — menjalankan paket produksi v3.1 apa adanya pada potongan rekaman AFDB, untuk contoh keluaran di
manual penggunaan (lampiran HKI). Tidak melatih atau mengubah apa pun; hanya membaca paket dan data.

Keluaran (dibaca build_contoh_ciptaan.py):
  _build/contoh.json      — hasil predict_ecg + predict_ibi apa adanya
  _build/contoh_ekg.png   — potongan EKG 50 Hz + R-peak + keputusan per window

Pemakaian (dari root repo):  python hki/sihedaf_v3_1/contoh_keluaran.py

Data: MIT-BIH Atrial Fibrillation Database (PhysioNet, ODC-BY 1.0) di ../../data/afdb. Pembaca WFDB tanpa pustaka wfdb
diambil dari v12 (atrium.baca_dat/baca_atr, dibuktikan sama dengan wfdb).
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "v2_revisi"))
sys.path.insert(0, str(REPO / "v12_shdb_atrium"))

import hrv_core                      # noqa: E402
from predictor import ECGPredictor   # noqa: E402
from atrium import baca_atr, baca_dat, baca_hea  # noqa: E402

BUILD = HERE / "_build"
AFDB = REPO / "data/afdb"
PAKET = REPO / "v3.1_kalibrasi_produksi/model_export"
DURASI = 60.0                         # detik per contoh

# (rekaman, label ritme di anotasi .atr) — ilustrasi tiap kelas: 04015 sinus, 04043 AFIB, 08378 AFL 2:1. Diambil 60 s dari
# tengah episode terpanjang. Ini contoh format keluaran, bukan bukti kinerja (kinerja: laporan v3.1, protokol v3).
CONTOH = [("04015", "(N"), ("04043", "(AFIB"), ("08378", "(AFL")]


def episode(rec, label):
    """Titik tengah (sampel) episode ritme `label` terpanjang di rekaman, jauh dari transisi ritme."""
    s, _, aux = baca_atr(AFDB / rec)
    fs, n = baca_hea(AFDB / rec)[:2]
    idx = [i for i, a in enumerate(aux) if a.startswith("(")]
    eps = [(int(s[i]), int(s[idx[j + 1]]) if j + 1 < len(idx) else n) for j, i in enumerate(idx) if aux[i] == label]
    a, b = max(eps, key=lambda e: e[1] - e[0])
    if (b - a) / fs < 2 * DURASI:
        raise ValueError(f"{rec}: episode {label} terpanjang hanya {(b - a) / fs:.0f} s")
    return (a + b) // 2, fs


def main():
    BUILD.mkdir(exist_ok=True)
    P = ECGPredictor(str(PAKET), name="sihedaf_v3_1", device="cpu")
    hasil = {"versi": P.meta["version"], "weights_sha256": P.meta["weights_sha256"],
             "class_bias": P.meta["class_bias"], "contoh": []}
    potongan = []
    for rec, label in CONTOH:
        x, fs = baca_dat(AFDB / rec, kanal=0)
        i0, _ = episode(rec, label)
        seg = x[i0:i0 + int(DURASI * fs)]
        seg = np.nan_to_num(seg)
        out = P.predict_ecg(seg, fs=fs)
        hasil["contoh"].append({"rekaman": rec, "label_anotasi": label.lstrip("("), "fs_asli": fs,
                                "mulai_detik_rekaman": round(i0 / fs, 1), "keluaran": out})
        potongan.append((rec, label.lstrip("("), seg, fs, out))
        s = out["summary"]
        print(f"{rec} {label:6s} → {s['class_name']:28s} conf {s['confidence']:.2f}  HR {s['heart_rate_bpm']}  "
              f"valid {s['n_windows_valid']}/{s['n_windows']}")

    # Uji cepat dari BACKEND.md (IBI dalam ms) + contoh status tidak terbaca + contoh salah satuan
    hasil["predict_ibi_normal"] = P.predict_ibi([800, 810, 790, 805, 800, 795, 810])
    hasil["predict_ibi_tidak_terbaca"] = P.predict_ibi([800, 150, 2500, 790, 805])
    try:
        P.predict_ibi([0.80, 0.81, 0.79, 0.80, 0.80])
    except ValueError as e:
        hasil["predict_ibi_detik"] = f"ValueError: {e}"
    # Latensi CPU: satu panggilan predict_ecg untuk 60 s (11 window), diulang; median per window
    import platform
    import time

    import torch
    rec, _, seg, fs, _ = potongan[0]
    P.predict_ecg(seg, fs=fs)                                           # pemanasan
    t = []
    for _ in range(20):
        t0 = time.perf_counter()
        P.predict_ecg(seg, fs=fs)
        t.append(time.perf_counter() - t0)
    n_win = hasil["contoh"][0]["keluaran"]["summary"]["n_windows"]
    hasil["latensi"] = {"ms_per_panggilan_60s": 1000 * float(np.median(t)),
                        "ms_per_window": 1000 * float(np.median(t)) / n_win, "n_window": n_win,
                        "cpu": nama_cpu(), "torch_threads": torch.get_num_threads(),
                        "python": platform.python_version(), "torch": torch.__version__,
                        "numpy": np.__version__, "scipy": __import__("scipy").__version__}
    print("latensi →", hasil["latensi"])
    print("predict_ibi normal  →", hasil["predict_ibi_normal"]["class_name"])
    print("predict_ibi buruk   →", hasil["predict_ibi_tidak_terbaca"])
    print("predict_ibi detik   →", hasil["predict_ibi_detik"])

    (BUILD / "contoh.json").write_text(json.dumps(hasil, indent=2, ensure_ascii=False))
    gambar(potongan)


def nama_cpu():
    import platform
    try:
        for baris in Path("/proc/cpuinfo").read_text().splitlines():
            if baris.startswith("model name"):
                return baris.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or platform.machine()


def gambar(potongan):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    sys.path.insert(0, str(REPO / "tools"))
    from report_fonts import font_path
    font_manager.fontManager.addfont(font_path("regular"))
    plt.rcParams["font.family"] = font_manager.FontProperties(fname=font_path("regular")).get_name()

    warna = {"Normal": "#1baf7a", "AFIB": "#eb6834", "AFL": "#2a78d6"}
    fig, axes = plt.subplots(len(potongan), 1, figsize=(7.2, 1.75 * len(potongan)), sharex=True)
    for ax, (rec, label, seg, fs, out) in zip(axes, potongan):
        x50 = hrv_core.resample_signal(seg, fs)
        pk = hrv_core.detect_rpeaks(x50, hrv_core.FS_DEVICE)
        t = np.arange(x50.size) / hrv_core.FS_DEVICE
        m = t < 20.0                                                   # tampilkan 20 s pertama
        lo, hi = np.percentile(x50[m], [0.5, 99.5])
        rng = hi - lo
        ax.plot(t[m], x50[m], color="#172B43", lw=0.7)
        pk = pk[pk / hrv_core.FS_DEVICE < 20.0]
        ax.plot(pk / hrv_core.FS_DEVICE, np.full(pk.size, hi + 0.12 * rng), "v", ms=3.2, color="#172B43",
                label="waktu R-peak terdeteksi")
        koma = lambda v: f"{v:.2f}".replace(".", ",")                  # noqa: E731
        for w in out["windows"]:                                       # window tidak tumpang tindih: 0–10 s, 10–20 s
            if w["start_sec"] not in (0.0, 10.0) or w.get("status") != "ok":
                continue
            k = w["class_name"].split()[0]
            y0 = lo - 0.32 * rng
            ax.add_patch(matplotlib.patches.Rectangle((w["start_sec"] + 0.1, y0), 9.8, 0.2 * rng, color=warna[k]))
            ax.text(w["start_sec"] + 5, y0 + 0.1 * rng, f"window {w['start_sec']:.0f}–{w['start_sec'] + 10:.0f} s: "
                    f"{k} {koma(w['confidence'])}", ha="center", va="center", fontsize=6.5, color="white")
        ax.set_ylim(lo - 0.36 * rng, hi + 0.25 * rng)
        s = out["summary"]
        ax.set_title(f"Rekaman {rec} (anotasi: {label}) → ringkasan 60 s: {s['class_name'].split()[0]} "
                     f"({koma(s['confidence'])}), {s['heart_rate_bpm']:.0f} bpm", fontsize=8, loc="left")
        ax.set_yticks([])
        ax.tick_params(labelsize=7)
        for sp in ("top", "right", "left"):
            ax.spines[sp].set_visible(False)
    axes[-1].xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",")))
    axes[-1].set_xlabel("waktu (detik), sinyal setelah resampling ke 50 Hz", fontsize=7.5)
    fig.tight_layout()
    fig.savefig(BUILD / "contoh_ekg.png", dpi=200)
    print("gambar →", BUILD / "contoh_ekg.png")


if __name__ == "__main__":
    main()
