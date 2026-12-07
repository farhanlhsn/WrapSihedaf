"""
regime.py — logika v19 tahap G (rancangan dikunci di RANCANGAN.md, 7 Desember 2026; hash di logs/v19_praregistrasi.log).

Pertanyaan: apakah embedding ECGFounder (1-lead, window EKG 50 Hz) membedakan flutter dari sinus takikardia di regime cepat-teratur
(detak ≥ 120 bpm, CV RR < 0,08), lintas dataset (leave-one-dataset-out Chapman–Shaoxing, Georgia, PTB-XL)?

Pemuat dan mesin diimpor dari v8 (Chapman), v13 (ECGFounder), v16 (tahap1), v16.3/v16.4 (Georgia); tidak disalin.
Jalankan dari folder ini (cwd = v19_expert_regime):
    python regime.py unduh      # rekaman Chapman–Shaoxing ST/AFL dari mirror S3 (SHA256)
    python regime.py embed      # embedding Chapman + Georgia → cache/v19/ (bisa dilanjutkan)
    python regime.py gerbang    # probe LODO + bootstrap → cache/v19/gerbang.json
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path[:0] = [str(REPO / "v16.4_nsrdb_georgia"), str(REPO / "v8_chapman_shaoxing"), str(REPO / "tools")]
import uji_baru as U164  # noqa: E402  (v16.4; membawa v16.3 → v16 → v13)
import chapman as V8  # noqa: E402

R163 = U164.R163
H16 = R163.H16
E13 = H16.E13
hrv_core = U164.hrv_core

CACHE = REPO / "cache/v19"
CH_DATA = "chapman_v19"                                   # data/chapman_v19/ (subset; terpisah dari data/chapman v8)
DATASET = ("Chapman", "Georgia", "PTB-XL")
N50 = int(hrv_core.WINDOW_SEC * hrv_core.FS_DEVICE)
HR_MIN, CV_MAKS = 120.0, 0.08                             # router R (RANCANGAN bagian 2)
GRID_C = (1e-3, 1e-2, 1e-1, 1.0)
N_BOOT, SEED = 2000, 2026
LEAD_EMBED, LEAD_PARITAS = "I", V8.LEAD                   # lead I untuk model; lead II hanya untuk paritas dengan v8


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def simpan_json(obj, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, indent=1, ensure_ascii=False, default=float))
    tmp.replace(path)


def cepat_teratur(hr, cv, hr_min=HR_MIN, hr_maks=np.inf, cv_maks=CV_MAKS):
    hr, cv = np.asarray(hr, float), np.asarray(cv, float)
    return (hr >= hr_min) & (hr < hr_maks) & (cv < cv_maks)


# ── Chapman–Shaoxing ───────────────────────────────────────────────────
def chapman_target():
    """Rekaman Shaoxing dengan satu kode ritme ST atau AFL menurut cache v8 (semua, termasuk yang tidak lolos cek v8)."""
    z = np.load(V8.CH_WIN)
    rec, rh = z["record"].astype(str), z["rhythm"].astype(str)
    sx = np.array([int(r[2:]) <= V8.SHAOXING_MAX for r in rec])
    m = sx & np.isin(rh, ("ST", "AFL"))
    return rec[m], rh[m]


def unduh_chapman(log=log):
    """Unduh subset lewat tools/unduh_physionet.unduh (SHA256, bisa dilanjutkan). Daftar SHA256SUMS disaring dengan himpunan nama
    rekaman, bukan ribuan pola fnmatch (±90 ribu berkas × ±4 ribu pola terlalu lambat)."""
    import requests
    import unduh_physionet as UP
    rec, _ = chapman_target()
    want = set(rec)
    daftar = UP.daftar_sha(V8.S3_BASE, requests.Session())
    subset = [(p, h) for p, h in daftar if p.startswith("WFDBRecords/") and Path(p).stem in want and p[-4:] in (".hea", ".mat")]
    ada = {Path(p).stem for p, _ in subset}
    if ada != want:
        raise RuntimeError(f"{len(want - ada)} rekaman target tidak ada di SHA256SUMS: {sorted(want - ada)[:5]}")
    log(f"Chapman: {len(want)} rekaman, {len(subset)} berkas")
    asli = UP.daftar_sha
    UP.daftar_sha = lambda base, sesi: subset                 # checksum tetap dari SHA256SUMS.txt resmi
    try:
        UP.unduh("ecg-arrhythmia", "1.0.0", CH_DATA, thread=16, log=log)
    finally:
        UP.daftar_sha = asli


def _chapman_window(path_hea, lead):
    from scipy.io import loadmat
    h = V8.parse_header(path_hea.read_text(encoding="utf-8", errors="replace"))
    val = loadmat(str(path_hea.with_suffix(".mat")))["val"]
    i = h["leads"].index(lead)
    sig = (val[i].astype(np.float64) - h["baseline"][i]) / h["gain"][i]
    wins, _ = hrv_core.signal_to_windows(sig, h["fs"], stride_sec=5.0)     # sama dengan v8._process_record
    return sig, h["fs"], (wins[0] if wins else None)


def embed_chapman(model, device, log=log):
    p = CACHE / "chapman.npz"
    if p.exists():
        return
    rec, rh = chapman_target()
    akar = REPO / "data" / CH_DATA / "WFDBRecords"
    lokasi = {q.stem: q for q in akar.rglob("*.hea")}
    v8 = np.load(V8.CH_WIN)
    v8hr = dict(zip(v8["record"].astype(str), np.where(v8["ok"], v8["hr"], np.nan)))
    kol = {k: [] for k in ("record", "rhythm", "hr", "cv", "ecg")}
    selisih, n_par = 0.0, 0
    for j, (r, ritme) in enumerate(zip(rec, rh)):
        hea = lokasi[r]
        _, _, w2 = _chapman_window(hea, LEAD_PARITAS)                        # paritas pembaca vs cache v8 (lead II)
        if w2 is not None and w2["ok"] and np.isfinite(v8hr[r]):
            selisih = max(selisih, abs(60000.0 / np.mean(w2["ibi_ms"]) - v8hr[r]))
            n_par += 1
        sig, fs, w = _chapman_window(hea, LEAD_EMBED)
        if w is None or not w["ok"]:
            continue
        ibi = np.asarray(w["ibi_ms"], np.float64)
        x50 = hrv_core.resample_signal(np.nan_to_num(sig), fs, hrv_core.FS_DEVICE)
        e = x50[int(round(w["start_sec"] * hrv_core.FS_DEVICE)):][:N50]
        for k, v in (("record", r), ("rhythm", ritme), ("hr", 60000.0 / ibi.mean()), ("cv", ibi.std() / ibi.mean()),
                     ("ecg", np.pad(e, (0, N50 - e.size)))):
            kol[k].append(v)
        if (j + 1) % 500 == 0:
            log(f"  Chapman {j + 1}/{len(rec)}")
    if selisih >= 1e-3:
        raise RuntimeError(f"paritas pembaca Chapman gagal: selisih detak lead II vs v8 {selisih:.4g} bpm")
    log(f"  paritas Chapman lead II vs v8: {n_par} rekaman, selisih maks {selisih:.2e} bpm")
    ecg = np.stack(kol["ecg"])
    lo, fi = _inferensi(model, device, ecg)
    CACHE.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(p.with_name("chapman.tmp.npz"), record=np.array(kol["record"]), rhythm=np.array(kol["rhythm"]),
                        hr=np.array(kol["hr"]), cv=np.array(kol["cv"]), logit=lo, fitur=fi, paritas_n=n_par, paritas_maks=selisih)
    p.with_name("chapman.tmp.npz").replace(p)


# ── Georgia ────────────────────────────────────────────────────────────
def embed_georgia(model, device, log=log):
    p = CACHE / "georgia.npz"
    if p.exists():
        return
    akar = U164.AKAR["Georgia"]
    kol = {k: [] for k in ("record", "kelompok", "afl", "hr", "cv", "d1_cache")}
    lo, fi = [], []
    for rec in U164.rekaman("Georgia"):
        z = np.load(U164.CACHE / "Georgia" / (rec.replace("/", "__") + ".npz"))
        if bool(z["kosong"]) or not (bool(z["afl"]) or str(z["kelompok"]) in ("sinus takikardia", "sinus normal", "lainnya")):
            continue
        if not cepat_teratur(z["hr"], z["cv"], hr_min=100.0).any():                # regime terluas yang dipakai (sensitivitas 2)
            continue
        x, fs = R163.baca_cinc(akar / rec)
        x = np.nan_to_num(np.asarray(x, np.float64))
        win, _ = hrv_core.signal_to_windows(x, fs)
        x50 = hrv_core.resample_signal(x, fs, hrv_core.FS_DEVICE)
        starts = [w["start_sec"] for w in win if w["ok"]]
        if not np.allclose(starts, z["start"]):
            raise RuntimeError(f"window Georgia {rec} tidak sejajar dengan cache v16.4")
        ecg = []
        for i, s0 in enumerate(starts):
            e = x50[int(round(s0 * hrv_core.FS_DEVICE)):][:N50]
            ecg.append(np.pad(e, (0, N50 - e.size)))
            for k, v in (("record", rec), ("kelompok", str(z["kelompok"])), ("afl", bool(z["afl"])), ("hr", z["hr"][i]),
                         ("cv", z["cv"][i]), ("d1_cache", z["d1"][i])):
                kol[k].append(v)
        a, b = _inferensi(model, device, np.stack(ecg))       # batch per rekaman seperti v16.4: bf16 di GPU peka ukuran batch
        lo.append(a)
        fi.append(b)
    lo, fi = np.concatenate(lo), np.concatenate(fi)
    d1 = H16.tahap1(lo)[1]
    selisih = float(np.max(np.abs(d1 - np.array(kol["d1_cache"]))))
    if selisih >= 0.05:
        raise RuntimeError(f"paritas Georgia gagal: selisih d1 vs cache v16.4 {selisih:.3f}")
    log(f"  paritas Georgia d1 vs v16.4: {len(d1)} window, selisih maks {selisih:.4f}")
    CACHE.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(p.with_name("georgia.tmp.npz"), **{k: np.array(v) for k, v in kol.items()},
                        logit=lo, fitur=fi, paritas_maks=selisih)
    p.with_name("georgia.tmp.npz").replace(p)


def _inferensi(model, device, ecg):
    lo, fi = [], []
    for i in range(0, len(ecg), R163.POTONG):
        a, b = E13.inferensi(model, E13.praproses(ecg[i:i + R163.POTONG], hrv_core.FS_DEVICE), device)
        lo.append(a)
        fi.append(b)
    return np.concatenate(lo), np.concatenate(fi)


def embed(log=log):
    import torch
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = E13.muat_model(device)
    embed_chapman(model, device, log)
    embed_georgia(model, device, log)


# ── data gabungan ─────────────────────────────────────────────────────
def muat():
    """Semua window kandidat dengan kolom seragam: dataset, unit, kelas ('AFL', 'ST', 'nonAF lain'), hr, cv, fitur, zs."""
    i = E13.indeks_label()

    def zs(logit):
        return logit[:, i["AFL"]] - logit[:, [i["NSR"], i["SR"], i["ST"]]].max(1)

    bag = []
    c = np.load(CACHE / "chapman.npz")
    bag.append(dict(dataset=np.full(len(c["record"]), "Chapman"), unit=c["record"].astype(str),
                    kelas=np.where(c["rhythm"] == "AFL", "AFL", "ST"), hr=c["hr"], cv=c["cv"], fitur=c["fitur"], zs=zs(c["logit"])))
    g = np.load(CACHE / "georgia.npz")
    kel = np.where(g["afl"], "AFL", np.where(g["kelompok"] == "sinus takikardia", "ST",
                                              np.where(g["kelompok"] == "AF/AFL", "AFIB", "nonAF lain")))
    bag.append(dict(dataset=np.full(len(kel), "Georgia"), unit=g["record"].astype(str), kelas=kel, hr=g["hr"], cv=g["cv"],
                    fitur=g["fitur"], zs=zs(g["logit"])))
    P = np.load(REPO / "cache/v15/ptbxl.npz")
    H = np.load(REPO / "cache/publikasi/paper2/jurnal/ptbxl_hrcv.npz")
    E = np.load(E13.CACHE / "ptbxl_50hz.npz")
    assert np.array_equal(H["ecg_id"], P["ecg_id"]) and len(E["fitur"]) == len(P["y"])
    kel = np.where(P["y"] == 2, "AFL", np.where(P["y"] == 1, "AFIB", np.where(P["st"], "ST", "nonAF lain")))
    ok = np.isfinite(H["hr"])
    bag.append(dict(dataset=np.full(ok.sum(), "PTB-XL"), unit=np.char.add("ptb", P["pasien"][ok].astype(str)), kelas=kel[ok],
                    hr=H["hr"][ok], cv=H["cv"][ok], fitur=E["fitur"][ok], zs=zs(E["logit"][ok])))
    out = {k: np.concatenate([b[k] for b in bag]) for k in bag[0]}
    out["fitur"] = out["fitur"].astype(np.float32)
    return out


# ── probe dan statistik ───────────────────────────────────────────────
def latih_probe(X, y, unit):
    """StandardScaler + LR L2 balanced; C dipilih dengan GroupKFold(5) per unit di data latih (RANCANGAN bagian 3)."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score
    from sklearn.model_selection import GroupKFold
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    def baru(C):
        return make_pipeline(StandardScaler(), LogisticRegression(C=C, class_weight="balanced", max_iter=5000))

    skor = {}
    for C in GRID_C:
        a = []
        for tr, va in GroupKFold(5).split(X, y, unit):
            if len(np.unique(y[va])) < 2:
                continue
            a.append(roc_auc_score(y[va], baru(C).fit(X[tr], y[tr]).decision_function(X[va])))
        skor[C] = float(np.mean(a))
    C = max(skor, key=skor.get)
    return baru(C).fit(X, y), C, skor


def auroc(y, s):
    """AUROC lewat peringkat (ties = rata-rata), y biner."""
    from scipy.stats import rankdata
    y = np.asarray(y, bool)
    n1, n0 = y.sum(), (~y).sum()
    r = rankdata(s)
    return float((r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def boot_auroc(y, skor, unit, strata, n_boot=N_BOOT, seed=SEED):
    """Bootstrap unit berstrata (strata per unit: dataset × punya positif). skor: {nama: array}. Sampel sama untuk semua skor."""
    unit = np.asarray(unit).astype(str)
    u, inv = np.unique(unit, return_inverse=True)
    idx_unit = [np.flatnonzero(inv == k) for k in range(len(u))]
    pos_u = np.array([y[ix].any() for ix in idx_unit])
    str_u = np.array([f"{strata[ix[0]]}|{p}" for ix, p in zip(idx_unit, pos_u)])
    grup = [np.flatnonzero(str_u == s) for s in np.unique(str_u)]
    rng = np.random.default_rng(seed)
    hasil = {k: np.empty(n_boot) for k in skor}
    for b in range(n_boot):
        pilih = np.concatenate([g[rng.integers(0, len(g), len(g))] for g in grup])
        ix = np.concatenate([idx_unit[k] for k in pilih])
        for k, s in skor.items():
            hasil[k][b] = auroc(y[ix], s[ix])
    out = {k: dict(auroc=auroc(y, s), ci=np.percentile(hasil[k], [2.5, 97.5]).tolist()) for k, s in skor.items()}
    nama = list(skor)
    for a in nama:
        for c in nama:
            if a < c:
                d = hasil[a] - hasil[c]
                out[f"{a} − {c}"] = dict(delta=out[a]["auroc"] - out[c]["auroc"], ci=np.percentile(d, [2.5, 97.5]).tolist(),
                                         p_lebih=float(np.mean(d > 0)))
    out["n"] = dict(pos=int(y.sum()), neg=int((~y).sum()), unit=int(len(u)))
    return out


def lodo(D, pilih, dataset=DATASET):
    """Leave-one-dataset-out pada window `pilih` (bool). Return skor dataset yang ditahan per sistem + info C."""
    y = D["kelas"] == "AFL"
    skor = {k: np.full(len(y), np.nan) for k in ("G", "B-RR", "G+RR", "B-ZS")}
    info = {}
    rr = np.stack([D["hr"], D["cv"]], 1)
    fitur = {"G": D["fitur"], "B-RR": rr, "G+RR": np.hstack([D["fitur"], rr])}
    for ds in dataset:
        tr = pilih & np.isin(D["dataset"], dataset) & (D["dataset"] != ds)
        te = pilih & (D["dataset"] == ds)
        info[ds] = {}
        for k, X in fitur.items():
            m, C, sk = latih_probe(X[tr], y[tr], D["unit"][tr])
            skor[k][te] = m.decision_function(X[te])
            info[ds][k] = dict(C=C, cv_auroc=sk, n_latih=int(tr.sum()), pos_latih=int(y[tr].sum()))
        skor["B-ZS"][te] = D["zs"][te]
    return skor, info


def evaluasi(D, pilih, dataset=DATASET, n_boot=N_BOOT):
    skor, info = lodo(D, pilih, dataset)
    y = D["kelas"] == "AFL"
    out = dict(info=info, per_dataset={})
    for ds in dataset:
        m = pilih & (D["dataset"] == ds)
        out["per_dataset"][ds] = boot_auroc(y[m], {k: v[m] for k, v in skor.items()}, D["unit"][m], D["dataset"][m], n_boot)
    m = pilih & np.isin(D["dataset"], dataset)
    out["pooled"] = boot_auroc(y[m], {k: v[m] for k, v in skor.items()}, D["unit"][m], D["dataset"][m], n_boot)
    return out, skor


def gerbang(log=log):
    D = muat()
    kandidat = np.isin(D["kelas"], ("AFL", "ST"))
    hasil = {}
    log("primer: ≥ 120 bpm, CV < 0,08, AFL vs ST")
    hasil["primer"], skor = evaluasi(D, kandidat & cepat_teratur(D["hr"], D["cv"]))
    log("sensitivitas 1: 120–170 bpm, CV < 0,05")
    hasil["ketat"], _ = evaluasi(D, kandidat & cepat_teratur(D["hr"], D["cv"], 120, 170, 0.05))
    log("sensitivitas 2: ≥ 100 bpm, CV < 0,08")
    hasil["longgar"], _ = evaluasi(D, kandidat & cepat_teratur(D["hr"], D["cv"], hr_min=100.0))
    log("sensitivitas 3: negatif = semua non-AF cepat-teratur")
    neg_semua = np.isin(D["kelas"], ("AFL", "ST")) | ((D["kelas"] == "nonAF lain") & (D["dataset"] != "Chapman"))
    hasil["nonaf_semua"], _ = evaluasi(D, neg_semua & cepat_teratur(D["hr"], D["cv"]))
    log("sensitivitas 4: tanpa Georgia")
    hasil["tanpa_georgia"], _ = evaluasi(D, kandidat & cepat_teratur(D["hr"], D["cv"]), dataset=("Chapman", "PTB-XL"))
    p = hasil["primer"]
    g1 = {ds: p["per_dataset"][ds]["G"]["auroc"] >= 0.85 for ds in DATASET}
    zs3 = all(p["per_dataset"][ds]["B-ZS"]["auroc"] >= 0.85 for ds in DATASET)
    g2 = p["pooled"]["B-ZS − G"]["p_lebih"] <= 0.05                     # P(G > B-ZS) = 1 − P(B-ZS > G)
    if all(g1.values()):
        vonis = "lolos: expert = probe G" if g2 else ("lolos: expert = B-ZS dengan ambang" if zs3 else "lolos H-G1, H-G2 tidak")
    elif all(p["per_dataset"][ds]["G"]["auroc"] < 0.75 for ds in DATASET):
        vonis = "gagal: informasi tidak terbaca dari embedding (hasil nol)"
    elif any(g1.values()):
        vonis = "tidak meyakinkan: lolos hanya di " + ", ".join(ds for ds, v in g1.items() if v)
    else:
        vonis = "tidak lolos (0,75 ≤ AUROC < 0,85 di sebagian dataset)"
    hasil["keputusan"] = dict(H_G1=g1, H_G2=bool(g2), bzs_tiga=bool(zs3), vonis=vonis)
    y = D["kelas"] == "AFL"
    m = kandidat & cepat_teratur(D["hr"], D["cv"])
    np.savez_compressed(CACHE / "gerbang_skor.npz", dataset=D["dataset"][m], unit=D["unit"][m], y=y[m], hr=D["hr"][m],
                        cv=D["cv"][m], **{k.replace("+", "_").replace("-", "_"): v[m] for k, v in skor.items()})
    simpan_json(hasil, CACHE / "gerbang.json")
    log("vonis:", vonis)
    return hasil


if __name__ == "__main__":
    langkah = sys.argv[1] if len(sys.argv) > 1 else "semua"
    if langkah in ("unduh", "semua"):
        unduh_chapman()
    if langkah in ("embed", "semua"):
        embed()
    if langkah in ("gerbang", "semua"):
        gerbang()
