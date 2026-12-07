"""Analisis tambahan versi jurnal paper 2 (rancangan dikunci di RANCANGAN.md, 29 November 2026). Evaluasi saja, tanpa training.

A. Flutter cepat dan teratur di luar AFDB: alarm P2 (paket v3.1) vs D-0/D-1 (ECGFounder zero-shot) di Chapman–Shaoxing, Georgia,
   PTB-XL (primer) dan Chapman–Ningbo, MIT-BIH (sekunder).
B. Alarm per pita detak pada window non-AF di 14 dataset (deskriptif), dengan paritas ke ringkasan v16.2–v16.4, v16.1 dan paper 2.

Pemuat data diimpor dari v8, v13, v16, v16.3–v16.9 (tidak disalin). Jalankan dari root repo (±5–10 menit CPU, bisa dilanjutkan):
  python publikasi/paper2/jurnal/analisis.py            # A lalu B
  python publikasi/paper2/jurnal/analisis.py a|b
Keluaran: cache/publikasi/paper2/jurnal/{a,b}.json (+ ptbxl_hrcv.npz, chapman_p31.npz sebagai cache antara).
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "v16.9_sinus_bradikardia"), str(ROOT / "v8_chapman_shaoxing")]
import bradikardia as B9  # noqa: E402  (v16.9; membawa v16.3–v16.7, v16, v13)

R163, U164, K = B9.R163, B9.U164, B9.K
H16 = R163.H16
E13 = H16.E13
hrv_core = E13.hrv_core

OUT = ROOT / "cache/publikasi/paper2/jurnal"
N_BOOT, SEED = 2000, 2026
AMBANG_D1 = R163.AMBANG                     # −1 (v16.2)
SHAOXING_MAX = 10646                         # v8: JS00001–JS10646 = Chapman–Shaoxing
PITA5 = ((0, 100, "< 100"), (100, 110, "100–110"), (110, 120, "110–120"), (120, 140, "120–140"), (140, np.inf, "≥ 140"))
PITA4 = ((0, 100, "< 100"), (100, 110, "100–110"), (110, 120, "110–120"), (120, np.inf, "≥ 120"))
DATASET_B9 = B9.DATASET


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def simpan(obj, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, indent=1, ensure_ascii=False, default=float))
    tmp.replace(path)


# ── statistik ─────────────────────────────────────────────────────────
def agregat(unit, sistem):
    """Per unit: jumlah window (den) dan jumlah window positif per sistem (num)."""
    u, inv = np.unique(np.asarray(unit).astype(str), return_inverse=True)
    den = np.bincount(inv, minlength=len(u)).astype(float)
    num = {k: np.bincount(inv, weights=np.asarray(v, float), minlength=len(u)) for k, v in sistem.items()}
    return den, num


def boot_strata(strata, kunci, pasangan=(), n_boot=N_BOOT, seed=SEED):
    """Fraksi Σnum/Σden dengan bootstrap unit berstrata (resample unit di dalam tiap strata). strata: [(den, num)]."""
    rng = np.random.default_rng(seed)
    tot_den = np.zeros(n_boot)
    tot = {k: np.zeros(n_boot) for k in kunci}
    for den, num in strata:
        for a in range(0, n_boot, 100):                                # per 100 sampel: hemat memori bila unit puluhan ribu
            b = min(a + 100, n_boot)
            idx = rng.integers(0, len(den), (b - a, len(den)))
            tot_den[a:b] += den[idx].sum(1)
            for k in kunci:
                tot[k][a:b] += num[k][idx].sum(1)
    n = float(sum(d.sum() for d, _ in strata))
    out = dict(n_window=int(n), n_unit=int(sum(len(d) for d, _ in strata)))
    with np.errstate(invalid="ignore", divide="ignore"):
        for k in kunci:
            out[k] = dict(nilai=float(sum(nm[k].sum() for _, nm in strata) / n) if n else None,
                          ci=np.nanpercentile(tot[k] / tot_den, [2.5, 97.5]).tolist() if n else None)
        for a, b in pasangan:
            d = tot[a] / tot_den - tot[b] / tot_den
            out[f"{a} − {b}"] = dict(delta=out[a]["nilai"] - out[b]["nilai"], ci=np.nanpercentile(d, [2.5, 97.5]).tolist(),
                                     p_lebih=float(np.nanmean(d > 0)))
    return out


# ── data ──────────────────────────────────────────────────────────────
def paket_v31():
    from predictor import ECGPredictor
    return ECGPredictor(str(ROOT / "v3.1_kalibrasi_produksi/model_export"), name="sihedaf_v3_1", device="cpu")


def chapman():
    """Window Chapman yang lolos cek (v8.load_chapman) + p31 paket v3.1 dari X/M; paritas ST ≥ 120 bpm dengan paper 2."""
    import chapman as V8
    ch = V8.load_chapman()
    p = OUT / "chapman_p31.npz"
    if p.exists():
        p31 = np.load(p)["p31"]
    else:
        P = paket_v31()
        p31 = np.concatenate([P.predict_proba_sequences(ch["X"][i:i + 4096], ch["M"][i:i + 4096])
                              for i in range(0, len(ch["X"]), 4096)]).astype(np.float32)
        p.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(p, p31=p31)
    assert len(p31) == len(ch["record"])
    ref = json.loads((ROOT / "publikasi/paper2/angka.json").read_text())["chap"]["p2"]
    st = (ch["rhythm"] == "ST") & (ch["hr"] >= 120)
    alarm = p31.argmax(1) != 0
    assert int(st.sum()) == ref["n120"], (int(st.sum()), ref["n120"])
    assert abs(alarm[st].mean() - ref["alarm120"]) < 1e-6, (alarm[st].mean(), ref["alarm120"])
    ningbo = np.array([int(r[2:]) > SHAOXING_MAX for r in ch["record"]])
    return dict(unit=ch["record"], hr=ch["hr"], cv=ch["cv"], rhythm=ch["rhythm"], cls=ch["cls"], p31=p31, ningbo=ningbo)


def ptbxl():
    """PTB-XL (urutan v13.ptbxl = cache v15/v13): p31 v15, d1 dari logit v13, detak/CV window detektor (dihitung ulang, p31 di-assert)."""
    P15 = dict(np.load(ROOT / "cache/v15/ptbxl.npz"))
    d1 = H16.tahap1(np.load(ROOT / "cache/v13/ptbxl_50hz.npz")["logit"])[1]
    p = OUT / "ptbxl_hrcv.npz"
    if p.exists():
        z = np.load(p)
        hr, cvv, p31u = z["hr"], z["cv"], z["p31"]
        assert np.array_equal(z["ecg_id"], P15["ecg_id"])
    else:
        P = E13.ptbxl()
        assert np.array_equal(P["ecg_id"], P15["ecg_id"]) and np.array_equal(P["y"], P15["y"])
        hr = np.full(len(P["y"]), np.nan)
        cvv = np.full(len(P["y"]), np.nan)
        seqs, ok = [], []
        for i, w in enumerate(P["ecg"]):
            ws, _ = hrv_core.signal_to_windows(np.asarray(w, np.float64), P["fs"], hrv_core.WINDOW_SEC)
            if ws and ws[0]["ok"]:
                ibi = np.asarray(ws[0]["ibi_ms"], np.float64)
                hr[i], cvv[i] = 60000.0 / ibi.mean(), ibi.std() / ibi.mean()
                seqs.append(hrv_core.build_sequence(ibi))
                ok.append(i)
        p31u = np.full((len(P["y"]), 3), np.nan, np.float32)
        p31u[ok] = paket_v31().predict_proba_sequences(np.stack([s[0] for s in seqs]), np.stack([s[1] for s in seqs]))
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_name(p.stem + ".tmp.npz")                         # atomik: A dan B bisa berjalan bersamaan
        np.savez_compressed(tmp, hr=hr, cv=cvv, p31=p31u, ecg_id=P15["ecg_id"])
        tmp.replace(p)
    ok = ~np.isnan(P15["p31"][:, 0])
    assert np.array_equal(ok, ~np.isnan(hr)) and np.allclose(p31u[ok], P15["p31"][ok], atol=1e-6)
    return dict(unit=P15["pasien"], y=P15["y"], st=P15["st"], ok=ok, hr=hr, cv=cvv, p31=P15["p31"], d1=d1)


def georgia_afl():
    """Satu window per EKG Georgia berlabel AFL (cache v16.4)."""
    kol = {k: [] for k in ("unit", "hr", "cv", "artefak", "d1", "p31")}
    for f in sorted((ROOT / "cache/v16.4/Georgia").glob("*.npz")):
        z = np.load(f)
        if bool(z["kosong"]) or not bool(z["afl"]):
            continue
        assert z["hr"].size == 1
        kol["unit"].append(f.stem)
        for k in ("hr", "cv", "artefak", "d1"):
            kol[k].append(z[k][0])
        kol["p31"].append(z["p31"][0])
    return {k: np.array(v) for k, v in kol.items()}


# ── A ─────────────────────────────────────────────────────────────────
def _subset_a(d, m, sistem_d1=True):
    """Metrik A untuk subset m dari satu data: alarm/AFL/Normal P2, alarm D-0/D-1 (bila ada), berpasangan P2 − D-1."""
    pred = d["p31"][m].argmax(1)
    s = {"P2 alarm": pred != 0, "P2 AFL": pred == 2, "P2 Normal": pred == 0}
    if sistem_d1:
        s["D-0 alarm"] = d["d1"][m] > 0
        s["D-1 alarm"] = d["d1"][m] > AMBANG_D1
    den, num = agregat(d["unit"][m], s)
    return (den, num), boot_strata([(den, num)], list(s), (("P2 alarm", "D-1 alarm"),) if sistem_d1 else ())


def definisi(d, nama):
    hr, cvv = d["hr"], d["cv"]
    base = d["afl"]
    return {"primer": base & (hr >= 120) & (cvv < 0.08),
            "ketat": base & (hr >= 120) & (hr < 170) & (cvv < 0.05),
            "semua AFL": base}[nama]


def analisis_a():
    log("A: memuat Chapman")
    ch = chapman()
    log("A: memuat PTB-XL")
    pt = ptbxl()
    log("A: memuat Georgia")
    ge = georgia_afl()
    data = {
        "Chapman–Shaoxing": dict(unit=ch["unit"], hr=ch["hr"], cv=ch["cv"], p31=ch["p31"],
                                 afl=(ch["rhythm"] == "AFL") & ~ch["ningbo"], d1=None),
        "Chapman–Ningbo": dict(unit=ch["unit"], hr=ch["hr"], cv=ch["cv"], p31=ch["p31"],
                               afl=(ch["rhythm"] == "AFL") & ch["ningbo"], d1=None),
        "Georgia": dict(unit=ge["unit"], hr=ge["hr"], cv=ge["cv"], p31=ge["p31"], d1=ge["d1"], afl=np.ones(len(ge["unit"]), bool),
                        artefak=ge["artefak"]),
        "PTB-XL": dict(unit=pt["unit"], hr=pt["hr"], cv=pt["cv"], p31=pt["p31"], d1=pt["d1"], afl=(pt["y"] == 2) & pt["ok"]),
    }
    out = {"rancangan_sha256": _sha_rancangan(), "per_data": {}, "gabungan": {}}
    strata = {}
    for nm, d in data.items():
        out["per_data"][nm] = {}
        for df in ("primer", "ketat", "semua AFL"):
            m = definisi(d, df)
            if not m.any():
                out["per_data"][nm][df] = dict(n_window=0)
                continue
            st, res = _subset_a(d, m, d["d1"] is not None)
            res["detak_median"], res["cv_median"] = float(np.median(d["hr"][m])), float(np.median(d["cv"][m]))
            out["per_data"][nm][df] = res
            strata[(nm, df)] = st
        if nm == "Georgia":
            m = definisi(d, "primer") & ~d["artefak"]
            out["per_data"][nm]["primer tanpa artefak"] = _subset_a(d, m)[1] if m.any() else dict(n_window=0)
    # gabungan primer (H-A1: P2 di tiga data primer; H-A2: P2 − D-1 di Georgia + PTB-XL)
    for df in ("primer", "ketat", "semua AFL"):
        tiga = [strata[(nm, df)] for nm in ("Chapman–Shaoxing", "Georgia", "PTB-XL") if (nm, df) in strata]
        out["gabungan"][f"{df}: Shaoxing + Georgia + PTB-XL"] = boot_strata(tiga, ["P2 alarm", "P2 AFL", "P2 Normal"])
        dua = [strata[(nm, df)] for nm in ("Georgia", "PTB-XL") if (nm, df) in strata]
        out["gabungan"][f"{df}: Georgia + PTB-XL"] = boot_strata(dua, ["P2 alarm", "D-0 alarm", "D-1 alarm"],
                                                                (("P2 alarm", "D-1 alarm"),))
    # sekunder: MIT-BIH (tanpa CV)
    Z, _ = R163.muat("MIT-BIH")
    afl = np.char.startswith(Z["ritme"].astype(str), "(AFL")
    mit = dict(unit=Z["subjek"], p31=Z["p31"], d1=Z["d1"])
    out["per_data"]["MIT-BIH (sekunder)"] = {
        "semua AFL": _subset_a(mit, afl)[1],
        "≥ 120 bpm (tanpa CV)": _subset_a(mit, afl & (Z["hr"] >= 120))[1] if (afl & (Z["hr"] >= 120)).any() else dict(n_window=0)}
    g = out["gabungan"]
    a1 = g["primer: Shaoxing + Georgia + PTB-XL"]["P2 alarm"]["nilai"]
    a2 = g["primer: Georgia + PTB-XL"]["P2 alarm − D-1 alarm"]["p_lebih"]
    out["vonis"] = dict(H_A1=dict(nilai=a1, lolos=a1 >= 0.80), H_A2=dict(p_lebih=a2, lolos=a2 >= 0.95),
                        tafsir=("trade-off berlaku di luar AFDB" if a1 >= 0.80 and a2 >= 0.95 else
                                "keunggulan P2 khas AFDB/08378" if a1 < 0.50 else "tidak meyakinkan"))
    simpan(out, OUT / "a.json")
    log("A selesai:", json.dumps(out["vonis"], ensure_ascii=False))
    return out


# ── B ─────────────────────────────────────────────────────────────────
def _pita(hr, nonaf, unit, sistem, pita):
    res = {}
    for lo, hi, nm in pita:
        m = nonaf & (hr >= lo) & (hr < hi)
        if not m.any():
            res[nm] = dict(n_window=0)
            continue
        den, num = agregat(unit[m], {k: v[m] for k, v in sistem.items()})
        res[nm] = boot_strata([(den, num)], list(sistem))
    return res


def _paritas(res4, ref, toleransi=1e-9):
    """res4: hasil PITA4; ref: {sistem: {pita: {alarm, n}}} dari ringkasan versi lama."""
    for s_ref, s in (("v3.1 paket", "P2"), ("D-1", "D-1")):
        for nm, r in ref[s_ref].items():
            if not r["n"]:
                continue
            assert res4[nm]["n_window"] == r["n"], (s, nm, res4[nm]["n_window"], r["n"])
            assert abs(res4[nm][s]["nilai"] - r["alarm"]) < toleransi, (s, nm, res4[nm][s]["nilai"], r["alarm"])


def analisis_b():
    v162 = json.loads((ROOT / "cache/v16.2/ringkasan.json").read_text())
    v163 = json.loads((ROOT / "cache/v16.3/ringkasan.json").read_text())
    v164 = json.loads((ROOT / "cache/v16.4/ringkasan.json").read_text())
    v161 = json.loads((ROOT / "cache/v16.1/ringkasan.json").read_text())
    ref = {"CPSC 2021": v162["label_resmi"]["alarm_pita"], "MIT-BIH": v163["hasil"]["MIT-BIH"]["pita"],
           "LTAFDB": v163["hasil"]["LTAFDB"]["pita"], "NSRDB": v164["nsrdb"]["pita"], "Georgia": v164["georgia"]["pita"],
           "CinC 2017": v163["hasil"]["CinC 2017"]["pita"]}
    out = {"rancangan_sha256": _sha_rancangan(), "data": {}, "paritas": []}
    path = OUT / "b.json"
    if path.exists():
        out = json.loads(path.read_text())
    for ds in (*DATASET_B9, "Georgia", "CinC 2017", "PTB-XL", "Chapman"):
        if ds in out["data"]:
            continue
        log("B:", ds)
        if ds in DATASET_B9:
            d = B9.muat(ds)
            hr, unit, nonaf = d["hr"], d["unit"], d["y2"] == 0
            sistem = {"P2": d["v31"], "D-1": d["d1"]}
        elif ds in ("Georgia", "CinC 2017"):
            Z = U164.muat("Georgia")[0] if ds == "Georgia" else R163.muat(ds)[0]
            hr, nonaf = Z["hr"], Z["y2"] == 0
            unit = Z["rekaman"] if ds == "Georgia" else Z["subjek"]
            sistem = {"P2": Z["p31"].argmax(1) != 0, "D-1": Z["d1"] > AMBANG_D1}
        elif ds == "PTB-XL":
            pt = ptbxl()
            hr, unit, nonaf = pt["hr"], pt["unit"], (pt["y"] == 0) & pt["ok"]
            p2 = np.nan_to_num(pt["p31"]).argmax(1) != 0
            sistem = {"P2": p2, "D-1": pt["d1"] > AMBANG_D1}
            st = pt["st"] & pt["ok"]                                   # paritas STACH dengan v16.1 / paper 2
            ref_st = v161["ptbxl_kelas"]
            assert abs(p2[st].mean() - ref_st["v3.1 paket"]["STACH"]) < 1e-9, (p2[st].mean(), ref_st["v3.1 paket"]["STACH"])
            assert abs((pt["d1"][st] > 0).mean() - ref_st["D-0"]["STACH"]) < 1e-9
            out["paritas"].append(f"PTB-XL STACH: P2 {p2[st].mean():.4f}, D-0 {(pt['d1'][st] > 0).mean():.4f} (n = {int(st.sum())})")
        else:
            ch = chapman()                                             # paritas ST ≥ 120 bpm di dalam chapman()
            hr, unit, nonaf = ch["hr"], ch["unit"], ch["cls"] == 0
            sistem = {"P2": ch["p31"].argmax(1) != 0}
            out["paritas"].append("Chapman ST ≥ 120 bpm: 1.729/1.743 sama dengan paper 2")
        res = dict(n_window_nonaf=int(nonaf.sum()), pita=_pita(hr, nonaf, unit, sistem, PITA5),
                   pita4=_pita(hr, nonaf, unit, sistem, PITA4))
        if ds in ref:
            _paritas(res["pita4"], ref[ds])
            out["paritas"].append(f"{ds}: pita 4 sama dengan ringkasan lama (P2 dan D-1, n dan alarm)")
        out["data"][ds] = res
        simpan(out, path)                                              # bisa dilanjutkan per dataset
    log("B selesai;", len(out["paritas"]), "cek paritas lolos")
    return out


def _sha_rancangan():
    import hashlib
    return hashlib.sha256((HERE / "RANCANGAN.md").read_bytes()).hexdigest()


if __name__ == "__main__":
    pilih = sys.argv[1:] or ["a", "b"]
    if "a" in pilih:
        analisis_a()
    if "b" in pilih:
        analisis_b()
