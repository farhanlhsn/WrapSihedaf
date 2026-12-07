"""v18 — pemilihan bias P2 yang nested (rancangan dikunci di RANCANGAN.md, 29 November 2026).

Model pasangan: untuk ulangan r dan pasangan fold {j, k}, MicroTransformer resep v3 dilatih pada fold di luar {j, k} lalu memprediksi
fold j dan k. Bias nested fold uji k dipilih dari prediksi fold j ≠ k oleh model pasangan {j, k} (tidak pernah melihat pasien fold k),
lalu diterapkan ke OOF standar v3 fold k. Training, data, fold, dan pemilihan bias diimpor dari v3 (`sihedaf_cv`), tidak disalin.

Jalankan dari root repo (GPU disarankan; bisa dilanjutkan):
  python v18_bias_nested/bias_nested.py paritas     # uji paritas training (ulangan 0, fold 0)
  python v18_bias_nested/bias_nested.py latih       # 50 model pasangan → cache/v18/pasangan/
  python v18_bias_nested/bias_nested.py evaluasi    # → cache/v18/ringkasan.json
"""
import json
import sys
import time
from itertools import combinations
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path[:0] = [str(REPO / "v3_evaluasi_robust"), str(REPO / "v2_revisi")]
import sihedaf_cv as cv  # noqa: E402

DATA = REPO / "cache/dataset_v2_detector.npz"
OOFD = REPO / "cache/oof_robust/detector_e30_r5_s2026"
OUT = REPO / "cache/v18"
SEED, N_REP, N_BOOT = 2026, 5, 2000
KWARGS = dict(input_dim=2, d_model=32, nhead=2, dim_ff=64, num_classes=3, dropout=0.1)      # = MODEL_KWARGS v3
HP = dict(epochs=30, batch_size=256, lr=1e-3, weight_decay=1e-4)                              # = EvalConfig v3


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def data():
    z = np.load(DATA)
    folds = np.load(OOFD / "folds.npz")["folds"]
    X, M, y, rec = z["X"], z["M"], z["y"], z["records"].astype(str)
    ibi = np.where(M > 0, X[..., 0], np.nan)
    hr = 60000.0 / np.nanmean(ibi, axis=1)
    return dict(X=X, M=M, y=y, rec=rec, folds=folds, hr=hr)


def device():
    import torch
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def latih_prediksi(D, tr, te, seed):
    net, mu, sd, _ = cv.train_dl("MicroTransformer", KWARGS, D["X"][tr], D["M"][tr], D["y"][tr], seed=seed, device=device(), **HP)
    return cv.predict_dl(net, D["X"][te], D["M"][te], mu, sd, device())


def paritas():
    D = data()
    f = D["folds"][0]
    tr, te = np.flatnonzero(f != 0), np.flatnonzero(f == 0)
    t0 = time.perf_counter()
    p = latih_prediksi(D, tr, te, SEED + 100 * 0 + 0)
    ref = np.load(OOFD / "MicroTransformer_r0.npz")["oof"][te]
    sama = float((p.argmax(1) == ref.argmax(1)).mean())
    dp = float(np.abs(p - ref).mean())
    hasil = dict(argmax_sama=sama, rata_abs_dp=dp, lolos=bool(sama >= 0.99 and dp < 0.01), detik=time.perf_counter() - t0)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "paritas.json").write_text(json.dumps(hasil, indent=1))
    log("paritas:", hasil)
    return hasil


def latih():
    par = json.loads((OUT / "paritas.json").read_text())
    assert par["lolos"], f"uji paritas gagal: {par}"
    D = data()
    (OUT / "pasangan").mkdir(parents=True, exist_ok=True)
    for r in range(N_REP):
        f = D["folds"][r]
        for j, k in combinations(range(5), 2):
            path = OUT / "pasangan" / f"r{r}_j{j}_k{k}.npz"
            if path.exists():
                continue
            tr = np.flatnonzero((f != j) & (f != k))
            te = np.flatnonzero((f == j) | (f == k))
            t0 = time.perf_counter()
            p = latih_prediksi(D, tr, te, SEED + 100 * r + 10 * j + k)
            tmp = path.with_name(path.stem + ".tmp.npz")
            np.savez(tmp, idx=te, prob=p.astype(np.float32))
            tmp.replace(path)
            log(f"r{r} pasangan ({j},{k}) selesai, {time.perf_counter() - t0:.0f} s")
    log("latih selesai")


def bias_nested(D, r):
    """OOF standar ulangan r dengan bias nested per fold; return (prob, bias (5, 3))."""
    f, y = D["folds"][r], D["y"]
    oof = np.load(OOFD / f"MicroTransformer_r{r}.npz")["oof"]
    pas = {}
    for j, k in combinations(range(5), 2):
        z = np.load(OUT / "pasangan" / f"r{r}_j{j}_k{k}.npz")
        pas[(j, k)] = dict(zip(z["idx"].tolist(), range(len(z["idx"])))), z["prob"], z["idx"]
    adj = np.empty_like(oof)
    biases = []
    for k in range(5):
        idx_in, prob_in = [], []
        for j in range(5):
            if j == k:
                continue
            _, prob, idx = pas[tuple(sorted((j, k)))]
            m = f[idx] == j                              # prediksi model pasangan {j, k} untuk fold j
            idx_in.append(idx[m])
            prob_in.append(prob[m])
        idx_in, prob_in = np.concatenate(idx_in), np.concatenate(prob_in)
        assert not np.any(f[idx_in] == k) and len(np.unique(idx_in)) == int((f != k).sum())
        b = cv.fit_class_bias(y[idx_in], prob_in)
        te = f == k
        adj[te] = cv.apply_bias(oof[te], b)
        biases.append(b)
    return adj, np.array(biases)


def evaluasi():
    D = data()
    y, rec = D["y"], D["rec"]
    pats = np.unique(rec)
    strata = cv.patient_strata(y, rec, pats)
    W = cv.bootstrap_weights(strata, N_BOOT, seed=SEED)                 # resample sama dengan v3
    pred = {"lama": [], "nested": []}
    bias = {"lama": [], "nested": []}
    for r in range(N_REP):
        oof = np.load(OOFD / f"MicroTransformer_r{r}.npz")["oof"]
        a, b = cv.crossfit_bias(y, oof, D["folds"][r])
        pred["lama"].append(a.argmax(1)); bias["lama"].append(b)
        a, b = bias_nested(D, r)
        pred["nested"].append(a.argmax(1)); bias["nested"].append(b)
    cms = {k: np.stack([cv.patient_cms(y, p, rec, pats) for p in v]) for k, v in pred.items()}
    boot = {k: cv.boot_metrics(c, W) for k, c in cms.items()}
    point = {k: cv.point_metrics(c) for k, c in cms.items()}
    out = {"metrik": {}, "selisih": {}, "bias": {}, "naskah": {}}
    for k in cms:
        out["metrik"][k] = {m: [float(point[k][m].mean()), *map(float, np.percentile(boot[k][m], [2.5, 97.5]))]
                            for m in cv.METRICS}
        bb = np.array(bias[k])                                            # (R, 5, 3)
        out["bias"][k] = dict(per_ulangan=bb.tolist(), di_batas=int(np.isclose(bb[..., 1:], cv.BIAS_GRID[0]).sum()
                                                                     + np.isclose(bb[..., 1:], cv.BIAS_GRID[-1]).sum()))
    for m in cv.METRICS:
        d = boot["nested"][m] - boot["lama"][m]
        out["selisih"][m] = [float(point["nested"][m].mean() - point["lama"][m].mean()),
                             *map(float, np.percentile(d, [2.5, 97.5])), float((d > 0).mean())]
    cepat = (y == 0) & (D["hr"] >= 120)
    a83 = (y == 2) & (rec == "08378")
    for k, v in pred.items():
        P = np.stack(v)
        out["naskah"][k] = dict(alarm_normal_cepat=float((P[:, cepat] != 0).mean()), n_normal_cepat=int(cepat.sum()),
                                alarm_08378=float((P[:, a83] != 0).mean()), recall_afl_08378=float((P[:, a83] == 2).mean()),
                                n_08378=int(a83.sum()))
    # paritas: versi "lama" harus sama dengan referensi P2 v3 (MicroTransformer +bias)
    t3 = next(r for r in json.loads((REPO / "v3_evaluasi_robust/laporan/_build/tables.json").read_text())["results"]
              if r["key"] == "MicroTransformer +bias")
    assert abs(out["metrik"]["lama"]["Macro-F1"][0] - t3["Macro-F1"][0]) < 1e-9, (out["metrik"]["lama"]["Macro-F1"], t3["Macro-F1"])
    dmf = out["selisih"]["Macro-F1"][0]
    dn = abs(out["naskah"]["nested"]["alarm_normal_cepat"] - out["naskah"]["lama"]["alarm_normal_cepat"])
    d8 = abs(out["naskah"]["nested"]["alarm_08378"] - out["naskah"]["lama"]["alarm_08378"])
    out["tafsir"] = ("kebocoran bias tidak memengaruhi kesimpulan" if abs(dmf) < 0.02 and dn < 0.05 and d8 < 0.05
                     else "angka AFDB naskah diganti versi nested")
    (OUT / "ringkasan.json").write_text(json.dumps(out, indent=1))
    log("evaluasi:", out["tafsir"], "| ΔMacro-F1", out["selisih"]["Macro-F1"])
    return out


if __name__ == "__main__":
    {"paritas": paritas, "latih": latih, "evaluasi": evaluasi}[sys.argv[1]]()
