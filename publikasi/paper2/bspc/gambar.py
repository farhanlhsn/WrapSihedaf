"""Gambar tambahan versi BSPC paper 2. Semua angka dari cache atau makro yang dibuat dari cache; tidak ada angka diketik.

  ruang_rr.pdf        detak dan CV RR per window: AFDB Normal, AFDB AFL, sinus takikardia berlabel (Chapman)
  contoh_ekg.pdf      Gambar 1: EKG PTB-XL sinus takikardia vs flutter cepat-teratur dengan RR hampir sama (dipilih dengan aturan)
  tiga_detektor.pdf   COSEn vs P2 vs D-1 pada kelompok yang sama (r3.json)
  batas_detak.pdf     manfaat dan biaya batas detak (r1.json)
  keterpisahan.pdf    AUROC lintas data RR: semua fitur vs detak saja (r2.json)
  episode.pdf         sensitivitas episode anotasi dan menit alarm palsu per jam non-AF, sistem bentuk gelombang vs sistem RR (r4.json)
Jalankan dari root repo dengan venv proyek (butuh pandas, matplotlib):
  ~/.venvs/sihedaf-v11/bin/python publikasi/paper2/bspc/gambar.py
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
P2 = HERE.parent
ROOT = HERE.parents[2]
C = ROOT / "cache"
R = C / "publikasi/paper2/revisi"
FIG = HERE / "gambar"
sys.path.insert(0, str(P2))
import angka as A2  # noqa: E402  (gaya, warna)

BLUE, ORANGE, GREEN, INK, MUTED, GRID = A2.BLUE, A2.ORANGE, A2.GREEN, A2.INK, A2.MUTED, A2.GRID
SIS = {"P2": (ORANGE, "o", "P2 (RR classifier)"), "D-1": (BLUE, "s", "D-1 (waveform gate)"),
       "COSEn": (GREEN, "^", "COSEn (entropy detector)")}
plt = A2.gaya()
LEBAR = 6.6                                                            # inci; lebar teks naskah 12 pt


def makro():
    m = {}
    for f in (P2 / "angka.tex", P2 / "jurnal/angka_jurnal.tex", HERE / "angka_revisi.tex"):
        m.update(re.findall(r"\\newcommand\{\\(\w+)\}\{([^{}\n]*)\}", f.read_text()))
    return m


def simpan(fig, nama):
    FIG.mkdir(exist_ok=True)
    fig.savefig(FIG / f"{nama}.pdf")
    fig.savefig(FIG / f"{nama}.png", dpi=220)
    plt.close(fig)


def rapikan(ax, sumbu="y"):
    ax.grid(axis=sumbu, color=GRID, lw=0.5)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def load(p):
    return json.loads(Path(p).read_text())


# ── ruang RR: detak vs keteraturan ────────────────────────────────────
def ruang_rr(m):
    """AFDB (window detektor 50 Hz, seperti v3.2) dan Chapman (window yang sama dengan paper 2): detak vs CV RR per window."""
    z = np.load(C / "dataset_v2_detector.npz")
    y, X, M = z["y"], z["X"], z["M"]
    ibi = [X[i, :int(M[i].sum()), 0] for i in range(len(y))]
    hr = np.array([60000.0 / v.mean() for v in ibi])
    cv = np.array([v.std() / v.mean() for v in ibi])
    nh = (y == 0) & (hr >= 120)
    assert str(int(nh.sum())) == m["nAfdbHi"] and f"{np.median(cv[nh]):.2f}" == m["cvAfdbHi"]
    assert f"{np.median(cv[(y == 2) & (hr >= 120)]):.2f}" == m["cvAflHi"]
    sys.path.insert(0, str(P2 / "jurnal"))
    import analisis as AN
    ch = AN.chapman()
    st = (ch["rhythm"] == "ST") & (ch["hr"] >= 100)                    # = kelompok naskah (\\chapNall)
    assert f"{int(st.sum()):,}" == m["chapNall"] and f"{int((st & (ch['hr'] >= 120)).sum()):,}" == m["chapNhi"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(LEBAR, 2.7), gridspec_kw=dict(width_ratios=[1, 1.25]))
    fig.subplots_adjust(left=0.08, right=0.98, top=0.88, bottom=0.17, wspace=0.27)
    # (a) sebaran detak
    tepi = np.arange(40, 181, 5)
    for v, col, mk, lab in ((hr[y == 0], MUTED, None, f"AFDB Normal windows (n = {int((y == 0).sum()):,})"),
                            (hr[y == 2], ORANGE, None, f"AFDB AFL windows (n = {int((y == 2).sum()):,})"),
                            (ch["hr"][st], BLUE, None, f"Labelled sinus tachycardia, Chapman (n = {int(st.sum()):,})")):
        h, _ = np.histogram(np.clip(v, tepi[0], tepi[-1] - 1e-6), tepi)
        a.stairs(100 * h / h.sum(), tepi, color=col, lw=1.3, label=lab)
    a.axvspan(120, 180, color=GRID, alpha=0.35, lw=0)
    a.text(150, 33, f"≥120 bpm:\n{m['pctAfdbHi']}% of AFDB\nNormal windows", ha="center", va="top", fontsize=6.3, color=INK)
    a.set_xlim(40, 180)
    a.set_ylim(0, 45)
    a.set_xlabel("Heart rate of window (bpm)")
    a.set_ylabel("Windows (%)")
    a.set_title("(a) Heart rate", loc="left", fontsize=7.5)
    rapikan(a)
    a.legend(frameon=False, loc="upper left", fontsize=6.1)
    # (b) detak vs CV RR
    rng = np.random.default_rng(2026)
    grup = ((None, BLUE, "^", 4, "Labelled sinus tachycardia (Chapman)"),          # urutan gambar: biru di bawah
            ((y == 0) & (hr >= 100), MUTED, "o", 3, "AFDB Normal ≥100 bpm"),
            ((y == 2), ORANGE, "s", 4, "AFDB AFL"))
    for mask, col, mk, s, lab in grup:
        if mask is None:
            xh, xc = ch["hr"][st], ch["cv"][st]
        else:
            xh, xc = hr[mask], cv[mask]
        k = rng.choice(len(xh), min(len(xh), 1500), replace=False)
        b.scatter(xh[k], np.clip(xc[k], 0.003, 0.5), s=s, marker=mk, color=col, alpha=0.45, lw=0, label=lab)
    b.axvline(120, color=INK, lw=0.6, ls=":")
    b.axhline(0.08, color=INK, lw=0.6, ls=":")
    b.text(176, 0.0035, "fast and regular", ha="right", va="bottom", fontsize=6.3, color=INK)
    b.set_yscale("log")
    b.set_xlim(95, 180)
    b.set_ylim(0.003, 0.5)
    b.set_xlabel("Heart rate of window (bpm)")
    b.set_ylabel("RR coefficient of variation")
    b.set_title("(b) Rate and regularity (up to 1,500 random windows per group)", loc="left", fontsize=7.5)
    rapikan(b, "both")
    lg = b.legend(frameon=True, facecolor="white", edgecolor="none", framealpha=0.92, loc="upper right", fontsize=6.1,
                  markerscale=2.5)
    for h in lg.legend_handles:
        h.set_alpha(1)
    simpan(fig, "ruang_rr")
    return dict(afdb_normal=int((y == 0).sum()), afdb_afl=int((y == 2).sum()), chapman_st=int(st.sum()),
                afdb_normal_ge100=int(((y == 0) & (hr >= 100)).sum()))


# ── Gambar 2: contoh EKG ─────────────────────────────────────────────
def contoh_ekg():
    """PTB-XL: flutter cepat-teratur dengan detak median dari subset primer analisis A, lalu STACH dengan detak dalam ±3 bpm
    dan CV RR terdekat. Aturan ditetapkan sebelum sinyal dilihat; tidak ada pemilihan manual."""
    import pandas as pd
    sys.path.insert(0, str(P2 / "jurnal"))
    import analisis as AN
    P15 = dict(np.load(C / "v15/ptbxl.npz"))
    h = np.load(C / "publikasi/paper2/jurnal/ptbxl_hrcv.npz")
    assert np.array_equal(h["ecg_id"], P15["ecg_id"])
    d1 = AN.H16.tahap1(np.load(C / "v13/ptbxl_50hz.npz")["logit"])[1]
    hr, cv, y, st, eid = h["hr"], h["cv"], P15["y"], P15["st"], P15["ecg_id"]
    afl = np.where((y == 2) & (hr >= 120) & (cv < 0.08))[0]
    assert len(afl) == 31                                              # = analisis A, PTB-XL primer
    k = afl[np.argmin(np.abs(hr[afl] - np.median(hr[afl])))]
    s = np.where(st & (y == 0) & ~np.isnan(hr))[0]
    kand = s[np.abs(hr[s] - hr[k]) <= 3]
    j = kand[np.argmin(np.abs(cv[kand] - cv[k]))]
    db = pd.read_csv(ROOT / "data/ptbxl/ptbxl_database.csv").set_index("ecg_id")
    KELAS = ("Normal", "AF", "AFL")
    fig = plt.figure(figsize=(LEBAR, 3.1))
    gs = fig.add_gridspec(2, 2, width_ratios=[3.4, 1], hspace=0.55, wspace=0.18, left=0.07, right=0.985, top=0.9, bottom=0.13)
    out = {}
    for r, (i, judul, warna) in enumerate(((j, "Sinus tachycardia (SCP code STACH)", BLUE),
                                            (k, "Atrial flutter (SCP code AFLT), fast and regular", ORANGE))):
        sig = AN.E13.A12.baca_dat(ROOT / "data/ptbxl" / db.loc[int(eid[i]), "filename_lr"], 0)[0]
        sig = np.nan_to_num(np.asarray(sig, np.float64))
        ws, _ = AN.hrv_core.signal_to_windows(sig, 100.0, AN.hrv_core.WINDOW_SEC)
        ibi = np.asarray(ws[0]["ibi_ms"], np.float64)
        assert abs(60000 / ibi.mean() - hr[i]) < 1e-6 and abs(ibi.std() / ibi.mean() - cv[i]) < 1e-9
        t = np.arange(len(sig)) / 100.0
        a = fig.add_subplot(gs[r, 0])
        a.plot(t, sig, color=INK, lw=0.6)
        a.set_xlim(0, 10)
        a.set_ylabel("Lead I (mV)")
        rapikan(a, "both")
        pred = KELAS[int(P15["p31"][i].argmax())]
        gate = "AF/AFL" if d1[i] > -1 else "sinus"
        a.set_title(f"{judul}:  PTB-XL ECG {int(eid[i])},  {hr[i]:.0f} bpm,  RR CV {cv[i]:.3f}      "
                    f"P2 → {pred}      D-1 → {gate} ($d_1$ = " + f"{d1[i]:.1f}".replace("-", "\u2212") + ")", loc="left", fontsize=7, color=INK)
        if r == 1:
            a.set_xlabel("Time (s)")
        b = fig.add_subplot(gs[r, 1])
        b.plot(np.arange(1, len(ibi) + 1), ibi, color=warna, marker="o" if r == 0 else "s", ms=3, lw=0.8)
        b.set_ylim(300, 560)
        b.set_ylabel("RR (ms)")
        rapikan(b, "both")
        if r == 1:
            b.set_xlabel("Beat")
        out[judul] = dict(ecg_id=int(eid[i]), hr=float(hr[i]), cv=float(cv[i]), p2=pred, d1=float(d1[i]))
    simpan(fig, "contoh_ekg")
    return out


# ── tiga detektor ────────────────────────────────────────────────────
def tiga_detektor():
    r3 = load(R / "r3.json")
    e, a = r3["eksternal"], r3["afdb"]
    baris = []                                  # (label, dict sistem->(nilai, ci) , kelompok)
    def tambah(lab, x, grup):
        baris.append((lab, {s: (x[s]["nilai"], x[s]["ci"]) for s in ("COSEn", "P2", "D-1") if s in x}, grup))
    nama = {"Chapman": "Chapman", "Georgia": "Georgia", "PTB-XL": "PTB-XL", "Latihan (v3.3)": "EPFL, Wrist, EPHNOGRAM"}
    for ds, x in e["ST klinis ≥ 120 bpm"].items():
        tambah(f"{nama[ds]}", x, "Labelled sinus tachycardia ≥120 bpm  (should not alarm)")
    for ds, x in e["Latihan ≥ 120 bpm"].items():
        tambah(nama[ds], x, "Exercise ECG ≥120 bpm  (should not alarm)")
    tambah("AFDB, all heart rates", a["Normal"], "AFDB Normal  (should not alarm)")
    for ds, x in e["Flutter cepat-teratur (analisis A, primer)"].items():
        tambah(nama[ds], x, "Fast, regular flutter  (should alarm)")
    tambah("AFDB record 08378", a["AFL 08378"], "Fast, regular flutter  (should alarm)")
    for ds, x in e["AFIB berlabel"].items():
        tambah(nama[ds], x, "Labelled AF  (should alarm)")
    tambah("AFDB", a["AFIB"], "Labelled AF  (should alarm)")
    fig, ax = plt.subplots(figsize=(LEBAR, 3.5))
    fig.subplots_adjust(left=0.2, right=0.98, top=0.9, bottom=0.12)
    yy, ylab, sebelum, pos = [], [], None, 0.0
    grup_pos = []
    for lab, d, g in baris:
        if g != sebelum:
            if sebelum is not None:
                pos += 0.8
            grup_pos.append((pos, g))
            pos += 0.9
            sebelum = g
        for o, s in zip((-0.22, 0, 0.22), ("COSEn", "P2", "D-1")):
            if s not in d:
                continue
            v, ci = d[s]
            col, mk, _ = SIS[s]
            if ci is not None and ci[0] != ci[1]:
                ax.plot([100 * ci[0], 100 * ci[1]], [pos + o] * 2, color=col, lw=1.0, solid_capstyle="round")
            ax.plot(100 * v, pos + o, mk, color=col, ms=4.2, mec="white", mew=0.5)
        yy.append(pos)
        ylab.append(lab)
        pos += 1
    for p, g in grup_pos:
        ax.text(-1, p - 0.45, g, ha="right", va="center", fontsize=7, fontweight="bold", color=INK, transform=ax.transData,
                clip_on=False)
    ax.set_yticks(yy, ylab)
    ax.set_ylim(pos - 0.4, -1.3)
    ax.set_xlim(-1, 101)
    ax.set_xlabel("Windows classified AF or AFL (%)")
    rapikan(ax, "x")
    ax.tick_params(axis="y", length=0)
    from matplotlib.lines import Line2D
    ax.legend(handles=[Line2D([], [], color=SIS[s][0], marker=SIS[s][1], ls="-", lw=1, ms=4.2, label=SIS[s][2])
                       for s in ("COSEn", "P2", "D-1")], loc="lower center", bbox_to_anchor=(0.4, 1.0), ncol=3, frameon=False)
    # label kelompok ditulis di kiri tick: geser ke luar sumbu
    for t in ax.texts:
        x = t.get_position()[0]
        t.set_x(x)
    ax.set_yticks(yy, ylab)
    fig.canvas.draw()
    for t, (p, g) in zip(list(ax.texts), grup_pos):
        t.remove()
    for p, g in grup_pos:
        ax.text(0.5, p - 0.42, g, ha="left", va="center", fontsize=7, fontweight="bold", color=INK,
                bbox=dict(fc="white", ec="none", pad=0.6), zorder=5)
    simpan(fig, "tiga_detektor")


# ── batas detak ──────────────────────────────────────────────────────
def batas_detak():
    r1 = load(R / "r1.json")
    X = r1["batas_bpm"]
    d = r1["data"]
    holter = ("AFDB", "LTAFDB", "MIT-BIH", "CPSC 2021", "NSRDB", "SHDB-AF", "Icentia11k", "afpdb", "incartdb", "EDB")
    klinis = ("Georgia", "Chapman", "CinC 2017", "PTB-XL")
    fig, (a, b) = plt.subplots(1, 2, figsize=(LEBAR, 3.0))
    fig.subplots_adjust(left=0.08, right=0.98, top=0.9, bottom=0.36, wspace=0.28)
    for grp, col, lab in ((holter, BLUE, "Holter and wearable (10 datasets)"), (klinis, ORANGE, "Short clinical/handheld ECG (4)")):
        for i, ds in enumerate(grp):
            v = [100 * d[ds][str(x)]["alarm_nonaf_hilang"]["nilai"] for x in X]
            a.plot(X, v, color=col, lw=0.8, alpha=0.75, marker="o" if col == BLUE else "s", ms=2.5, label=lab if i == 0 else None)
    a.set_title("(a) P2 false alarms removed", loc="left", fontsize=7.5)
    a.set_ylabel("Non-AF alarms removed (%)")
    a.set_xlabel("Rate limit (bpm)")
    a.set_xticks(X)
    a.set_ylim(0, 100)
    rapikan(a)
    a.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.2))
    # (b) biaya
    fl = r1["flutter"]
    g = fl["primer"]["gabungan"]
    sa = fl["semua AFL"]["gabungan"]
    for src, col, mk, lab in ((g, GREEN, "^", "Fast, regular flutter ECGs (3 databases)"), (sa, ORANGE, "s", "All AFL-labelled ECGs")):
        v = np.array([100 * src[str(x)]["nilai"] for x in X])
        lo = np.array([100 * src[str(x)]["ci"][0] for x in X])
        hi = np.array([100 * src[str(x)]["ci"][1] for x in X])
        b.fill_between(X, lo, hi, color=col, alpha=0.15, lw=0)
        b.plot(X, v, color=col, marker=mk, ms=3.5, lw=1.2, label=lab)
    for i, ds in enumerate(holter + klinis):
        vv = [d[ds][str(x)]["af_terdeteksi_hilang"] for x in X]
        if vv[0]["nilai"] is None or vv[0]["n_unit"] < 2:
            continue
        b.plot(X, [100 * q["nilai"] for q in vv], color=BLUE, lw=0.6, alpha=0.6, label="Detected AF/AFL windows, per dataset" if i == 0 else None)
    b.set_title("(b) Decisions withheld", loc="left", fontsize=7.5)
    b.set_ylabel("Withheld (%)")
    b.set_xlabel("Rate limit (bpm)")
    b.set_xticks(X)
    b.set_ylim(0, 102)
    rapikan(b)
    b.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.2))
    simpan(fig, "batas_detak")


# ── keterpisahan RR ──────────────────────────────────────────────────
def keterpisahan():
    r2 = load(R / "r2.json")
    ld = r2["pita"]["130–160"]["lintas_data"]
    fig, ax = plt.subplots(figsize=(LEBAR * 0.8, 2.4))
    fig.subplots_adjust(left=0.22, right=0.97, top=0.86, bottom=0.2)
    ax.axvspan(0.5, 0.70, color=GRID, alpha=0.35, lw=0)
    ax.axvspan(0.90, 1.0, color=GREEN, alpha=0.08, lw=0)
    ax.text(0.6, -0.75, "no information", ha="center", fontsize=6.3, color=MUTED)
    ax.text(0.8, -0.75, "partial", ha="center", fontsize=6.3, color=MUTED)
    ax.text(0.95, -0.75, "separable", ha="center", fontsize=6.3, color=MUTED)
    nm = list(ld)
    for i, ds in enumerate(nm):
        x = ld[ds]
        for o, key, col, mk, lab in ((-0.13, "semua_fitur", BLUE, "o", "16 HRV features"), (0.13, "detak_saja", ORANGE, "s", "Heart rate only")):
            v, lo, hi = x[key]
            ax.plot([lo, hi], [i + o] * 2, color=col, lw=1.0)
            ax.plot(v, i + o, mk, color=col, ms=4.5, mec="white", mew=0.5, label=lab if i == 0 else None)
    ax.set_yticks(range(len(nm)), [f"{ds}\n({ld[ds]['n_afl']} AFL / {ld[ds]['n_st']} ST)" for ds in nm])
    ax.set_ylim(len(nm) - 0.5, -1.1)
    ax.set_xlim(0.5, 1.0)
    ax.set_xlabel("AUROC, AFL vs sinus tachycardia at 130–160 bpm\n(logistic regression trained on the other two datasets)")
    rapikan(ax, "x")
    ax.tick_params(axis="y", length=0)
    ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2)
    simpan(fig, "keterpisahan")


# ── episode ──────────────────────────────────────────────────────────
def episode():
    r4 = load(R / "r4.json")["data"]
    urut = ("AFDB", "LTAFDB", "MIT-BIH", "CPSC 2021", "SHDB-AF", "Icentia11k")
    fig, (a, b) = plt.subplots(1, 2, figsize=(LEBAR, 2.8), sharey=True)
    fig.subplots_adjust(left=0.12, right=0.98, top=0.78, bottom=0.16, wspace=0.08)
    for i, ds in enumerate(urut):
        x = r4[ds]
        for o, s, kunci_se, kunci_fa in ((-0.14, "D-1", "det_ann_S1", "palsu_S1"), (0.14, "P2", "det_ann_R", "palsu_R")):
            col, mk, _ = SIS[s]
            lab = "Waveform system (D-1 + 30-s rule)" if s == "D-1" else "RR system (P2 + 30-s rule)"
            v = x["se_anotasi"][kunci_se]
            a.plot([100 * v["ci"][0], 100 * v["ci"][1]], [i + o] * 2, color=col, lw=1)
            a.plot(100 * v["nilai"], i + o, mk, color=col, ms=4.5, mec="white", mew=0.5, label=lab if i == 0 else None)
            f = x["palsu_menit_per_jam_nonaf"][kunci_fa]
            b.plot([f["ci"][0], f["ci"][1]], [i + o] * 2, color=col, lw=1)
            b.plot(f["nilai"], i + o, mk, color=col, ms=4.5, mec="white", mew=0.5)
    a.set_yticks(range(len(urut)), urut)
    a.set_ylim(len(urut) - 0.5, -0.5)
    a.set_xlim(60, 100)
    a.set_xlabel("Sensitivity, annotated AF/AFL episodes ≥30 s (%)")
    a.set_title("(a) Episode sensitivity", loc="left", fontsize=7.5)
    b.set_xlabel("False-alarm minutes per hour of non-AF recording")
    b.set_title("(b) False-alarm time", loc="left", fontsize=7.5)
    b.set_xlim(0, None)
    for q in (a, b):
        rapikan(q, "x")
        q.tick_params(axis="y", length=0)
    fig.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.55, 1.0), ncol=2, fontsize=7)
    simpan(fig, "episode")


if __name__ == "__main__":
    m = makro()
    info_rr = ruang_rr(m)
    info = contoh_ekg()
    tiga_detektor()
    batas_detak()
    keterpisahan()
    episode()
    (HERE / "gambar" / "contoh_ekg.json").write_text(json.dumps(info, indent=1, ensure_ascii=False))
    (HERE / "gambar" / "ruang_rr.json").write_text(json.dumps(info_rr, indent=1))
    print("6 gambar di", FIG.relative_to(ROOT))
    print(json.dumps(info, indent=1, ensure_ascii=False))
