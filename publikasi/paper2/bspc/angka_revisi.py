"""Angka dan tabel tambahan versi BSPC paper 2: analisis revisi R1–R4 (dikunci) dan R5 (bias nested, v18). Semua dari cache.

Melengkapi ../angka.tex dan ../jurnal/angka_jurnal.tex (dipakai apa adanya). Sumber:
  cache/publikasi/paper2/revisi/r1.json … r4.json, r4_rincian.json   publikasi/paper2/revisi/analisis_revisi.py (rancangan dikunci)
  cache/v18/ringkasan.json                                            v18_bias_nested (bias P2 nested sepenuhnya)
Assert: hash rancangan = log praregistrasi, tafsir R2 = "informasi parsial" di ketiga uji, versi "lama" v18 = angka naskah lama
(macro-F1 P2, alarm Normal >= 120 bpm), ambang sintetis P2 di r3 = makro naskah, R1 paritas 13 data.
Jalankan dari root repo:  python publikasi/paper2/bspc/angka_revisi.py
Keluaran: bspc/angka_revisi.tex (makro \\Rv..., tabel; \\tabelEpisodeBspc = tabel episode jurnal dengan label peran
Training/Threshold/Held-out seperti Tabel 1) dan bspc/angka_revisi.json.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
P2 = HERE.parent
ROOT = HERE.parents[2]
C = ROOT / "cache"
R = C / "publikasi/paper2/revisi"


def load(p):
    return json.loads(Path(p).read_text())


def makro_lama(nama):
    for f in (P2 / "angka.tex", P2 / "jurnal/angka_jurnal.tex"):
        m = re.search(r"\\newcommand\{\\" + nama + r"\}\{([^}]*)\}", f.read_text())
        if m:
            return m.group(1)
    raise KeyError(nama)


def neg(s):
    return s.replace("-", "$-$", 1) if s.startswith("-") else s


def pc(x, d=1):
    return neg(f"{100 * x:.{d}f}")


def n2(x):
    return neg(f"{x:.2f}")


def n3(x):
    return neg(f"{x:.3f}")


def ci_pc(ci, d=1):
    return f"[{pc(ci[0], d)}, {pc(ci[1], d)}]"


def ci_n(ci, f=n2):
    return f"[{f(ci[0])}, {f(ci[1])}]"


def ribu(n):
    return f"{int(n):,}".replace(",", "{,}")


def pval(p):
    return "$>$0.999" if p >= 0.9995 else ("$<$0.001" if p <= 0.0005 else f"{p:.2f}" if 0.01 <= p <= 0.99 else f"{p:.3f}")


NAMA = {"afpdb": "AFPDB", "incartdb": "INCART", "Chapman": "Chapman--Shaoxing/Ningbo", "Chapman–Shaoxing": "Chapman--Shaoxing"}
HOLTER7 = ("AFDB", "LTAFDB", "MIT-BIH", "CPSC 2021", "NSRDB", "SHDB-AF", "Icentia11k")      # Holter dan patch wearable
KLINIS10 = ("Georgia", "Chapman")                                                         # EKG klinis 10 s


def kumpulkan():
    r1, r2, r3, r4, r4r = (load(R / f) for f in ("r1.json", "r2.json", "r3.json", "r4.json", "r4_rincian.json"))
    kunci = (ROOT / "logs/paper2_revisi_praregistrasi.log").read_text().split()[0]
    assert all(x["rancangan_sha256"] == kunci for x in (r1, r2, r3, r4, r4r)), "analisis tidak memakai rancangan yang dikunci"
    assert len(r1["paritas"]) == 13, r1["paritas"]
    v18 = load(C / "v18/ringkasan.json")
    return dict(r1=r1, r2=r2, r3=r3, r4=r4, r4r=r4r, v18=v18)


def makro(D):
    m = {}
    # ── R5: bias nested (v18) ─────────────────────────────────────────
    v = D["v18"]
    lama, nest, sel, nk = v["metrik"]["lama"], v["metrik"]["nested"], v["selisih"], v["naskah"]
    assert f"{lama['Macro-F1'][0]:.3f}" == makro_lama("JptwoMf"), "v18 'lama' bukan P2 naskah"
    assert f"{100 * nk['lama']['alarm_normal_cepat']:.0f}" == makro_lama("afdbHiPtwo")
    assert v["tafsir"] == "kebocoran bias tidak memengaruhi kesimpulan"
    m["RvMfNest"], m["RvMfNestCI"] = n3(nest["Macro-F1"][0]), ci_n(nest["Macro-F1"][1:], lambda x: f"{x:.2f}")
    m["RvMfD"], m["RvMfDCI"] = n3(sel["Macro-F1"][0]), ci_n(sel["Macro-F1"][1:3], n3)
    m["RvAflRecNest"] = f"{nest['AFL R'][0]:.2f}"
    m["RvHiOld"], m["RvHiNest"] = pc(nk["lama"]["alarm_normal_cepat"]), pc(nk["nested"]["alarm_normal_cepat"])
    m["RvEightNest"], m["RvEightRecNest"] = pc(nk["nested"]["alarm_08378"], 0), f"{nk['nested']['recall_afl_08378']:.2f}"
    bias = v["bias"]["nested"]
    m["RvBiasEdge"] = str(bias["di_batas"]) if "di_batas" in bias else str(
        sum(b[2] <= -7 for ul in bias["per_ulangan"] for b in ul))
    assert v["bias"]["lama"]["di_batas"] == 0
    # ── R1: batas detak ───────────────────────────────────────────────
    d1 = D["r1"]["data"]
    ben = {ds: d1[ds]["120"]["alarm_nonaf_hilang"]["nilai"] for ds in d1}
    m["RaHolterMin"], m["RaHolterMax"] = pc(min(ben[k] for k in HOLTER7), 0), pc(max(ben[k] for k in HOLTER7), 0)
    m["RaKlinisMin"], m["RaKlinisMax"] = pc(min(ben[k] for k in KLINIS10), 0), pc(max(ben[k] for k in KLINIS10), 0)
    m["RaEdb"], m["RaIncart"], m["RaCinc"] = pc(ben["EDB"], 0), pc(ben["incartdb"], 0), pc(ben["CinC 2017"], 0)
    biaya = {ds: d1[ds]["120"]["af_terdeteksi_hilang"] for ds in d1}
    biaya = {ds: b["nilai"] for ds, b in biaya.items() if b["nilai"] is not None and b["n_unit"] > 1}    # EDB: satu subjek AF
    m["RaCostMin"], m["RaCostMax"] = pc(min(biaya.values()), 0), pc(max(biaya.values()), 0)
    fl = D["r1"]["flutter"]
    g = fl["primer"]["gabungan"]
    assert g["120"]["nilai"] == 1.0                          # definisi primer (>= 120 bpm): bukan temuan
    m["RaFlutOneForty"], m["RaFlutOneFortyCI"] = pc(g["140"]["nilai"]), ci_pc(g["140"]["ci"])
    m["RaFlutOneFifty"], m["RaFlutOneFiftyCI"] = pc(g["150"]["nilai"]), ci_pc(g["150"]["ci"])
    m["RaNFlut"] = ribu(sum(x["n_ekg"] for k, x in fl["primer"].items() if k != "gabungan"))
    sa = fl["semua AFL"]
    m["RaAflAll"], m["RaAflAllCI"] = pc(sa["gabungan"]["120"]["nilai"]), ci_pc(sa["gabungan"]["120"]["ci"])
    m["RaNAflAll"] = ribu(sum(x["n_ekg"] for k, x in sa.items() if k != "gabungan"))
    m["RaEightOneForty"] = pc(fl["08378"]["140"])
    # ── R2: keterpisahan RR ───────────────────────────────────────────
    p = D["r2"]["pita"]["130–160"]
    ld = p["lintas_data"]
    assert all(t["tafsir"] == "informasi parsial" for t in D["r2"]["tafsir"].values())
    semua = [x["semua_fitur"][0] for x in ld.values()]
    detak = [x["detak_saja"][0] for x in ld.values()]
    m["RbAllMin"], m["RbAllMax"] = n2(min(semua)), n2(max(semua))
    m["RbHrMin"], m["RbHrMax"] = n2(min(detak)), n2(max(detak))
    sx, ge = ld["Chapman–Shaoxing"], ld["Georgia"]
    m["RbSxAll"], m["RbSxHr"], m["RbGeAll"], m["RbGeHr"] = (n2(x) for x in (sx["semua_fitur"][0], sx["detak_saja"][0],
                                                                             ge["semua_fitur"][0], ge["detak_saja"][0]))
    pt = ld["PTB-XL"]
    m["RbPtAll"], m["RbPtHr"], m["RbPtNst"] = n2(pt["semua_fitur"][0]), n2(pt["detak_saja"][0]), str(pt["n_st"])
    m["RbNAfl"], m["RbNSt"] = ribu(sum(x["n_afl"] for x in ld.values())), ribu(sum(x["n_st"] for x in ld.values()))
    co = p["gabungan_auroc_fitur"]["cosen"]
    terbaik = max(p["gabungan_auroc_fitur"], key=lambda k: max(p["gabungan_auroc_fitur"][k][0], 1 - p["gabungan_auroc_fitur"][k][0]))
    assert terbaik == "cosen", terbaik
    m["RbCosen"], m["RbCosenCI"] = n2(co[0]), ci_n(co[1:])
    # ── R3: COSEn ─────────────────────────────────────────────────────
    r3 = D["r3"]
    assert r3["ambang"] == -1.4
    assert all(x is None for x in r3["sintetis"]["ambang_cosen"].values())
    assert all(str(x) == makro_lama("thrPtwo") for x in r3["sintetis"]["ambang_p2"].values())
    m["RcSynMinNonAf"] = pc(min(min(x) for x in r3["sintetis"]["bukan_af"].values()), 0)
    m["RcNan"] = ribu(r3["afdb"]["cosen_nan"])
    eks = r3["eksternal"]
    st = [x["COSEn"]["nilai"] for x in eks["ST klinis ≥ 120 bpm"].values()] + \
         [x["COSEn"]["nilai"] for x in eks["Latihan ≥ 120 bpm"].values()]
    m["RcStMin"], m["RcStMax"] = pc(min(st)), pc(max(st))
    stp = [x["P2"]["nilai"] for g in ("ST klinis ≥ 120 bpm", "Latihan ≥ 120 bpm") for x in eks[g].values()]
    m["RcStPtwoMin"], m["RcStPtwoMax"] = pc(min(stp)), pc(max(stp))
    flc = [x["COSEn"]["nilai"] for x in eks["Flutter cepat-teratur (analisis A, primer)"].values()]
    m["RcFlutMin"], m["RcFlutMax"] = pc(min(flc)), pc(max(flc))
    a = r3["afdb"]
    m["RcAfdbAf"], m["RcAfdbAfPtwo"] = pc(a["AFIB"]["COSEn"]["nilai"]), pc(a["AFIB"]["P2"]["nilai"])
    m["RcAfdbAfl"], m["RcEight"] = pc(a["AFL"]["COSEn"]["nilai"]), pc(a["AFL 08378"]["COSEn"]["nilai"], 0)
    m["RcAfdbHi"] = pc(a["Normal ≥ 120 bpm"]["COSEn"]["nilai"])
    # ── R4: episode anotasi ───────────────────────────────────────────
    r4 = D["r4"]["data"]
    besar = [k for k in r4 if r4[k]["n_episode_anotasi_30"] >= 10]                       # INCART: 3 episode
    se1 = [r4[k]["se_anotasi"]["det_ann_S1"]["nilai"] for k in besar]
    m["RdSeMin"], m["RdSeMax"] = n2(min(se1)), n2(max(se1))
    seq = [r4[k]["se_naskah"]["det_ref_S1"]["nilai"] for k in besar]
    m["RdSeQMin"], m["RdSeQMax"] = n2(min(seq)), n2(max(seq))
    for k, nm in (("AFDB", "Afdb"), ("SHDB-AF", "Shdb")):
        d = r4[k]["se_anotasi"]["det_ann_S1 − det_ann_R"]
        m[f"RdD{nm}"], m[f"RdD{nm}CI"] = pc(d["delta"]), ci_pc(d["ci"])
        m[f"RdP{nm}"] = pval(d["p_lebih"])
    pals = [r4[k]["palsu_menit_per_jam_nonaf"]["palsu_S1 − palsu_R"]["p_lebih"] for k in r4]
    assert max(pals) < 0.05, pals                          # S1 < R di semua data
    m["RdFaPMax"] = f"{max(pals):.2f}"
    rr = D["r4r"]["data"]
    pendek = [rr[k]["30–60 s"]["S1"]["nilai"] for k in besar]
    panjang = [rr[k]["≥ 120 s"]["S1"]["nilai"] for k in besar]
    m["RdShortMin"], m["RdShortMax"] = n2(min(pendek)), n2(max(pendek))
    m["RdLongMin"], m["RdLongMax"] = n2(min(panjang)), n2(max(panjang))
    tanpa = {k: rr[k]["tanpa window"]["n_episode"] / r4[k]["n_episode_anotasi_30"] for k in besar}
    m["RdLostMax"] = pc(max(tanpa.values()))
    # angka lama yang di naskah HISS masih diketik: alarm palsu S1 di NSRDB (v16.5), sama dengan tabel episode
    ns = load(C / "v16.5/ringkasan.json")["hasil"]["NSRDB"]["D-1"]["30"]["palsu_per_jam"]
    m["RvNsrdbFa"] = f"{ns:.2f}"
    # wilayah cepat-teratur AFDB (>= 120 bpm, CV RR < 0,08) per kelas, window detektor 50 Hz (cara hitung v3.2)
    import numpy as np
    z = np.load(C / "dataset_v2_detector.npz")
    y, X, M = z["y"], z["X"], z["M"]
    ibi = [X[i, :int(M[i].sum()), 0] for i in range(len(y))]
    hr = np.array([60000.0 / v.mean() for v in ibi])
    cvv = np.array([v.std() / v.mean() for v in ibi])
    r = (hr >= 120) & (cvv < 0.08)
    assert str(int(((y == 0) & (hr >= 120)).sum())) == makro_lama("nAfdbHi")
    m["RrNormal"], m["RrAf"], m["RrAfl"] = (ribu(((y == c) & r).sum()) for c in (0, 1, 2))
    assert f"NSRDB & locked & 409 & -- & -- & -- & {m['RvNsrdbFa']} &" in (P2 / "jurnal/angka_jurnal.tex").read_text()
    return m


def tabel_ratelimit(D):
    """Lampiran: manfaat dan biaya batas detak per data (P2)."""
    d1 = D["r1"]["data"]
    urut = ("AFDB", "LTAFDB", "MIT-BIH", "CPSC 2021", "NSRDB", "EDB", "SHDB-AF", "afpdb", "incartdb", "Icentia11k",
            "Georgia", "CinC 2017", "PTB-XL", "Chapman")

    def sel(x):
        if x["nilai"] is None:
            return "--"
        if x["ci"] is None:
            return pc(x["nilai"]) + "$^{a}$"
        return f"{pc(x['nilai'])} ({pc(x['ci'][0])}--{pc(x['ci'][1])})"

    rows = []
    for ds in urut:
        d = d1[ds]
        sel_ = [sel(d["alarm_nonaf"])]
        for X in ("120", "140", "150"):
            sel_ += [sel(d[X]["alarm_nonaf_hilang"]), sel(d[X]["af_terdeteksi_hilang"])]
        rows.append(" & ".join([NAMA.get(ds, ds) + (" (out-of-fold)" if ds == "AFDB" else "")] + sel_) + r" \\")
    return rows


def tabel_cosen(D):
    r3 = D["r3"]
    rows = []

    def baris(label, x, unit=True):
        n = ribu(x["n_window"]) + (f" / {ribu(x['n_unit'])}" if unit and x["n_unit"] != x["n_window"] else "")
        sel = []
        for s in ("COSEn", "P2", "D-1"):
            if s not in x:
                sel.append("--")
            elif x[s].get("ci") is None or x[s]["ci"][0] == x[s]["ci"][1]:      # satu unit atau interval nol
                sel.append(pc(x[s]["nilai"]))
            else:
                sel.append(f"{pc(x[s]['nilai'])} ({pc(x[s]['ci'][0])}--{pc(x[s]['ci'][1])})")
        rows.append(" & ".join([label, n] + sel) + r" \\")

    a = r3["afdb"]
    rows.append(r"\multicolumn{5}{@{}l}{\textit{AFDB (out-of-fold for P2)}} \\")
    for k, lab in (("Normal", "Normal"), ("Normal ≥ 120 bpm", r"Normal $\geq$120\,bpm"), ("AFIB", "AF"), ("AFL", "AFL"),
                   ("AFL 08378", "AFL, record 08378")):
        baris(lab, a[k])
    e = r3["eksternal"]
    grup = (("ST klinis ≥ 120 bpm", r"Labelled sinus tachycardia $\geq$120\,bpm"), ("Latihan ≥ 120 bpm",
            r"Exercise ECG $\geq$120\,bpm (device mode)"), ("Flutter cepat-teratur (analisis A, primer)", "Fast, regular flutter"),
            ("AFIB berlabel", "Labelled AF (all rates)"), ("AFL berlabel", "Labelled AFL (all rates)"))
    for k, lab in grup:
        rows.append(r"\midrule")
        rows.append(r"\multicolumn{5}{@{}l}{\textit{" + lab + r"}} \\")
        for ds, x in e[k].items():
            baris({"Latihan (v3.3)": "EPFL, Wrist, EPHNOGRAM", "Chapman": "Chapman--Shaoxing/Ningbo" if "ST" in k else
                   "Chapman--Shaoxing"}.get(ds, ds), x)
    return rows


def tabel_anotasi(D):
    r4, rr = D["r4"]["data"], D["r4r"]["data"]
    rows = []
    for ds in ("AFDB", "LTAFDB", "MIT-BIH", "CPSC 2021", "SHDB-AF", "Icentia11k"):
        x = r4[ds]
        sa = x["se_anotasi"]
        d = sa["det_ann_S1 − det_ann_R"]
        cov = x["cakupan_waktu_af"]["af_tertutup"]["nilai"]
        rows.append(" & ".join([
            ds + ("$^{a}$" if ds == "Icentia11k" else ""),
            f"{ribu(x['n_episode_naskah_30'])} / {ribu(x['n_episode_anotasi_30'])}",
            pc(cov),
            n2(x["se_naskah"]["det_ref_S1"]["nilai"]), n2(sa["det_ann_S1"]["nilai"]), n2(sa["det_ann_R"]["nilai"]),
            f"{pc(d['delta'])} [{pc(d['ci'][0])}, {pc(d['ci'][1])}]", pval(d["p_lebih"]),
            f"{n2(rr[ds]['≥ 120 s']['S1']['nilai'])} / {n2(rr[ds]['≥ 120 s']['R']['nilai'])}",
        ]) + r" \\")
    return rows


def tabel_episode():
    """Tabel episode dari ../jurnal/angka_jurnal.tex dengan label peran BSPC (sama dengan kolom Tabel 1, tanpa istilah audit).
    Angka tidak diubah; hanya kolom peran yang diganti."""
    teks = (P2 / "jurnal/angka_jurnal.tex").read_text()
    blok = re.search(r"\\newcommand\{\\tabelEpisode\}\{\n(.*?)\n\}", teks, re.S).group(1).splitlines()
    peran = {"train/select": "training, threshold", "select": "threshold", "locked": "held-out", "locked$^{a}$": "held-out$^{a}$"}
    rows = []
    for b in blok:
        sel = b.split(" & ")
        assert sel[1] in peran, sel
        sel[1] = peran[sel[1]]
        rows.append(" & ".join(sel))
    assert len(rows) == 11
    return rows


def tulis(D, m):
    lines = ["% Dibuat oleh angka_revisi.py dari cache; jangan diedit manual."]
    lines += [f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in m.items()]
    for nama, isi in (("tabelRateLimit", tabel_ratelimit(D)), ("tabelCosen", tabel_cosen(D)), ("tabelAnotasi", tabel_anotasi(D)),
                      ("tabelEpisodeBspc", tabel_episode())):
        lines.append(f"\\newcommand{{\\{nama}}}{{")
        lines += isi
        lines.append("}")
    (HERE / "angka_revisi.tex").write_text("\n".join(lines) + "\n")
    (HERE / "angka_revisi.json").write_text(json.dumps(m, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    D = kumpulkan()
    m = makro(D)
    tulis(D, m)
    print(f"{len(m)} makro, 4 tabel")
    for k, v in m.items():
        print(f"  {k} = {v}")
