"""
paket.py — logika v16.10: mengemas S1 (D-1 + episode AF ≥ 30 s) menjadi paket yang bisa dipasang di backend.

Versi minor: TANPA training, tanpa ambang baru, tanpa evaluasi baru. Yang dikerjakan:
1. menulis metadata paket (`model_export/sihedaf_af_d1.json`): sumber + checksum ECGFounder, konfigurasi Net1D, indeks label,
   konstanta praproses, ambang D-1, aturan episode, ringkasan evaluasi v16.2–v16.9 (dibaca dari `cache/v16.x/ringkasan.json`);
2. membuktikan `predictor_af.AFPredictor` (berkas mandiri untuk server) identik dengan kode riset yang dievaluasi:
   praproses dan logit vs v13/v16.1, skor vs v16, aturan episode vs v16.5, dan d1 vs cache v13 pada EKG AFDB asli;
3. demo pada rekaman AFDB dan uji cepat setelah deploy.

Paket ini KANDIDAT untuk uji perangkat. Paket produksi aktif tetap `v3.1_kalibrasi_produksi/model_export/`.
"""
import json
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path[:0] = [str(HERE), str(REPO / "v2_revisi")]
import hrv_core  # noqa: E402
import predictor_af as PA  # noqa: E402

EKSPOR = HERE / "model_export"
NAMA = "sihedaf_af_d1"
SUMBER = REPO / "data/ecgfounder"
CACHE = REPO / "cache/v16.10"
AMBANG, LANGKAH, MIN_EPISODE = -1.0, 5.0, 30.0
URL_BOBOT = "https://huggingface.co/PKUDigitalHealth/ECGFounder/resolve/main/1_lead_ECGFounder.pth"
URL_KODE = "https://raw.githubusercontent.com/PKUDigitalHealth/ECGFounder/master/"
LABEL = {"NSR": "NORMAL SINUS RHYTHM", "SR": "SINUS RHYTHM", "ST": "SINUS TACHYCARDIA", "AF": "ATRIAL FIBRILLATION",
         "AFL": "ATRIAL FLUTTER"}
# sama dengan pemanggilan Net1D di v13 `ecgfounder.muat_model` (dibuktikan lewat paritas logit)
NET1D = dict(in_channels=1, base_filters=64, ratio=1, filter_list=[64, 160, 160, 400, 400, 1024, 1024],
             m_blocks_list=[2, 2, 2, 3, 3, 4, 4], kernel_size=16, stride=2, groups_width=16, verbose=False, use_bn=False,
             use_do=False, n_classes=150, return_features=True)
PRAPROSES = dict(fs_model=500, n_model=5000, notch_hz=50, notch_q=30, bandpass_hz=[0.67, 40], bandpass_orde=4,
                 median_baseline_sec=0.4, zscore_eps=1e-8)
BERKAS = {"weights": "1_lead_ECGFounder.pth", "kode": "net1d.py", "lisensi": "LICENSE_ECGFounder"}
REKAMAN_PARITAS = ("08378", "04936")


# ── modul riset (hanya untuk paritas; tidak dipakai server) ────────────
def riset():
    """(E13, H16, A161, E165) = v13 ecgfounder, v16 hierarki, v16.1 deteksi_af, v16.5 episode."""
    for p in ("v16.1_dua_kelas", "v16.5_episode_30s"):
        if str(REPO / p) not in sys.path:
            sys.path.insert(0, str(REPO / p))
    import deteksi_af as A161
    import episode as E165
    return A161.E13, A161.H16, A161, E165


# ── metadata ───────────────────────────────────────────────────────────
def indeks_label():
    tugas = [b.strip() for b in (SUMBER / "kode/tasks.txt").read_text().splitlines() if b.strip()]
    assert len(tugas) == 150, len(tugas)
    return {k: tugas.index(v) for k, v in LABEL.items()}


def _r(v):
    return json.loads((REPO / f"cache/v{v}/ringkasan.json").read_text())


def _bersih(o):
    """NaN → None, numpy → Python (JSON yang sah)."""
    if isinstance(o, dict):
        return {k: _bersih(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_bersih(v) for v in o]
    if isinstance(o, (float, np.floating)):
        return None if not np.isfinite(o) else float(o)
    if isinstance(o, np.integer):
        return int(o)
    return o


def evaluasi_dari_cache():
    """Angka kunci S1/D-1 dan pembanding v3.1 dari ringkasan versi yang mengevaluasinya. Tidak ada angka yang dihitung di sini."""
    r2, r5, r6, r7, r9, r4 = (_r(v) for v in ("16.2", "16.5", "16.6", "16.7", "16.9", "16.4"))
    ep = lambda h: {k: h[k] for k in ("palsu_per_jam", "se_episode_30", "n_ref_30", "se_durasi", "ppv_durasi", "jam")}
    out = {
        "catatan": "Disalin oleh paket.evaluasi_dari_cache dari cache/v16.x/ringkasan.json; lihat README versi itu untuk "
                   "protokol. Nilai [titik, bawah, atas] = CI 95% bootstrap subjek.",
        "window_cpsc2021_v16.2": {
            "protokol": "D-1 per window vs paket v3.1, CPSC 2021, ambang dikunci sebelum sinyal dibaca",
            "n": r2["n_uji"],
            "analisis_dikunci": {s: {m: r2["titik"][s][m] for m in ("Macro-F1", "Se", "Sp")} for s in ("D-1", "v3.1 paket")},
            "label_resmi": {s: {m: r2["label_resmi"]["titik"][s][m] for m in ("Macro-F1", "Se", "Sp")}
                            for s in ("D-1", "v3.1 paket")},
        },
        "episode_30s_v16.5": {
            "protokol": "aturan ≥ 30 s di atas keputusan per window; S1 = D-1, R = v3.1",
            **{ds: {"S1": ep(h["D-1"]["30"]), "R": ep(h["v3.1"]["30"])} for ds, h in r5["hasil"].items()},
        },
        "episode_data_baru_v16.6": {
            "protokol": "S1 (analisis sekunder) di data yang tidak dipakai memilih aturan",
            **{ds: {"S1": ep(h["D-1 30 s"]), "R": ep(h["v3.1 30 s"])} for ds, h in r6["hasil"].items()},
        },
        "konfirmasi_wearable_v16.7": {
            "protokol": "uji konfirmasi primer S1, Icentia11k 600 pasien (CC BY-NC-SA, hanya evaluasi)",
            "pasien_AF": {"S1": ep(r7["icentia"]["AF"]["S1 = D-1 + 30 s"]), "R": ep(r7["icentia"]["AF"]["R = v3.1 + 30 s"])},
            "pasien_tanpa_AF": {"S1": ep(r7["icentia"]["non-AF"]["S1 = D-1 + 30 s"]),
                                "R": ep(r7["icentia"]["non-AF"]["R = v3.1 + 30 s"])},
            "ci_se_episode_30": r7["ci"]["se"], "ci_palsu_per_jam": r7["ci"]["palsu"],
            "terkonfirmasi": r7["keputusan"]["terkonfirmasi"],
            "derau_nstdb_palsu_per_jam_S1": {k: v["S1 = D-1 + 30 s"] for k, v in r7["nstdb"].items()},
        },
        "orang_sehat_nsrdb_v16.4": {"alarm_window": {s: r4["nsrdb"]["alarm"][s] for s in ("D-1", "v3.1 paket")}},
        "sinus_bradikardia_ltafdb_v16.9": {k: r9["P1"]["(SBR"][k] for k in ("jam", "subjek", "laju")},
    }
    return _bersih(out)


BATASAN = [
    "Hanya 2 kelas (Normal vs AF). AFIB dan AFL tidak dibedakan; untuk 3 kelas tetap paket v3.1.",
    "AFL 2:1 yang cepat dan teratur (AFDB 08378) sebagian besar tidak terdeteksi: ECGFounder 1-lead 50 Hz menyebutnya sinus.",
    "Sensitivitas per window 3–5 poin lebih rendah dari v3.1 di EKG non-Holter (CinC 2017, Icentia11k, Georgia).",
    "Sinus bradikardia / detak < 50 bpm menaikkan alarm palsu (LTAFDB: 8,89 vs 0,48 per jam untuk v3.1; 90% dari 3 subjek).",
    "Derau SNR ≤ 6 dB memicu 5–8 alarm palsu per jam; gerbang kualitas SQI (v16.8) gagal untuk derau otot.",
    "Rekaman < 30 s atau tanpa 30 s sinyal terbaca berturut-turut tidak bisa diputuskan (status eksplisit, bukan 'Normal').",
    "Belum pernah diuji pada rekaman perangkat SIHEDAF berlabel. Ambang −1 dan aturan 30 s berasal dari data publik.",
    "Inferensi bfloat16 di GPU peka ukuran batch (d1 bergeser ±0,05, maksimum terukur 0,5); keputusan di dekat ambang bisa berbeda.",
]


def buat_metadata(uji_cepat, paritas, latensi):
    import torch
    import scipy
    sha = {k: PA._sha256(p) for k, p in (("weights", SUMBER / BERKAS["weights"]), ("kode", SUMBER / "kode/net1d.py"),
                                         ("lisensi", SUMBER / "kode/LICENSE"), ("tasks", SUMBER / "kode/tasks.txt"))}
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True, text=True).stdout.strip()
    return {
        "version": "16.10",
        "nama_sistem": "S1 = D-1 (ECGFounder zero-shot, d1 > −1) + episode AF ≥ 30 s",
        "status": "kandidat untuk uji perangkat; BUKAN paket produksi aktif (aktif: v3.1_kalibrasi_produksi)",
        "labels_map": {"0": "Normal (tidak ada episode AF)", "1": "AF (AFIB atau AFL)"},
        "model": {
            "nama": "ECGFounder 1-lead (Net1D), beku, zero-shot",
            "pemilik": "PKUDigitalHealth", "lisensi": "MIT", "pustaka": "arXiv:2410.04133; NEJM AI 2025",
            "weights_file": BERKAS["weights"], "weights_url": URL_BOBOT, "weights_sha256": sha["weights"],
            "kode_file": BERKAS["kode"], "kode_url": URL_KODE + "net1d.py", "kode_sha256": sha["kode"],
            "lisensi_file": BERKAS["lisensi"], "lisensi_url": URL_KODE + "LICENSE", "lisensi_sha256": sha["lisensi"],
            "tasks_url": URL_KODE + "tasks.txt", "tasks_sha256": sha["tasks"],
            "config": NET1D, "label_index": indeks_label(), "label_nama": LABEL,
        },
        "preprocessing": {"hrv_core": hrv_core.preprocessing_config(), **PRAPROSES},
        "keputusan": {
            "skor": "d1 = log((pAF + pAFL) / pN); pN, pAF, pAFL = softmax atas [maks(NSR, SR, ST), AF, AFL]",
            "ambang_d1": AMBANG, "langkah_sec": LANGKAH, "toleransi_langkah_sec": 0.5, "episode_min_sec": MIN_EPISODE,
            "aturan": "alarm bila run window AF berturut-turut (lolos cek kualitas) membentang ≥ episode_min_sec",
            "asal": {"ambang": "v16.2 (dikunci sebelum CPSC 2021 dibaca)", "aturan": "v16.5; terkonfirmasi v16.6 dan v16.7"},
        },
        "uji_cepat": uji_cepat,
        "paritas": paritas,
        "latensi_ms_per_window": latensi,
        "evaluasi": evaluasi_dari_cache(),
        "batasan": BATASAN,
        "parent": {"model_3_kelas_aktif": "v3.1_kalibrasi_produksi/model_export/sihedaf_v3_1.json",
                   "kode_riset": ["v13_ecgfounder/ecgfounder.py", "v16_hierarki_ecgfounder/hierarki.py",
                                  "v16.1_dua_kelas/deteksi_af.py", "v16.5_episode_30s/episode.py"]},
        "versions": {"python": platform.python_version(), "torch": torch.__version__, "numpy": np.__version__,
                     "scipy": scipy.__version__},
        "git_commit": commit,
        "created": time.strftime("%Y-%m-%d %H:%M:%S"),
    }


def metadata_sementara():
    """Metadata minimal (tanpa uji cepat/paritas/evaluasi) supaya AFPredictor bisa dimuat sebelum ekspor akhir."""
    m = buat_metadata(uji_cepat=None, paritas=None, latensi=None)
    return m


def salin_berkas():
    """Bobot, net1d.py, dan lisensi ECGFounder dari data/ecgfounder/ ke model_export/ (tidak di-commit; lihat .gitignore)."""
    EKSPOR.mkdir(exist_ok=True)
    for src, k in ((SUMBER / BERKAS["weights"], "weights"), (SUMBER / "kode/net1d.py", "kode"),
                   (SUMBER / "kode/LICENSE", "lisensi")):
        dst = EKSPOR / BERKAS[k]
        if not dst.exists() or PA._sha256(dst) != PA._sha256(src):
            shutil.copyfile(src, dst)


def tulis(meta):
    EKSPOR.mkdir(exist_ok=True)
    p = EKSPOR / f"{NAMA}.json"
    p.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n")
    return p


# ── uji cepat ──────────────────────────────────────────────────────────
def hitung_uji_cepat(P, durasi=60.0):
    d1 = {}
    for pola in ("teratur_75", "tidak_teratur"):
        x = PA.sinyal_uji(pola, hrv_core.FS_DEVICE, durasi)
        d1[pola] = [round(float(v), 4) for v in P.predict_windows(x.reshape(-1, P.n50))[0]]
    return {"keterangan": "EKG buatan deterministik (predictor_af.sinyal_uji), 6 window 10 s; d1 dihitung di CPU float32. "
                          "Hanya memeriksa reproduksi angka, bukan akurasi.",
            "durasi_sec": durasi, "d1": d1, "toleransi_cpu": 0.02, "toleransi_cuda_bf16": 0.6}


# ── paritas ────────────────────────────────────────────────────────────
def jendela_afdb(rec, n_lain=300):
    """Semua window AFL + n_lain window lain berjarak tetap dari satu rekaman AFDB (pola v16.1 `jendela_paritas`).
    Return (EKG 50 Hz (n, 500), d1 cache v13 (n,), label (n,), t_start (n,))."""
    E13, H16, _, _ = riset()
    recs, t0s, y = E13._afdb()
    idx = np.flatnonzero(recs == rec)
    lain = idx[y[idx] != 2]
    pilih = np.sort(np.r_[idx[y[idx] == 2], lain[np.linspace(0, len(lain) - 1, n_lain).astype(int)]])
    w, _ = E13.jendela_afdb(rec, t0s[pilih], "50hz")
    z = np.load(REPO / f"cache/v13/afdb_50hz/{rec}.npz")
    d1c = np.full(len(recs), np.nan)
    d1c[z["idx"]] = H16.tahap1(z["logit"])[1]
    assert np.isfinite(d1c[pilih]).all()
    return w, d1c[pilih], y[pilih], t0s[pilih]


def paritas_kode(P, w):
    """AFPredictor vs kode riset pada window yang sama, perangkat yang sama (CPU): harus sama persis."""
    E13, H16, A161, _ = riset()
    x_ref = E13.praproses(w, hrv_core.FS_DEVICE)
    x = P.praproses(w)
    det = A161.DetektorAF("cpu")
    lo_ref, _ = E13.inferensi(det.model, x_ref, "cpu", 64)
    lo = P.logit(w, 64)
    d1_ref = H16.tahap1(lo_ref)[1]
    d1 = P.skor(lo)
    out = dict(n=int(len(w)), praproses_identik=bool(np.array_equal(x, x_ref)),
               logit_selisih_maks=float(np.abs(lo - lo_ref).max()), d1_selisih_maks=float(np.abs(d1 - d1_ref).max()),
               indeks_label_sama=bool(P.idx == {k: E13.indeks_label()[k] for k in PA.LABELS}))
    assert out["praproses_identik"] and out["logit_selisih_maks"] == 0.0 and out["d1_selisih_maks"] == 0.0, out
    assert out["indeks_label_sama"], out
    return out, d1


def paritas_cache(d1, d1_cache, ambang=AMBANG):
    """d1 paket (CPU float32) vs cache v13 (GPU bfloat16) yang dipakai semua evaluasi v16.x."""
    sel = np.abs(d1 - d1_cache)
    beda = (d1 > ambang) != (d1_cache > ambang)
    return dict(n=int(len(d1)), keputusan_sama=float(1 - beda.mean()), n_beda=int(beda.sum()),
                selisih_maks=float(sel.max()), selisih_median=float(np.median(sel)),
                jarak_ambang_yang_beda=[round(float(v), 3) for v in np.abs(d1_cache[beda] - ambang)])


def paritas_aturan(P, n_uji=300, seed=2026):
    """AFPredictor.episode vs v16.5 `episode.aturan` pada urutan acak (dengan window hilang)."""
    _, _, _, E165 = riset()
    rng = np.random.default_rng(seed)
    beda = 0
    for _ in range(n_uji):
        n = int(rng.integers(1, 400))
        ada = rng.random(n) > rng.choice([0.0, 0.05, 0.3])
        start = (np.arange(n) * LANGKAH)[ada]
        af = rng.random(start.size) < rng.choice([0.1, 0.5, 0.9])
        ref = E165.aturan(np.zeros(start.size, int), start, af, LANGKAH, MIN_EPISODE)
        alarm, ep = P.episode(start, af)
        beda += int(not np.array_equal(ref, alarm))
        run = E165._run(start, alarm, LANGKAH)
        beda += int(not np.allclose(np.array(ep, float).reshape(-1, 2), run))
    assert beda == 0, beda
    return dict(n_urutan=n_uji, tidak_sama=beda)


# ── demo rekaman AFDB ──────────────────────────────────────────────────
def interval_af_afdb(rec):
    """Interval [awal, akhir) detik berlabel (AFIB / (AFL dari .atr AFDB (label ritme berlaku sampai label berikutnya)."""
    E13 = riset()[0]
    base = REPO / "data/afdb" / rec
    s, _, aux = E13.A12.baca_atr(base)
    hea = (base.with_suffix(".hea")).read_text().split()
    fs, n = float(hea[2]), int(hea[3])
    t = np.r_[np.asarray(s, float) / fs, n / fs]
    return [(float(t[i]), float(t[i + 1]), a.strip("\x00")) for i, a in enumerate(aux)
            if a.strip("\x00") in ("(AFIB", "(AFL")], fs, n


def _irisan(A, B):
    return float(sum(max(0.0, min(a1, b1) - max(a0, b0)) for a0, a1 in A for b0, b1 in B))


def demo(P, rec, t0, t1, log=print):
    """predict_ecg pada potongan [t0, t1) detik rekaman AFDB (kanal 0), dibandingkan dengan label .atr. Disimpan ke cache."""
    CACHE.mkdir(parents=True, exist_ok=True)
    p = CACHE / f"demo_{rec}_{int(t0)}_{int(t1)}.json"
    if p.exists():
        return json.loads(p.read_text())
    E13 = riset()[0]
    x, fs = E13.A12.baca_dat(REPO / "data/afdb" / rec, 0)
    iv, _, _ = interval_af_afdb(rec)
    ref = [(max(a, t0) - t0, min(b, t1) - t0) for a, b, _ in iv if b > t0 and a < t1]
    t = time.time()
    h = P.predict_ecg(x[int(t0 * fs):int(t1 * fs)], fs)
    al = [(e["start_sec"], e["end_sec"]) for e in h["episodes"]]
    dur_ref, dur_al = sum(b - a for a, b in ref), sum(b - a for a, b in al)
    kena = _irisan(ref, al)
    out = dict(rekaman=rec, t0=t0, t1=t1, ringkasan=h["summary"], episode=h["episodes"],
               label_af=[[a, b] for a, b in ref], label_af_sec=dur_ref, alarm_sec=dur_al,
               se_durasi=kena / dur_ref if dur_ref else None, alarm_di_luar_af_sec=dur_al - kena,
               n_episode_label_30=int(sum(b - a >= MIN_EPISODE for a, b in ref)),
               n_episode_label_30_terdeteksi=int(sum(b - a >= MIN_EPISODE and _irisan([(a, b)], al) > 0 for a, b in ref)),
               detik_proses=time.time() - t,
               window=[[w["start_sec"], w.get("d1"), w.get("heart_rate_bpm")] for w in h["windows"]])
    p.write_text(json.dumps(_bersih(out)))
    log(f"demo {rec}: {out['detik_proses']:.0f} s")
    return out


def latensi(P, w, n=30):
    """Median ms per window (praproses + inferensi), batch 1 dan 64, setelah 3 pemanasan."""
    import torch
    out = {"device": P.device.type, "thread": torch.get_num_threads()}
    for batch in (1, 64):
        x = np.resize(w, (batch, w.shape[1]))
        for _ in range(3):
            P.predict_windows(x, batch)
        t = []
        for _ in range(n if batch == 1 else 5):
            a = time.perf_counter()
            P.predict_windows(x, batch)
            t.append((time.perf_counter() - a) * 1000 / batch)
        out[f"batch_{batch}"] = round(float(np.median(t)), 1)
    return out


def paritas_alur(hasil_demo, rec, ambang=AMBANG):
    """Alur penuh predict_ecg (deteksi R-peak → window → d1) vs window dataset v2 + cache v13 pada awal window yang sama."""
    E13, H16, _, _ = riset()
    recs, t0s, _ = E13._afdb()
    idx = np.flatnonzero(recs == rec)
    z = np.load(REPO / f"cache/v13/afdb_50hz/{rec}.npz")
    d1c = np.full(len(recs), np.nan)
    d1c[z["idx"]] = H16.tahap1(z["logit"])[1]
    cache = {round(float(t), 3): float(d1c[i]) for i, t in zip(idx, t0s[idx])}
    paket = {round(w[0] + hasil_demo["t0"], 3): w[1] for w in hasil_demo["window"] if w[1] is not None}
    sama = sorted(set(cache) & set(paket))
    a, b = np.array([paket[t] for t in sama]), np.array([cache[t] for t in sama])
    beda = (a > ambang) != (b > ambang)
    return dict(rekaman=rec, window_paket=len(paket), window_dataset_v2=len(cache), window_sama=len(sama),
                keputusan_sama=float(1 - beda.mean()), n_beda=int(beda.sum()), selisih_maks=float(np.abs(a - b).max()),
                jarak_ambang_yang_beda_maks=float(np.abs(b[beda] - ambang).max()) if beda.any() else 0.0)
