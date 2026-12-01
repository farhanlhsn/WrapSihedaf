"""Analisis tambahan paper 1 versi jurnal dari cache, tanpa training (jawaban review internal 2 Desember 2026).

  urutan   : efek pooling (per-fold vs pooled) diukur ulang di titik lain urutan dekomposisi, yaitu pada window detektor,
             untuk P0 (model fold dekomposisi, argmax) dan P2 (referensi, bias cross-fit).
  sesp     : sensitivitas dan spesifisitas per kelas (tidak bergantung prevalensi) untuk langkah stride naskah D, E, F
             (cache dekomposisi E, F, G), dengan CI bootstrap pasien yang sama dengan Tabel 2 naskah.
  lopo     : leave-one-AFL-patient-out untuk P2 − P0 dan P2 − P1 (pola v3.2 "tanpa 04936": pasien dibuang dari penilaian dan
             dari pemilihan bias cross-fit; model fold tidak dilatih ulang). Pasien 04936 harus sama dengan cache v3.2 (assert).

Jalankan dari root repo:  python publikasi/paper1/jurnal/analisis_cepat.py   (lopo paralel 7 proses)
Keluaran: cache/publikasi/paper1_jurnal/analisis_cepat.json
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "v3.2_uji_takikardia"), str(ROOT / "publikasi"), str(ROOT / "v3_evaluasi_robust")]
OUT = ROOT / "cache/publikasi/paper1_jurnal/analisis_cepat.json"
AFL_PATIENTS = ["04043", "04908", "04936", "06426", "07910", "08215", "08378"]
KELAS = ("Normal", "AF", "AFL")


def _sesp(cm):
    """cm (..., 3, 3) → sensitivitas dan spesifisitas per kelas (..., 3)."""
    tot = cm.sum((-1, -2))[..., None]
    tp = np.diagonal(cm, axis1=-2, axis2=-1)
    pos, pred = cm.sum(-1), cm.sum(-2)
    tn = tot - pos - pred + tp
    return tp / np.maximum(pos, 1e-12), tn / np.maximum(tot - pos, 1e-12)


def sesp():
    import dekomposisi_v1 as DK
    cv = DK.cv
    S = DK.muat_set()
    lab, det = S["lab"], S["det"]
    patients = np.unique(det["rec"])
    W = cv.bootstrap_weights(cv.patient_strata(det["y"], det["rec"], patients), DK.N_BOOT, seed=DK.evl.SEED)
    oofs = [np.load(DK.OUT / f"oof_r{r}.npz") for r in range(DK.N_REPEATS)]
    keep = DK.jarangkan(lab["t"], lab["rec"], lab["y"])
    w_af = np.where(lab["y"] == 1, 2.0, 1.0)
    langkah = {"D": (None, None), "E": (keep, None), "F": (keep, w_af)}       # huruf naskah
    ring = json.loads((DK.OUT / "ringkasan.json").read_text())["langkah"]
    out = {}
    for k, (m, w) in langkah.items():
        m = np.ones(len(lab["y"]), bool) if m is None else m
        ww = np.ones(m.sum()) if w is None else w[m]
        cms = np.stack([DK.cms_berbobot(lab["y"][m], o["lab"].argmax(1)[m], lab["rec"][m], patients, ww) for o in oofs])
        # paritas: macro-F1 titik sama dengan ringkasan dekomposisi (huruf cache = huruf naskah + 1)
        mf = cv.point_metrics(cms)["Macro-F1"].mean()
        assert abs(mf - ring[chr(ord(k) + 1)]["Macro-F1"][0]) < 1e-9, (k, mf)
        se, sp = _sesp(cms.sum(1))                                              # (R, 3)
        bse, bsp = _sesp(np.einsum("bp,rpij->brij", W, cms))                   # (B, R, 3)
        bse, bsp = bse.mean(1), bsp.mean(1)
        out[k] = {f"{m_}_{KELAS[c]}": [float(v.mean(0)[c]), *map(float, np.percentile(b[:, c], [2.5, 97.5]))]
                  for m_, v, b in (("se", se, bse), ("sp", sp, bsp)) for c in range(3)}
        out[k]["_boot"] = (bse, bsp)
    for a, b in (("D", "E"), ("E", "F")):
        for m_, i in (("se", 0), ("sp", 1)):
            for c in range(3):
                d = out[b]["_boot"][i][:, c] - out[a]["_boot"][i][:, c]
                out[b][f"d_{m_}_{KELAS[c]}"] = [out[b][f"{m_}_{KELAS[c]}"][0] - out[a][f"{m_}_{KELAS[c]}"][0],
                                                *map(float, np.percentile(d, [2.5, 97.5]))]
    for k in out:
        out[k].pop("_boot")
    return out


def urutan():
    import dekomposisi_v1 as DK
    import takikardia as T
    cv = DK.cv
    d = T.load()
    pred, _, _ = T.cached_predictions(d)
    folds = d["folds"]
    out = {}
    for nama, P in (("P0", pred["v1"]), ("P2", pred["v31"])):
        cms = np.stack([cv.patient_cms(d["y"], p, d["rec"], d["patients"]) for p in P])
        pooled = float(cv.point_metrics(cms)["Macro-F1"].mean())
        per_fold = float(np.mean([DK.rata_per_fold(d["y"], p, folds[r]) for r, p in enumerate(P)]))
        out[nama] = {"pooled": pooled, "per_fold": per_fold, "selisih": pooled - per_fold}
    ring = json.loads((ROOT / "cache/v3_2/ringkasan.json").read_text())["sens_all"]["rows"]
    assert abs(out["P0"]["pooled"] - ring["v1"]["Macro-F1"][0]) < 1e-9
    assert abs(out["P2"]["pooled"] - ring["v31"]["Macro-F1"][0]) < 1e-9
    return out


def _lopo(p):
    import takikardia as T
    d = T.load()
    keep = d["rec"] != p
    pr = T.oof_predictions(d, keep)
    hasil = T.metrics_with_ci(d, {k: pr[k] for k in ("v1", "v2_prod", "v31")}, keep)
    print("lopo", p, {k: [round(x, 3) for x in v] for k, v in hasil["pairs_v31_minus"].items()}, flush=True)
    return p, hasil


def lopo():
    with ProcessPoolExecutor(max_workers=len(AFL_PATIENTS)) as ex:
        hasil = dict(ex.map(_lopo, AFL_PATIENTS))
    ref = json.loads((ROOT / "cache/v3_2/ringkasan.json").read_text())["sens_wo"]["pairs_v31_minus"]
    for k in ("v1", "v2_prod"):
        assert max(abs(a - b) for a, b in zip(hasil["04936"]["pairs_v31_minus"][k], ref[k])) < 1e-9, k
    return hasil


def main():
    out = {"sesp": sesp(), "urutan": urutan()}
    print("sesp", json.dumps(out["sesp"])[:600], "\nurutan", out["urutan"], flush=True)
    out["lopo"] = lopo()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1))
    print("tulis", OUT)


if __name__ == "__main__":
    main()
