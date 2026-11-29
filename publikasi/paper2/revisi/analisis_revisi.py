"""Analisis revisi paper 2 (HISS), rancangan dikunci di RANCANGAN.md (29 November 2026). Evaluasi saja, tanpa training.

R1. Batas detak: tanpa keputusan ritme di atas X bpm (manfaat dan biaya per data).
R2. Keterpisahan RR langsung: flutter berlabel vs sinus takikardia berlabel pada ≥ 120 bpm (16 fitur HRV, regresi logistik).
R3. COSEn (Lake & Moorman 2011, ambang −1,4) sebagai detektor RR independen yang sudah terbit, dibanding P2 dan D-1.
R4. Sensitivitas episode terhadap episode anotasi ≥ 30 s tanpa memandang cek kualitas.

Pemuat data diimpor dari analisis jurnal paper 2 (yang membawa v16.9 → v16.3–v16.7, v16, v13, v8) dan v3.2; tidak disalin.
Jalankan dari root repo (bisa dilanjutkan; cache antara di cache/publikasi/paper2/revisi/):
  python publikasi/paper2/revisi/analisis_revisi.py            # r1 r2 r3 r4
  python publikasi/paper2/revisi/analisis_revisi.py r2 r3
"""
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "publikasi/paper2/jurnal"), str(ROOT / "v3.2_uji_takikardia")]
import analisis as AJ  # noqa: E402  (pemuat analisis A/B paper 2 jurnal, boot_strata)
import takikardia as T32  # noqa: E402  (v3.2: generator sintetis, ambang)

B9, R163, U164, H16, E13, hrv_core = AJ.B9, AJ.R163, AJ.U164, AJ.H16, AJ.E13, AJ.hrv_core
E, C, K = B9.E, B9.C, B9.K                       # v16.5 episode, v16.6 celah, v16.7 konfirmasi
A12, U162 = E.A12, E.U162
OUT = ROOT / "cache/publikasi/paper2/revisi"
N_BOOT, SEED = AJ.N_BOOT, AJ.SEED
AMBANG_D1 = AJ.AMBANG_D1                         # −1
BATAS = (100, 120, 140, 150)                     # R1: X bpm (dikunci)
COSEN_AF = -1.4                                  # R3: ambang makalah
log, simpan = AJ.log, AJ.simpan


def sha_rancangan():
    return hashlib.sha256((HERE / "RANCANGAN.md").read_bytes()).hexdigest()


# ── statistik ─────────────────────────────────────────────────────────
def rasio(unit, den_w, num_w):
    """Σnum/Σden dengan CI bootstrap unit (unit dengan den > 0), memakai AJ.boot_strata."""
    u, inv = np.unique(np.asarray(unit).astype(str), return_inverse=True)
    den = np.bincount(inv, np.asarray(den_w, float), len(u))
    num = np.bincount(inv, np.asarray(num_w, float), len(u))
    keep = den > 0
    if not keep.any():
        return dict(nilai=None, ci=None, n_unit=0, den=0.0)
    b = AJ.boot_strata([(den[keep], {"r": num[keep]})], ["r"])
    return dict(nilai=b["r"]["nilai"], ci=b["r"]["ci"] if keep.sum() > 1 else None, n_unit=int(keep.sum()), den=float(den.sum()))


def bandingkan(unit, sistem, pasangan):
    """Fraksi window positif per sistem pada unit yang sama + selisih berpasangan (bootstrap unit)."""
    den, num = AJ.agregat(unit, sistem)
    out = AJ.boot_strata([(den, num)], list(sistem), pasangan)
    if out["n_unit"] < 2:
        for k in sistem:
            out[k]["ci"] = None
    return out


def bobot_boot(unit, y, n_boot=N_BOOT, seed=SEED):
    """(B, n) multiplisitas window dari resample unit dengan pengembalian, berstrata menurut kelas unit (AFL bila ada window AFL)."""
    u, inv = np.unique(np.asarray(unit).astype(str), return_inverse=True)
    kelas = np.zeros(len(u), int)
    np.maximum.at(kelas, inv, np.asarray(y, int))
    rng = np.random.default_rng(seed)
    cnt = np.zeros((n_boot, len(u)))
    for c in (0, 1):
        idx = np.flatnonzero(kelas == c)
        tarik = idx[rng.integers(0, idx.size, (n_boot, idx.size))]
        for b in range(n_boot):
            cnt[b] += np.bincount(tarik[b], minlength=len(u))
    return cnt[:, inv]


def auroc(skor, y, W=None):
    """AUROC (Mann–Whitney, seri = ½) dengan multiplisitas window W (n,) atau (B, n). Return skalar atau (B,)."""
    skor, y = np.asarray(skor, float), np.asarray(y, int)
    W1 = np.ones((1, len(y))) if W is None else np.atleast_2d(W)
    o = np.argsort(skor, kind="mergesort")
    s, yy, Wo = skor[o], y[o], W1[:, o]
    _, awal = np.unique(s, return_index=True)
    gn = np.add.reduceat(Wo * (yy == 0), awal, axis=1)
    gp = np.add.reduceat(Wo * (yy == 1), awal, axis=1)
    sebelum = np.cumsum(gn, 1) - gn
    with np.errstate(invalid="ignore", divide="ignore"):
        a = (gp * (sebelum + 0.5 * gn)).sum(1) / (gp.sum(1) * gn.sum(1))
    return float(a[0]) if W is None else a


def auroc_ci(skor, y, unit, W=None):
    W = bobot_boot(unit, y) if W is None else W
    a = auroc(skor, y, W)
    return [auroc(skor, y), *np.nanpercentile(a, [2.5, 97.5]).tolist()]


# ── data bersama ──────────────────────────────────────────────────────
def ibi_dari(X, M):
    n = M.sum(1).astype(int)
    return [X[i, :n[i], 0].astype(np.float64) for i in range(len(X))]


def afdb():
    """Window detektor AFDB: y 3 kelas, hr (dari X/M), P2 = OOF MicroTransformer + bias cross-fit (5 ulangan, cache v3.2),
    D-1 (cache v13 lewat v16.5). Paritas: window Normal ≥ 120 bpm sama dengan ringkasan v3.2."""
    z = np.load(ROOT / "cache/dataset_v2_detector.npz")
    y, rec, X, M = z["y"], z["records"].astype(str), z["X"], z["M"]
    hr = np.array([60000.0 / v.mean() for v in ibi_dari(X, M)])
    p2 = np.load(ROOT / "cache/v3_2/prediksi.npz")["semuav31"]          # (5, N) kelas
    ea = E._afdb()
    assert np.array_equal(ea["rec"], rec) and np.array_equal((p2 != 0), ea["v31"])
    ref = json.loads((ROOT / "cache/v3_2/ringkasan.json").read_text())["by_hr"]["Normal | 120–∞ bpm"]
    cepat = (y == 0) & (hr >= 120)
    assert int(cepat.sum()) == ref["n"] and abs((p2[:, cepat] != 0).mean() - (1 - ref["v31"][0])) < 1e-9
    return dict(y=y, unit=rec, hr=hr, X=X, M=M, p2=(p2 != 0).mean(0), p2_kelas=p2, d1=ea["d1"])


def georgia_xm():
    """Georgia (Challenge 2021, lead I) kelompok AF/AFL dan sinus takikardia: X/M window yang sama dengan cache v16.4 (dihitung
    ulang dari sinyal dengan hrv_core, paritas awal window dan detak)."""
    p = OUT / "georgia_xm.npz"
    if p.exists():
        return dict(np.load(p))
    kol = {k: [] for k in ("rec", "X", "M", "hr", "cv", "d1", "p31", "kelompok", "afl", "y_rek")}
    for f in sorted((ROOT / "cache/v16.4/Georgia").glob("*.npz")):
        z = np.load(f)
        if bool(z["kosong"]) or str(z["kelompok"]) not in ("AF/AFL", "sinus takikardia"):
            continue
        rec = f.stem.replace("__", "/")
        x, fs = R163.baca_cinc(U164.AKAR["Georgia"] / rec)
        win, _ = hrv_core.signal_to_windows(np.nan_to_num(np.asarray(x, np.float64)), fs)
        ok = [w for w in win if w["ok"]]
        assert len(ok) == 1 and ok[0]["start_sec"] == z["start"][0], rec
        ibi = np.asarray(ok[0]["ibi_ms"], np.float64)
        assert abs(60000.0 / ibi.mean() - z["hr"][0]) < 1e-9 and abs(ibi.std() / ibi.mean() - z["cv"][0]) < 1e-12, rec
        Xs, Ms = hrv_core.build_sequence(ibi)
        for k, v in (("rec", f.stem), ("X", Xs), ("M", Ms), ("hr", z["hr"][0]), ("cv", z["cv"][0]), ("d1", z["d1"][0]),
                     ("p31", z["p31"][0]), ("kelompok", str(z["kelompok"])), ("afl", bool(z["afl"])), ("y_rek", int(z["y_rek"]))):
            kol[k].append(v)
    out = {k: np.array(v) for k, v in kol.items()}
    OUT.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(p.with_name(p.stem + ".tmp.npz"), **out)
    p.with_name(p.stem + ".tmp.npz").replace(p)
    return out


def ptbxl_xm():
    """PTB-XL AF, AFL dan STACH (sinus takikardia): X/M window detektor (dihitung ulang, paritas detak dengan cache analisis jurnal)."""
    pt = AJ.ptbxl()
    p = OUT / "ptbxl_xm.npz"
    pilih = np.flatnonzero(pt["ok"] & ((pt["y"] > 0) | pt["st"]))
    if p.exists():
        z = dict(np.load(p))
        assert np.array_equal(z["idx"], pilih)
    else:
        P = E13.ptbxl()
        X = np.zeros((len(pilih), hrv_core.MAX_BEATS, 2), np.float32)
        M = np.zeros((len(pilih), hrv_core.MAX_BEATS), np.float32)
        for j, i in enumerate(pilih):
            ws, _ = hrv_core.signal_to_windows(np.asarray(P["ecg"][i], np.float64), P["fs"], hrv_core.WINDOW_SEC)
            ibi = np.asarray(ws[0]["ibi_ms"], np.float64)
            assert ws[0]["ok"] and abs(60000.0 / ibi.mean() - pt["hr"][i]) < 1e-9
            X[j], M[j] = hrv_core.build_sequence(ibi)
        z = dict(idx=pilih, X=X, M=M)
        OUT.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(p.with_name(p.stem + ".tmp.npz"), **z)
        p.with_name(p.stem + ".tmp.npz").replace(p)
    i = z["idx"]
    return dict(X=z["X"], M=z["M"], y=pt["y"][i], st=pt["st"][i], unit=pt["unit"][i].astype(str), hr=pt["hr"][i], cv=pt["cv"][i],
                p31=pt["p31"][i], d1=pt["d1"][i])


def chapman_xm():
    import chapman as V8
    ch = V8.load_chapman()
    ningbo = np.array([int(r[2:]) > AJ.SHAOXING_MAX for r in ch["record"]])
    p31 = np.load(AJ.OUT / "chapman_p31.npz")["p31"]                  # paket v3.1 (paritas di AJ.chapman)
    AJ.chapman()                                                       # assert paritas ST ≥ 120 bpm dengan paper 2
    return dict(X=ch["X"], M=ch["M"], rhythm=ch["rhythm"], unit=ch["record"].astype(str), hr=ch["hr"], cv=ch["cv"],
                ningbo=ningbo, p31=p31)


# ── R1 ────────────────────────────────────────────────────────────────
def data_b(ds):
    """(unit, hr, af, nonaf, alarm P2 ∈ [0, 1]) dengan cabang pemuat yang sama dengan analisis B."""
    if ds == "AFDB":
        a = afdb()
        return a["unit"], a["hr"], a["y"] > 0, a["y"] == 0, a["p2"]
    if ds in AJ.DATASET_B9:
        d = B9.muat(ds)
        return d["unit"], d["hr"], d["y2"] == 1, d["y2"] == 0, np.asarray(d["v31"], float)
    if ds in ("Georgia", "CinC 2017"):
        Z = U164.muat("Georgia")[0] if ds == "Georgia" else R163.muat(ds)[0]
        unit = Z["rekaman"] if ds == "Georgia" else Z["subjek"]
        return unit, Z["hr"], Z["y2"] == 1, Z["y2"] == 0, (Z["p31"].argmax(1) != 0).astype(float)
    if ds == "PTB-XL":
        pt = AJ.ptbxl()
        return pt["unit"], pt["hr"], (pt["y"] > 0) & pt["ok"], (pt["y"] == 0) & pt["ok"], \
            (np.nan_to_num(pt["p31"]).argmax(1) != 0).astype(float)
    ch = AJ.chapman()
    return ch["unit"], ch["hr"], ch["cls"] > 0, ch["cls"] == 0, (ch["p31"].argmax(1) != 0).astype(float)


def r1():
    b = json.loads((AJ.OUT / "b.json").read_text())
    data = ("AFDB", *[d for d in AJ.DATASET_B9 if d != "svdb"], "Georgia", "CinC 2017", "PTB-XL", "Chapman")
    out = {"rancangan_sha256": sha_rancangan(), "batas_bpm": BATAS, "data": {}, "flutter": {}, "paritas": []}
    for ds in data:
        log("R1:", ds)
        unit, hr, af, nonaf, a = data_b(ds)
        hr = np.nan_to_num(hr, nan=-1.0)
        if ds in b["data"]:                                            # paritas dengan analisis B (pita ≥ 120, P2)
            ref = b["data"][ds]["pita4"]["≥ 120"]
            m = nonaf & (hr >= 120)
            assert int(m.sum()) == ref["n_window"], (ds, int(m.sum()), ref["n_window"])
            if m.any():
                assert abs(a[m].mean() - ref["P2"]["nilai"]) < 1e-9, (ds, a[m].mean(), ref["P2"]["nilai"])
            out["paritas"].append(f"{ds}: non-AF ≥ 120 bpm sama dengan analisis B (n = {int(m.sum())})")
        res = dict(n_window_nonaf=int(nonaf.sum()), n_window_af=int(af.sum()), n_unit=int(np.unique(unit.astype(str)).size),
                   alarm_nonaf=rasio(unit, nonaf, nonaf * a), deteksi_af=rasio(unit, af, af * a))
        for X in BATAS:
            c = hr >= X
            res[str(X)] = dict(
                alarm_nonaf_hilang=rasio(unit, nonaf * a, (nonaf & c) * a),           # manfaat
                af_tanpa_keputusan=rasio(unit, af, af & c),                           # biaya
                af_terdeteksi_hilang=rasio(unit, af * a, (af & c) * a),               # biaya
                nonaf_tanpa_keputusan=rasio(unit, nonaf, nonaf & c))                  # deskriptif tambahan (bagian 6)
        out["data"][ds] = res
        simpan(out, OUT / "r1.json")
    # flutter cepat-teratur (analisis A) dan 08378
    ch, pt, ge = AJ.chapman(), AJ.ptbxl(), AJ.georgia_afl()
    A = {"Chapman–Shaoxing": dict(unit=ch["unit"], hr=ch["hr"], cv=ch["cv"], afl=(ch["rhythm"] == "AFL") & ~ch["ningbo"]),
         "Georgia": dict(unit=ge["unit"], hr=ge["hr"], cv=ge["cv"], afl=np.ones(len(ge["unit"]), bool)),
         "PTB-XL": dict(unit=pt["unit"], hr=pt["hr"], cv=pt["cv"], afl=(pt["y"] == 2) & pt["ok"])}
    for df in ("primer", "semua AFL"):
        out["flutter"][df] = {}
        strata = {X: [] for X in BATAS}
        for nm, d in A.items():
            m = AJ.definisi(d, df)
            out["flutter"][df][nm] = {"n_ekg": int(m.sum())}
            for X in BATAS:
                c = (d["hr"][m] >= X).astype(float)
                out["flutter"][df][nm][str(X)] = rasio(d["unit"][m], np.ones(m.sum()), c)
                den, num = AJ.agregat(d["unit"][m], {"r": c})
                strata[X].append((den, num))
        out["flutter"][df]["gabungan"] = {str(X): AJ.boot_strata(strata[X], ["r"])["r"] for X in BATAS}
    a = afdb()
    m = (a["y"] == 2) & (a["unit"] == "08378")
    out["flutter"]["08378"] = {"n_window": int(m.sum()), **{str(X): float((a["hr"][m] >= X).mean()) for X in BATAS}}
    simpan(out, OUT / "r1.json")
    log("R1 selesai")
    return out


# ── R2 ────────────────────────────────────────────────────────────────
def fitur(X, M):
    return np.stack([hrv_core.hrv_features(v) for v in ibi_dari(X, M)]).astype(np.float64)


def data_r2():
    """{data: dict(F, y (1 AFL, 0 ST), unit, hr)} pada ≥ 120 bpm, satu window per EKG."""
    ch = chapman_xm()
    ge = georgia_xm()
    pt = ptbxl_xm()
    out = {}
    m_afl = (ch["rhythm"] == "AFL") & ~ch["ningbo"] & (ch["hr"] >= 120)
    m_st = (ch["rhythm"] == "ST") & (ch["hr"] >= 120)
    for nm, (X, M, unit, hr, afl, st) in {
            "Chapman–Shaoxing": (ch["X"], ch["M"], ch["unit"], ch["hr"], m_afl, m_st),
            "Georgia": (ge["X"], ge["M"], ge["rec"], ge["hr"], ge["afl"] & (ge["hr"] >= 120),
                        (ge["kelompok"] == "sinus takikardia") & (ge["hr"] >= 120)),
            "PTB-XL": (pt["X"], pt["M"], pt["unit"], pt["hr"], (pt["y"] == 2) & (pt["hr"] >= 120),
                       pt["st"] & (pt["y"] == 0) & (pt["hr"] >= 120))}.items():
        m = afl | st
        assert not (afl & st).any()
        out[nm] = dict(F=fitur(X[m], M[m]), y=afl[m].astype(int), unit=np.char.add(nm[:3] + ":", unit[m].astype(str)), hr=hr[m])
    return out


def lipatan(unit, y, k=5, seed=SEED):
    """Fold per unit, diacak di dalam kelas unit lalu dibagi bergiliran."""
    u, inv = np.unique(unit, return_inverse=True)
    kelas = np.zeros(len(u), int)
    np.maximum.at(kelas, inv, y)
    rng = np.random.default_rng(seed)
    fu = np.empty(len(u), int)
    for c in (0, 1):
        idx = rng.permutation(np.flatnonzero(kelas == c))
        fu[idx] = np.arange(idx.size) % k
    return fu[inv]


def model_lr():
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    return make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=5000))


def oof(F, y, fold):
    s = np.zeros(len(y))
    for k in np.unique(fold):
        te = fold == k
        s[te] = model_lr().fit(F[~te], y[~te]).decision_function(F[te])
    return s


def r2():
    D = data_r2()
    IHR = hrv_core.FEATURE_NAMES.index("hr_mean")
    out = {"rancangan_sha256": sha_rancangan(), "fitur": hrv_core.FEATURE_NAMES, "pita": {}}
    for pita, (lo, hi) in {"≥ 120": (120, np.inf), "130–160": (130, 160)}.items():
        Dp = {nm: {k: v[(d["hr"] >= lo) & (d["hr"] < hi)] for k, v in d.items()} for nm, d in D.items()}
        res = {"per_data": {}, "lintas_data": {}}
        for nm, d in Dp.items():
            r = dict(n_afl=int(d["y"].sum()), n_st=int((d["y"] == 0).sum()), n_unit=int(np.unique(d["unit"]).size),
                     detak_median_afl=float(np.median(d["hr"][d["y"] == 1])) if d["y"].any() else None,
                     detak_median_st=float(np.median(d["hr"][d["y"] == 0])))
            if r["n_afl"] < 5:
                res["per_data"][nm] = r | dict(catatan="AFL < 5 EKG: tidak dinilai")
                continue
            W = bobot_boot(d["unit"], d["y"])
            r["auroc_fitur"] = {f: auroc_ci(d["F"][:, j], d["y"], d["unit"], W) for j, f in enumerate(hrv_core.FEATURE_NAMES)}
            fold = lipatan(d["unit"], d["y"])
            r["cv_semua_fitur"] = auroc_ci(oof(d["F"], d["y"], fold), d["y"], d["unit"], W)
            r["cv_detak_saja"] = auroc_ci(oof(d["F"][:, [IHR]], d["y"], fold), d["y"], d["unit"], W)
            res["per_data"][nm] = r
            log(f"R2 {pita} {nm}: AFL {r['n_afl']}, ST {r['n_st']}, CV semua {r['cv_semua_fitur'][0]:.3f}, "
                f"detak {r['cv_detak_saja'][0]:.3f}")
        g = {k: np.concatenate([d[k] for d in Dp.values()]) for k in ("F", "y", "unit")}
        Wg = bobot_boot(g["unit"], g["y"])
        res["gabungan_auroc_fitur"] = {f: auroc_ci(g["F"][:, j], g["y"], g["unit"], Wg) for j, f in enumerate(hrv_core.FEATURE_NAMES)}
        for uji in Dp:
            latih = [nm for nm in Dp if nm != uji]
            Ft = np.concatenate([Dp[nm]["F"] for nm in latih])
            yt = np.concatenate([Dp[nm]["y"] for nm in latih])
            du = Dp[uji]
            if du["y"].sum() < 5:
                res["lintas_data"][uji] = dict(latih=latih, catatan="AFL < 5 EKG di data uji: tidak dinilai")
                continue
            res["lintas_data"][uji] = dict(
                latih=latih, n_afl=int(du["y"].sum()), n_st=int((du["y"] == 0).sum()),
                semua_fitur=auroc_ci(model_lr().fit(Ft, yt).decision_function(du["F"]), du["y"], du["unit"]),
                detak_saja=auroc_ci(model_lr().fit(Ft[:, [IHR]], yt).decision_function(du["F"][:, [IHR]]), du["y"], du["unit"]))
            log(f"R2 {pita} lintas → {uji}: semua {res['lintas_data'][uji]['semua_fitur'][0]:.3f}, "
                f"detak {res['lintas_data'][uji]['detak_saja'][0]:.3f}")
        out["pita"][pita] = res
    # tafsir yang dikunci: model semua fitur, lintas data, pita 130–160 bpm
    t = {}
    for uji, r in out["pita"]["130–160"]["lintas_data"].items():
        if "semua_fitur" in r:
            v = r["semua_fitur"][0]
            t[uji] = dict(auroc=v, tafsir="memuat informasi pemisah" if v >= 0.90 else
                          "praktis tidak memisahkan" if v <= 0.70 else "informasi parsial")
    out["tafsir"] = t
    simpan(out, OUT / "r2.json")
    log("R2 selesai:", json.dumps(t, ensure_ascii=False))
    return out


# ── R3 ────────────────────────────────────────────────────────────────
def cosen(ibi_ms):
    """COSEn (Lake & Moorman 2011): m = 1; r mulai 30 ms, naik 1 ms sampai ≥ 5 kecocokan panjang 2 (maks 1000 ms);
    COSEn = SampEn + ln(2r) − ln(rerata RR), RR dan r dalam detik. NaN bila tidak terdefinisi."""
    x = np.asarray(ibi_ms, np.float64) / 1000.0
    n = x.size
    if n < 4:
        return np.nan
    iu = np.triu_indices(n - 1, 1)                      # pasangan templat (i < j), N − m templat untuk kedua panjang
    b = np.abs(x[:n - 1, None] - x[None, :n - 1])[iu]
    a = np.maximum(b, np.abs(x[1:, None] - x[None, 1:])[iu])
    if a.size < 5:
        return np.nan
    r_ms = max(30, int(np.ceil(np.partition(a, 4)[4] * 1000.0 - 1e-6)))
    if r_ms > 1000:
        return np.nan
    r = r_ms / 1000.0
    A, B = int((a <= r + 1e-9).sum()), int((b <= r + 1e-9).sum())
    return float(np.log(B / A) + np.log(2 * r) - np.log(x.mean()))


def cosen_af(X, M):
    c = np.array([cosen(v) for v in ibi_dari(X, M)])
    return c > COSEN_AF, c


def r3():
    out = {"rancangan_sha256": sha_rancangan(), "ambang": COSEN_AF}
    # sintetis (generator, seed, dan pemotongan 30 detak sama dengan v3.2)
    sint, ambang = {}, {}
    for j, (jn, (kind, scale)) in enumerate(T32.JITTERS.items()):
        tab = np.zeros((len(T32.BPMS), 1))
        for bi, bpm in enumerate(T32.BPMS):
            seqs = [hrv_core.build_sequence(v) for v in T32.synthetic_ibi(bpm, kind, scale, T32.N_SYNTH, T32.SEED + 1000 * j + bpm)]
            af, _ = cosen_af(np.stack([s[0] for s in seqs]), np.stack([s[1] for s in seqs]))
            tab[bi, 0] = 1.0 - af.mean()
        sint[jn] = tab[:, 0].tolist()
        ambang[jn] = T32.normal_threshold(tab)
    v32 = json.loads((ROOT / "cache/v3_2/ringkasan.json").read_text())["threshold"]["v31"]
    out["sintetis"] = dict(bpm=T32.BPMS, bukan_af=sint, ambang_cosen=ambang, ambang_p2=v32)
    log("R3 sintetis:", ambang, "P2:", v32)
    # AFDB
    a = afdb()
    c_af, c = cosen_af(a["X"], a["M"])
    S = {"COSEn": c_af.astype(float), "P2": a["p2"], "D-1": a["d1"].astype(float)}
    P = (("COSEn", "P2"), ("COSEn", "D-1"))
    kel = {"Normal": a["y"] == 0, "Normal ≥ 120 bpm": (a["y"] == 0) & (a["hr"] >= 120), "AFIB": a["y"] == 1, "AFL": a["y"] == 2,
           "AFL 08378": (a["y"] == 2) & (a["unit"] == "08378"), "AFL selain 08378": (a["y"] == 2) & (a["unit"] != "08378")}
    out["afdb"] = {k: bandingkan(a["unit"][m], {s: v[m] for s, v in S.items()}, P) for k, m in kel.items()}
    out["afdb"]["cosen_nan"] = int(np.isnan(c).sum())
    # data eksternal
    ch, ge, pt = chapman_xm(), georgia_xm(), ptbxl_xm()
    L = H16.latihan()
    J = L["J"]
    baris = np.concatenate([np.flatnonzero((J["sumber"] == s) & (J["mode"] == "perangkat") & J["ok"]) for s in np.unique(J["sumber"])])
    assert np.array_equal(J["hr"][baris], L["hr"])
    sumber = {
        "Chapman": dict(X=ch["X"], M=ch["M"], unit=ch["unit"], hr=ch["hr"], cv=ch["cv"], P2=ch["p31"].argmax(1) != 0, D1=None),
        "Georgia": dict(X=ge["X"], M=ge["M"], unit=ge["rec"], hr=ge["hr"], cv=ge["cv"], P2=ge["p31"].argmax(1) != 0,
                        D1=ge["d1"] > AMBANG_D1),
        "PTB-XL": dict(X=pt["X"], M=pt["M"], unit=pt["unit"], hr=pt["hr"], cv=pt["cv"], P2=np.nan_to_num(pt["p31"]).argmax(1) != 0,
                       D1=pt["d1"] > AMBANG_D1),
        "Latihan (v3.3)": dict(X=J["X"][baris], M=J["M"][baris], unit=L["subjek"], hr=L["hr"], cv=L["cv"],
                               P2=L["p31"].argmax(1) != 0, D1=H16.tahap1(L["logit"])[1] > AMBANG_D1)}
    for nm, d in sumber.items():
        log("R3 COSEn:", nm)
        d["COSEn"], d["c"] = cosen_af(d["X"], d["M"])
    ch_afl_sx = (ch["rhythm"] == "AFL") & ~ch["ningbo"]
    kelompok = {
        "ST klinis ≥ 120 bpm": {"Chapman": (ch["rhythm"] == "ST") & (ch["hr"] >= 120),
                                "Georgia": (ge["kelompok"] == "sinus takikardia") & (ge["hr"] >= 120),
                                "PTB-XL": pt["st"] & (pt["y"] == 0) & (pt["hr"] >= 120)},
        "Latihan ≥ 120 bpm": {"Latihan (v3.3)": L["hr"] >= 120},
        "Flutter cepat-teratur (analisis A, primer)": {
            "Chapman": ch_afl_sx & (ch["hr"] >= 120) & (ch["cv"] < 0.08),
            "Georgia": ge["afl"] & (ge["hr"] >= 120) & (ge["cv"] < 0.08),
            "PTB-XL": (pt["y"] == 2) & (pt["hr"] >= 120) & (pt["cv"] < 0.08)},
        "AFIB berlabel": {"Georgia": (ge["y_rek"] == 1) & ~ge["afl"], "PTB-XL": pt["y"] == 1},
        "AFL berlabel": {"Georgia": ge["afl"], "PTB-XL": pt["y"] == 2},
    }
    out["eksternal"] = {}
    for kn, per in kelompok.items():
        out["eksternal"][kn] = {}
        for nm, m in per.items():
            d = sumber[nm]
            s = {"COSEn": d["COSEn"][m], "P2": d["P2"][m]}
            if d["D1"] is not None:
                s["D-1"] = d["D1"][m]
            pas = tuple(("COSEn", k) for k in s if k != "COSEn")
            out["eksternal"][kn][nm] = bandingkan(d["unit"][m], s, pas) | dict(cosen_nan=int(np.isnan(d["c"][m]).sum()))
    simpan(out, OUT / "r3.json")
    log("R3 selesai")
    return out


# ── R4 ────────────────────────────────────────────────────────────────
AF_ATR = ("(AFIB", "(AFL")
AKAR_ATR = {"AFDB": ROOT / "data/afdb", "LTAFDB": ROOT / "data/ltafdb", "MIT-BIH": ROOT / "data/mitdb"}


def interval_atr(base, af_label=AF_ATR):
    """Interval AF dari label ritme .atr (berlaku sampai label ritme berikutnya; pola v16.6 `interval_ritme`) + durasi rekaman."""
    fs, n = A12.baca_hea(base)[:2]
    s, _, aux = A12.baca_atr(base)
    rr = [(si / fs, a.strip("\x00").strip()) for si, a in zip(s, aux) if a.strip("\x00").strip().startswith("(")]
    return [(t0, rr[i + 1][0] if i + 1 < len(rr) else n / fs) for i, (t0, lab) in enumerate(rr) if lab in af_label], n / fs


def data_r4(ds):
    """Window analisis naskah (pemuat v16.5–v16.7), alarm per window sebelum aturan (S1: D-1, R: P2, (R, N)), semua rekaman
    data itu dengan unit dan interval AF anotasi + durasi."""
    if ds == "AFDB":
        d = E._afdb()
    elif ds in ("LTAFDB", "MIT-BIH"):
        d = E._ext(ds)
    elif ds == "CPSC 2021":
        d = E._cpsc()
    elif ds in ("SHDB-AF", "incartdb"):
        d, _ = C.muat(ds)
    else:
        d, _ = K.muat("Icentia")
        d = K.bagian(d, d["grup"] == "AF")
    d = dict(d, v31=np.atleast_2d(d["v31"]), d1=np.asarray(d["d1"], bool))
    if ds in AKAR_ATR:
        recs = sorted(set(R[0] for R in R163.rekaman(ds))) if ds != "AFDB" else sorted(set(d["rec"]))
        unit = {r: (R163.subjek(ds, r) if ds != "AFDB" else r) for r in recs}
        if ds == "AFDB":                                             # 00735 dan 03665 tanpa sinyal: tidak ada di data AFDB
            assert len(recs) == 23
        iv = {r: interval_atr(AKAR_ATR[ds] / r) for r in recs}
    elif ds == "CPSC 2021":
        recs = list(U162.K15.rekaman_cpsc())
        unit = {r: U162.subjek(r) for r in recs}
        iv = {}
        for r in recs:
            fs, n = A12.baca_hea(U162.K15.CPSC / r)[:2]
            iv[r] = ([(a, b) for a, b, _ in U162.interval_af(r)], n / fs)
    elif ds in ("SHDB-AF", "incartdb"):
        recs = C.rekaman(ds)
        unit = C.unit_rekaman(ds)
        iv = {}
        for r in recs:
            fs, n = A12.baca_hea(C.AKAR[ds] / r)[:2]
            iv[r] = ([(a, b) for a, b, af in C.interval_ritme(ds, r) if af], n / fs)
            if ds == "SHDB-AF":                                      # paritas pembaca label dengan v16.6
                assert iv[r][0] == interval_atr(C.AKAR[ds] / r, tuple(C.AF_LABEL))[0]
    else:
        sel = [x for x in K.seleksi() if x["group"] == "AF"]
        recs = [x["segment"] for x in sel]
        unit = {x["segment"]: x["patient"] for x in sel}
        iv = {}
        for r in recs:
            fs = float((K.IC_DATA / f"{r}.hea").read_text().split()[2])
            n = int((K.IC_DATA / f"{r}.hea").read_text().split()[3])
            iv[r] = ([(a, b) for a, b, lab in K.interval_icentia(r) if lab in K.AF_LABEL], n / fs)
    assert set(d["rec"]) <= set(recs), ds
    return d, recs, unit, iv


def _dur(iv):
    g = E._gabung(np.asarray(iv, float).reshape(-1, 2))
    return float((g[:, 1] - g[:, 0]).sum()) if len(g) else 0.0


def r4_data(ds):
    d, recs, unit, iv = data_r4(ds)
    L = d["langkah"]
    S1 = E.aturan(d["rec"], d["start"], d["d1"], L)
    RR = np.stack([E.aturan(d["rec"], d["start"], v, L) for v in d["v31"]])
    n_rep = len(RR)
    kol = ("n_ann30", "det_ann_S1", "det_ann_R", "n_ref30", "det_ref_S1", "det_ref_R", "af_detik", "af_tertutup",
           "palsu_S1", "palsu_R", "jam_nonaf")
    per_unit = {}
    urut = {r: np.flatnonzero(d["rec"] == r) for r in np.unique(d["rec"])}
    for r in recs:
        u = str(unit[r])
        acc = per_unit.setdefault(u, dict.fromkeys(kol, 0.0))
        af_iv, dur_rec = iv[r]
        A = E._gabung(np.asarray(af_iv, float).reshape(-1, 2))
        ann30 = [e for e in A if e[1] - e[0] >= E.PRIMER]
        m = urut.get(r, np.zeros(0, int))
        m = m[np.argsort(d["start"][m], kind="stable")]
        s = d["start"][m]
        Wn = np.stack([s, s + E.W], 1) if len(s) else np.zeros((0, 2))
        D_S1 = E._run(s, S1[m], L)
        D_R = [E._run(s, x[m], L) for x in RR]
        Rref = E._run(s, d["y2"][m] == 1, L)
        ref30 = [e for e in Rref if e[1] - e[0] >= E.PRIMER]
        acc["n_ann30"] += len(ann30)
        acc["det_ann_S1"] += sum(E._overlap(e[None], D_S1) > 0 for e in ann30)
        acc["det_ann_R"] += np.mean([sum(E._overlap(e[None], D) > 0 for e in ann30) for D in D_R])
        acc["n_ref30"] += len(ref30)
        acc["det_ref_S1"] += sum(E._overlap(e[None], D_S1) > 0 for e in ref30)
        acc["det_ref_R"] += np.mean([sum(E._overlap(e[None], D) > 0 for e in ref30) for D in D_R])
        af_det = _dur(A)
        acc["af_detik"] += af_det
        acc["af_tertutup"] += E._overlap(A, Wn) if len(A) and len(Wn) else 0.0
        acc["palsu_S1"] += (_dur(D_S1) - (E._overlap(D_S1, A) if len(A) and len(D_S1) else 0.0)) / 60.0
        acc["palsu_R"] += np.mean([(_dur(D) - (E._overlap(D, A) if len(A) and len(D) else 0.0)) / 60.0 for D in D_R])
        acc["jam_nonaf"] += max(dur_rec - af_det, 0.0) / 3600.0
    U = sorted(per_unit)
    v = {k: np.array([per_unit[u][k] for u in U], float) for k in kol}
    # paritas: Se episode definisi naskah sama dengan v16.5 `metrik` (S1, ulangan 0 untuk R)
    m1 = E.metrik(d["rec"], d["start"], d["y2"], S1, L)
    assert int(v["n_ref30"].sum()) == m1["n_ref_30"], (ds, v["n_ref30"].sum(), m1["n_ref_30"])
    assert abs(v["det_ref_S1"].sum() / v["n_ref30"].sum() - m1["se_episode_30"]) < 1e-12
    mR = np.mean([E.metrik(d["rec"], d["start"], d["y2"], x, L)["se_episode_30"] for x in RR])
    assert abs(v["det_ref_R"].sum() / v["n_ref30"].sum() - mR) < 1e-9

    def b(den, nums):
        keep = v[den] > 0
        return AJ.boot_strata([(v[den][keep], {k: v[k][keep] for k in nums})], list(nums),
                              ((nums[0], nums[1]),) if len(nums) == 2 else ())
    return dict(n_rekaman=len(recs), n_rekaman_dengan_window=len(urut), n_unit=len(U), ulangan_R=n_rep,
                n_episode_anotasi_30=int(v["n_ann30"].sum()), n_episode_naskah_30=int(v["n_ref30"].sum()),
                se_anotasi=b("n_ann30", ("det_ann_S1", "det_ann_R")), se_naskah=b("n_ref30", ("det_ref_S1", "det_ref_R")),
                cakupan_waktu_af=b("af_detik", ("af_tertutup",)),
                palsu_menit_per_jam_nonaf=b("jam_nonaf", ("palsu_S1", "palsu_R")),
                jam_af=float(v["af_detik"].sum() / 3600), jam_nonaf=float(v["jam_nonaf"].sum()))


PITA_DURASI = ((30, 60, "30–60 s"), (60, 120, "60–120 s"), (120, np.inf, "≥ 120 s"))


def r4_rincian_data(ds):
    """Post-hoc deskriptif (RANCANGAN bagian 6): episode anotasi ≥ 30 s per pita durasi, dan penyebab episode terlewat:
    tanpa window analisis di dalam episode, rentang run window di dalam episode < 30 s (aturan 30 s tidak bisa terpicu dari
    window di dalamnya), atau dapat dinilai."""
    d, recs, unit, iv = data_r4(ds)
    L = d["langkah"]
    S1 = E.aturan(d["rec"], d["start"], d["d1"], L)
    RR = np.stack([E.aturan(d["rec"], d["start"], v, L) for v in d["v31"]])
    kat = [nm for *_, nm in PITA_DURASI] + ["tanpa window", "rentang < 30 s", "dapat dinilai"]
    per_unit = {}
    urut = {r: np.flatnonzero(d["rec"] == r) for r in np.unique(d["rec"])}
    for r in recs:
        acc = per_unit.setdefault(str(unit[r]), {k: [0.0, 0.0, 0.0] for k in kat})   # [n, det S1, det R]
        A = E._gabung(np.asarray(iv[r][0], float).reshape(-1, 2))
        m = urut.get(r, np.zeros(0, int))
        m = m[np.argsort(d["start"][m], kind="stable")]
        s = d["start"][m]
        D_S1 = E._run(s, S1[m], L)
        D_R = [E._run(s, x[m], L) for x in RR]
        for e in A:
            if e[1] - e[0] < E.PRIMER:
                continue
            det = [float(E._overlap(e[None], D_S1) > 0), float(np.mean([E._overlap(e[None], D) > 0 for D in D_R]))]
            dalam = (s >= e[0]) & (s + E.W <= e[1])
            run = E._run(s, dalam, L)
            span = float((run[:, 1] - run[:, 0]).max()) if len(run) else 0.0
            for k in ([nm for lo, hi, nm in PITA_DURASI if lo <= e[1] - e[0] < hi]
                      + ["tanpa window" if not dalam.any() else "rentang < 30 s" if span < E.PRIMER else "dapat dinilai"]):
                acc[k][0] += 1
                acc[k][1] += det[0]
                acc[k][2] += det[1]
    U = sorted(per_unit)
    out = {}
    for k in kat:
        n = np.array([per_unit[u][k][0] for u in U])
        keep = n > 0
        res = dict(n_episode=int(n.sum()))
        if keep.any():
            res |= AJ.boot_strata([(n[keep], {"S1": np.array([per_unit[u][k][1] for u in U])[keep],
                                              "R": np.array([per_unit[u][k][2] for u in U])[keep]})], ["S1", "R"])
        out[k] = res
    return out


def r4_rincian():
    path = OUT / "r4_rincian.json"
    out = json.loads(path.read_text()) if path.exists() else {"rancangan_sha256": sha_rancangan(), "post_hoc": True, "data": {}}
    for ds in ("AFDB", "LTAFDB", "MIT-BIH", "CPSC 2021", "SHDB-AF", "incartdb", "Icentia11k"):
        if ds in out["data"]:
            continue
        log("R4 rincian:", ds)
        out["data"][ds] = r4_rincian_data(ds)
        simpan(out, path)
    log("R4 rincian selesai")
    return out


def r4():
    path = OUT / "r4.json"
    out = json.loads(path.read_text()) if path.exists() else {"rancangan_sha256": sha_rancangan(), "data": {}}
    for ds in ("AFDB", "LTAFDB", "MIT-BIH", "CPSC 2021", "SHDB-AF", "incartdb", "Icentia11k"):
        if ds in out["data"]:
            continue
        log("R4:", ds)
        out["data"][ds] = r4_data(ds)
        r = out["data"][ds]
        log(f"  episode anotasi {r['n_episode_anotasi_30']} vs naskah {r['n_episode_naskah_30']}; Se S1 "
            f"{r['se_anotasi']['det_ann_S1']['nilai']:.3f} (naskah {r['se_naskah']['det_ref_S1']['nilai']:.3f})")
        simpan(out, path)
    log("R4 selesai")
    return out


if __name__ == "__main__":
    for bagian in sys.argv[1:] or ["r1", "r2", "r3", "r4"]:
        {"r1": r1, "r2": r2, "r3": r3, "r4": r4, "r4_rincian": r4_rincian}[bagian]()
