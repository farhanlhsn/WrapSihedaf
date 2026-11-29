"""Analisis tambahan paper 2 setelah review eksternal (16 November 2026). Semuanya dari cache, tanpa training.

1. Sebaran prediksi (Normal/AF/AFL) pada window flutter 2:1 rekaman 08378 untuk setiap konfigurasi Tabel I, supaya recall kelas
   AFL bisa dibedakan dari alarm (AF atau AFL). Keputusan memakai bias cross-fit yang sama dengan evaluasi tiap versi
   (`sihedaf_cv.crossfit_bias`); P0 dan P1 memakai prediksi tersimpan v3.2. Recall AFL hasilnya di-assert sama dengan ringkasan
   tiap versi di `angka.py`.
2. Conformal (LAC, 90%) untuk P2 di AFDB: cakupan empiris pada fold uji, ukuran himpunan prediksi, dan rentang ambang per fold
   (prosedur = `takikardia_asli.abstain_afdb`; fraksi himpunan kosong di-assert sama dengan cache v3.3).

Jalankan dari root repo (±10 menit CPU, bisa dilanjutkan; hasil per (konfigurasi, ulangan) di cache/publikasi/paper2/tambahan/):
  python publikasi/paper2/tambahan.py
Keluaran: cache/publikasi/paper2/tambahan.json
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "v3.3_takikardia_asli"), str(ROOT / "v3_evaluasi_robust"), str(ROOT / "v2_revisi")]
import sihedaf_cv as cv  # noqa: E402

OOF = ROOT / "cache/oof_robust/detector_e30_r5_s2026"
OUT = ROOT / "cache/publikasi/paper2"
N_REPEATS, ALPHA = 5, 0.10
V11 = {"bigru_s": "bigru/bawaan", "bigru_f": "bigru/wp100", "tcn_s": "tcn/bawaan", "tcn_f": "tcn/wp100",
       "it_s": "inceptiontime/bawaan", "it_f": "inceptiontime/wp100", "mr": "minirocket/bawaan", "xgb": "xgboost/bawaan",
       "svm": "svm/bawaan"}
BERKAS = {"p2": lambda r: (OOF / f"MicroTransformer_r{r}.npz", "oof"),
          "v7a": lambda r: (OOF / f"MicroTransformer_takikardia130_r{r}.npz", "oof"),
          "v7b": lambda r: (OOF / f"MicroTransformer_takikardia160_r{r}.npz", "oof"),
          "v8a": lambda r: (ROOT / f"cache/v8/oof/afdb_chapman_r{r}.npz", "oof_afdb"),
          "v8c": lambda r: (ROOT / f"cache/v8/oof/afdb_chapman_bersih_r{r}.npz", "oof_afdb")}


def _data():
    d = np.load(ROOT / "cache/dataset_v2_detector.npz")
    return d["y"], d["records"].astype(str), np.load(OOF / "folds.npz")["folds"]


def _oof(k, r, folds):
    if k in V11:                       # v11 menyimpan OOF per fold; dirakit seperti runner.muat_hasil
        p = np.full((folds.shape[1], 3), np.nan, np.float64)
        for f in range(5):
            z = np.load(ROOT / f"cache/v11/{V11[k]}/r{r}_k{f}.npz")
            assert np.array_equal(z["idx"], np.flatnonzero(folds[r] == f)), (k, r, f)
            p[z["idx"]] = z["oof"]
        assert not np.isnan(p).any()
        return p
    path, kunci = BERKAS[k](r)
    return np.load(path)[kunci].astype(np.float64)


def kerja(job):
    """Satu (konfigurasi, ulangan): bias cross-fit → prediksi; untuk P2 juga himpunan conformal per fold uji."""
    k, r = job
    path = OUT / "tambahan" / f"{k}_r{r}.npz"
    if path.exists():
        return k, r
    import takikardia_asli as TA
    y, _, folds = _data()
    adj, _ = cv.crossfit_bias(y, _oof(k, r, folds), folds[r])
    out = {"pred": adj.argmax(1).astype(np.int8)}
    if k == "p2":
        cov, size, qs = np.zeros(len(y), bool), np.zeros(len(y), np.int8), []
        for f in range(5):
            tr, te = folds[r] != f, folds[r] == f
            q = TA.ambang_conformal(y[tr], adj[tr], ALPHA)
            S = (1.0 - adj[te]) <= q
            cov[te], size[te] = S[np.arange(te.sum()), y[te]], S.sum(1)
            qs.append(q)
        out.update(cov=cov, size=size, q=np.array(qs))
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.stem + ".tmp.npz")
    np.savez(tmp, **out)
    tmp.replace(path)
    return k, r


def main():
    y, rec, _ = _data()
    kunci = ["p2", *V11, "v7a", "v7b", "v8a", "v8c"]
    jobs = [(k, r) for k in kunci for r in range(N_REPEATS)]
    with ProcessPoolExecutor(min(6, os.cpu_count() or 1)) as ex:
        for k, r in ex.map(kerja, jobs):
            print("selesai", k, r, flush=True)
    muat = lambda k: [np.load(OUT / "tambahan" / f"{k}_r{r}.npz") for r in range(N_REPEATS)]  # noqa: E731
    pred = {k: np.stack([z["pred"] for z in muat(k)]) for k in kunci}
    v32 = np.load(ROOT / "cache/v3_2/prediksi.npz")
    assert np.array_equal(pred["p2"], v32["semuav31"]), "keputusan P2 berbeda dari cache v3.2"
    pred["p0"], pred["p1"] = v32["semuav1"], v32["semuav2_prod"]
    m08, afl = (y == 2) & (rec == "08378"), y == 2
    hasil = {"n_08378": int(m08.sum()), "konfigurasi": {}}
    for k, P in pred.items():
        hasil["konfigurasi"][k] = {
            "08378": [float((P[:, m08] == c).mean()) for c in range(3)],          # fraksi ditebak Normal / AF / AFL
            "afl_semua": [float((P[:, afl] == c).mean()) for c in range(3)],
            "se_af_afl": float((P[:, y > 0] != 0).mean()), "sp": float((P[:, y == 0] == 0).mean())}
    Z = muat("p2")
    cov, size = np.stack([z["cov"] for z in Z]), np.stack([z["size"] for z in Z])
    q = np.concatenate([z["q"] for z in Z])
    v33 = json.loads((ROOT / "cache/v3_3/ringkasan.json").read_text())["abstain"]
    kelas = ("Normal", "AFIB", "AFL")
    for c, nm in enumerate(kelas):     # himpunan kosong per kelas = "tidak yakin" varian kosong_ragu=True di v3.3
        assert abs((size[:, y == c] == 0).mean() - v33["kosong_ragu=True"]["afdb"][nm][3]) < 1e-9, nm
    assert abs(np.median(q) - v33["kosong_ragu=True"]["ambang_median"]) < 1e-6      # v3.3 menghitung di float32
    hasil["conformal_p2"] = {
        "cakupan": float(cov.mean()), "cakupan_per_kelas": {nm: float(cov[:, y == c].mean()) for c, nm in enumerate(kelas)},
        "ukuran_himpunan": [float((size == s).mean()) for s in range(4)],
        "ambang_fold": [float(q.min()), float(np.median(q)), float(q.max())], "ambang_paket": float(v33["ambang_paket"])}
    (OUT / "tambahan.json").write_text(json.dumps(hasil, indent=1, ensure_ascii=False))
    for k, r in hasil["konfigurasi"].items():
        f = r["08378"]
        print(f"{k:8s} 08378 N/AF/AFL {f[0]:.3f}/{f[1]:.3f}/{f[2]:.3f}  alarm {1 - f[0]:.3f}", flush=True)
    print(json.dumps(hasil["conformal_p2"], ensure_ascii=False), flush=True)
    print("SELESAI", flush=True)


if __name__ == "__main__":
    main()
