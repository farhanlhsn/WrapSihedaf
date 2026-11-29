"""Enam konfigurasi AFDB-only yang belum diuji di EKG latihan fisik (paper 2, Tabel I), dari model fold v11 yang tersimpan.

v3.3 hanya menjalankan BiGRU (dua bobot) dan TCN bobot penuh. Skrip ini menjalankan sisanya dengan cara yang sama (model fold +
bias cross-fit fold-nya, `takikardia_asli.prediksi_keluarga`) tanpa mengubah folder v3.3: TCN bobot lunak, InceptionTime (dua
bobot), MiniRocket, XGBoost, SVM. Tidak ada training.

Tahap (dari root repo; keluaran di cache/publikasi/paper2/latihan_v11/):
  python publikasi/paper2/latihan_v11.py bias             bias cross-fit per (konfigurasi, ulangan); keputusan OOF di-assert sama
                                                          dengan tambahan.py
  python publikasi/paper2/latihan_v11.py fitur            fitur HRV window latihan fisik dari IBI float64 (ekstraksi v3.3 diulang;
                                                          X, M, dan metadata di-assert identik dengan cache/v3_3/jendela.npz)
  python publikasi/paper2/latihan_v11.py prediksi <kunci> paritas model fold (OOF AFDB + uji stres tersimpan) lalu prediksi window
                                                          latihan fisik. MiniRocket butuh venv dengan aeon.
  python publikasi/paper2/latihan_v11.py ringkas          alarm ≥ 120 bpm, CI subjek, selisih berpasangan vs P2 → latihan_v11.json

`tcn_f_cek` (TCN bobot penuh) hanya untuk membuktikan alur ini mengulang prediksi v3.3 yang sudah ada.
"""
import importlib.util
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "v3.3_takikardia_asli"), str(ROOT / "v3_evaluasi_robust"), str(ROOT / "v2_revisi")]
import sihedaf_cv as cv  # noqa: E402

OUT = ROOT / "cache/publikasi/paper2/latihan_v11"
CFG = {"tcn_s": ("tcn", "bawaan"), "it_s": ("inceptiontime", "bawaan"), "it_f": ("inceptiontime", "wp100"),
       "mr": ("minirocket", "bawaan"), "xgb": ("xgboost", "bawaan"), "svm": ("svm", "bawaan"), "tcn_f_cek": ("tcn", "wp100")}
V33 = {"tcn_f_cek": "v11_tcn_wp100"}                    # kunci prediksi v3.3 untuk uji paritas alur
N_REPEATS, N_PARITAS = 5, 2000
# Batas paritas terhadap keluaran tersimpan (OOF AFDB dan uji stres di r*_k*.npz): selisih probabilitas maks dan kesamaan argmax.
# Model DL dijalankan di perangkat yang mereproduksi keluaran tersimpan: TCN bobot lunak cocok di CPU (1e-6) tetapi berbeda sampai
# 7e-3 di GPU, TCN bobot penuh sebaliknya. SVM dilatih dengan scikit-learn 1.6.1 (selisih terukur ≤ 6e-4).
TOL, ARGMAX_MIN = 1e-3, 0.999


def _data():
    d = np.load(ROOT / "cache/dataset_v2_detector.npz")
    folds = np.load(ROOT / "cache/oof_robust/detector_e30_r5_s2026/folds.npz")["folds"]
    return d, folds


def _oof(model, setelan, r, folds):
    p = np.full((folds.shape[1], 3), np.nan, np.float64)
    for f in range(5):
        z = np.load(ROOT / f"cache/v11/{model}/{setelan}/r{r}_k{f}.npz")
        assert np.array_equal(z["idx"], np.flatnonzero(folds[r] == f)), (model, setelan, r, f)
        p[z["idx"]] = z["oof"]
    assert not np.isnan(p).any()
    return p


# ── bias ────────────────────────────────────────────────────────────────
def _bias_job(job):
    k, r = job
    path = OUT / f"bias_{k}_r{r}.npz"
    if not path.exists():
        d, folds = _data()
        adj, b = cv.crossfit_bias(d["y"], _oof(*CFG[k], r, folds), folds[r])
        tmp = path.with_name(path.stem + ".tmp.npz")
        np.savez(tmp, bias=b, pred=adj.argmax(1).astype(np.int8))
        tmp.replace(path)
    return k, r


def bias():
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(min(6, os.cpu_count() or 1)) as ex:
        for k, r in ex.map(_bias_job, [(k, r) for k in CFG for r in range(N_REPEATS)]):
            print("bias", k, r, flush=True)
    for k in CFG:                                        # keputusan OOF harus sama dengan tambahan.py (bila ada)
        for r in range(N_REPEATS):
            ref = ROOT / f"cache/publikasi/paper2/tambahan/{k.replace('_cek', '')}_r{r}.npz"
            if ref.exists():
                assert np.array_equal(np.load(OUT / f"bias_{k}_r{r}.npz")["pred"], np.load(ref)["pred"]), (k, r)
    print("SELESAI bias", flush=True)


# ── fitur HRV window latihan fisik ──────────────────────────────────────
def fitur():
    """Fitur HRV harus dihitung dari IBI float64 dan semua detak (X hanya memuat 30 detak pertama dalam float32), jadi ekstraksi
    v3.3 diulang dan setiap window dicocokkan dengan jendela.npz."""
    import takikardia_asli as TA
    hc = TA.hrv_core
    J = TA.muat_jendela()
    loader = {"EPFL": TA.rekaman_epfl, "Wrist": TA.rekaman_wrist, "EPHNOGRAM": TA.rekaman_ephnogram}
    F = np.zeros((len(J["ok"]), len(hc.FEATURE_NAMES)), np.float64)
    i = 0
    for s in ("EPFL", "Wrist", "EPHNOGRAM"):
        for rek in loader[s]():
            for mode, st, w, ok, _ in TA.jendela(rek):
                w = np.asarray(w, np.float64)
                assert (J["sumber"][i], J["rekaman"][i], J["mode"][i]) == (s, rek["rekaman"], mode), i
                assert J["start"][i] == st and bool(J["ok"][i]) == bool(ok) and J["n_ibi"][i] == w.size, i
                if ok:
                    xs, ms = hc.build_sequence(w)
                    assert np.array_equal(xs, J["X"][i]) and np.array_equal(ms, J["M"][i]), i
                    F[i] = hc.hrv_features(w)
                i += 1
        print(f"{s}: sampai window {i}", flush=True)
    assert i == len(J["ok"])
    OUT.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT / "fitur.npz", F=F)
    print("SELESAI fitur", flush=True)


# ── prediksi ────────────────────────────────────────────────────────────
def _impor(nama, path):
    spec = importlib.util.spec_from_file_location(nama, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _pemuat(model, mod, device):
    """Fungsi (path tanpa akhiran) → fungsi prediksi(X, M, F) → probabilitas, untuk satu model fold tersimpan."""
    if model in ("tcn", "inceptiontime"):                # sama dengan takikardia_asli._jaringan + cv.predict_dl
        import torch

        def muat(base):
            z = torch.load(base.with_suffix(".pt"), map_location="cpu", weights_only=True)
            net = mod.buat_net(z["setelan"])
            net.load_state_dict(z["state_dict"])
            net, mu, sd = net.to(device).eval(), z["mu"].numpy(), z["sd"].numpy()
            return lambda X, M, F: cv.predict_dl(net, X, M, mu, sd, device)
    elif model == "xgboost":
        from xgboost import XGBClassifier

        def muat(base):
            m = XGBClassifier()
            m.load_model(base.with_suffix(".json"))
            return lambda X, M, F: mod.prediksi(m, X, M, F, None)
    else:                                                # minirocket, svm
        import joblib

        def muat(base):
            m = joblib.load(base.with_suffix(".joblib"))
            return lambda X, M, F: mod.prediksi(m, X, M, F, None)
    return muat


def prediksi(kunci):
    model, setelan = CFG[kunci]
    path = OUT / f"kelas_{kunci}.npz"
    if path.exists():
        print("sudah ada:", path, flush=True)
        return
    mod = _impor(f"model_{model}", ROOT / "v11_model_tim" / model / "model.py")
    from bersama import data as D                        # paket v11; sys.path diatur oleh model.py
    d, _ = _data()
    Xa, Ma, Fa = d["X"], d["M"], d["F"]
    uji = D.set_uji_stres()
    device = "cpu"
    if model in ("tcn", "inceptiontime"):                # pilih perangkat yang mereproduksi keluaran tersimpan fold (0, 0)
        import torch
        base0 = ROOT / f"cache/v11/{model}/{setelan}/r0_k0"
        ref0 = np.load(base0.with_suffix(".npz"))["stres"]
        calon = (["cuda"] if torch.cuda.is_available() else []) + ["cpu"]
        beda = {dv: float(np.abs(_pemuat(model, mod, dv)(base0)(uji.X, uji.M, uji.F) - ref0).max()) for dv in calon}
        device = min(beda, key=beda.get)
        print(f"  perangkat {device} (selisih uji stres fold 0/0: {beda})", flush=True)
    muat = _pemuat(model, mod, device)
    J = np.load(ROOT / "cache/v3_3/jendela.npz")
    ok = J["ok"]
    Xl, Ml, Fl = J["X"][ok], J["M"][ok], np.load(OUT / "fitur.npz")["F"][ok]
    kelas = np.zeros((N_REPEATS * 5, int(ok.sum())), np.int8)
    par = []
    for r in range(N_REPEATS):
        b = np.load(OUT / f"bias_{kunci}_r{r}.npz")["bias"]
        for k in range(5):
            base = ROOT / f"cache/v11/{model}/{setelan}/r{r}_k{k}"
            z = np.load(base.with_suffix(".npz"))
            f = muat(base)
            idx = z["idx"][:N_PARITAS]
            pa, ps = f(Xa[idx], Ma[idx], Fa[idx]), f(uji.X, uji.M, uji.F)
            da, ds = float(np.abs(pa - z["oof"][:N_PARITAS]).max()), float(np.abs(ps - z["stres"]).max())
            sama = float(np.mean(pa.argmax(1) == z["oof"][:N_PARITAS].argmax(1)))
            par.append((da, ds, sama))
            assert max(da, ds) < TOL and sama >= ARGMAX_MIN, (kunci, r, k, da, ds, sama)
            kelas[r * 5 + k] = cv.apply_bias(f(Xl, Ml, Fl), b[k]).argmax(1)
            print(f"  {kunci} r{r} k{k}: selisih OOF {da:.1e}, uji stres {ds:.1e}, argmax sama {sama:.4f}", flush=True)
    par = np.array(par)
    if kunci in V33:                                     # alur ini harus mengulang prediksi v3.3 untuk model yang sama
        ref = np.load(ROOT / "cache/v3_3/prediksi.npz")[V33[kunci]]
        cocok = float(np.mean(kelas == ref))
        print(f"  paritas alur vs v3.3 ({V33[kunci]}): {cocok:.6f}", flush=True)
        assert ref.shape == kelas.shape and cocok >= 0.9995, cocok
    tmp = path.with_name(path.stem + ".tmp.npz")
    np.savez_compressed(tmp, kelas=kelas, paritas=par)
    tmp.replace(path)
    print(f"SELESAI {kunci}: selisih maks OOF {par[:, 0].max():.1e}, uji stres {par[:, 1].max():.1e}, "
          f"argmax sama min {par[:, 2].min():.4f}", flush=True)


# ── ringkasan ───────────────────────────────────────────────────────────
def ringkas():
    import takikardia_asli as TA
    J = TA.muat_jendela()
    ok = J["ok"]
    hr, subj, mode = J["hr"][ok], J["subjek"][ok], J["mode"][ok]
    dev, man = mode == "perangkat", mode == "manual"
    p2 = np.load(ROOT / "cache/v3_3/prediksi.npz")["v31"]
    hasil = {}
    for k in CFG:
        z = np.load(OUT / f"kelas_{k}.npz")
        K = z["kelas"].astype(np.int64)
        alarm = (K != 0).mean(0)
        row = {}
        for nama, msk in (("dev", dev), ("man", man)):
            m = msk & (hr >= 120)
            t, ci, _ = TA._boot_subjek(subj[m], alarm[m])
            row[nama] = dict(alarm=t, ci=ci.tolist(), n=int(m.sum()), subjek=int(np.unique(subj[m]).size))
        row["banding"] = TA.banding_alarm(J, K, p2, dev)
        row["paritas"] = dict(selisih_oof=float(z["paritas"][:, 0].max()), selisih_stres=float(z["paritas"][:, 1].max()),
                              argmax_sama_min=float(z["paritas"][:, 2].min()))
        hasil[k] = row
        print(f"{k:10s} dev {100 * row['dev']['alarm']:.1f}% [{100 * row['dev']['ci'][0]:.1f}, {100 * row['dev']['ci'][1]:.1f}]"
              f"  man {100 * row['man']['alarm']:.1f}%  Δ vs P2 {100 * row['banding']['delta']:+.1f}", flush=True)
    v33 = json.loads((ROOT / "cache/v3_3/ringkasan.json").read_text())["utama"]
    for k, kv in V33.items():                            # angka ringkasan harus sama dengan v3.3 untuk model pembuktian
        assert abs(hasil[k]["dev"]["alarm"] - v33[kv]["alarm"]) < 5e-4, (hasil[k]["dev"]["alarm"], v33[kv]["alarm"])
    (OUT.parent / "latihan_v11.json").write_text(json.dumps(hasil, indent=1, ensure_ascii=False))
    print("SELESAI ringkas", flush=True)


if __name__ == "__main__":
    tahap = sys.argv[1]
    if tahap == "prediksi":
        prediksi(sys.argv[2])
    else:
        {"bias": bias, "fitur": fitur, "ringkas": ringkas}[tahap]()
