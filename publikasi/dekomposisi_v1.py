"""Dekomposisi angka v1 (klaim 0,826 → front-end lama 0,418) per faktor, untuk paper evaluasi kritis.

Resep v1 (MicroTransformer, weighted CE, argmax; konstanta diimpor dari v3_evaluasi_robust/eval_versi_lama.py)
dilatih pada window ekstraksi v1 (`old_lab`: R-peak anotasi 250 Hz, stride N 5 s / AFIB 10 s / AFL 1 s), lalu tiap
model fold diuji pada pasien yang tidak dilatih di empat set uji. Training sama untuk semua langkah, jadi selisih
antar langkah hanya berasal dari cara mengukur:

  B  partisi v1 (StratifiedGroupKFold shuffle, seed 42), Macro-F1 dirata-rata per fold  ← cara model.ipynb melapor
  D  fold v3 (5 ulangan × 5 fold), rata-rata per fold
  E  fold v3, pooled OOF
  F  + window AFL uji dijarangkan ke stride ≥ 5 s (window 1 s tumpang tindih 90%)
  G  + window AFIB uji diberi bobot 2 (emulasi stride 5 s; ekstraksi v1 memakai 10 s)
  H  window ekstraksi v2 dengan R-peak anotasi (`dataset_v2_annotation`, stride seragam 5 s, cek kualitas hrv_core)
  I  window ekstraksi v2 dengan R-peak detektor 50 Hz (`dataset_v2_detector`, kondisi perangkat)
  J  front-end backend lama (`find_peaks` polos di sinyal 50 Hz, tanpa cek kualitas)

Ditambah demo bahwa StratifiedGroupKFold(shuffle=True) dengan 23 pasien hampir tidak mengubah partisi antar seed.

Jalankan dari root repo:
  python publikasi/dekomposisi_v1.py latih     # ±25 menit GPU; hasil per ulangan di cache, bisa dilanjutkan
  python publikasi/dekomposisi_v1.py hitung    # metrik + bootstrap pasien → cache/publikasi/dekomposisi_v1/ringkasan.json
  python publikasi/dekomposisi_v1.py auroc     # AUROC per kelas + bootstrap pasien → cache/publikasi/dekomposisi_v1/auroc.json
  python publikasi/dekomposisi_v1.py cocok     # langkah H–J pada window berpasangan → cache/publikasi/dekomposisi_v1/cocok.json
"""
import json
import sys
import time
import types
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
try:
    import wfdb  # noqa: F401
except ModuleNotFoundError:   # wfdb hanya dipakai pembangun dataset di eval_versi_lama; dataset sudah ada di cache
    sys.modules["wfdb"] = types.ModuleType("wfdb")
sys.path[:0] = [str(ROOT / "v3_evaluasi_robust"), str(ROOT / "v2_revisi"), str(ROOT / "v1_lama")]
import eval_versi_lama as evl  # noqa: E402
import sihedaf_cv as cv  # noqa: E402

OOF_DIR = ROOT / "cache/oof_robust/detector_e30_r5_s2026"
VL = OOF_DIR / "versi_lama"
OUT = ROOT / "cache/publikasi/dekomposisi_v1"
N_REPEATS, N_BOOT = evl.N_REPEATS, 2000
SEED_PARTISI_V1 = evl.SEED + 10_000          # seed latih partisi v1: SEED_PARTISI_V1 + k
# Skor yang dilaporkan model.ipynb (sama dengan CLAIM di v3_evaluasi_robust/laporan/build_report.py)
KLAIM = {"Macro-F1": 0.8257, "Macro-F1 sd": 0.0836}


def muat_set():
    lab = np.load(VL / "old_lab.npz")
    import pandas as pd
    tab = pd.read_csv(VL / "old_lab_tabular.csv", dtype={"record": str})
    assert len(tab) == len(lab["y"]) and (tab["label"].to_numpy() == lab["y"]).all() \
        and (tab["record"].to_numpy() == lab["records"].astype(str)).all(), "CSV tabular tidak sejajar dengan old_lab"
    ann = np.load(ROOT / "cache/dataset_v2_annotation.npz")
    det = np.load(ROOT / "cache/dataset_v2_detector.npz")
    fe = np.load(VL / "old_frontend.npz")
    return {
        "lab": dict(X=lab["X"], M=lab["mask"], y=lab["y"], rec=lab["records"].astype(str),
                    t=tab["window_start"].to_numpy(np.float64)),
        "ann": dict(X=ann["X"], M=ann["M"], y=ann["y"], rec=ann["records"].astype(str)),
        "det": dict(X=det["X"], M=det["M"], y=det["y"], rec=det["records"].astype(str)),
        "fe": dict(X=fe["X"], M=fe["M"], y=fe["y"], rec=fe["records"].astype(str)),
    }


def partisi_v1(lab):
    """Fold per window persis seperti model.ipynb: StratifiedGroupKFold(5, shuffle=True, random_state=42)."""
    from sklearn.model_selection import StratifiedGroupKFold
    f = np.empty(len(lab["y"]), dtype=np.int8)
    for k, (_, va) in enumerate(StratifiedGroupKFold(5, shuffle=True, random_state=42)
                                .split(lab["X"], lab["y"], lab["rec"])):
        f[va] = k
    return f


# ── Tahap 1: training (GPU, bisa dilanjutkan) ───────────────────────────
def latih():
    import torch
    OUT.mkdir(parents=True, exist_ok=True)
    S = muat_set()
    lab = S["lab"]
    folds = np.load(OOF_DIR / "folds.npz")["folds"]
    patients = np.unique(S["det"]["rec"])
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"device {device}; window: " + ", ".join(f"{k} {len(v['y'])}" for k, v in S.items()), flush=True)

    def fit(tr, seed):
        net, mu, sd, t = cv.train_dl("MicroTransformer", evl.MODEL_KWARGS, lab["X"][tr], lab["M"][tr], lab["y"][tr],
                                     seed=seed, device=device, **evl.HP)
        return net, mu, sd, t

    for r in range(N_REPEATS):
        out = OUT / f"oof_r{r}.npz"
        if out.exists():
            continue
        rec2fold = {p: int(folds[r][S["det"]["rec"] == p][0]) for p in patients}
        fset = {k: np.array([rec2fold[x] for x in v["rec"]]) for k, v in S.items()}
        oof = {k: np.full((len(v["y"]), 3), np.nan, dtype=np.float32) for k, v in S.items()}
        for k in range(5):
            net, mu, sd, t = fit(fset["lab"] != k, evl.SEED + 100 * r + k)
            for name, d in S.items():
                te = fset[name] == k
                oof[name][te] = cv.predict_dl(net, d["X"][te], d["M"][te], mu, sd, device)
            print(f"  ulangan {r} fold {k}: {t:.0f}s", flush=True)
        assert all(not np.isnan(v).any() for v in oof.values())
        tmp = out.with_name(out.stem + ".tmp.npz")
        np.savez(tmp, **oof)
        tmp.replace(out)
        print(f"✓ ulangan {r}", flush=True)

    out = OUT / "oof_partisi_v1.npz"
    if not out.exists():
        f = partisi_v1(lab)
        oof = np.full((len(lab["y"]), 3), np.nan, dtype=np.float32)
        for k in range(5):
            net, mu, sd, t = fit(f != k, SEED_PARTISI_V1 + k)
            te = f == k
            oof[te] = cv.predict_dl(net, lab["X"][te], lab["M"][te], mu, sd, device)
            print(f"  partisi v1 fold {k}: {t:.0f}s", flush=True)
        tmp = out.with_name(out.stem + ".tmp.npz")
        np.savez(tmp, lab=oof, folds=f)
        tmp.replace(out)
        print("✓ partisi v1", flush=True)
    print("SELESAI", flush=True)


# ── Tahap 2: metrik ──────────────────────────────────────────────────────
def jarangkan(t, rec, y, kelas=2, jarak=5.0):
    """Buang window kelas `kelas` yang mulai < `jarak` detik setelah window terakhir yang disimpan (per rekaman)."""
    keep = np.ones(len(y), bool)
    idx = np.flatnonzero(y == kelas)
    last = {}
    for i in idx[np.lexsort((t[idx], rec[idx]))]:
        if rec[i] in last and t[i] - last[rec[i]] < jarak - 1e-6:
            keep[i] = False
        else:
            last[rec[i]] = t[i]
    return keep


def cms_berbobot(y, pred, rec, patients, w):
    pidx = np.searchsorted(patients, rec)
    flat = (pidx * cv.K + y) * cv.K + pred
    return np.bincount(flat, weights=w, minlength=len(patients) * cv.K * cv.K).reshape(len(patients), cv.K, cv.K)


def rata_per_fold(y, pred, f):
    from sklearn.metrics import f1_score
    return [f1_score(y[f == k], pred[f == k], average="macro", zero_division=0) for k in np.unique(f)]


def demo_partisi(y, rec, seeds):
    """Berapa partisi pasien berbeda yang dihasilkan StratifiedGroupKFold(shuffle=True) untuk banyak seed."""
    from sklearn.model_selection import StratifiedGroupKFold
    patients = np.unique(rec)
    afl = set(np.unique(rec[y == 2]))
    parts, afl_parts = [], []
    for s in seeds:
        assign = {}
        for k, (_, va) in enumerate(StratifiedGroupKFold(5, shuffle=True, random_state=s).split(np.zeros(len(y)), y, rec)):
            for p in np.unique(rec[va]):
                assign[p] = k
        groups = [frozenset(p for p in patients if assign[p] == k) for k in range(5)]
        parts.append(frozenset(groups))
        afl_parts.append(frozenset(g & afl for g in groups if g & afl))
    top = max(set(afl_parts), key=afl_parts.count)
    return {"n_seed": len(seeds), "partisi_berbeda": len(set(parts)), "partisi_afl_berbeda": len(set(afl_parts)),
            "frac_partisi_afl_terbanyak": afl_parts.count(top) / len(seeds),
            "partisi_afl_terbanyak": sorted(sorted(g) for g in top)}


def hitung():
    S = muat_set()
    folds = np.load(OOF_DIR / "folds.npz")["folds"]
    det = S["det"]
    patients = np.unique(det["rec"])
    strata = cv.patient_strata(det["y"], det["rec"], patients)
    W = cv.bootstrap_weights(strata, N_BOOT, seed=evl.SEED)          # sama dengan laporan v3
    oofs = [np.load(OUT / f"oof_r{r}.npz") for r in range(N_REPEATS)]
    rec2fold = [{p: int(folds[r][det["rec"] == p][0]) for p in patients} for r in range(N_REPEATS)]
    fset = {k: [np.array([rec2fold[r][x] for x in v["rec"]]) for r in range(N_REPEATS)] for k, v in S.items()}
    lab = S["lab"]

    # set uji turunan dari window lab
    keep_afl = jarangkan(lab["t"], lab["rec"], lab["y"])
    w_afib = np.where(lab["y"] == 1, 2.0, 1.0)

    def cms_langkah(name, mask=None, w=None):
        d = S[name]
        m = np.ones(len(d["y"]), bool) if mask is None else mask
        ww = np.ones(m.sum()) if w is None else w[m]
        return np.stack([cms_berbobot(d["y"][m], o[name].argmax(1)[m], d["rec"][m], patients, ww) for o in oofs])

    langkah = {
        "E": ("Fold v3, pooled OOF (window v1)", cms_langkah("lab")),
        "F": ("+ AFL uji dijarangkan ke stride ≥ 5 s", cms_langkah("lab", keep_afl)),
        "G": ("+ AFIB uji bobot 2 (emulasi stride 5 s)", cms_langkah("lab", keep_afl, w_afib)),
        "H": ("Window v2, R-peak anotasi 250 Hz", cms_langkah("ann")),
        "I": ("Window v2, R-peak detektor 50 Hz", cms_langkah("det")),
        "J": ("Front-end lama find_peaks 50 Hz", cms_langkah("fe")),
    }
    mets = ("Macro-F1", "Normal R", "AFIB F1", "AFL P", "AFL R", "AFL F1")
    boot = {k: cv.boot_metrics(c, W) for k, (_, c) in langkah.items()}
    point = {k: cv.point_metrics(c) for k, (_, c) in langkah.items()}
    hasil = {}
    keys = list(langkah)
    for i, k in enumerate(keys):
        row = {"label": langkah[k][0]}
        for m in mets:
            row[m] = [float(point[k][m].mean()), *map(float, np.percentile(boot[k][m], [2.5, 97.5]))]
        if i:
            prev = keys[i - 1]
            for m in ("Macro-F1", "AFL P", "AFL F1"):
                dd = boot[k][m] - boot[prev][m]
                row[f"Δ {m}"] = [float(point[k][m].mean() - point[prev][m].mean()),
                                 *map(float, np.percentile(dd, [2.5, 97.5])), float(np.mean(dd > 0))]
        hasil[k] = row

    # langkah rata-rata per fold
    pv1 = np.load(OUT / "oof_partisi_v1.npz")
    fB = rata_per_fold(lab["y"], pv1["lab"].argmax(1), pv1["folds"])
    fD = [rata_per_fold(lab["y"], o["lab"].argmax(1), fset["lab"][r]) for r, o in enumerate(oofs)]
    hasil["A"] = {"label": "Klaim model.ipynb (partisi v1, rata-rata per fold)",
                  "Macro-F1": [KLAIM["Macro-F1"]], "sd_antar_fold": KLAIM["Macro-F1 sd"]}
    hasil["B"] = {"label": "Diulang: partisi v1, rata-rata per fold", "Macro-F1": [float(np.mean(fB))],
                  "sd_antar_fold": float(np.std(fB, ddof=1)), "per_fold": list(map(float, fB))}
    hasil["D"] = {"label": "Fold v3, rata-rata per fold", "Macro-F1": [float(np.mean(fD))],
                  "sd_antar_fold": float(np.std(np.ravel(fD), ddof=1)),
                  "sd_antar_ulangan": float(np.std(np.mean(fD, 1), ddof=1))}

    # paritas dengan OOF cache v3 (eval_versi_lama.py): run GPU berbeda, harus dekat
    lama = [np.load(VL / f"oof_r{r}.npz") for r in range(N_REPEATS)]
    paritas = {}
    for name in ("lab", "det", "fe"):
        d = S[name]
        c_baru = np.stack([cv.patient_cms(d["y"], o[name].argmax(1), d["rec"], patients) for o in oofs])
        c_lama = np.stack([cv.patient_cms(d["y"], o[name].argmax(1), d["rec"], patients) for o in lama])
        paritas[name] = {"baru": float(cv.point_metrics(c_baru)["Macro-F1"].mean()),
                         "cache_v3": float(cv.point_metrics(c_lama)["Macro-F1"].mean()),
                         "argmax_sama": float(np.mean([(a[name].argmax(1) == b[name].argmax(1)).mean()
                                                       for a, b in zip(oofs, lama)]))}

    # jumlah window per set uji
    def hitung_afl(y, rec, m=None):
        m = np.ones(len(y), bool) if m is None else m
        return {"kelas": np.bincount(y[m], minlength=3).tolist(),
                "afl_04936": int(((y == 2) & (rec == "04936") & m).sum())}
    jumlah = {"lab": hitung_afl(lab["y"], lab["rec"]), "lab_jarang": hitung_afl(lab["y"], lab["rec"], keep_afl),
              "ann": hitung_afl(S["ann"]["y"], S["ann"]["rec"]), "det": hitung_afl(det["y"], det["rec"]),
              "fe": hitung_afl(S["fe"]["y"], S["fe"]["rec"])}

    import sklearn
    seeds = list(range(100))
    demo = {"det": demo_partisi(det["y"], det["rec"], seeds), "lab": demo_partisi(lab["y"], lab["rec"], seeds),
            "fold_v3": {"partisi_berbeda": len({frozenset(frozenset(np.unique(det["rec"][folds[r] == k])) for k in range(5))
                                                 for r in range(N_REPEATS)}), "n_ulangan": N_REPEATS},
            "sklearn": sklearn.__version__}

    ring = {"langkah": {k: hasil[k] for k in "ABDEFGHIJ"}, "paritas": paritas, "jumlah_window": jumlah,
            "demo_partisi": demo, "n_boot": N_BOOT, "seed_partisi_v1": SEED_PARTISI_V1}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "ringkasan.json").write_text(json.dumps(ring, indent=1, ensure_ascii=False))
    cetak(ring)


def cetak(ring):
    f = lambda x: f"{x:.3f}"
    print("| Langkah | Kondisi | Macro-F1 | AFL P | AFL R | AFL F1 | Δ Macro-F1 vs langkah sebelumnya [CI] (P) |")
    print("|---|---|---|---|---|---|---|")
    for k, r in ring["langkah"].items():
        mf = r["Macro-F1"]
        if len(mf) == 1:
            print(f"| {k} | {r['label']} | {f(mf[0])} ± {f(r['sd_antar_fold'])} (sd antar fold) | | | | |")
            continue
        cells = [f"{f(r[m][0])} [{r[m][1]:.2f}–{r[m][2]:.2f}]" for m in ("Macro-F1", "AFL P", "AFL R", "AFL F1")]
        d = r.get("Δ Macro-F1")
        dd = f"{d[0]:+.3f} [{d[1]:+.3f}; {d[2]:+.3f}] (P = {d[3]:.3f})" if d else ""
        print(f"| {k} | {r['label']} | " + " | ".join(cells) + f" | {dd} |")
    print("\nParitas dengan OOF cache v3:", json.dumps(ring["paritas"], ensure_ascii=False))
    print("Jumlah window:", json.dumps(ring["jumlah_window"], ensure_ascii=False))
    print("Demo partisi:", json.dumps(ring["demo_partisi"], ensure_ascii=False))


def _auc_boot(score, pos, pidx, w, W):
    """AUROC berbobot untuk titik (baris 0, semua pasien bobot 1) dan setiap sampel bootstrap pasien W (B, P).
    Ties ditangani per nilai skor unik (setengah bobot), sama dengan sklearn.roc_auc_score."""
    u, g = np.unique(score, return_inverse=True)
    G, P = len(u), W.shape[1]
    Wall = np.vstack([np.ones((1, P)), W])
    out = np.empty(len(Wall))
    for lo in range(0, len(Wall), 250):
        Wb = Wall[lo:lo + 250]
        ww = Wb[:, pidx] * w[None, :]
        wp = np.stack([np.bincount(g[pos], weights=ww[j, pos], minlength=G) for j in range(len(Wb))])
        wn = np.stack([np.bincount(g[~pos], weights=ww[j, ~pos], minlength=G) for j in range(len(Wb))])
        cn = np.cumsum(wn, 1) - wn
        out[lo:lo + len(Wb)] = (wp * (cn + 0.5 * wn)).sum(1) / (wp.sum(1) * wn.sum(1))
    return out


def auroc():
    """AUROC one-vs-rest per kelas untuk langkah E–J (di naskah D–I) dengan 25 model fold yang sama, rata-rata ulangan,
    CI 95% dari resample pasien yang sama dengan hitung(), dan Δ berpasangan terhadap langkah sebelumnya.
    Ditambahkan 16 November 2026 untuk paper 1 → cache/publikasi/dekomposisi_v1/auroc.json (±10 menit CPU)."""
    from sklearn.metrics import roc_auc_score
    S = muat_set()
    det = S["det"]
    patients = np.unique(det["rec"])
    W = cv.bootstrap_weights(cv.patient_strata(det["y"], det["rec"], patients), N_BOOT, seed=evl.SEED)
    oofs = [np.load(OUT / f"oof_r{r}.npz") for r in range(N_REPEATS)]
    lab = S["lab"]
    keep_afl = jarangkan(lab["t"], lab["rec"], lab["y"])
    w_afib = np.where(lab["y"] == 1, 2.0, 1.0)
    langkah = {"E": ("lab", None, None), "F": ("lab", keep_afl, None), "G": ("lab", keep_afl, w_afib),
               "H": ("ann", None, None), "I": ("det", None, None), "J": ("fe", None, None)}
    kelas = ("Normal", "AF", "AFL")
    arr = {}
    for k, (name, mask, w) in langkah.items():
        d = S[name]
        m = np.ones(len(d["y"]), bool) if mask is None else mask
        y, rec = d["y"][m], d["rec"][m]
        pidx = np.searchsorted(patients, rec)
        assert (patients[pidx] == rec).all()
        ww = np.ones(m.sum()) if w is None else w[m]
        a = np.zeros((N_REPEATS, 3, N_BOOT + 1))
        for r, o in enumerate(oofs):
            p = o[name][m].astype(np.float64)
            for c in range(3):
                a[r, c] = _auc_boot(p[:, c], y == c, pidx, ww, W)
                ref = roc_auc_score(y == c, p[:, c], sample_weight=None if w is None else ww)
                assert abs(a[r, c, 0] - ref) < 1e-9, (k, r, c, a[r, c, 0], ref)
        arr[k] = a.mean(0)
        print(k, "AUROC", np.round(arr[k][:, 0], 4), flush=True)
    ci = lambda x: [float(x[0]), *map(float, np.percentile(x[1:], [2.5, 97.5]))]  # noqa: E731
    hasil, keys = {}, list(langkah)
    for i, k in enumerate(keys):
        a = arr[k]
        row = {nm: ci(a[c]) for c, nm in enumerate(kelas)}
        row["macro"] = ci(a.mean(0))
        if i:
            b = arr[keys[i - 1]]
            for c, nm in enumerate(kelas):
                row[f"d_{nm}"] = ci(a[c] - b[c])
            row["d_macro"] = ci(a.mean(0) - b.mean(0))
        hasil[k] = row
    (OUT / "auroc.json").write_text(json.dumps({"langkah": hasil, "n_boot": N_BOOT, "n_ulangan": N_REPEATS},
                                               indent=1, ensure_ascii=False))


# ── Tahap 4: front-end pada window yang berpasangan ─────────────────────
def t_frontend(fe):
    """Waktu mulai (detik) tiap window `old_frontend.npz`, yang tidak disimpan di cache. Direkonstruksi dari aturan
    eval_versi_lama.build_old_frontend: kisi 5 s dari awal rekaman, window harus di dalam satu segmen N/AFIB/AFL, dan tidak
    ada window yang gagal. Dicek per rekaman: jumlah window dan urutan label harus sama dengan isi cache."""
    sys.path.insert(0, str(ROOT / "v12_shdb_atrium"))
    import atrium                                          # pembaca .hea/.atr tanpa wfdb (dibuktikan sama di v12)
    from fractions import Fraction
    hc = evl.hrv_core
    assert int(fe["n_fail"].sum()) == 0, "ada window gagal: urutan window tidak bisa direkonstruksi"
    W, STRIDE = int(hc.WINDOW_SEC * hc.FS_DEVICE), int(5 * hc.FS_DEVICE)
    rec_all, t = fe["records"].astype(str), np.full(len(fe["y"]), np.nan)
    for rec, n_tot in zip(fe["rec_list"].astype(str), fe["n_total"]):
        fs, n_samp, _, _ = atrium.baca_hea(ROOT / "data/afdb" / rec)
        samp, _, aux = atrium.baca_atr(ROOT / "data/afdb" / rec)
        seg = [(s * hc.FS_DEVICE / fs, evl.LABEL_MAP.get(a.strip("\x00").strip(), -1))
               for s, a in zip(samp, aux) if a.strip("\x00").strip().startswith("(")]
        fr = Fraction(int(round(hc.FS_DEVICE)), int(round(fs))).limit_denominator(1000)
        n50 = -(-n_samp * fr.numerator // fr.denominator)             # panjang keluaran resample_poly
        starts, labs = np.array([s for s, _ in seg] + [n50]), np.array([l for _, l in seg])
        ts, ys = [], []
        for s in range(0, n50 - W + 1, STRIDE):
            i = np.searchsorted(starts, s, side="right") - 1
            if i < 0 or labs[i] < 0 or starts[i + 1] < s + W:
                continue
            ts.append(s / hc.FS_DEVICE)
            ys.append(labs[i])
        m = rec_all == rec
        assert len(ts) == n_tot == m.sum() and np.array_equal(ys, fe["y"][m]), f"rekonstruksi {rec} tidak cocok dengan cache"
        t[m] = ts
    assert not np.isnan(t).any()
    return t


def pasangkan(a, b, tol):
    """Pasangan satu-satu window a dan b dengan rekaman dan label sama dan selisih waktu mulai ≤ tol detik. Window sah di
    tiap set berjarak ≥ 5 s per rekaman, jadi untuk tol < 2,5 s pasangannya unik (di-assert). Return indeks (ia, ib)."""
    assert tol < 2.5
    ia, ib = [], []
    for rec in np.unique(a["rec"]):
        ja, jb = np.flatnonzero(a["rec"] == rec), np.flatnonzero(b["rec"] == rec)
        if not len(jb):
            continue
        jb = jb[np.argsort(b["t"][jb], kind="stable")]
        tb = b["t"][jb]
        assert np.all(np.diff(tb) >= 5 - 1e-6) and np.all(np.diff(np.sort(a["t"][ja])) >= 5 - 1e-6), rec
        p = np.clip(np.searchsorted(tb, a["t"][ja]), 1, len(tb) - 1) if len(tb) > 1 else np.zeros(len(ja), int)
        kiri = np.clip(p - 1, 0, None)
        dekat = np.where(np.abs(tb[kiri] - a["t"][ja]) <= np.abs(tb[p] - a["t"][ja]), kiri, p)
        ok = (np.abs(tb[dekat] - a["t"][ja]) <= tol + 1e-6) & (b["y"][jb[dekat]] == a["y"][ja])
        ia.append(ja[ok])
        ib.append(jb[dekat[ok]])
    ia, ib = np.concatenate(ia), np.concatenate(ib)
    assert len(np.unique(ia)) == len(ia) and len(np.unique(ib)) == len(ib)
    return ia, ib


def cocok():
    """Uji sensitivitas langkah H–J (naskah G–I): front-end dibandingkan pada window yang berpasangan, supaya selisihnya tidak
    tercampur perbedaan window yang diloloskan tiap ekstraksi. Ekstraktor v2 maju 1 s setelah window yang ditolak, sehingga
    kisi 5 s set anotasi dan detektor bergeser satu terhadap yang lain; front-end lama memakai kisi tetap. Dua aturan pasangan:
    waktu mulai sama persis (tol 0) dan selisih ≤ 2 s (tumpang tindih ≥ 80%). Model fold dan resample pasien sama dengan
    hitung(). Ditambahkan 16 November 2026 (review eksternal) → cache/publikasi/dekomposisi_v1/cocok.json."""
    S = muat_set()
    ann, det, fe = S["ann"], S["det"], S["fe"]
    ann["t"] = np.load(ROOT / "cache/dataset_v2_annotation.npz")["t_start"].astype(np.float64)
    det["t"] = np.load(ROOT / "cache/dataset_v2_detector.npz")["t_start"].astype(np.float64)
    fe["t"] = t_frontend(np.load(VL / "old_frontend.npz"))
    patients = np.unique(det["rec"])
    W = cv.bootstrap_weights(cv.patient_strata(det["y"], det["rec"], patients), N_BOOT, seed=evl.SEED)
    oofs = [np.load(OUT / f"oof_r{r}.npz") for r in range(N_REPEATS)]
    ring = json.loads((OUT / "ringkasan.json").read_text())["langkah"]
    mets = ("Macro-F1", "AFL P", "AFL R")
    huruf = {"ann": "H", "det": "I", "fe": "J"}

    def nilai(name, idx):
        d = S[name]
        c = np.stack([cms_berbobot(d["y"][idx], o[name].argmax(1)[idx], d["rec"][idx], patients, np.ones(len(idx)))
                      for o in oofs])
        return {m: v.mean() for m, v in cv.point_metrics(c).items()}, cv.boot_metrics(c, W)

    def baris(pt, bt):
        return {m: [float(pt[m]), *map(float, np.percentile(bt[m], [2.5, 97.5]))] for m in mets}

    def pasien(name, idx):
        d = S[name]
        return {"n_pasien": int(len(np.unique(d["rec"][idx]))),
                "n_pasien_afl": int(len(np.unique(d["rec"][idx][d["y"][idx] == 2])))}

    def selisih(a, b):
        dd = b[1]["Macro-F1"] - a[1]["Macro-F1"]
        return [float(b[0]["Macro-F1"] - a[0]["Macro-F1"]), *map(float, np.percentile(dd, [2.5, 97.5])), float(np.mean(dd > 0))]

    penuh = {k: nilai(k, np.arange(len(S[k]["y"]))) for k in huruf}
    for k, h in huruf.items():                                 # konsisten dengan hitung()
        assert abs(penuh[k][0]["Macro-F1"] - ring[h]["Macro-F1"][0]) < 1e-12, k
    hasil = {"n_boot": N_BOOT, "jumlah": {k: len(S[k]["y"]) for k in huruf},
             "penuh": {"I-H": selisih(penuh["ann"], penuh["det"]), "J-I": selisih(penuh["det"], penuh["fe"])}, "tol": {}}
    assert abs(hasil["penuh"]["I-H"][0] - ring["I"]["Δ Macro-F1"][0]) < 1e-12
    assert abs(hasil["penuh"]["J-I"][0] - ring["J"]["Δ Macro-F1"][0]) < 1e-12
    for tol in (0.0, 2.0):
        out = {}
        for a, b in (("ann", "det"), ("det", "fe")):
            ia, ib = pasangkan(S[a], S[b], tol)
            va, vb = nilai(a, ia), nilai(b, ib)
            out[huruf[a] + huruf[b]] = {
                "n": int(len(ia)), "kelas": np.bincount(S[a]["y"][ia], minlength=3).tolist(), **pasien(a, ia),
                "cakupan": [len(ia) / len(S[a]["y"]), len(ib) / len(S[b]["y"])],
                huruf[a]: baris(*va), huruf[b]: baris(*vb), "Δ Macro-F1": selisih(va, vb)}
        # window detektor yang punya pasangan di kedua set lain: rantai H → I → J pada window yang sama
        i_a, i_d1 = pasangkan(ann, det, tol)
        i_d2, i_f = pasangkan(det, fe, tol)
        sama, p1, p2 = np.intersect1d(i_d1, i_d2, return_indices=True)
        v = {"ann": nilai("ann", i_a[p1]), "det": nilai("det", sama), "fe": nilai("fe", i_f[p2])}
        out["HIJ"] = {"n": int(len(sama)), "kelas": np.bincount(det["y"][sama], minlength=3).tolist(),
                      **pasien("det", sama),
                      "cakupan": {k: len(sama) / len(S[k]["y"]) for k in huruf},
                      **{huruf[k]: baris(*v[k]) for k in huruf},
                      "Δ I-H": selisih(v["ann"], v["det"]), "Δ J-I": selisih(v["det"], v["fe"])}
        hasil["tol"][f"{tol:g}"] = out
        for k, r in out.items():
            print(f"tol {tol:g} s | {k}: n = {r['n']:,}, kelas {r['kelas']}, pasien {r['n_pasien']} (AFL {r['n_pasien_afl']}), "
                  f"cakupan {r['cakupan']}", flush=True)
            for kk in ("Δ Macro-F1", "Δ I-H", "Δ J-I"):
                if kk in r:
                    d = r[kk]
                    print(f"    {kk}: {d[0]:+.4f} [{d[1]:+.4f}; {d[2]:+.4f}] (P = {d[3]:.3f})", flush=True)
            print("    " + " | ".join(f"{h} {r[h]['Macro-F1'][0]:.4f} (AFL P {r[h]['AFL P'][0]:.3f}, R {r[h]['AFL R'][0]:.3f})"
                                      for h in "HIJ" if h in r), flush=True)
    print("penuh:", json.dumps(hasil["penuh"]), flush=True)
    (OUT / "cocok.json").write_text(json.dumps(hasil, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    {"latih": latih, "hitung": hitung, "auroc": auroc, "cocok": cocok}[sys.argv[1]]()
