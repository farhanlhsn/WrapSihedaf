"""Metrik deteksi detak gaya ANSI/AAMI EC57 untuk dua front-end paper 1 (jawaban review internal 2 Desember 2026).

Evaluasi saja, tanpa training. Untuk 23 rekaman AFDB:
  detektor 50 Hz  = hrv_core.detect_rpeaks pada sinyal 50 Hz satu rekaman penuh (front-end dataset_v2_detector);
  front-end lama  = eval_versi_lama._old_backend_window (resample 250 Hz, find_peaks tinggi = rerata, jarak 0,4 s) yang
                    dijalankan per window 10 s; untuk metrik detak dipakai window kisi 10 s yang tidak tumpang tindih
                    (subset dari kisi 5 s front-end itu), sehingga setiap detak dinilai satu kali.
Karena front-end lama sering memilih gelombang lain (mis. T), metrik juga dihitung setelah pergeseran konstan per rekaman
dibuang (median selisih ke detak referensi terdekat), supaya kesalahan yang bukan sekadar geser tetap terlihat.
Referensi: anotasi .qrsc bila ada (05091, 07859), selain itu .qrs, sama dengan set window anotasi naskah. Hanya detak di
dalam segmen ritme N/AFIB/AFL yang dinilai. Pasangan satu-satu dengan toleransi 150 ms (EC57; `pembersih.cocokkan` v3.4).

Paritas yang di-assert:
  - window ekstraktor v2 dari R-peak detektor sama dengan cache/dataset_v2_detector.npz (jumlah, label, IBI) per rekaman;
  - _old_backend_window pada waktu mulai yang direkonstruksi (dekomposisi_v1.t_frontend) sama dengan old_frontend.npz.

Jalankan dari root repo:  python publikasi/paper1/jurnal/deteksi_detak.py   (±beberapa menit, 6 proses)
Keluaran: cache/publikasi/paper1_jurnal/deteksi_detak.json
"""
import json
import shutil
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "v3.4_pembersih_detak"), str(ROOT / "publikasi")]
OUT = ROOT / "cache/publikasi/paper1_jurnal/deteksi_detak.json"
TOL = 0.15
KELAS = ("Normal", "AF", "AFL")


def _ref(rec):
    import pembersih as P
    afdb = P.AFDB
    nama = f"{rec}.qrsc" if (afdb / f"{rec}.qrsc").exists() else f"{rec}.qrs"
    d = Path(tempfile.mkdtemp())
    try:
        (d / f"{rec}.atr").symlink_to(afdb / nama)
        s, _, _ = P.A12.baca_atr(d / rec)
    finally:
        shutil.rmtree(d)
    return np.unique(s), nama


def _nilai(det_s, ref_s, lab_ref, lab_det):
    """TP/FN per kelas (detak referensi), FP per kelas (detak deteksi), galat waktu pasangan (s)."""
    import pembersih as P
    e, j = P.cocokkan(det_s, ref_s, tol=TOL) if len(det_s) else (np.zeros(0), np.zeros(0, int))
    cocok_ref = np.zeros(len(ref_s), bool)
    cocok_ref[j] = True
    # detak deteksi yang berpasangan: cocokkan() tidak mengembalikan indeks det, jadi hitung ulang lewat jumlah
    out = {}
    for k in range(3):
        mr, md = lab_ref == k, lab_det == k
        tp = int((cocok_ref & mr).sum())
        out[KELAS[k]] = dict(ref=int(mr.sum()), tp=tp, fn=int(mr.sum()) - tp, det=int(md.sum()))
    return out, e, j


def proses(rec):
    import pembersih as P
    import dekomposisi_v1 as DK
    hc, L5, A12 = P.hrv_core, P.L5, P.A12
    evl = DK.evl
    x, fs = A12.baca_dat(P.AFDB / rec, L5.ECG_CHANNEL)
    s, _, aux = A12.baca_atr(P.AFDB / rec)
    rh = [(int(a), b.strip("\x00").strip()) for a, b in zip(s, aux) if b.strip("\x00").strip().startswith("(")]
    r_samp = np.array([a for a, _ in rh])
    r_lab = np.array([L5.LABEL_MAP.get(b, -1) for _, b in rh])
    x50 = hc.resample_signal(np.nan_to_num(x), fs, hc.FS_DEVICE)
    FS = hc.FS_DEVICE

    # detektor 50 Hz + paritas dengan dataset_v2_detector
    p_det = hc.detect_rpeaks(x50, FS)
    t_end, ibi = hc.peaks_to_ibi(p_det, FS)
    rows = P._window_afdb(t_end, ibi, P._label_detak(p_det, fs, r_samp, r_lab))
    z = np.load(P.DATA_LAMA)
    m = z["records"].astype(str) == rec
    assert len(rows) == int(m.sum()), (rec, len(rows), int(m.sum()))
    assert np.array_equal([r[2] for r in rows], z["y"][m]), rec
    Xc, Mc = z["X"][m], z["M"][m]
    for (t, w_ibi, _, _), xc, mc in zip(rows, Xc, Mc):
        assert np.allclose(w_ibi[:int(mc.sum())], xc[mc > 0, 0], atol=1e-3), (rec, t)

    # front-end lama: paritas pada window cache, lalu detak dari kisi 10 s tanpa tumpang tindih
    W = int(hc.WINDOW_SEC * FS)
    fe = np.load(DK.VL / "old_frontend.npz")
    t_fe = DK.t_frontend(fe)
    mf = fe["records"].astype(str) == rec
    for t0, xc, mc in zip(t_fe[mf], fe["X"][mf], fe["M"][mf]):
        a = int(round(t0 * FS))
        out = evl._old_backend_window(x50[a:a + W])
        assert out is not None and np.allclose(out[0], xc, atol=1e-3) and np.array_equal(out[1], mc), (rec, t0)
    p_fe = []
    for a in range(0, len(x50) - W + 1, W):
        sig = evl.resample(x50[a:a + W], int(W * 250 / FS))
        pk, _ = evl.find_peaks(sig, distance=250 * 0.4, height=np.mean(sig))
        p_fe.append(a / FS + pk / 250.0)
    p_fe = np.concatenate(p_fe)
    akhir = (len(x50) - W + 1 + W - 1) // W * W / FS          # detak setelah kisi terakhir tidak dinilai

    ref_samp, nama_ref = _ref(rec)
    ref_s = ref_samp / fs

    def label(t):
        i = np.searchsorted(r_samp / fs, t, side="right") - 1
        return np.where(i >= 0, r_lab[np.clip(i, 0, None)], -1)

    lab_ref = label(ref_s)
    rr_sebelum = np.r_[np.nan, np.diff(ref_s)]
    hasil = {"rec": rec, "ref": nama_ref}
    def geser(det_s):
        """Buang pergeseran konstan per rekaman: median selisih detak deteksi ke referensi terdekat."""
        j = np.clip(np.searchsorted(ref_s, det_s), 1, len(ref_s) - 1)
        dekat = np.where(np.abs(ref_s[j - 1] - det_s) <= np.abs(ref_s[j] - det_s), j - 1, j)
        off = float(np.median(det_s - ref_s[dekat]))
        return det_s - off, off

    varian = [("detektor", p_det / FS, len(x50) / FS), ("lama", p_fe, akhir)]
    varian += [(n + "_geser", geser(d)[0], b) for n, d, b in varian]
    hasil["offset_s"] = {"detektor": geser(p_det / FS)[1], "lama": geser(p_fe)[1]}
    for nama, det_s, batas in varian:
        r_in = ref_s < batas
        d_in = det_s < batas
        rs, ls, rr = ref_s[r_in], lab_ref[r_in], rr_sebelum[r_in]
        ds = det_s[d_in]
        per, e, j = _nilai(ds, rs, ls, label(ds))
        cocok = np.zeros(len(rs), bool)
        cocok[j] = True
        cepat = (rr < 0.4) & (ls >= 0)
        hasil[nama] = dict(
            per_kelas=per,
            # FP = detak deteksi di dalam segmen berlabel yang tidak berpasangan
            fp={KELAS[k]: int((label(ds) == k).sum()) - int((cocok & (ls == k)).sum()) for k in range(3)},
            galat_ms=((e[ls[j] >= 0] - np.median(e[ls[j] >= 0])) * 1000).round(2).tolist() if len(e) else [],
            cepat=dict(ref={KELAS[k]: int((cepat & (ls == k)).sum()) for k in range(3)},
                       tp={KELAS[k]: int((cepat & (ls == k) & cocok).sum()) for k in range(3)}),
        )
    print(rec, nama_ref, {k: (v["per_kelas"]["AFL"]["tp"], v["per_kelas"]["AFL"]["ref"]) for k, v in hasil.items()
                                                    if isinstance(v, dict) and "per_kelas" in v}, flush=True)
    return hasil


def ringkas(per_rek):
    out = {}
    for nama in ("detektor", "lama", "detektor_geser", "lama_geser"):
        r = {}
        for k in KELAS + ("semua",):
            ks = KELAS if k == "semua" else (k,)
            ref = sum(h[nama]["per_kelas"][c]["ref"] for h in per_rek for c in ks)
            tp = sum(h[nama]["per_kelas"][c]["tp"] for h in per_rek for c in ks)
            fp = sum(h[nama]["fp"][c] for h in per_rek for c in ks)
            rc = sum(h[nama]["cepat"]["ref"][c] for h in per_rek for c in ks)
            tc = sum(h[nama]["cepat"]["tp"][c] for h in per_rek for c in ks)
            r[k] = dict(ref=ref, tp=tp, fn=ref - tp, fp=fp, se=tp / ref if ref else None,
                        ppv=tp / (tp + fp) if tp + fp else None,
                        cepat_ref=rc, cepat_frac=rc / ref if ref else None, se_cepat=tc / rc if rc else None)
        g = np.concatenate([np.asarray(h[nama]["galat_ms"]) for h in per_rek])
        r["galat_ms"] = dict(sd=float(np.std(g)), p95_abs=float(np.percentile(np.abs(g), 95)), n=int(g.size))
        r["se_per_rekaman_min"] = min(
            sum(h[nama]["per_kelas"][c]["tp"] for c in KELAS) / max(1, sum(h[nama]["per_kelas"][c]["ref"] for c in KELAS))
            for h in per_rek)
        out[nama] = r
    return out


def main():
    import pembersih as P
    recs = P.daftar_rekaman()
    assert len(recs) == 23
    with ProcessPoolExecutor(max_workers=6) as ex:
        per = list(ex.map(proses, recs))
    hasil = {"toleransi_s": TOL, "rekaman": recs, "ringkasan": ringkas(per),
             "per_rekaman": [{k: v for k, v in h.items()} for h in per]}
    for h in hasil["per_rekaman"]:
        for nama in ("detektor", "lama", "detektor_geser", "lama_geser"):
            h[nama].pop("galat_ms")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(hasil, indent=1))
    for nama, r in hasil["ringkasan"].items():
        print(nama, {k: (round(v["se"], 4), round(v["ppv"], 4), v["cepat_ref"], v["se_cepat"] and round(v["se_cepat"], 3))
                     for k, v in r.items() if k in KELAS + ("semua",)}, r["galat_ms"])
    print("tulis", OUT)


if __name__ == "__main__":
    main()
