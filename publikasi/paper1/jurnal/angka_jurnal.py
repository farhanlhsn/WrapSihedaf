"""Angka tambahan paper 1 versi jurnal (Physiological Measurement), semuanya dari cache.

Memakai ../angka.py (versi konferensi) untuk semua angka lama, lalu menambah:
  - konfigurasi v11 yang belum ada di versi konferensi: XGBoost bobot penuh, dan resampling di dalam fold latih
    (BiGRU under/over, XGBoost SMOTE) → cache/v11/<model>/<setelan>/ringkasan.json;
  - recall AFL per pasien P0 (v1) dan P2 (v3.1), recall terbaik di antara semua konfigurasi, asal AFL palsu;
  - bias nested sepenuhnya (v18) → cache/v18/ringkasan.json;
  - jumlah parameter model DL (info.parameter v11).

Jalankan dari root repo:  python publikasi/paper1/angka.py && python publikasi/paper1/jurnal/angka_jurnal.py
Keluaran: jurnal/angka_jurnal.tex (makro berawalan J), jurnal/angka_jurnal.json, jurnal/gambar/forest_jurnal.pdf (+ .png).
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import angka as A1  # noqa: E402

ROOT = A1.ROOT
FIG = HERE / "gambar"
TAMBAH = [("xgboost", "bobot_penuh", "XGBoost", "full"),
          ("bigru", "under", "BiGRU, random undersampling", "resample"),
          ("bigru", "over", "BiGRU, random oversampling", "resample"),
          ("xgboost", "under", "XGBoost, random undersampling", "resample"),
          ("xgboost", "smote", "XGBoost, SMOTE", "resample")]
BANDING = "cache/publikasi/paper1_jurnal/banding_resep.json"   # dari banding_resep.py
SEMUA_V11 = [(m, s) for m, s, _ in A1.V11] + [(m, s) for m, s, _, _ in TAMBAH]


def kumpulkan():
    A = A1.kumpulkan()
    model = list(A["model"])
    for m, s, nama, grup in TAMBAH:
        r = A1.load(f"cache/v11/{m}/{s}/ringkasan.json")
        d = r["banding_v31"]["Macro-F1"]
        model.append(dict(grup=grup, nama=nama, delta=d[0], lo=d[1], hi=d[2], p=d[3], mf=r["metrik"]["bias"]["Macro-F1"][0],
                          vonis=A1.vonis(d[3])))
    assert not any(x["vonis"] == "better" for x in model)
    # nama tampilan: dua implementasi BiGRU dibedakan (review internal 2 Desember 2026)
    for x in model:
        if x["nama"].startswith("BiGRU"):
            x["nama"] = "BiGRU-1 (attention)" if x["grup"] == "v3" else x["nama"].replace("BiGRU", "BiGRU-2")
    # recall AFL per pasien: v1 (P0) dan v3.1 (P2) dari ringkasan v11 harus sama di semua setelan dan sama dengan tabel v3
    per = [A1.load(f"cache/v11/{m}/{s}/ringkasan.json") for m, s in SEMUA_V11]
    p0, p2 = per[0]["afl_per_pasien"]["v1"], per[0]["afl_per_pasien"]["v31"]
    assert all(r["afl_per_pasien"]["v1"] == p0 and r["afl_per_pasien"]["v31"] == p2 for r in per)
    assert all(abs(p2[p] - A["afl_pasien"][p]) < 1e-12 for p in A1.AFL_PATIENTS)
    v3 = A1.load("v3_evaluasi_robust/laporan/_build/tables.json")
    terbaik = {}
    for p in A1.AFL_PATIENTS:
        i = A1.AFL_PATIENTS.index(p)
        vals = [v3["afl_recall"][k]["mean"][i] for k in ("LightGBM", "MaskedResNet1D", "BiGRUAttention")]
        vals += [r["afl_per_pasien"]["bias"][p] for r in per]
        terbaik[p] = max(vals)
    assert all(abs(terbaik[p] - A["rec_max"][p]) < 1e-12 for p in ("07910", "08215")), (terbaik, A["rec_max"])
    palsu = {k: per[0]["afl_palsu"][k] for k in ("v1", "v31")}
    assert all(r["afl_palsu"]["v1"] == palsu["v1"] and r["afl_palsu"]["v31"] == palsu["v31"] for r in per)
    # v18: bias nested sepenuhnya; versi "lama" = referensi P2 Tabel/Gambar 2
    v18 = A1.load("cache/v18/ringkasan.json")
    assert abs(v18["metrik"]["lama"]["Macro-F1"][0] - A["ref"]["mf"][0]) < 1e-9
    param = {nama: A1.load(f"cache/v11/{m}/bawaan/ringkasan.json")["info"]["parameter"]
             for m, nama in (("bigru", "BiGRU"), ("tcn", "TCN"), ("inceptiontime", "InceptionTime"))}
    banding = A1.load(BANDING)
    tabel = (HERE.parent / "angka.tex").read_text()
    i = tabel.index("\\newcommand{\\tabelDekomposisi}{")
    tabel = tabel[i + len("\\newcommand{\\tabelDekomposisi}{"):tabel.index("\n}\n", i) + 1]
    assert "original notebook" in tabel
    tabel = tabel.replace("Reported in the original notebook", "Reported in the original development run")
    return dict(A=A, model=model, afl=dict(p0=p0, p2=p2, terbaik=terbaik, palsu=palsu), v18=v18, param=param,
                banding=banding, tabel=tabel)


def tulis_tex(J):
    n, ci, sd = A1.n, A1.ci, A1.sd
    m = {}
    mods = J["model"]
    m["JnConfig"] = str(len(mods))
    m["JnWorse"] = str(sum(x["vonis"] == "worse" for x in mods))
    m["JnNs"] = str(sum(x["vonis"] == "n.s." for x in mods))
    rs = [x for x in mods if x["grup"] == "resample"]
    m["JnResample"] = str(len(rs))
    m["JnResampleWorse"] = str(sum(x["vonis"] == "worse" for x in rs))
    nama_rs = {"BiGRU-2, random undersampling": "Under", "BiGRU-2, random oversampling": "Over",
               "XGBoost, random undersampling": "XgbUnder", "XGBoost, SMOTE": "Smote"}
    assert sorted(x["nama"] for x in rs) == sorted(nama_rs)
    for key, x in ((nama_rs[x["nama"]], x) for x in rs):
        m[f"Jmf{key}"] = n(x["mf"])
        m[f"Jd{key}"] = sd(x["delta"])
        m[f"Jci{key}"] = ci(x["lo"], x["hi"], 3)
        m[f"Jp{key}"] = f"{x['p']:.3f}"
    m["JtabelDekomposisi"] = J["tabel"]
    # banding berpasangan resep vs resep pada model yang sama (banding_resep.py)
    for kunci, nm in (("bigru/over_vs_bawaan", "BigruOver"), ("bigru/under_vs_bawaan", "BigruUnder"),
                      ("bigru/wp100_vs_bawaan", "BigruFull"), ("tcn/wp100_vs_bawaan", "TcnFull"),
                      ("inceptiontime/wp100_vs_bawaan", "ItFull"), ("xgboost/smote_vs_bawaan", "XgbSmote"),
                      ("xgboost/under_vs_bawaan", "XgbUnder"), ("xgboost/bobot_penuh_vs_bawaan", "XgbFull")):
        d = J["banding"][kunci]["Macro-F1"]
        m[f"Jpr{nm}"] = sd(d[0])
        m[f"Jpr{nm}CI"] = ci(d[1], d[2], 3)
        m[f"Jpr{nm}P"] = f"{d[3]:.2f}"
    xf = next(x for x in mods if x["grup"] == "full" and x["nama"] == "XGBoost")
    m["JmfXgbFull"] = n(xf["mf"])
    m["JdXgbFull"] = sd(xf["delta"])
    # recall AFL per pasien (baris tabel)
    A = J["A"]
    rows = []
    for p in A1.AFL_PATIENTS:
        w = A["afl_window"][p]
        rows.append(f"{p} & {w:,} & {100 * w / sum(A['afl_window'].values()):.1f} & {J['afl']['p0'][p]:.2f} & "
                    f"{J['afl']['p2'][p]:.2f} & {J['afl']['terbaik'][p]:.2f} \\\\")
    m["JtabelPasien"] = "\n" + "\n".join(rows) + "\n"
    m["JrecPzeroSeven"] = f"{J['afl']['p0']['07910']:.2f}"
    m["JnAflWin"] = f"{sum(A['afl_window'].values()):,}"
    pa = J["afl"]["palsu"]
    for k, nm in (("v1", "Pzero"), ("v31", "Ptwo")):
        m[f"Jfp{nm}"] = f"{pa[k]['total']:,.0f}"
        m[f"Jfp{nm}Normal"] = f"{pa[k]['dari_normal']:,.0f}"
        m[f"Jfp{nm}Af"] = f"{pa[k]['dari_afib']:,.0f}"
        m[f"Jfp{nm}NoAfl"] = f"{pa[k]['pasien_tanpa_afl']:,.0f}"
    m["JfpRatio"] = f"{pa['v1']['total'] / pa['v31']['total']:.0f}"
    m["JfpPzeroNoAflPct"] = f"{100 * pa['v1']['pasien_tanpa_afl'] / pa['v1']['total']:.0f}"
    m["JfpPtwoNoAflPct"] = f"{100 * pa['v31']['pasien_tanpa_afl'] / pa['v31']['total']:.0f}"
    # v18
    V = J["v18"]
    m["JnestOld"] = n(V["metrik"]["lama"]["Macro-F1"][0])
    m["JnestNew"] = n(V["metrik"]["nested"]["Macro-F1"][0])
    m["JnestNewCI"] = ci(*V["metrik"]["nested"]["Macro-F1"][1:])
    d = V["selisih"]["Macro-F1"]
    m["JnestD"] = sd(d[0])
    m["JnestDCI"] = ci(d[1], d[2], 3)
    m["JnestP"] = f"{d[3]:.2f}"
    da = V["selisih"]["AFL R"]
    m["JnestAflR"] = sd(da[0])
    m["JnestAflRCI"] = ci(da[1], da[2], 3)
    m["JnestBoundary"] = str(V["bias"]["nested"]["di_batas"])
    m["JnestRecOld"] = f"{V['naskah']['lama']['recall_afl_08378']:.2f}"
    m["JnestRecNew"] = f"{V['naskah']['nested']['recall_afl_08378']:.2f}"
    for k, nm in (("lama", "Old"), ("nested", "New")):
        m[f"JnestFlutter{nm}"] = f"{100 * V['naskah'][k]['alarm_08378']:.0f}"
    for nama, v in J["param"].items():
        m[f"Jparam{nama}"] = f"{v:,}"
    lines = ["% Dibuat otomatis oleh jurnal/angka_jurnal.py dari cache. Jangan diedit manual."]
    lines += [f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in m.items()]
    (HERE / "angka_jurnal.tex").write_text("\n".join(lines) + "\n")


def gambar_forest(J):
    plt = A1.gaya()
    plt.rcParams.update({"font.size": 8.5, "axes.titlesize": 9})
    from matplotlib.lines import Line2D
    grup = {"v3": "Screening (full class weights)", "soft": "Soft class weights", "full": "Full class weights",
            "resample": "Resampling within training folds"}
    rows = []
    for g in grup:
        rows.append(("hdr", grup[g]))
        rows += [("m", x) for x in J["model"] if x["grup"] == g]
    fig = plt.figure(figsize=(6.3, 4.7))
    ax = fig.add_axes([0.36, 0.1, 0.5, 0.82])
    y = np.arange(len(rows))[::-1]
    for yi, (t, x) in zip(y, rows):
        if t == "hdr":
            continue
        worse = x["vonis"] == "worse"
        c, mk = (A1.ORANGE, "s") if worse else (A1.BLUE, "o")
        ax.errorbar(x["delta"], yi, xerr=[[x["delta"] - x["lo"]], [x["hi"] - x["delta"]]], fmt=mk, ms=5, color=c, ecolor=c,
                    elinewidth=1.1, capsize=0, zorder=3)
        ax.text(1.01, yi, "P < 0.01" if x["p"] < 0.005 else f"P = {x['p']:.2f}", transform=ax.get_yaxis_transform(), ha="left",
                va="center", fontsize=7.5, color=A1.MUTED)
    ax.axvline(0, color=A1.INK, lw=0.7, zorder=1)
    ax.set_xlim(-0.40, 0.06)
    ax.set_ylim(-0.6, len(rows) - 0.4)
    ax.set_yticks(y, [x if t == "hdr" else "    " + x["nama"] for t, x in rows])
    ax.tick_params(axis="y", length=0)
    for lab, (t, _) in zip(ax.get_yticklabels(), rows):
        if t == "hdr":
            lab.set_fontweight("bold")
    ax.set_xlabel("Δ macro-F1 vs recalibrated reference P2 (95% patient-bootstrap CI)")
    ax.grid(axis="x", color=A1.GRID, lw=0.5)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    h1 = Line2D([0], [0], marker="s", ms=5, color=A1.ORANGE, lw=1, label="worse (P ≤ 0.05)")
    h2 = Line2D([0], [0], marker="o", ms=5, color=A1.BLUE, lw=1, label="not distinguishable")
    ax.legend(handles=[h1, h2], loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=2, frameon=False, fontsize=8,
              handletextpad=0.3, borderaxespad=0.1)
    FIG.mkdir(exist_ok=True)
    fig.savefig(FIG / "forest_jurnal.pdf")
    fig.savefig(FIG / "forest_jurnal.png", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    J = kumpulkan()
    (HERE / "angka_jurnal.json").write_text(json.dumps({k: v for k, v in J.items() if k != "A"}, indent=1, ensure_ascii=False,
                                                       default=float))
    tulis_tex(J)
    gambar_forest(J)
    print("konfigurasi:", len(J["model"]), [(x["grup"], x["nama"], round(x["delta"], 3), x["vonis"]) for x in J["model"]])
    print("v18 ΔMacro-F1:", J["v18"]["selisih"]["Macro-F1"])
