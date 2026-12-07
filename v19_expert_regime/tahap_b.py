"""
tahap_b.py — logika v19 tahap B (rancangan dikunci di RANCANGAN_B.md, 7 Desember 2026; hash di logs/v19_praregistrasi.log).

S-F = D-1 (d1 > −1) atau (router R dan zs > τ); R = detak ≥ 120 bpm dan CV RR < 0,08; zs = skor zero-shot AFL vs sinus ECGFounder.
τ dipilih hanya di data tahap G, lalu S-F dinilai di AFDB, EKG latihan fisik v3.3, dan 7 Holter (aturan episode ≥ 30 s v16.5).

Pemuat, aturan episode, dan metrik diimpor dari v16.5–v16.9 (tidak disalin). Jalankan dari folder ini:
    python tahap_b.py ambang     # τ dari data tahap G → cache/v19/ambang.json
    python tahap_b.py holter     # zs untuk window R di 7 Holter → cache/v19/holter/<ds>.npz (bisa dilanjutkan, GPU)
    python tahap_b.py evaluasi   # H-B1–H-B3 + laporan sekunder → cache/v19/tahap_b.json
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path[:0] = [str(HERE), str(REPO / "v16.9_sinus_bradikardia")]
import regime as G  # noqa: E402  (v19 tahap G)
import bradikardia as B9  # noqa: E402  (v16.9 → v16.7 → v16.6 → v16.5 → v16.4 …)

E, C, K, U164, R163 = B9.E, B9.C, B9.K, B9.U164, B9.R163
H16, E13, hrv_core = G.H16, G.E13, G.hrv_core
A12 = U164.A12
CACHE = G.CACHE
HOLTER = ("NSRDB", "EDB", "SHDB-AF", "afpdb", "incartdb", "svdb", "Icentia11k")
LANGKAH = 5.0
AMBANG_D1 = R163.AMBANG                                   # −1
N_BOOT, SEED = 2000, 2026
PITA = ((0, 100, "< 100"), (100, 120, "100–120"), (120, 140, "120–140"), (140, np.inf, "≥ 140"))
log = G.log


def zs_dari_logit(logit):
    i = E13.indeks_label()
    return logit[:, i["AFL"]] - logit[:, [i["NSR"], i["SR"], i["ST"]]].max(1)


def router(hr, cv):
    return G.cepat_teratur(hr, cv)


# ── 3. ambang dari data tahap G ────────────────────────────────────────
def ambang():
    D = G.muat()
    m = router(D["hr"], D["cv"])
    out = dict(per_dataset={})
    for q, nama in ((95, "tau"), (98, "tau98")):
        nilai = {}
        for ds in G.DATASET:
            st = m & (D["dataset"] == ds) & (D["kelas"] == "ST")
            nilai[ds] = float(np.percentile(D["zs"][st], q))
        out[nama] = max(nilai.values())
        out["per_dataset"][nama] = nilai
    for nama in ("tau", "tau98"):                         # angka dalam sampel (deskriptif)
        out[f"dalam_sampel_{nama}"] = {ds: dict(
            recall_afl=float((D["zs"][m & (D["dataset"] == ds) & (D["kelas"] == "AFL")] > out[nama]).mean()),
            alarm_st=float((D["zs"][m & (D["dataset"] == ds) & (D["kelas"] == "ST")] > out[nama]).mean())) for ds in G.DATASET}
    G.simpan_json(out, CACHE / "ambang.json")
    log(f"τ = {out['tau']:.3f}, τ98 = {out['tau98']:.3f}")
    return out


# ── 4. data uji ────────────────────────────────────────────────────────
def hr_cv_ibi(X, M):
    ibi = X[..., 0].astype(np.float64)
    m = M.astype(bool)
    n = m.sum(1)
    mu = np.where(m, ibi, 0).sum(1) / n
    sd = np.sqrt(np.where(m, (ibi - mu[:, None]) ** 2, 0).sum(1) / n)
    return 60000.0 / mu, sd / mu


def afdb():
    d = E._afdb()
    z = np.load(REPO / "cache/dataset_v2_detector.npz")
    logit = E13.muat_afdb("50hz")[0]
    d1 = H16.tahap1(logit)[1]
    assert np.array_equal(d1 > AMBANG_D1, d["d1"])
    hr, cv = hr_cv_ibi(z["X"], z["M"])
    return dict(d, y3=z["y"].astype(int), hr=hr, cv=cv, zs=zs_dari_logit(logit), d1c=d1)


def latihan():
    d = E._latihan()
    L = H16.latihan()
    assert len(L["logit"]) == len(d["rec"]) and np.array_equal(H16.tahap1(L["logit"])[1] > AMBANG_D1, d["d1"])
    return dict(d, hr=L["hr"].astype(float), cv=L["cv"].astype(float), zs=zs_dari_logit(L["logit"]))


def _lokasi(ds):
    """(folder cache per rekaman, akar sinyal, nama file cache dari nama rekaman)."""
    if ds == "NSRDB":
        return U164.CACHE / "NSRDB", U164.AKAR["NSRDB"]
    if ds == "EDB":
        return E.CACHE / "EDB", E.EDB
    if ds == "Icentia11k":
        return K.CACHE / "Icentia", K.IC_DATA
    return C.CACHE / ds, C.AKAR[ds]


def holter_dasar(ds):
    """Pemuat v16.9 + cv dan d1 kontinu dari cache per rekaman, dicocokkan lewat (rekaman, start)."""
    d = B9.muat(ds)
    folder, _ = _lokasi(ds)
    cv = np.full(len(d["rec"]), np.nan)
    d1c = np.full(len(d["rec"]), np.nan)
    for r in np.unique(d["rec"]):
        z = np.load(folder / (str(r).replace("/", "__") + ".npz"))
        peta = {round(float(s), 3): i for i, s in enumerate(z["start"])}
        m = np.flatnonzero(d["rec"] == r)
        j = np.array([peta[round(float(s), 3)] for s in d["start"][m]])
        cv[m], d1c[m] = z["cv"][j], z["d1"][j]
        assert np.allclose(z["hr"][j], d["hr"][m])
    assert np.isfinite(cv).all() and np.array_equal(d1c > AMBANG_D1, d["d1"])
    return dict(d, cv=cv, d1c=d1c)


def holter_zs(ds, model, device):
    """zs dan d1 (paritas) untuk window R satu dataset Holter → cache/v19/holter/<ds>.npz."""
    p = CACHE / "holter" / f"{ds}.npz"
    if p.exists():
        return
    d = holter_dasar(ds)
    _, akar = _lokasi(ds)
    R = np.flatnonzero(router(d["hr"], d["cv"]))
    zs, d1re = np.full(len(R), np.nan), np.full(len(R), np.nan)
    recs = np.unique(d["rec"][R])
    for j, r in enumerate(recs):
        k = np.flatnonzero(d["rec"][R] == r)
        x, fs = A12.baca_dat(akar / str(r), 0)[:2]
        x50 = hrv_core.resample_signal(np.nan_to_num(np.asarray(x, np.float64)), fs, hrv_core.FS_DEVICE)
        ecg = []
        for s0 in d["start"][R[k]]:
            e = x50[int(round(s0 * hrv_core.FS_DEVICE)):][:G.N50]
            ecg.append(np.pad(e, (0, G.N50 - e.size)))
        lo, _ = G._inferensi(model, device, np.stack(ecg))
        zs[k], d1re[k] = zs_dari_logit(lo), H16.tahap1(lo)[1]
        if (j + 1) % 10 == 0 or j + 1 == len(recs):
            log(f"  {ds}: {j + 1}/{len(recs)} rekaman")
    sama = float(np.mean((d1re > AMBANG_D1) == (d["d1c"][R] > AMBANG_D1))) if len(R) else 1.0
    maks = float(np.max(np.abs(d1re - d["d1c"][R]))) if len(R) else 0.0
    if sama < 0.99 or maks >= 0.15:
        raise RuntimeError(f"paritas {ds} gagal: keputusan sama {sama:.4f}, selisih maks {maks:.3f}")
    log(f"  paritas {ds}: {len(R)} window R, keputusan sama {sama:.4f}, selisih d1 maks {maks:.3f}")
    p.parent.mkdir(parents=True, exist_ok=True)
    np.savez(p.with_name(f"{ds}.tmp.npz"), idx=R, zs=zs, d1re=d1re, paritas_sama=sama, paritas_maks=maks)
    p.with_name(f"{ds}.tmp.npz").replace(p)


def holter_semua():
    import torch
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = E13.muat_model(device)
    for ds in HOLTER:
        holter_zs(ds, model, device)


def holter(ds):
    d = holter_dasar(ds)
    z = np.load(CACHE / "holter" / f"{ds}.npz")
    zs = np.full(len(d["rec"]), -np.inf)                  # di luar R, zs tidak dipakai S-F (−inf = tidak pernah > τ)
    zs[z["idx"]] = z["zs"]
    assert np.array_equal(np.flatnonzero(router(d["hr"], d["cv"])), z["idx"])
    return dict(d, zs=zs, zs_ada=np.isin(np.arange(len(zs)), z["idx"]))


# ── sistem ─────────────────────────────────────────────────────────────
def keputusan(d, tau, tau98):
    R = router(d["hr"], d["cv"])
    d1 = np.asarray(d["d1"], bool)
    out = {"D-1": d1, "S-F": d1 | (R & (d["zs"] > tau)), "S-F τ98": d1 | (R & (d["zs"] > tau98))}
    if "zs_ada" not in d:                                  # tanpa router butuh zs di semua window (AFDB, latihan)
        out["tanpa router"] = d1 | (d["zs"] > tau)
    return out


# ── statistik ──────────────────────────────────────────────────────────
def boot_rasio(unit, num, den, num_b=None, n_boot=N_BOOT, seed=SEED):
    """Σnum/Σden dengan bootstrap unit; num_b → selisih berpasangan (a − b)."""
    u, inv = np.unique(np.asarray(unit).astype(str), return_inverse=True)
    A = np.bincount(inv, weights=np.asarray(num, float), minlength=len(u))
    Dn = np.bincount(inv, weights=np.asarray(den, float), minlength=len(u))
    Bv = np.bincount(inv, weights=np.asarray(num_b, float), minlength=len(u)) if num_b is not None else None
    idx = np.random.default_rng(seed).integers(0, len(u), (n_boot, len(u)))
    with np.errstate(invalid="ignore", divide="ignore"):
        ra = A[idx].sum(1) / Dn[idx].sum(1)
        out = dict(nilai=float(A.sum() / Dn.sum()) if Dn.sum() else None, ci=np.nanpercentile(ra, [2.5, 97.5]).tolist(),
                   n=int(Dn.sum()), unit=int((Dn > 0).sum()))
        if Bv is not None:
            dd = ra - Bv[idx].sum(1) / Dn[idx].sum(1)
            out.update(delta=float((A.sum() - Bv.sum()) / Dn.sum()), ci_delta=np.nanpercentile(dd, [2.5, 97.5]).tolist(),
                       p_lebih=float(np.nanmean(dd > 0)))
    return out


def dua_kelas(y2, a):
    y2, a = np.asarray(y2, bool), np.asarray(a, bool)
    tp, fn, fp, tn = (y2 & a).sum(), (y2 & ~a).sum(), (~y2 & a).sum(), (~y2 & ~a).sum()
    f1 = lambda p, q, r: 2 * p / (2 * p + q + r) if (2 * p + q + r) else float("nan")  # noqa: E731
    return dict(se=float(tp / (tp + fn)), sp=float(tn / (tn + fp)), macro_f1=float((f1(tp, fp, fn) + f1(tn, fn, fp)) / 2))


# ── evaluasi ───────────────────────────────────────────────────────────
def evaluasi_afdb(A, tau, tau98):
    S = keputusan(A, tau, tau98)
    p2 = A["v31"]                                          # (5, N): OOF v3.1 + bias cross-fit, 5 ulangan
    unit, y3 = A["unit"], A["y3"]
    afl, nor = y3 == 2, y3 == 0
    out = dict(sistem={})
    for k, a in list(S.items()) + [("P2", None)]:
        if a is None:                                      # P2: rata-rata 5 ulangan (titik saja)
            out["sistem"][k] = dict(recall_afl=float(np.mean([r[afl].mean() for r in p2])),
                                    recall_afib=float(np.mean([r[y3 == 1].mean() for r in p2])),
                                    alarm_normal=float(np.mean([r[nor].mean() for r in p2])),
                                    dua_kelas={m: float(np.mean([dua_kelas(A["y2"], r)[m] for r in p2])) for m in ("se", "sp", "macro_f1")},
                                    recall_08378=float(np.mean([r[afl & (unit == "08378")].mean() for r in p2])))
            continue
        out["sistem"][k] = dict(
            recall_afl=boot_rasio(unit, a & afl, afl, S["D-1"] & afl),
            recall_afl_tanpa_04936=boot_rasio(unit[unit != "04936"], (a & afl)[unit != "04936"], afl[unit != "04936"],
                                              (S["D-1"] & afl)[unit != "04936"]),
            recall_afib=boot_rasio(unit, a & (y3 == 1), y3 == 1),
            alarm_normal=boot_rasio(unit, a & nor, nor, S["D-1"] & nor),
            alarm_normal_120=boot_rasio(unit, a & nor & (A["hr"] >= 120), nor & (A["hr"] >= 120)),
            recall_08378=float(a[afl & (unit == "08378")].mean()),
            per_pasien_afl={r: dict(n=int((afl & (unit == r)).sum()), recall=float(a[afl & (unit == r)].mean()))
                            for r in np.unique(unit[afl])},
            dua_kelas=dua_kelas(A["y2"], a),
            episode=E.metrik(A["rec"], A["start"], A["y2"], E.aturan(A["rec"], A["start"], a, LANGKAH), LANGKAH, unit))
        out["sistem"][k]["episode"].pop("palsu_unit")
    tambah = S["S-F"] & ~S["D-1"]
    out["asal_alarm_tambahan"] = {n: int((tambah & (y3 == c)).sum()) for c, n in ((0, "Normal"), (1, "AFIB"), (2, "AFL"))}
    out["window_R"] = {n: int((router(A["hr"], A["cv"]) & (y3 == c)).sum()) for c, n in ((0, "Normal"), (1, "AFIB"), (2, "AFL"))}
    return out


def evaluasi_latihan(L, tau, tau98):
    S = keputusan(L, tau, tau98)
    S["P2"] = L["v31"][0]
    u, hr = L["unit"], L["hr"]
    out = dict(sistem={})
    for k, a in S.items():
        o = dict(alarm_120=boot_rasio(u, a & (hr >= 120), hr >= 120, S["D-1"] & (hr >= 120)),
                 per_pita={lab: boot_rasio(u, a & (hr >= lo) & (hr < hi), (hr >= lo) & (hr < hi)) for lo, hi, lab in PITA},
                 per_sumber={s: float(a[(L["sumber"] == s) & (hr >= 120)].mean()) for s in np.unique(L["sumber"])})
        ep = E.metrik(L["rec"], L["start"], L["y2"], E.aturan(L["rec"], L["start"], a, L["langkah"]), L["langkah"], u)
        o["episode_palsu_per_jam"], o["jam"] = ep["palsu_per_jam"], ep["jam"]
        out["sistem"][k] = o
    out["n_window_120"] = int((hr >= 120).sum())
    out["n_window_R"] = int(router(hr, L["cv"]).sum())
    return out


def ritme_svdb(rec, start):
    """Label ritme svdb per window (interval label aux '(' yang memuat seluruh window; '' bila melintasi batas)."""
    out = np.full(len(rec), "", dtype=object)
    for r in np.unique(rec):
        iv = C.interval_ritme("svdb", r)                   # hanya batas interval; label teks dibaca ulang di bawah
        base = C.AKAR["svdb"] / r
        fs, n = A12.baca_hea(base)[:2]
        s, _, aux = A12.baca_atr(base)
        lab = [(si / fs, a.strip("\x00").strip()) for si, a in zip(s, aux) if a.strip("\x00").strip().startswith("(")]
        assert len(lab) == len(iv)
        m = np.flatnonzero(rec == r)
        for i, (t0, L) in enumerate(lab):
            t1 = lab[i + 1][0] if i + 1 < len(lab) else n / fs
            inside = (start[m] >= t0) & (start[m] + E.W <= t1)
            out[m[inside]] = L
    return out


def evaluasi_holter(tau, tau98):
    per, gab = {}, {}
    for ds in HOLTER:
        d = holter(ds)
        S = keputusan(d, tau, tau98)
        R = router(d["hr"], d["cv"])
        o = dict(window=int(len(d["rec"])), window_R=int(R.sum()), window_R_af=int((R & (d["y2"] == 1)).sum()), sistem={})
        for k, a in S.items():
            ep = E.metrik(d["rec"], d["start"], d["y2"], E.aturan(d["rec"], d["start"], a, LANGKAH), LANGKAH, d["unit"])
            gab.setdefault(k, {}).update({f"{ds}|{u}": v for u, v in ep.pop("palsu_unit").items()})
            non = d["y2"] == 0
            o["sistem"][k] = dict(episode=ep, alarm_window_nonaf=float(a[non].mean()),
                                  se_window=float(a[d["y2"] == 1].mean()) if (d["y2"] == 1).any() else None)
        if ds == "svdb":
            rit = ritme_svdb(d["rec"], d["start"])
            o["ritme_R"] = {str(r): int((R & (rit == r)).sum()) for r in np.unique(rit[R])}
            svt = rit == "(SVTA"
            o["alarm_window_svta"] = {k: float(a[svt].mean()) if svt.any() else None for k, a in S.items()}
            o["n_window_svta"] = int(svt.sum())
        per[ds] = o
        log(f"  {ds}: {o['window']} window, R {o['window_R']}")
    gabung = {}
    for k in gab:
        e = sum(v[0] for v in gab[k].values())
        h = sum(v[1] for v in gab[k].values())
        gabung[k] = dict(palsu_per_jam=e / h, episode_palsu=int(e), jam=h)
    for k in ("S-F", "S-F τ98"):
        gabung[f"{k} − D-1"] = E.boot_palsu(gab[k], gab["D-1"], N_BOOT, SEED)
    return dict(per_dataset=per, gabungan=gabung)


def evaluasi():
    T = json.loads((CACHE / "ambang.json").read_text())
    tau, tau98 = T["tau"], T["tau98"]
    log("AFDB ...")
    hA = evaluasi_afdb(afdb(), tau, tau98)
    log("latihan fisik ...")
    hL = evaluasi_latihan(latihan(), tau, tau98)
    log("Holter ...")
    hH = evaluasi_holter(tau, tau98)
    sf = hA["sistem"]["S-F"]
    hb1 = bool(sf["recall_afl"]["delta"] >= 0.15 and sf["recall_afl"]["ci_delta"][0] > 0 and sf["recall_08378"] >= 0.50)
    hb2 = bool(hL["sistem"]["S-F"]["alarm_120"]["nilai"] <= 0.05)
    hb3 = bool(hH["gabungan"]["S-F − D-1"]["delta"] <= 0.10)
    if hb1 and hb2 and hb3:
        vonis = "lolos: S-F + 30 s menggantikan S1 sebagai kandidat detektor AF 2 kelas"
    elif hb1:
        vonis = "trade-off masih ada pada τ ini (H-B1 lolos, " + ("H-B2" if not hb2 else "") + (" H-B3" if not hb3 else "") + " tidak)"
    else:
        vonis = "H-B1 tidak lolos: ambang tidak berpindah ke flutter AFDB; berhenti"
    out = dict(ambang=T, afdb=hA, latihan=hL, holter=hH, keputusan=dict(H_B1=hb1, H_B2=hb2, H_B3=hb3, vonis=vonis))
    G.simpan_json(out, CACHE / "tahap_b.json")
    log("vonis:", vonis)
    return out


def pasca_afl_afdb():
    """Analisis SETELAH hasil (RANCANGAN_B bagian 9.3, deskriptif): per pasien AFL AFDB, keanggotaan router dan sebaran zs."""
    A = afdb()
    tau = json.loads((CACHE / "ambang.json").read_text())["tau"]
    R = router(A["hr"], A["cv"])
    out = dict(tau=tau, per_pasien={})
    for r in np.unique(A["unit"][A["y3"] == 2]):
        m = (A["y3"] == 2) & (A["unit"] == r)
        out["per_pasien"][str(r)] = dict(n=int(m.sum()), di_R=int((m & R).sum()), hr_median=float(np.median(A["hr"][m])),
                                         cv_median=float(np.median(A["cv"][m])),
                                         zs_p10_50_90=np.percentile(A["zs"][m], [10, 50, 90]).tolist(),
                                         zs_lebih_tau=float((A["zs"][m] > tau).mean()))
    nr = (A["y3"] == 0) & R
    out["normal_R"] = dict(n=int(nr.sum()), zs_p10_50_90=np.percentile(A["zs"][nr], [10, 50, 90]).tolist())
    G.simpan_json(out, CACHE / "pasca_afl_afdb.json")
    return out


if __name__ == "__main__":
    langkah = sys.argv[1] if len(sys.argv) > 1 else "semua"
    if langkah in ("ambang", "semua"):
        ambang()
    if langkah in ("holter", "semua"):
        holter_semua()
    if langkah in ("evaluasi", "semua"):
        evaluasi()
