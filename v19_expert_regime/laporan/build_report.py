"""Laporan PDF v19: expert per regime ritme (sinus takikardia vs flutter cepat-teratur), tahap G dan tahap B.

Dua tahap (pola v3_evaluasi_robust/laporan/build_report.py):
  1. --extract: baca cache/v19/{gerbang,ambang,tahap_b,pasca_afl_afdb,notebook}.json (ditulis v19.ipynb), hitung ulang angka kunci dari
     cache mentah (AUROC B-ZS tahap G, τ, recall AFL dan 08378 AFDB, alarm latihan fisik) dan assert sama, ambil pembanding v1, gambar grafik.
  2. tanpa argumen: rakit laporan/laporan_v19_expert_regime.pdf.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
V = HERE.parent
REPO = V.parent
TMP = HERE / "_build"
OUT = HERE / "laporan_v19_expert_regime.pdf"
sys.path[:0] = [str(REPO / "tools"), str(V)]
from laporan_sihedaf import BIRU, HIJAU, INK, GRAY, ORANYE, Laporan, ci, fnum, pct, sg, thou  # noqa: E402

TANGGAL = "7 Desember 2026"
DS = ("Chapman", "Georgia", "PTB-XL")
NAMA_DS = {"Chapman": "Chapman–Shaoxing", "Georgia": "Georgia", "PTB-XL": "PTB-XL"}


def _json(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def extract():
    import numpy as np
    import regime as G
    import tahap_b as T
    C = G.CACHE
    HG, TA, HB, P, NB = (_json(C / f) for f in ("gerbang.json", "ambang.json", "tahap_b.json", "pasca_afl_afdb.json", "notebook.json"))
    # 1. tahap G: AUROC B-ZS (tanpa training) dihitung ulang dari skor tersimpan
    S = np.load(C / "gerbang_skor.npz")
    for ds in DS:
        m = S["dataset"] == ds
        assert abs(G.auroc(S["y"][m], S["B_ZS"][m]) - HG["primer"]["per_dataset"][ds]["B-ZS"]["auroc"]) < 1e-12, ds
        assert abs(G.auroc(S["y"][m], S["G"][m]) - HG["primer"]["per_dataset"][ds]["G"]["auroc"]) < 1e-12, ds
    # 2. τ dihitung ulang dari data tahap G
    D = G.muat()
    R = G.cepat_teratur(D["hr"], D["cv"])
    tau = max(np.percentile(D["zs"][R & (D["dataset"] == ds) & (D["kelas"] == "ST")], 95) for ds in DS)
    assert abs(tau - TA["tau"]) < 1e-12 and abs(tau - HB["ambang"]["tau"]) < 1e-12
    # 3. AFDB: S-F dihitung ulang langsung dari logit v13 + IBI detektor (tanpa pemuat tahap_b)
    z = np.load(REPO / "cache/dataset_v2_detector.npz")
    logit = G.E13.muat_afdb("50hz")[0]
    d1 = G.H16.tahap1(logit)[1] > T.AMBANG_D1
    hr, cv = T.hr_cv_ibi(z["X"], z["M"])
    zs = T.zs_dari_logit(logit)
    sf = d1 | (G.cepat_teratur(hr, cv) & (zs > tau))
    y, rec = z["y"], z["records"].astype(str)
    A = HB["afdb"]["sistem"]
    assert abs(sf[y == 2].mean() - A["S-F"]["recall_afl"]["nilai"]) < 1e-12
    assert abs(d1[y == 2].mean() - A["D-1"]["recall_afl"]["nilai"]) < 1e-12
    assert sf[(y == 2) & (rec == "08378")].mean() == A["S-F"]["recall_08378"] == 0.0
    # 4. latihan fisik: alarm ≥ 120 bpm dihitung ulang
    L = G.H16.latihan()
    zl, d1l = T.zs_dari_logit(L["logit"]), G.H16.tahap1(L["logit"])[1] > T.AMBANG_D1
    sfl = d1l | (G.cepat_teratur(L["hr"], L["cv"]) & (zl > tau))
    c120 = L["hr"] >= 120
    assert abs(sfl[c120].mean() - HB["latihan"]["sistem"]["S-F"]["alarm_120"]["nilai"]) < 1e-12
    # 5. pembanding v1 (data uji sama): AFDB 3 kelas dari tabel v3, latihan fisik dari v3.3
    t3 = _json(REPO / "v3_evaluasi_robust/laporan/_build/tables.json")
    v1_afdb = t3["old"]["rows"]["lama det"]
    v33 = _json(REPO / "cache/v3_3/ringkasan.json")["utama"]["v1"]
    assert v33["n"] == HB["latihan"]["n_window_120"]
    # sebaran zs untuk grafik
    afdb = {k: zs[m].tolist() for k, m in (("08378", (y == 2) & (rec == "08378")), ("04936", (y == 2) & (rec == "04936")),
                                            ("Normal AFDB di R", (y == 0) & G.cepat_teratur(hr, cv)))}
    tg = {k: D["zs"][R & np.isin(D["dataset"], DS) & (D["kelas"] == k)].tolist() for k in ("ST", "AFL")}
    # setelah hasil (deskriptif): bila τ diturunkan ke median zs 08378, berapa sinus takikardia ikut dialarmkan?
    t83 = float(np.median(afdb["08378"]))
    Rl = G.cepat_teratur(L["hr"], L["cv"])
    turun = dict(tau=t83, st_g=float(np.mean(np.array(tg["ST"]) > t83)), afl_g=float(np.mean(np.array(tg["AFL"]) > t83)),
                 latihan_R=float(np.mean(zl[Rl] > t83)), latihan_R_sekarang=float(np.mean(zl[Rl] > tau)), n_latihan_R=int(Rl.sum()),
                 med_st_g=float(np.median(tg["ST"])), med_afl_g=float(np.median(tg["AFL"])))
    TMP.mkdir(exist_ok=True)
    (TMP / "v19.json").write_text(json.dumps(dict(HG=HG, TA=TA, HB=HB, P=P, NB=NB, v1_afdb=v1_afdb, v1_latihan=v33, turun=turun),
                                             indent=1, ensure_ascii=False), encoding="utf-8")
    grafik(HG, HB, TA, afdb, tg)
    print("extract selesai; assert AUROC tahap G, τ, recall AFL/08378 AFDB, dan alarm latihan fisik cocok dengan cache")


def _gaya():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    from report_fonts import font_path
    font_manager.fontManager.addfont(font_path("regular"))
    plt.rcParams.update({"font.family": font_manager.FontProperties(fname=font_path("regular")).get_name(), "font.size": 10,
                         "axes.edgecolor": "#B8C4D0", "xtick.color": GRAY, "ytick.color": GRAY})
    return plt


def grafik(HG, HB, TA, afdb, tg):
    import numpy as np
    from laporan_sihedaf import sumbu_koma
    plt = _gaya()
    # 1. AUROC tahap G per dataset yang ditahan
    fig, ax = plt.subplots(figsize=(7.6, 2.5), dpi=200)
    rows = list(DS) + ["gabungan"]
    gaya = (("G", "probe embedding", BIRU, "o", .2), ("B-ZS", "zero-shot (tanpa training)", ORANYE, "D", 0),
            ("B-RR", "RR saja (detak + CV)", HIJAU, "s", -.2))
    for i, ds in enumerate(rows[::-1]):
        r = HG["primer"]["pooled"] if ds == "gabungan" else HG["primer"]["per_dataset"][ds]
        for k, lab, warna, mk, off in gaya:
            ax.plot(r[k]["ci"], [i + off] * 2, color=warna, lw=1.8)
            ax.plot(r[k]["auroc"], i + off, mk, color=warna, ms=5, label=lab if i == 0 else None)
    ax.axvline(.85, color=INK, lw=.8, ls="--")
    ax.text(.852, len(rows) - .45, "gerbang 0,85", fontsize=7, color=GRAY)
    ax.set_yticks(range(len(rows)), [NAMA_DS.get(d, "gabungan (pooled)") for d in rows[::-1]], fontsize=8)
    ax.set_xlim(.55, 1.005)
    ax.set_xlabel("AUROC flutter vs sinus takikardia, dataset yang ditahan (CI 95%)", fontsize=8.5)
    ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="x", color="#E6ECF1"); sumbu_koma(ax, "x")
    ax.legend(frameon=False, fontsize=7.5, loc="lower left")
    fig.tight_layout(); fig.savefig(TMP / "auroc_g.png"); plt.close(fig)
    # 2. recall AFL per pasien AFDB
    A = HB["afdb"]["sistem"]
    pas = sorted(A["S-F"]["per_pasien_afl"], key=lambda r: -A["S-F"]["per_pasien_afl"][r]["n"])
    fig, ax = plt.subplots(figsize=(7.6, 2.3), dpi=200)
    x = np.arange(len(pas))
    for off, k, warna, mk, lab in ((-.18, "D-1", BIRU, "o", "D-1"), (.18, "S-F", ORANYE, "D", "S-F (usulan)")):
        v = [A[k]["per_pasien_afl"][r]["recall"] for r in pas]
        ax.bar(x + off, v, .34, color=warna, label=lab)
        ax.plot(x + off, v, mk, color=INK, ms=3)
    ax.set_xticks(x, [f"{r}\n(n = {A['S-F']['per_pasien_afl'][r]['n']})" for r in pas], fontsize=7.5)
    ax.set_ylim(0, 1.05); ax.set_ylabel("recall window AFL", fontsize=8.5)
    ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="y", color="#E6ECF1"); sumbu_koma(ax)
    ax.legend(frameon=False, fontsize=7.5, loc="upper right")
    fig.tight_layout(); fig.savefig(TMP / "per_pasien.png"); plt.close(fig)
    # 3. sebaran zs: tahap G vs AFDB, dengan τ
    fig, ax = plt.subplots(figsize=(7.6, 2.7), dpi=200)
    grup = (("sinus takikardia (tahap G)", tg["ST"], BIRU, "o"), ("flutter (tahap G)", tg["AFL"], ORANYE, "D"),
            ("Normal AFDB di regime R", afdb["Normal AFDB di R"], BIRU, "s"), ("AFL 04936 (AFDB)", afdb["04936"], HIJAU, "^"),
            ("AFL 08378 (AFDB, 2:1)", afdb["08378"], ORANYE, "v"))
    rng = np.random.default_rng(0)
    for i, (lab, v, warna, mk) in enumerate(grup[::-1]):
        v = np.asarray(v)
        ax.scatter(v, i + rng.uniform(-.25, .25, len(v)), s=4, color=warna, marker=mk, alpha=.45, lw=0)
        q = np.percentile(v, [25, 50, 75])
        ax.plot(q[[0, 2]], [i, i], color=INK, lw=2.2)
        ax.plot(q[1], i, "|", color=INK, ms=11, mew=2)
    ax.axvline(TA["tau"], color=INK, lw=1, ls="--")
    ax.text(TA["tau"] + .1, len(grup) - .55, f"τ = {fnum(TA['tau'])}", fontsize=7.5, color=INK)
    ax.set_yticks(range(len(grup)), [g[0] for g in grup[::-1]], fontsize=8)
    ax.set_xlim(-12, 6)
    ax.set_xlabel("zs = logit AFL − maks(logit NSR, SR, ST); garis hitam = kuartil, tanda = median", fontsize=8)
    ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="x", color="#E6ECF1"); sumbu_koma(ax, "x")
    fig.tight_layout(); fig.savefig(TMP / "sebaran_zs.png"); plt.close(fig)


def build():
    J = json.loads((TMP / "v19.json").read_text(encoding="utf-8"))
    HG, TA, HB, P, NB, v1a, v1l, TR = J["HG"], J["TA"], J["HB"], J["P"], J["NB"], J["v1_afdb"], J["v1_latihan"], J["turun"]
    pg, A, Lt, H = HG["primer"], HB["afdb"]["sistem"], HB["latihan"], HB["holter"]
    sf, d1 = A["S-F"], A["D-1"]
    lat = Lt["sistem"]
    hg = H["gabungan"]
    L = Laporan(OUT, "v19: expert per regime ritme", "SIHEDAF  /  V19  /  EXPERT REGIME",
                "v19_expert_regime/v19.ipynb, cache/v19/", TANGGAL)

    # 1. ringkasan
    y = L.page("Ringkasan: expert flutter murah, tetapi flutter 2:1 08378 tetap hilang",
               "Dua rancangan dikunci sebelum data dinilai (tahap G gerbang, tahap B sistem); evaluasi tanpa training model baru")
    au = [pg["per_dataset"][d]["B-ZS"]["auroc"] for d in DS]
    y = L.kartu([(f"{fnum(min(au), 2)}–{fnum(max(au), 2)}", "AUROC zero-shot tahap G", "flutter vs sinus takikardia, 3 dataset"),
                 (f"{fnum(d1['recall_afl']['nilai'], 2)} → {fnum(sf['recall_afl']['nilai'], 2)}", "recall AFL AFDB (D-1 → S-F)",
                  "hampir semua dari 04936"),
                 (pct(sf["recall_08378"], 0), "flutter 2:1 08378 dialarmkan", "D-1 juga 0%; P2 100%"),
                 (f"{pct(lat['D-1']['alarm_120']['nilai'])} → {pct(lat['S-F']['alarm_120']['nilai'])}", "alarm sinus takikardia asli",
                  f"latihan fisik ≥ 120 bpm, n = {thou(Lt['n_window_120'])}")], y)
    y = L.para("<b>Pertanyaan.</b> Paper 2 menemukan trade-off: paket v3.1 (P2, berbasis interval RR) menangkap flutter cepat dan teratur, "
               "tetapi juga mengalarmkan hampir semua sinus takikardia; D-1 (ECGFounder zero-shot, sistem 2 kelas terbaik saat ini) hampir tidak "
               "mengalarmkan sinus takikardia, tetapi kehilangan flutter 2:1. v19 mencoba <i>mixture of experts</i> dengan router aturan: window "
               "yang cepat dan teratur (≥ 120 bpm, CV RR &lt; 0,08) diputuskan oleh expert khusus flutter vs sinus, window lain tetap D-1.", y)
    y = L.para(f"<b>Jawaban singkat.</b> Tahap G lolos: di regime itu ECGFounder memisahkan flutter dari sinus takikardia lintas tiga dataset "
               f"klinis (AUROC {fnum(min(au), 2)}–{fnum(max(au), 2)}), bahkan tanpa training, sehingga expert = skor zero-shot <i>zs</i> dengan "
               f"ambang. Tahap B <b>tidak lolos</b>: di AFDB recall AFL naik {fnum(d1['recall_afl']['nilai'])} → {fnum(sf['recall_afl']['nilai'])}, "
               f"tetapi flutter 2:1 pasien 08378 tetap 0%. Biayanya kecil (alarm sinus takikardia asli {pct(lat['D-1']['alarm_120']['nilai'])} → "
               f"{pct(lat['S-F']['alarm_120']['nilai'])}, episode palsu Holter {fnum(hg['D-1']['palsu_per_jam'])} → "
               f"{fnum(hg['S-F']['palsu_per_jam'])} per jam). Sesuai aturan yang dikunci, v19 berhenti dan S1 (D-1 + episode ≥ 30 s) tetap sistem "
               "terbaik.", y)
    K = HB["keputusan"]
    ya = lambda b: "lolos" if b else "<b>tidak lolos</b>"  # noqa: E731
    rows = [["H-G1 gerbang", "probe ≥ 0,85 di ketiga dataset yang ditahan",
             " / ".join(fnum(pg["per_dataset"][d]["G"]["auroc"]) for d in DS), ya(all(HG["keputusan"]["H_G1"].values()))],
            ["H-G2", "probe &gt; zero-shot, P ≥ 0,95", f"Δ {sg(-pg['pooled']['B-ZS − G']['delta'])}, P = "
             f"{fnum(1 - pg['pooled']['B-ZS − G']['p_lebih'], 2)}", ya(HG["keputusan"]["H_G2"]) + " → expert = zero-shot"],
            ["H-B1 flutter AFDB", "Δ recall AFL ≥ 0,15, CI bawah &gt; 0, dan 08378 ≥ 0,50",
             f"Δ {sg(sf['recall_afl']['delta'])} {ci(*sf['recall_afl']['ci_delta'], 3)}; 08378 {pct(sf['recall_08378'], 0)}", ya(K["H_B1"])],
            ["H-B2 sinus takikardia", "alarm latihan fisik ≥ 120 bpm ≤ 5%",
             f"{pct(lat['S-F']['alarm_120']['nilai'])} {ci(*[100 * c for c in lat['S-F']['alarm_120']['ci']], 1)}%", ya(K["H_B2"])],
            ["H-B3 Holter", "episode palsu/jam S-F − S1 ≤ 0,10",
             f"{sg(hg['S-F − D-1']['delta'])} {ci(*hg['S-F − D-1']['ci'], 3)}", ya(K["H_B3"])]]
    y = L.table(["Hipotesis", "Kriteria (dikunci)", "Hasil", "Vonis"], rows, y,
                widths=[L.CW * .17, L.CW * .33, L.CW * .3, L.CW * .2], sorot=(3,))
    y = L.para(f"<b>Temuan.</b> (1) Masalah D-1 pada flutter klinis adalah skor dan ambangnya, bukan kurangnya informasi: skor khusus AFL vs "
               f"sinus sudah memisahkan. (2) Interval RR saja tidak cukup (AUROC {fnum(min(pg['per_dataset'][d]['B-RR']['auroc'] for d in DS), 2)}–"
               f"{fnum(max(pg['per_dataset'][d]['B-RR']['auroc'] for d in DS), 2)}). (3) Router menangkap 08378 "
               f"({P['per_pasien']['08378']['di_R']} dari {P['per_pasien']['08378']['n']} window), tetapi skor <i>zs</i> 08378 setara window Normal "
               f"AFDB (median {fnum(P['per_pasien']['08378']['zs_p10_50_90'][1], 2)} vs {fnum(P['normal_R']['zs_p10_50_90'][1], 2)}; ambang "
               f"{fnum(TA['tau'], 2)}). Menurunkan ambang ke level 08378 akan mengembalikan sebagian trade-off: ±{pct(TR['latihan_R'], 0)} window "
               "latihan fisik di regime R ikut dialarmkan (halaman 6).", y)

    # 2. perbandingan dengan versi sebelumnya
    y = L.page("Perbandingan dengan versi sebelumnya dan v1", "Data uji dan window sama; AFDB window detektor 50 Hz; nilai titik (CI di halaman 5)")
    v = lambda x: x if isinstance(x, (int, float)) else x["nilai"]  # noqa: E731
    p2 = A["P2"]
    rows = [["Recall AFL (alarm AF pada window AFL)", fnum(v(d1["recall_afl"])), fnum(v(sf["recall_afl"])), fnum(p2["recall_afl"]),
             f"{fnum(v1a['AFL R'][0])}*"],
            ["Recall AFL tanpa 04936", fnum(v(d1["recall_afl_tanpa_04936"])), fnum(v(sf["recall_afl_tanpa_04936"])), "–", "–"],
            ["Recall 08378 (AFL 2:1)", pct(d1["recall_08378"], 0), pct(sf["recall_08378"], 0), pct(p2["recall_08378"], 0), "–"],
            ["Recall AFIB", fnum(v(d1["recall_afib"])), fnum(v(sf["recall_afib"])), fnum(p2["recall_afib"]), f"{fnum(v1a['AFIB R'][0])}*"],
            ["Alarm palsu window Normal", pct(v(d1["alarm_normal"])), pct(v(sf["alarm_normal"])), pct(p2["alarm_normal"]),
             f"{pct(1 - v1a['Normal R'][0])}*"],
            ["Macro-F1 2 kelas AFDB", fnum(d1["dua_kelas"]["macro_f1"]), fnum(sf["dua_kelas"]["macro_f1"]), fnum(p2["dua_kelas"]["macro_f1"]), "–"],
            ["Alarm sinus takikardia asli ≥ 120 bpm", pct(lat["D-1"]["alarm_120"]["nilai"]), pct(lat["S-F"]["alarm_120"]["nilai"]),
             pct(lat["P2"]["alarm_120"]["nilai"]), pct(v1l["alarm"])],
            ["Episode AF palsu/jam, 7 Holter (≥ 30 s)", fnum(hg["D-1"]["palsu_per_jam"]), fnum(hg["S-F"]["palsu_per_jam"]), "–", "–"]]
    y = L.table(["Metrik", "D-1 (v16.2; + 30 s = S1)", "S-F (v19)", "P2 = v3.1", "v1"], rows, y,
                widths=[L.CW * .36, L.CW * .18, L.CW * .14, L.CW * .14, L.CW * .18], sorot=(3, 7))
    y = L.para("* v1 dari tabel v3 (model v1 dilatih dan diuji ulang dengan fold dan window detektor yang sama), metrik 3 kelas: recall AFL "
               f"3 kelas {fnum(v1a['AFL R'][0])} dengan presisi AFL hanya {fnum(v1a['AFL P'][0])}, jadi sebagian besar alarm AFL v1 palsu. "
               "Alarm sinus takikardia v1 dari v3.3 (window latihan fisik yang sama). P2 di AFDB = OOF MicroTransformer + bias cross-fit, rata-rata "
               "5 ulangan (titik saja).", y, "small")
    y = L.para("<b>Membaca tabel.</b> S-F hanya bisa menambah alarm terhadap D-1, jadi sensitivitasnya tidak pernah turun. Yang dibeli: "
               f"{HB['afdb']['asal_alarm_tambahan']['AFL']} window AFL dan {HB['afdb']['asal_alarm_tambahan']['AFIB']} window AFIB tambahan di AFDB, "
               f"dengan harga {HB['afdb']['asal_alarm_tambahan']['Normal']} window Normal, kenaikan alarm sinus takikardia asli 2,3 poin, dan "
               f"{fnum(hg['S-F − D-1']['delta'])} episode palsu per jam di Holter. P2 dan v1 menangkap jauh lebih banyak AFL, tetapi "
               "mengalarmkan 98% sinus takikardia asli: trade-off paper 2 belum terselesaikan.", y)
    y = L.para("<b>Uji stres takikardia (protokol butir 9).</b> Uji sintetis v3.2 berbasis urutan RR, jadi tidak berlaku untuk expert bentuk "
               "gelombang. Penggantinya EKG latihan fisik asli (EPFL, Wrist, EPHNOGRAM; detektor perangkat 50 Hz), dipakai sejak v13: "
               f"per pita detak, alarm S-F 120–140 bpm {pct(lat['S-F']['per_pita']['120–140']['nilai'])} dan ≥ 140 bpm "
               f"{pct(lat['S-F']['per_pita']['≥ 140']['nilai'])} (D-1: {pct(lat['D-1']['per_pita']['120–140']['nilai'])} dan "
               f"{pct(lat['D-1']['per_pita']['≥ 140']['nilai'])}; P2: {pct(lat['P2']['per_pita']['120–140']['nilai'])} dan "
               f"{pct(lat['P2']['per_pita']['≥ 140']['nilai'])}).", y)

    # 3. metode
    y = L.page("Metode", "RANCANGAN.md (tahap G) dan RANCANGAN_B.md (tahap B) dikunci; sha256 di logs/v19_praregistrasi.log")
    for tx in (
        "<b>Router R.</b> Window 10 s dengan detak ≥ 120 bpm dan CV interval RR &lt; 0,08, dihitung dari interval RR detektor produksi pada "
        "window 50 Hz yang sama. Definisi ini dari fenotipe AFL AFDB (median 139 bpm, CV 0,03) dan sama dengan analisis A paper 2.",
        "<b>Skor zero-shot zs.</b> zs = logit[AFL] − maks(logit[NSR], logit[SR], logit[ST]) dari head 150 label ECGFounder 1-lead (beku, tanpa "
        "penyetelan). D-1 memakai skor lain: d1 = log((pAF + pAFL) / pN), alarm bila d1 &gt; −1.",
        "<b>Tahap G (gerbang).</b> Flutter vs sinus takikardia di regime R, tiga dataset EKG klinis lead I: Chapman–Shaoxing (unduh subset "
        "2.012 rekaman dari mirror S3, SHA256), Georgia (cache v16.4), PTB-XL (cache v13). Leave-one-dataset-out: latih di dua, uji di yang "
        "ketiga. Probe = regresi logistik L2 pada embedding 1.024 dimensi (C dipilih dengan GroupKFold di data latih). Pembanding: zs "
        "(tanpa training) dan regresi logistik pada [detak, CV]. Gerbang lolos bila AUROC probe ≥ 0,85 di ketiga dataset.",
        f"<b>Ambang τ.</b> Dipilih hanya dari data tahap G: persentil ke-95 zs pada window sinus takikardia, diambil maksimum dari tiga dataset "
        f"(spesifisitas ≥ 95% di setiap dataset). τ = {fnum(TA['tau'])} (dari Georgia; Chapman {fnum(TA['per_dataset']['tau']['Chapman'])}, "
        f"PTB-XL {fnum(TA['per_dataset']['tau']['PTB-XL'])}). Varian τ98 = {fnum(TA['tau98'])}.",
        "<b>Tahap B.</b> S-F = D-1 atau (R dan zs &gt; τ), dinilai di data yang tidak dipakai memilih apa pun di v19: AFDB (23 rekaman, window "
        "detektor, logit cache v13), EKG latihan fisik v3.3 (sinus, mode perangkat), dan 7 Holter (NSRDB, EDB, SHDB-AF, afpdb, incartdb, svdb, "
        "Icentia11k) dengan aturan episode ≥ 30 s v16.5. Di Holter, zs dihitung ulang dari sinyal hanya untuk window R (±15 ribu window); "
        "paritas d1 dengan cache v16.4–v16.7 di-assert.",
        "<b>Statistik.</b> CI 95% bootstrap unit 2.000× (seed 2026): rekaman/pasien/subjek sesuai dataset; perbandingan berpasangan dengan "
        "sampel yang sama. Episode palsu per jam = jumlah episode alarm tanpa tumpang tindih dengan episode AF referensi / jumlah jam rekaman.",
    ):
        y = L.para(tx, y)
    rows = [[NAMA_DS[d], f"{pg['per_dataset'][d]['n']['pos']} / {pg['per_dataset'][d]['n']['neg']}", str(pg["per_dataset"][d]["n"]["unit"]),
             {"Chapman": "rekaman ST/AFL Shaoxing, lead I", "Georgia": "label SNOMED per rekaman, lead I",
              "PTB-XL": "AFLT vs STACH, lead I, 100 Hz"}[d]] for d in DS]
    y = L.table(["Data tahap G", "AFL / ST di regime R", "Unit", "Catatan"], rows, y,
                widths=[L.CW * .2, L.CW * .2, L.CW * .1, L.CW * .5])

    # 4. hasil tahap G
    y = L.page("Hasil tahap G: informasinya ada, dan sudah ada tanpa training",
               "AUROC dataset yang ditahan (leave-one-dataset-out), CI 95% bootstrap unit 2.000×")
    rows = []
    for d in list(DS) + ["gabungan"]:
        r = pg["pooled"] if d == "gabungan" else pg["per_dataset"][d]
        rows.append([NAMA_DS.get(d, "Gabungan (pooled)"), f"{r['n']['pos']} / {r['n']['neg']}"] +
                    [f"{fnum(r[k]['auroc'])} {ci(*r[k]['ci'])}" for k in ("G", "B-ZS", "B-RR")])
    y = L.table(["Dataset ditahan", "AFL / ST", "Probe embedding", "Zero-shot zs", "RR saja"], rows, y,
                widths=[L.CW * .2, L.CW * .14, L.CW * .22, L.CW * .22, L.CW * .22], sorot=(4,))
    y = L.chart(TMP / "auroc_g.png", y, 175)
    rows = []
    for an, lab in (("ketat", "Ketat: 120–170 bpm, CV &lt; 0,05"), ("longgar", "Longgar: ≥ 100 bpm"),
                    ("nonaf_semua", "Negatif = semua non-AF cepat-teratur"), ("tanpa_georgia", "Tanpa Georgia (Chapman ↔ PTB-XL)")):
        h = HG[an]
        fmt = lambda k: " / ".join(fnum(h["per_dataset"][d][k]["auroc"]) if d in h["per_dataset"] else "–" for d in DS)  # noqa: E731
        rows.append([lab, fmt("G"), fmt("B-ZS"), fnum(h["pooled"]["B-ZS"]["auroc"])])
    y = L.table(["Sensitivitas", "Probe (Chapman / Georgia / PTB-XL)", "Zero-shot (idem)", "Zero-shot pooled"], rows, y,
                widths=[L.CW * .34, L.CW * .25, L.CW * .25, L.CW * .16])
    y = L.para(f"Probe tidak lebih baik dari zs (Δ pooled {sg(-pg['pooled']['B-ZS − G']['delta'])}, P = "
               f"{fnum(1 - pg['pooled']['B-ZS − G']['p_lebih'], 2)}), dan menambah [detak, CV] ke embedding tidak mengubah apa pun. Menurut aturan "
               "yang dikunci, expert tahap B = zs dengan ambang. AUROC pooled zs hampir sama dengan rata-rata per dataset, pertanda skalanya "
               "serupa antar dataset. Georgia mungkin tumpang tindih dengan data pralatih ECGFounder (HEEDB, Emory); hasil tanpa Georgia sama.", y)

    # 5. hasil tahap B
    y = L.page("Hasil tahap B: AFDB, latihan fisik, Holter", f"S-F = D-1 atau (R dan zs > τ), τ = {fnum(TA['tau'])}; CI 95% bootstrap unit")
    rows = []
    for k in ("D-1", "S-F", "S-F τ98", "tanpa router"):
        s = A[k]
        rows.append([k, f"{fnum(s['recall_afl']['nilai'])} {ci(*s['recall_afl']['ci'])}", pct(s["recall_08378"], 0),
                     fnum(s["recall_afib"]["nilai"]), pct(s["alarm_normal"]["nilai"]), fnum(s["dua_kelas"]["macro_f1"]),
                     fnum(s["episode"]["palsu_per_jam"])])
    y = L.section("AFDB (23 rekaman)", y)
    y = L.table(["Sistem", "Recall AFL", "08378", "Recall AFIB", "Alarm Normal", "Macro-F1 2 kelas", "Episode palsu/jam"], rows, y,
                widths=[L.CW * .14, L.CW * .2, L.CW * .1, L.CW * .13, L.CW * .14, L.CW * .14, L.CW * .15], sorot=(2,))
    y = L.section("EKG latihan fisik asli (sinus; window mode perangkat)", y)
    rows = []
    for k in ("D-1", "S-F", "S-F τ98", "tanpa router", "P2"):
        s = lat[k]
        rows.append([k, f"{pct(s['alarm_120']['nilai'])} {ci(*[100 * c for c in s['alarm_120']['ci']], 1)}%"] +
                    [pct(s["per_pita"][p]["nilai"]) for p in ("< 100", "100–120", "120–140", "≥ 140")] + [fnum(s["episode_palsu_per_jam"], 2)])
    y = L.table(["Sistem", "Alarm ≥ 120 bpm", "&lt; 100", "100–120", "120–140", "≥ 140", "Episode palsu/jam"], rows, y,
                widths=[L.CW * .14, L.CW * .22, L.CW * .11, L.CW * .11, L.CW * .11, L.CW * .11, L.CW * .2], sorot=(2,))
    y = L.section("Holter (aturan episode ≥ 30 s)", y)
    rows = []
    for ds, o in H["per_dataset"].items():
        a, b = o["sistem"]["D-1"]["episode"], o["sistem"]["S-F"]["episode"]
        se = lambda e: fnum(e["se_episode_30"]) if e["se_episode_30"] == e["se_episode_30"] else "–"  # noqa: E731
        rows.append([ds, thou(o["window"]), thou(o["window_R"]), f"{fnum(a['palsu_per_jam'])} → {fnum(b['palsu_per_jam'])}",
                     f"{se(a)} → {se(b)}"])
    rows.append(["Gabungan", "", "", f"{fnum(hg['D-1']['palsu_per_jam'])} → {fnum(hg['S-F']['palsu_per_jam'])}", ""])
    y = L.table(["Dataset", "Window", "Window R", "Episode palsu/jam (S1 → S-F)", "Se episode ≥ 30 s (S1 → S-F)"], rows, y,
                widths=[L.CW * .16, L.CW * .14, L.CW * .14, L.CW * .3, L.CW * .26], sorot=(len(rows),))
    y = L.para("Router memang perlu: tanpa router, alarm Normal AFDB naik ke "
               f"{pct(A['tanpa router']['alarm_normal']['nilai'])} dan alarm latihan fisik ke {pct(lat['tanpa router']['alarm_120']['nilai'])} "
               "tanpa menangkap 08378. svdb tidak punya label ritme, jadi alarm pada SVT tidak bisa dihitung.", y, "small")

    # 6. per pasien + pasca
    y = L.page("Per pasien AFL dan kenapa 08378 tidak tertangkap", "AFDB; analisis zs per pasien dibuat setelah hasil (deskriptif, bukan pengujian)")
    y = L.chart(TMP / "per_pasien.png", y, 160)
    rows = []
    for r, x in sorted(P["per_pasien"].items(), key=lambda t: -t[1]["n"]):
        rows.append([r, str(x["n"]), str(x["di_R"]), fnum(x["hr_median"], 0), fnum(x["cv_median"]), fnum(x["zs_p10_50_90"][1], 2),
                     pct(x["zs_lebih_tau"], 0), f"{fnum(d1['per_pasien_afl'][r]['recall'], 2)} → {fnum(sf['per_pasien_afl'][r]['recall'], 2)}"])
    y = L.table(["Pasien", "Window AFL", "Di regime R", "Detak median", "CV median", "zs median", "zs &gt; τ", "Recall D-1 → S-F"], rows, y,
                widths=[L.CW * .1, L.CW * .12, L.CW * .12, L.CW * .12, L.CW * .1, L.CW * .11, L.CW * .1, L.CW * .23])
    y = L.chart(TMP / "sebaran_zs.png", y, 190)
    y = L.para(f"Router bekerja untuk 08378 (detak median {fnum(P['per_pasien']['08378']['hr_median'], 0)} bpm, CV "
               f"{fnum(P['per_pasien']['08378']['cv_median'])}). Skor zs 08378 (median {fnum(P['per_pasien']['08378']['zs_p10_50_90'][1], 2)}) "
               f"berada di antara sinus takikardia klinis tahap G (median {fnum(TR['med_st_g'], 2)}) dan flutter klinis tahap G "
               f"({fnum(TR['med_afl_g'], 2)}), dan setara window Normal AFDB di regime R ({fnum(P['normal_R']['zs_p10_50_90'][1], 2)}; hanya "
               f"{P['normal_R']['n']} window). Bila τ diturunkan ke median 08378, separuh 08378 tertangkap, tetapi window latihan fisik di regime R "
               f"yang dialarmkan naik dari {pct(TR['latihan_R_sekarang'])} ke {pct(TR['latihan_R'])} (n = {thou(TR['n_latihan_R'])}) dan sinus "
               f"takikardia tahap G ke {pct(TR['st_g'])}. Itu juga berarti memilih ambang di AFDB, yang tidak diizinkan rancangan. Angka ini dihitung "
               "setelah hasil. Kemungkinan penyebab yang tidak bisa dibedakan di sini: kanal AFDB bukan lead I, gelombang F kecil di kanal ini, atau "
               "sifat rekaman Holter lama.", y)

    # 7. kesimpulan + batasan
    y = L.page("Kesimpulan, langkah berikutnya, batasan", "Keputusan mengikuti aturan yang dikunci di RANCANGAN_B.md bagian 6")
    for tx in (
        "<b>Kesimpulan.</b> (1) Di regime cepat-teratur, ECGFounder zero-shot membedakan flutter klinis dari sinus takikardia lintas dataset, "
        "tanpa training. (2) Menambahkan expert ini ke D-1 hanya di regime itu hampir tidak menambah alarm palsu, tetapi tidak mengembalikan "
        "flutter 2:1 pasien 08378, kasus yang menjadi alasan v19. H-B1 tidak lolos, jadi v19 berhenti; S-F tidak menggantikan S1. "
        "(3) Trade-off paper 2 tetap berlaku untuk flutter seperti 08378: hanya model RR (P2) yang menangkapnya, dengan harga alarm sinus "
        "takikardia 98%.",
        "<b>Langkah berikutnya.</b> S1 (D-1 + 30 s) tetap kandidat uji perangkat. S-F dengan τ yang sudah dikunci bisa diuji ulang bila data "
        "perangkat SIHEDAF memuat flutter 2:1 berlabel: pertanyaannya apakah flutter di lead perangkat terlihat oleh ECGFounder. Untuk paper, "
        "hasil ini memperkuat kesimpulan bahwa batas berikutnya adalah data perangkat, bukan model baru.",
        "<b>Batasan.</b> (1) AFDB hanya 7 pasien AFL, 58% window AFL dari 04936, dan kegagalan inti berasal dari satu pasien (08378); itu tidak "
        "membuktikan ECGFounder gagal untuk semua flutter 2:1. (2) Data tahap G kecil (148 window flutter), semuanya EKG klinis 10 s, dan "
        "sudah pernah dilihat di analisis A paper 2 (alarm sistem, bukan embedding). (3) Georgia mungkin tumpang tindih dengan data pralatih "
        "ECGFounder. (4) AFDB memakai kanal 0, bukan lead I. (5) Ablation tanpa router hanya di AFDB dan latihan fisik; svdb tanpa label ritme. "
        "(6) LTAFDB, MIT-BIH, CinC 2017, dan CPSC 2021 tidak dipakai karena CV per window tidak tersimpan di cache. (7) Icentia11k "
        "(CC BY-NC-SA) hanya untuk evaluasi akademik.",
        "<b>Yang tidak bisa disimpulkan.</b> Apakah expert ini akan menangkap flutter 2:1 di perangkat SIHEDAF; apakah ambang τ dari EKG klinis "
        "10 s cocok untuk Holter atau wearable lain; dan apakah 08378 mewakili flutter 2:1 pada umumnya.",
    ):
        y = L.para(tx, y)

    # 8. lampiran
    y = L.page("Lampiran teknis: reproduksi, paritas, penyimpangan", "Semua angka laporan dihitung dari cache/v19 dan di-assert terhadap hasil notebook")
    for tx in (
        "<b>Reproduksi.</b> Dari root repo: python tools/run_notebook.py v19_expert_regime/v19.ipynb (embedding dan skor di cache/v19 dilewati; "
        "tanpa cache ±1 menit GPU plus unduhan Chapman 0,24 GB; bootstrap ±22 menit CPU). Lalu python v19_expert_regime/laporan/build_report.py "
        "--extract, lalu python v19_expert_regime/laporan/build_report.py. Modul: regime.py (tahap G), tahap_b.py (tahap B).",
        "<b>Paritas.</b> Pembaca Chapman: detak lead II vs cache v8, 1.950 rekaman, selisih maksimum 0,00004 bpm. Georgia: d1 dihitung ulang vs "
        "cache v16.4, 1.187 window, selisih 0,0000. Holter: keputusan d1 sama di ≥ 99,98% window R per dataset, selisih maksimum ≤ 0,063.",
        "<b>Penyimpangan.</b> Tahap G: inferensi Georgia diubah dari per 4.096 window menjadi per rekaman setelah paritas pertama gagal "
        "(0,066 &gt; 0,05); autocast bf16 di GPU peka ukuran batch; batas tidak dilonggarkan. C probe sering di batas bawah grid (0,001), tidak "
        "memengaruhi keputusan. Tahap B: ablation tanpa router hanya di AFDB dan latihan fisik; svdb tanpa label ritme; analisis zs per pasien "
        "dibuat setelah hasil.",
        "<b>Pemeriksaan otomatis laporan.</b> --extract menghitung ulang AUROC probe dan zs tahap G dari skor tersimpan, τ dari data tahap G, "
        "recall AFL dan 08378 AFDB dari logit v13 dan IBI detektor, serta alarm latihan fisik ≥ 120 bpm, lalu meng-assert semuanya sama dengan "
        "hasil notebook.",
    ):
        y = L.para(tx, y)
    y = L.para(f"Lingkungan notebook: commit {NB['commit']}, Python {NB['python']}, numpy {NB['numpy']}, scikit-learn {NB['sklearn']}, torch "
               f"{NB['torch']}, {NB['gpu']}; notebook ±{fnum(NB['durasi_menit'], 1)} menit. Dijalankan 7 Desember 2026, Linux lokal.", y, "small")
    L.selesai()
    print("PDF:", OUT, L.page_no, "halaman")


if __name__ == "__main__":
    if "--extract" in sys.argv:
        extract()
    else:
        build()
