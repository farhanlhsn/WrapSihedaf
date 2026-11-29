"""Angka, tabel, dan gambar tambahan untuk versi jurnal paper 2. Semua dari cache, dengan assert ke ringkasan tiap versi.

Melengkapi ../angka.tex (angka versi konferensi, tetap dipakai apa adanya). Sumber baru:
  cache/publikasi/paper2/jurnal/a.json, b.json    analisis A (flutter cepat-teratur) dan B (pita detak lintas data), analisis.py
  cache/v16.2–v16.7/ringkasan.json                 D-1 dan S1 (= D-1 + episode AF ≥ 30 s) vs paket v3.1, rancangan dikunci
  cache/v16.9/ringkasan.json                       sinus bradikardia LTAFDB
Jalankan dari root repo (sesudah analisis.py):  python publikasi/paper2/jurnal/angka_jurnal.py
Keluaran: jurnal/angka_jurnal.tex (makro \\J..., tabel), jurnal/angka_jurnal.json, jurnal/gambar/pita_lintas.pdf (+ .png).
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent))
import angka as A2  # noqa: E402  (gaya gambar dan format angka versi konferensi)

C = ROOT / "cache"
FIG = HERE / "gambar"


def load(p):
    return json.loads((C / p).read_text())


def pc(x, d=1):
    return f"{100 * x:.{d}f}"


def ci_pc(ci, d=1):
    return f"[{100 * ci[0]:.{d}f}, {100 * ci[1]:.{d}f}]"


def n3(x):
    return f"{x:.3f}"


def ribu(n):
    return f"{int(n):,}".replace(",", "{,}")


# ── kumpulkan ─────────────────────────────────────────────────────────
def kumpulkan():
    a, b = load("publikasi/paper2/jurnal/a.json"), load("publikasi/paper2/jurnal/b.json")
    v162, v163, v164 = load("v16.2/ringkasan.json"), load("v16.3/ringkasan.json"), load("v16.4/ringkasan.json")
    v165, v166, v167, v169 = (load(f"v16.{k}/ringkasan.json") for k in (5, 6, 7, 9))
    kunci = (ROOT / "logs/paper2_jurnal_praregistrasi.log").read_text().split()[0]      # hash saat dikunci (sebelum amandemen)
    assert a["rancangan_sha256"] == kunci == b["rancangan_sha256"], "analisis tidak memakai rancangan yang dikunci"
    assert len(b["paritas"]) == 8, b["paritas"]
    return dict(a=a, b=b, v162=v162, v163=v163, v164=v164, v165=v165, v166=v166, v167=v167, v169=v169)


# ── makro ─────────────────────────────────────────────────────────────
def makro(D):
    a, b = D["a"], D["b"]
    m = {}
    # A: flutter cepat-teratur di luar AFDB
    g3 = a["gabungan"]["primer: Shaoxing + Georgia + PTB-XL"]
    g2 = a["gabungan"]["primer: Georgia + PTB-XL"]
    k2 = a["gabungan"]["ketat: Georgia + PTB-XL"]
    assert g3["P2 alarm"]["nilai"] == 1.0 and a["vonis"]["H_A1"]["lolos"] and a["vonis"]["H_A2"]["lolos"]
    m["JnAflFast"] = ribu(g3["n_window"])
    m["JaflFastPtwoAfl"] = pc(g3["P2 AFL"]["nilai"])
    m["JaflFastDzero"], m["JaflFastDone"] = pc(g2["D-0 alarm"]["nilai"]), pc(g2["D-1 alarm"]["nilai"])
    m["JnAflFastPair"] = ribu(g2["n_window"])
    d = g2["P2 alarm − D-1 alarm"]
    m["JaflFastDelta"], m["JaflFastDeltaCI"] = pc(d["delta"]), ci_pc(d["ci"])
    m["JaflFastP"] = f"{d['p_lebih']:.2f}"
    m["JaflStrictDone"] = pc(k2["D-1 alarm"]["nilai"])
    pd_ = a["per_data"]
    sx, ge, pt = pd_["Chapman–Shaoxing"], pd_["Georgia"], pd_["PTB-XL"]
    m["JaflSxAll"], m["JaflSxAllAfl"] = pc(sx["semua AFL"]["P2 alarm"]["nilai"]), pc(sx["semua AFL"]["P2 AFL"]["nilai"])
    m["JaflSxAllHr"] = f"{sx['semua AFL']['detak_median']:.0f}"
    m["JaflGeAll"], m["JaflGeAllDone"] = pc(ge["semua AFL"]["P2 alarm"]["nilai"]), pc(ge["semua AFL"]["D-1 alarm"]["nilai"])
    m["JaflGeAllHr"] = f"{ge['semua AFL']['detak_median']:.0f}"
    m["JnAflGe"], m["JnAflSx"], m["JnAflPt"] = (ribu(x["semua AFL"]["n_window"]) for x in (ge, sx, pt))
    # B: alarm non-AF ≥ 120 bpm lintas data
    berlabel = {ds: r for ds, r in b["data"].items() if ds not in TANPA_LABEL}       # SVDB: tanpa label ritme, dilaporkan terpisah
    p2 = {ds: r["pita4"]["≥ 120"]["P2"]["nilai"] for ds, r in berlabel.items() if r["pita4"]["≥ 120"].get("n_window")}
    d1 = {ds: r["pita4"]["≥ 120"]["D-1"]["nilai"] for ds, r in berlabel.items()
          if r["pita4"]["≥ 120"].get("n_window") and "D-1" in r["pita4"]["≥ 120"]}
    sv = b["data"]["svdb"]["pita4"]["≥ 120"]
    m["JbSvdbPtwo"], m["JbSvdbDone"], m["JnWinSvdb"] = pc(sv["P2"]["nilai"]), pc(sv["D-1"]["nilai"]), ribu(sv["n_window"])
    m["JnDataB"] = str(len(p2))
    m["JbPtwoMin"], m["JbPtwoMax"] = pc(min(p2.values())), pc(max(p2.values()))
    m["JbPtwoNinety"] = str(sum(v >= 0.93 for v in p2.values()))
    holter = ("LTAFDB", "CPSC 2021", "NSRDB", "SHDB-AF")
    klinis = ("Georgia", "PTB-XL", "CinC 2017")
    m["JbHolterMin"], m["JbHolterMax"] = pc(min(d1[k] for k in holter), 0), pc(max(d1[k] for k in holter), 0)
    m["JbKlinisMin"], m["JbKlinisMax"] = pc(min(d1[k] for k in klinis), 0), pc(max(d1[k] for k in klinis), 0)
    m["JbIcentiaPtwo"], m["JbIcentiaDone"] = pc(p2["Icentia11k"]), pc(d1["Icentia11k"])
    m["JnWinB"] = ribu(sum(r["pita4"]["≥ 120"]["n_window"] for r in berlabel.values()))
    low = [r["pita"]["< 100"]["P2"]["nilai"] for r in berlabel.values()]
    m["JbLowMin"], m["JbLowMax"] = pc(min(low), 0), pc(max(low), 0)
    ep = D["v165"]["hasil"]["Latihan fisik"]
    m["JexFaSone"], m["JexFaR"] = f"{ep['D-1']['30']['palsu_per_jam']:.2f}", f"{ep['v3.1']['30']['palsu_per_jam']:.1f}"
    # D-1 vs paket (window, 2 kelas): CPSC 2021 label resmi, replikasi v16.3, Georgia
    se = {"CPSC 2021": D["v162"]["label_resmi"]["titik"], "Georgia": D["v164"]["georgia"]["titik"],
          **{ds: D["v163"]["hasil"][ds]["titik"] for ds in ("CinC 2017", "MIT-BIH", "LTAFDB")}}
    for ds, key in (("CPSC 2021", "Cpsc"), ("Georgia", "Ge"), ("CinC 2017", "Cinc"), ("MIT-BIH", "Mit"), ("LTAFDB", "Lt")):
        m[f"JseDone{key}"], m[f"JsePtwo{key}"] = n3(se[ds]["D-1"]["Se"][0]), n3(se[ds]["v3.1 paket"]["Se"][0])
        m[f"JspDone{key}"], m[f"JspPtwo{key}"] = n3(se[ds]["D-1"]["Sp"][0]), n3(se[ds]["v3.1 paket"]["Sp"][0])
    gst = D["v164"]["georgia"]["kelompok"]["sinus takikardia"]
    m["JgeStN"], m["JgeStPtwo"], m["JgeStDone"] = ribu(gst["v3.1 paket"]["n"]), pc(gst["v3.1 paket"]["alarm"]), pc(gst["D-1"]["alarm"])
    # episode (S1 vs R) — Icentia konfirmasi primer
    ic = D["v167"]
    m["JicSe"], m["JicSeCI"] = n3(ic["H2"]["titik_a"]), f"[{n3(ic['ci']['se'][0])}, {n3(ic['ci']['se'][1])}]"
    m["JicSeR"] = n3(ic["H2"]["titik_b"])
    m["JicFa"], m["JicFaCI"] = f"{ic['H1']['titik_a']:.2f}", f"[{ic['ci']['palsu'][0]:.2f}, {ic['ci']['palsu'][1]:.2f}]"
    m["JicFaR"] = f"{ic['H1']['titik_b']:.2f}"
    m["JicPat"] = str(ic["data"]["Icentia"]["unit"])
    jam_af, jam_no = ic["icentia"]["AF"]["S1 = D-1 + 30 s"]["jam"], ic["icentia"]["non-AF"]["S1 = D-1 + 30 s"]["jam"]
    assert abs(jam_af + jam_no - ic["data"]["Icentia"]["jam"]) < 1e-6
    m["JicJamAf"], m["JicJamNon"] = f"{jam_af:.0f}", f"{jam_no:.0f}"
    # P0 (tanpa bias) di AFDB: tidak bergantung pada pemilihan bias yang tidak nested
    a2 = json.loads((HERE.parent / "angka.json").read_text())
    m["JpzeroAfdbHi"] = pc(a2["afdb120"]["p0"], 0)
    # biaya: bradikardia, derau
    sb = D["v169"]["P1"]["(SBR"]["laju"]
    m["JsbrSone"], m["JsbrSoneCI"] = f"{sb['nilai']:.2f}", f"[{sb['ci'][0]:.2f}, {sb['ci'][1]:.2f}]"
    m["JsbrR"] = f"{sb['nilai_b']:.2f}"
    nst = D["v167"]["nstdb"]
    lo = [nst[k]["S1 = D-1 + 30 s"] for k in ("06", "00", "_6")]
    m["JnstMin"], m["JnstMax"] = f"{min(lo):.1f}", f"{max(lo):.1f}"
    lr = [nst[k]["R = v3.1 + 30 s"] for k in ("06", "00", "_6")]
    m["JnstRMin"], m["JnstRMax"] = f"{min(lr):.1f}", f"{max(lr):.1f}"
    # semua Holter (9 database) untuk D-1 pada non-AF ≥ 120 bpm, dan NSRDB (orang sehat) tersendiri
    semua_h = ("LTAFDB", "CPSC 2021", "NSRDB", "EDB", "SHDB-AF", "afpdb", "incartdb", "MIT-BIH")
    m["JnHolterAll"] = {8: "eight"}[len(semua_h)]
    m["JbHolterAllMin"], m["JbHolterAllMax"] = pc(min(d1[k] for k in semua_h)), pc(max(d1[k] for k in semua_h), 0)
    ns = b["data"]["NSRDB"]["pita4"]["≥ 120"]["D-1"]
    m["JbNsrdbDone"], m["JbNsrdbDoneCI"] = pc(ns["nilai"]), ci_pc(ns["ci"])
    # P(Δ > 0) = 1 dari 2.000 resample ditulis > 0,999; batas bawah eksak untuk 155/155
    m["JaflFastP"] = "$>$0.999" if d["p_lebih"] == 1.0 else f"= {d['p_lebih']:.3f}"
    m["JaflFastLo"] = pc(0.025 ** (1 / g3["n_unit"]))                      # Clopper–Pearson eksak dengan n = unit (pasien/EKG)
    # alarm palsu S1 per jam non-AF (penyebut tabel = seluruh waktu analisis, termasuk AF)
    per_nonaf = {}
    for ds, src, key in (("LTAFDB", "v165", None), ("MIT-BIH", "v165", None), ("CPSC 2021", "v165", None), ("SHDB-AF", "v166", None)):
        dt = D[src]["data"][ds]
        h = D[src]["hasil"][ds]["D-1"]["30"] if src == "v165" else D[src]["hasil"][ds]["D-1 30 s"]
        per_nonaf[ds] = h["palsu_per_jam"] * dt["window"] / (dt["window"] - dt["window_AF"])
    m["JfaNonafMin"], m["JfaNonafMax"] = f"{min(per_nonaf.values()):.2f}", f"{max(per_nonaf.values()):.2f}"
    # D-1 di latihan fisik ≥ 120 bpm (v16.2 H4, pita detak), dengan paritas n terhadap paper 2
    pl = D["v162"]["h4"]["latihan"]["D-1"]["pita"]
    hi = [k for k in pl if k.split("–")[0].isdigit() and int(k.split("–")[0]) >= 120]
    n_hi = sum(pl[k]["n"] for k in hi)
    assert f"{n_hi:,}" == A2_makro("nWinEx"), (n_hi, A2_makro("nWinEx"))
    m["JexDoneHi"] = pc(sum(pl[k]["alarm"] * pl[k]["n"] for k in hi) / n_hi)
    t3 = next(r for r in json.loads((ROOT / "v3_evaluasi_robust/laporan/_build/tables.json").read_text())["results"]
              if r["key"] == "MicroTransformer +bias")
    p1 = json.loads((ROOT / "publikasi/paper1/angka.json").read_text())["ref"]["mf"]
    assert abs(t3["Macro-F1"][0] - p1[0]) < 1e-12
    m["JptwoMf"], m["JptwoMfCI"] = n3(t3["Macro-F1"][0]), f"[{t3['Macro-F1'][1]:.2f}, {t3['Macro-F1'][2]:.2f}]"
    m["JptwoRn"], m["JptwoRaf"] = n3(t3["Normal R"][0]), n3(t3["AFIB R"][0])
    m["JptwoRafl"], m["JptwoRaflCI"] = n3(t3["AFL R"][0]), f"[{t3['AFL R'][1]:.2f}, {t3['AFL R'][2]:.2f}]"
    # biaya komputasi gerbang: latensi CPU (v16.1) dan jumlah parameter dari checkpoint
    m["JgateMs"] = f"{load('v16.1/ringkasan.json')['latensi']['cpu']['ms_per_window']:.0f}"
    m["JgateParams"] = f"{jumlah_parameter() / 1e6:.1f}"
    # D-1 di flutter AFDB dan 08378, PTB-XL STACH; kelas P2 pada ST klinis Chapman ≥ 120 bpm
    m.update(d1_tambahan())
    return m


def jumlah_parameter():
    import torch
    sd = torch.load(ROOT / "data/ecgfounder/1_lead_ECGFounder.pth", map_location="cpu", weights_only=False)
    sd = sd.get("state_dict", sd) if isinstance(sd, dict) else sd
    return sum(v.numel() for k, v in sd.items() if hasattr(v, "numel") and "num_batches_tracked" not in k and "running_" not in k)


def A2_makro(nama):
    import re
    t = (HERE.parent / "angka.tex").read_text()
    return re.search(r"\\newcommand\{\\" + nama + r"\}\{([^}]*)\}", t).group(1)


def d1_tambahan():
    sys.path.insert(0, str(HERE))
    import analisis as AN
    out = {}
    z = np.load(C / "dataset_v2_detector.npz")
    y, rec = z["y"], z["records"].astype(str)
    d1 = AN.B9.E.A161.d1_afdb()
    assert len(d1) == len(y)
    afl, a83 = y == 2, (y == 2) & (rec == "08378")
    assert f"{int(afl.sum()):,}" == A2_makro("nAflAfdb") and str(int(a83.sum())) == A2_makro("nEightThreeAfl")
    assert pc((d1[afl] > 0).mean(), 0) == A2_makro("gateAflAll") and str(int((d1[a83] > 0).sum())) == A2_makro("gateEightThreeHit")
    out["JdoneAflAfdb"] = pc((d1[afl] > AN.AMBANG_D1).mean())
    out["JdoneEightThree"] = str(int((d1[a83] > AN.AMBANG_D1).sum()))
    d250 = AN.H16.tahap1(AN.E13.muat_afdb("250hz")[0])[1]          # kontrol v13: jalur EKG asli 250 Hz pada window yang sama
    assert len(d250) == len(y)
    out["JdoneAflNative"] = pc((d250[afl] > AN.AMBANG_D1).mean())
    out["JdoneEightThreeNative"] = str(int((d250[a83] > AN.AMBANG_D1).sum()))
    pt = AN.ptbxl()
    st = pt["st"] & pt["ok"]
    assert abs((pt["d1"][st] > 0).mean() - float(A2_makro("gateStach")) / 100) < 0.0006
    out["JdoneStach"] = pc((pt["d1"][st] > AN.AMBANG_D1).mean())
    ch = AN.chapman()
    m = (ch["rhythm"] == "ST") & (ch["hr"] >= 120)
    pred = ch["p31"][m].argmax(1)
    out["JchapStAf"], out["JchapStAfl"] = pc((pred == 1).mean()), pc((pred == 2).mean())
    return out


# ── tabel episode (S1 vs R) ───────────────────────────────────────────
PERAN = {"AFDB": "train/select", "Latihan fisik": "select", "LTAFDB": "locked", "MIT-BIH": "locked", "CPSC 2021": "locked",
         "NSRDB": "locked", "EDB": "locked", "SHDB-AF": "locked$^{a}$", "afpdb": "locked$^{a}$", "incartdb": "locked$^{a}$", "Icentia11k": "locked"}
NAMA = {"Latihan fisik": "Exercise ECG", "Icentia11k": "Icentia11k$^{b}$", "afpdb": "AFPDB$^{c}$", "incartdb": "INCART"}


def tabel_episode(D):
    rows = []
    for ds in ("AFDB", "Latihan fisik", "LTAFDB", "MIT-BIH", "CPSC 2021", "NSRDB", "EDB"):
        h, dt = D["v165"]["hasil"][ds], D["v165"]["data"][ds]
        s, r = h["D-1"]["30"], h["v3.1"]["30"]
        rows.append((ds, dt["jam"], s.get("n_ref_30", 0), s, r, dt["window"] / (dt["window"] - dt["window_AF"])))
    for ds in ("SHDB-AF", "afpdb", "incartdb"):
        h, dt = D["v166"]["hasil"][ds], D["v166"]["data"][ds]
        rows.append((ds, dt["jam"], h["D-1 30 s"].get("n_ref_30", 0), h["D-1 30 s"], h["v3.1 30 s"],
                     dt["window"] / (dt["window"] - dt["window_AF"])))
    ic = D["v167"]["icentia"]
    s_af, r_af = ic["AF"]["S1 = D-1 + 30 s"], ic["AF"]["R = v3.1 + 30 s"]
    s_no, r_no = ic["non-AF"]["S1 = D-1 + 30 s"], ic["non-AF"]["R = v3.1 + 30 s"]
    rows.append(("Icentia11k", D["v167"]["data"]["Icentia"]["jam"], s_af["n_ref_30"],
                 dict(se_episode_30=s_af["se_episode_30"], palsu_per_jam=s_no["palsu_per_jam"]),
                 dict(se_episode_30=r_af["se_episode_30"], palsu_per_jam=r_no["palsu_per_jam"]), 1.0))   # kelompok non-AF
    # paritas dengan README/ringkasan: S1 di SHDB-AF, Icentia
    assert abs(rows[7][3]["se_episode_30"] - 0.9423543689320388) < 1e-12
    assert abs(rows[-1][3]["se_episode_30"] - D["v167"]["H2"]["titik_a"]) < 1e-12
    assert abs(rows[-1][3]["palsu_per_jam"] - D["v167"]["H1"]["titik_a"]) < 1e-12
    baris = []
    for ds, jam, nref, s, r, k in rows:
        def f(x):
            if x is None or (isinstance(x, float) and np.isnan(x)) or not nref:
                return "--"
            return f"{round(x * nref)}/{int(nref)}" if nref < 10 else n3(x)
        baris.append(f"{NAMA.get(ds, ds)} & {PERAN[ds]} & {ribu(round(jam))} & {ribu(nref) if nref else '--'} & "
                     f"{f(s.get('se_episode_30'))} & {f(r.get('se_episode_30'))} & {s['palsu_per_jam']:.2f} & {r['palsu_per_jam']:.2f} & "
                     f"{s['palsu_per_jam'] * k:.2f} & {r['palsu_per_jam'] * k:.2f} \\\\")
    return baris


# ── tabel A ───────────────────────────────────────────────────────────
def tabel_a(D):
    pd_ = D["a"]["per_data"]
    baris = []

    def sel(r, k):
        if k not in r:
            return "--"
        v, (lo, hi) = r[k]["nilai"], r[k]["ci"]
        if lo == hi == v == 1.0:
            return f"100 [{pc(0.025 ** (1 / r['n_unit']), 0)}, 100]$^{{c}}$"
        return f"{pc(v, 0)} [{pc(lo, 0)}, {pc(hi, 0)}]"
    for ds, lbl in (("Chapman–Shaoxing", "Chapman--Shaoxing"), ("Georgia", "Georgia"), ("PTB-XL", "PTB-XL"),
                    ("Chapman–Ningbo", "Chapman--Ningbo$^{a}$")):
        r = pd_[ds]["primer"]
        baris.append(f"{lbl} & {r['n_window']} & {r['detak_median']:.0f} & {r['cv_median']:.3f} & {sel(r, 'P2 alarm')} & "
                     f"{sel(r, 'P2 AFL')} & {sel(r, 'D-0 alarm')} & {sel(r, 'D-1 alarm')} \\\\")
    for ds, lbl in (("Chapman–Shaoxing", "Chapman--Shaoxing"), ("Georgia", "Georgia"), ("PTB-XL", "PTB-XL")):
        r = pd_[ds]["semua AFL"]
        baris.append(f"{lbl}, all AFL & {r['n_window']} & {r['detak_median']:.0f} & {r['cv_median']:.3f} & {sel(r, 'P2 alarm')} & "
                     f"{sel(r, 'P2 AFL')} & {sel(r, 'D-0 alarm')} & {sel(r, 'D-1 alarm')} \\\\")
    return baris


# ── tabel dataset ─────────────────────────────────────────────────────
def tabel_data(D):
    v165, v166, v167 = D["v165"]["data"], D["v166"]["data"], D["v167"]["data"]
    u = {"CPSC 2021": D["v162"]["label_resmi"]["n_uji"]["subjek"], "CinC 2017": D["v163"]["hasil"]["CinC 2017"]["n"]["unit"],
         "MIT-BIH": D["v163"]["hasil"]["MIT-BIH"]["n"]["unit"], "LTAFDB": D["v163"]["hasil"]["LTAFDB"]["n"]["unit"]}
    assert u["LTAFDB"] == v165["LTAFDB"]["unit"] and u["MIT-BIH"] == v165["MIT-BIH"]["unit"]
    ge = D["v164"]["data"]["Georgia"]
    n_chap = len(np.load(C / "publikasi/paper2/jurnal/chapman_p31.npz")["p31"])      # EKG lolos cek (satu window per pasien)
    n_ptb = len(np.load(C / "v15/ptbxl.npz")["y"])
    # (nama, rekaman, unit, label, kolom peran: latih RR, pilih ambang D-1, uji terkunci D-1/S1, uji stres paper ini)
    X = "$\\bullet$"
    rows = [
        ("AFDB", "Holter, 250\\,Hz", "23", "beat and rhythm", X, X, "", X),
        ("Synthetic regular rhythms", "RR only", "--", "Normal by design", "", "", "", X),
        ("Exercise ECG (EPFL, Wrist, EPHNOGRAM)", "chest ECG, 250--8000\\,Hz", "\\nSubjTotal", "none (presumed sinus)", "", X, "", X),
        ("Chapman--Shaoxing and Ningbo", "12-lead 10\\,s, 500\\,Hz", ribu(n_chap), "physician rhythm", "($\\bullet$)$^{b}$", "", "", X),
        ("PTB-XL", "12-lead 10\\,s, 100\\,Hz", ribu(n_ptb), "cardiologist (SCP)", "", X, "", X),
        ("Icentia11k (subset)", "wearable patch, 250\\,Hz", "\\nIcentiaPat", "beat and rhythm", "", X, "", X),
        ("Icentia11k (new segments)$^{d}$", "wearable patch, 250\\,Hz", str(v167["Icentia"]["unit"]), "beat and rhythm", "", "", X, X),
        ("CPSC 2021", "Holter, 200\\,Hz", str(u["CPSC 2021"]), "rhythm episodes", "", "", X, X),
        ("CinC 2017", "handheld, 300\\,Hz", ribu(u["CinC 2017"]), "record label", "", "", X, X),
        ("MIT-BIH Arrhythmia", "Holter, 360\\,Hz", str(u["MIT-BIH"]), "beat and rhythm", "", "", X, X),
        ("LTAFDB", "Holter, 128\\,Hz", str(u["LTAFDB"]), "beat and rhythm", "", "", X, X),
        ("NSRDB", "Holter, 128\\,Hz", str(v165["NSRDB"]["unit"]), "healthy (no AF)", "", "", X, X),
        ("Georgia", "12-lead 10\\,s, 500\\,Hz", ribu(ge["rekaman"]), "physician (SNOMED)", "", "", X, X),
        ("EDB", "Holter, 250\\,Hz", str(v165["EDB"]["unit"]), "beat and rhythm", "", "", X, X),
        ("SHDB-AF", "Holter, 200\\,Hz", str(v166["SHDB-AF"]["unit"]), "rhythm episodes", "", "", X + "$^{c}$", X),
        ("AFPDB, INCART", "Holter excerpts, 128--257\\,Hz", f"{v166['afpdb']['unit']}, {v166['incartdb']['unit']}",
         "beat (rhythm: INCART)", "", "", X + "$^{c}$", X),
        ("SVDB", "Holter excerpts, 128\\,Hz", str(v166["svdb"]["unit"]), "beat only", "", "", "", X),
        ("NSTDB (MIT-BIH + noise)", "Holter, 360\\,Hz", f"{v167['nstdb']['unit']} records", "beat and rhythm", "", "", X, ""),
    ]
    return [" & ".join(r) + " \\\\" for r in rows]


# ── tabel B (lampiran) ────────────────────────────────────────────────
URUT_B = ("Chapman", "Georgia", "PTB-XL", "CinC 2017", "Icentia11k", "LTAFDB", "CPSC 2021", "NSRDB", "EDB", "SHDB-AF", "afpdb",
          "incartdb", "MIT-BIH", "svdb")
TANPA_LABEL = ("svdb",)                                   # tidak ada anotasi ritme (1 dari 78 rekaman punya satu label non-AF)
LABEL_B = {"Chapman": "Chapman", "Icentia11k": "Icentia11k", "afpdb": "AFPDB$^{a}$", "incartdb": "INCART", "svdb": "SVDB$^{b}$"}
LABEL_G = {**LABEL_B, "afpdb": "AFPDB (presumed AF-free)", "svdb": "SVDB (no rhythm labels)"}


def tabel_b(D):
    baris = []
    for ds in URUT_B:
        r = D["b"]["data"][ds]["pita"]
        sel = []
        for nm in ("< 100", "100–110", "110–120", "120–140", "≥ 140"):
            x = r[nm]
            if not x.get("n_window"):
                sel.append("--")
                continue
            dd = x.get("D-1")
            sel.append(f"{pc(x['P2']['nilai'], 0)}/{pc(dd['nilai'], 0) if dd else '--'}")
        baris.append(f"{LABEL_B.get(ds, ds)} & " + " & ".join(sel) + " \\\\")
    return baris


# ── gambar pita lintas data ───────────────────────────────────────────
def gambar_pita_lintas(D):
    plt = A2.gaya()
    plt.rcParams.update({"font.size": 8})
    fig = plt.figure(figsize=(5.6, 3.6))
    ax = fig.add_axes([0.27, 0.12, 0.60, 0.78])
    urut = list(URUT_B)[::-1]
    for i, ds in enumerate(urut):
        x = D["b"]["data"][ds]["pita4"]["≥ 120"]
        n = x["n_window"]
        for k, warna, mk, dy in (("P2", A2.ORANGE, "o", 0.14), ("D-1", A2.BLUE, "s", -0.14)):
            if k not in x:
                continue
            v, (lo, hi) = 100 * x[k]["nilai"], (100 * c for c in x[k]["ci"])
            ax.plot([lo, hi], [i + dy] * 2, color=warna, lw=1.0, clip_on=False)
            ax.plot(v, i + dy, mk, color=warna, ms=4.2, mec="white", mew=0.5, clip_on=False)
        ax.text(104, i, f"{n:,}", va="center", fontsize=6.5, color=A2.MUTED, clip_on=False)
    for y in (0.5, 8.5, 9.5):                                          # batas: SVDB | Holter | wearable | EKG 10-60 s
        ax.axhline(y, color=A2.MUTED, lw=0.4, ls=(0, (2, 2)))
    ax.set_yticks(range(len(urut)))
    ax.set_yticklabels([LABEL_G.get(d, d) for d in urut])
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.6, len(urut) - 0.4)
    ax.set_xlabel("Windows at $\\geq$120 bpm classified AF or AFL (%)")
    ax.grid(axis="x", color=A2.GRID, lw=0.5)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.text(104, len(urut) - 0.35, "windows", fontsize=6.5, color=A2.MUTED, clip_on=False)
    from matplotlib.lines import Line2D
    h = [Line2D([], [], color=A2.ORANGE, marker="o", lw=1, mec="white", label="P2 (RR-interval package)"),
         Line2D([], [], color=A2.BLUE, marker="s", lw=1, mec="white", label="D-1 (waveform gate)")]
    ax.legend(handles=h, loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=2, frameon=False, fontsize=7, handletextpad=0.4)
    FIG.mkdir(exist_ok=True)
    fig.savefig(FIG / "pita_lintas.pdf")
    fig.savefig(FIG / "pita_lintas.png", dpi=200)


def tulis_esm(D):
    """Online Resource 1: alarm per pita detak dengan CI bootstrap (b.json), satu baris per data × pita × sistem."""
    import csv
    nama = {"Chapman": "Chapman-Shaoxing and Ningbo", "afpdb": "AFPDB (presumed AF-free by design, no rhythm labels)",
            "incartdb": "INCART", "svdb": "SVDB (no rhythm labels)"}
    with open(HERE / "ESM_1.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["dataset", "heart_rate_band_bpm", "system", "non_af_windows", "units", "alarm_fraction", "ci95_low", "ci95_high",
                    "ci_note"])
        for ds in URUT_B:
            pita = dict(D["b"]["data"][ds]["pita"])
            pita[">=120 (Fig. 3)"] = D["b"]["data"][ds]["pita4"]["≥ 120"]                 # pita gabungan untuk Gambar 3
            for band, x in pita.items():
                for sis in ("P2", "D-1"):
                    if x.get("n_window") and sis in x:
                        lo, hi = x[sis]["ci"]
                        if x["n_unit"] == 1:
                            ci, cat = ["NA", "NA"], "single unit: between-unit uncertainty not estimable"
                        elif lo == hi:
                            ci, cat = [f"{lo:.4f}", f"{hi:.4f}"], "degenerate: all resampled units gave the same value; not a precise estimate"
                        else:
                            ci, cat = [f"{lo:.4f}", f"{hi:.4f}"], ""
                        w.writerow([nama.get(ds, ds), band.replace("–", "-").replace("≥ ", ">=").replace("< ", "<"), sis,
                                    x["n_window"], x["n_unit"], f"{x[sis]['nilai']:.4f}", *ci, cat])


def tulis(D, m):
    lines = ["% Dibuat oleh angka_jurnal.py dari cache; jangan diedit manual."]
    lines += [f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in m.items()]
    for nama, isi in (("tabelEpisode", tabel_episode(D)), ("tabelFlutterLuar", tabel_a(D)), ("tabelData", tabel_data(D)),
                      ("tabelPitaLintas", tabel_b(D))):
        lines.append(f"\\newcommand{{\\{nama}}}{{")
        lines += isi
        lines.append("}")
    (HERE / "angka_jurnal.tex").write_text("\n".join(lines) + "\n")
    (HERE / "angka_jurnal.json").write_text(json.dumps(m, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    D = kumpulkan()
    m = makro(D)
    tulis(D, m)
    gambar_pita_lintas(D)
    tulis_esm(D)
    print(f"{len(m)} makro, 4 tabel, 1 gambar")
