"""
contoh_keluaran.py — menjalankan paket v16.10 (S1 = D-1 + episode AF ≥ 30 s) apa adanya pada potongan rekaman AFDB, untuk
contoh keluaran di manual penggunaan (lampiran HKI). Tidak melatih atau mengubah apa pun; hanya membaca paket dan data.

Keluaran (dibaca build_contoh_ciptaan.py):
  _build/contoh.json      — hasil predict_ecg apa adanya + contoh status + latensi + ringkasan lapisan model
  _build/contoh_ekg.png   — potongan EKG 50 Hz + R-peak + keputusan per window

Pemakaian (dari root repo):  python hki/sihedaf_v16_10/contoh_keluaran.py

Data: MIT-BIH Atrial Fibrillation Database (PhysioNet, ODC-BY 1.0) di ../../data/afdb. Pemilihan potongan (tengah episode
terpanjang tiap irama) dan pembaca WFDB memakai fungsi yang sama dengan hki/sihedaf_v3_1/contoh_keluaran.py.
"""
import importlib.util
import json
import platform
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PAKET_DIR = REPO / "v16.10_paket_deteksi_af"
sys.path[:0] = [str(PAKET_DIR), str(REPO / "v2_revisi"), str(REPO / "v12_shdb_atrium")]

import hrv_core                      # noqa: E402
import predictor_af as PA            # noqa: E402
from atrium import baca_dat          # noqa: E402

_spec = importlib.util.spec_from_file_location("contoh_keluaran_v3_1", HERE.parent / "sihedaf_v3_1/contoh_keluaran.py")
CK31 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(CK31)       # episode(), nama_cpu(), CONTOH, AFDB, DURASI (tidak menjalankan main)

BUILD = HERE / "_build"
PAKET = PAKET_DIR / "model_export"
# Keputusan yang diharapkan per contoh. 08378 = AFL 2:1 cepat teratur: batasan yang sudah diketahui (terlewat), sengaja
# ditampilkan di manual. Bila salah satu berubah, skrip gagal supaya teks manual diperiksa ulang.
HARAP = {"04015": False, "04043": True, "08378": False}


def lapisan_model(P):
    """Jumlah parameter dan ukuran keluaran tiap bagian Net1D untuk satu window (dihitung, bukan diketik)."""
    import torch
    m = P.model
    bentuk = {}
    kait = [mod.register_forward_hook(lambda _m, _i, o, n=n: bentuk.__setitem__(n, list(o.shape[1:])))
            for n, mod in [("first_conv", m.first_conv), ("dense", m.dense)]
            + [(f"stage_{i}", s) for i, s in enumerate(m.stage_list)]]
    with torch.no_grad():
        _, fitur = m(torch.zeros(1, 1, int(P.pre["n_model"])))
    for k in kait:
        k.remove()
    n = lambda mod: int(sum(p.numel() for p in mod.parameters()))        # noqa: E731
    return {"total": n(m), "first_conv": n(m.first_conv), "dense": n(m.dense), "fitur": int(fitur.shape[1]),
            "tahap": [{"parameter": n(s), "blok": len(s.block_list), "keluaran": bentuk[f"stage_{i}"]}
                      for i, s in enumerate(m.stage_list)],
            "keluaran_first_conv": bentuk["first_conv"], "keluaran_dense": bentuk["dense"]}


def main():
    BUILD.mkdir(exist_ok=True)
    P = PA.AFPredictor(str(PAKET), device="cpu")
    uji = P.uji_cepat()
    hasil = {"versi": P.meta["version"], "weights_sha256": P.meta["model"]["weights_sha256"],
             "kode_sha256": P.meta["model"]["kode_sha256"], "ambang_d1": P.ambang, "episode_min_sec": P.min_span,
             "uji_cepat": uji, "lapisan": lapisan_model(P), "contoh": []}
    potongan = []
    for rec, label in CK31.CONTOH:
        x, fs = baca_dat(CK31.AFDB / rec, kanal=0)
        i0, _ = CK31.episode(rec, label)
        seg = np.nan_to_num(x[i0:i0 + int(CK31.DURASI * fs)])
        out = P.predict_ecg(seg, fs=fs)
        s = out["summary"]
        assert s["status"] == "ok" and s["af_detected"] == HARAP[rec], (rec, s)
        hasil["contoh"].append({"rekaman": rec, "label_anotasi": label.lstrip("("), "fs_asli": fs,
                                "mulai_detik_rekaman": round(i0 / fs, 1), "keluaran": out})
        potongan.append((rec, label.lstrip("("), seg, fs, out))
        print(f"{rec} {label:6s} → AF {str(s['af_detected']):5s} episode {s['n_episodes']}  HR {s['heart_rate_bpm']}  "
              f"window AF {s['n_windows_af']}/{s['n_windows_valid']}")

    # contoh status (untuk tabel penanganan status di manual)
    rec, _, seg, fs, _ = potongan[1]
    hasil["status_terlalu_pendek"] = P.predict_ecg(seg[:int(20 * fs)], fs=fs)["summary"]
    hasil["status_tidak_terbaca"] = P.predict_ecg(np.zeros(int(60 * fs)), fs=fs)
    hasil["status_tidak_terbaca"]["windows"] = hasil["status_tidak_terbaca"]["windows"][:1]
    assert hasil["status_terlalu_pendek"]["status"] == "terlalu_pendek"
    assert hasil["status_tidak_terbaca"]["summary"]["status"] == "tidak_terbaca"

    # latensi CPU: satu panggilan predict_ecg untuk 60 s (11 window), termasuk deteksi puncak R dan praproses
    import torch
    P.predict_ecg(seg, fs=fs)
    t = []
    for _ in range(10):
        t0 = time.perf_counter()
        P.predict_ecg(seg, fs=fs)
        t.append(time.perf_counter() - t0)
    n_win = potongan[1][4]["summary"]["n_windows"]
    hasil["latensi"] = {"ms_per_panggilan_60s": 1000 * float(np.median(t)),
                        "ms_per_window": 1000 * float(np.median(t)) / n_win, "n_window": n_win,
                        "cpu": CK31.nama_cpu(), "torch_threads": torch.get_num_threads(),
                        "python": platform.python_version(), "torch": torch.__version__,
                        "numpy": np.__version__, "scipy": __import__("scipy").__version__}
    print("latensi →", hasil["latensi"])
    (BUILD / "contoh.json").write_text(json.dumps(hasil, indent=2, ensure_ascii=False))
    gambar(potongan, P.ambang)


def gambar(potongan, ambang):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    sys.path.insert(0, str(REPO / "tools"))
    from report_fonts import font_path
    font_manager.fontManager.addfont(font_path("regular"))
    plt.rcParams["font.family"] = font_manager.FontProperties(fname=font_path("regular")).get_name()

    warna = {False: "#1baf7a", True: "#eb6834"}
    koma = lambda v, d=1: f"{v:.{d}f}".replace(".", ",").replace("-", "−")          # noqa: E731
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
        ax.plot(pk / hrv_core.FS_DEVICE, np.full(pk.size, hi + 0.12 * rng), "v", ms=3.2, color="#172B43")
        for w in out["windows"]:                                       # window tidak tumpang tindih: 0–10 s, 10–20 s
            if w["start_sec"] not in (0.0, 10.0) or w.get("status") != "ok":
                continue
            y0 = lo - 0.32 * rng
            ax.add_patch(matplotlib.patches.Rectangle((w["start_sec"] + 0.1, y0), 9.8, 0.2 * rng, color=warna[w["af"]]))
            ax.text(w["start_sec"] + 5, y0 + 0.1 * rng, f"window {w['start_sec']:.0f}–{w['start_sec'] + 10:.0f} s: "
                    f"d1 = {koma(w['d1'])} → {'AF' if w['af'] else 'bukan AF'}", ha="center", va="center", fontsize=6.5,
                    color="white")
        ax.set_ylim(lo - 0.36 * rng, hi + 0.25 * rng)
        s = out["summary"]
        kep = f"episode AF {s['af_duration_sec']:.0f} s" if s["af_detected"] else "tidak ada episode AF"
        ax.set_title(f"Rekaman {rec} (anotasi: {label}) → ringkasan 60 s: {kep}, {s['heart_rate_bpm']:.0f} bpm",
                     fontsize=8, loc="left")
        ax.set_yticks([])
        ax.tick_params(labelsize=7)
        for sp in ("top", "right", "left"):
            ax.spines[sp].set_visible(False)
    axes[-1].xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",")))
    axes[-1].set_xlabel(f"waktu (detik), sinyal setelah resampling ke 50 Hz; window AF bila d1 > {koma(ambang, 0)}",
                        fontsize=7.5)
    fig.tight_layout()
    fig.savefig(BUILD / "contoh_ekg.png", dpi=200)
    print("gambar →", BUILD / "contoh_ekg.png")


if __name__ == "__main__":
    main()
