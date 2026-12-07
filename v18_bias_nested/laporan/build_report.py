"""Laporan PDF v18: pemilihan bias P2 yang nested sepenuhnya vs bias cross-fit v3.

Dua tahap (pola v3_evaluasi_robust/laporan/build_report.py):
  1. --extract: baca cache/v18/ringkasan.json (ditulis sel evaluasi bias_nested.ipynb), hitung ulang prediksi lama dan nested dari OOF v3
     dan model pasangan (assert alarm Normal ≥ 120 bpm, alarm 08378, bias per fold), ambil baris v1 dari tabel v3, gambar grafik.
  2. tanpa argumen: rakit laporan/laporan_v18_bias_nested.pdf.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
V = HERE.parent
REPO = V.parent
TMP = HERE / "_build"
OUT = HERE / "laporan_v18_bias_nested.pdf"
sys.path[:0] = [str(REPO / "tools"), str(V)]
from laporan_sihedaf import BIRU, ORANYE, INK, GRAY, Laporan, ci, fnum, pct, sg  # noqa: E402

TANGGAL = "2 Desember 2026"
METRIK = ("Macro-F1", "Normal R", "AFIB P", "AFIB R", "AFL P", "AFL R", "AFL F1")


def extract():
    import numpy as np
    import bias_nested as B
    R = json.loads((B.OUT / "ringkasan.json").read_text(encoding="utf-8"))
    nb = json.loads((B.OUT / "notebook.json").read_text(encoding="utf-8"))
    par = json.loads((B.OUT / "paritas.json").read_text(encoding="utf-8"))
    D = B.data()
    y, rec = D["y"], D["rec"]
    cepat, a83 = (y == 0) & (D["hr"] >= 120), (y == 2) & (rec == "08378")
    for k in ("lama", "nested"):
        P, bb = [], []
        for r in range(B.N_REP):
            if k == "lama":
                oof = np.load(B.OOFD / f"MicroTransformer_r{r}.npz")["oof"]
                a, b = B.cv.crossfit_bias(y, oof, D["folds"][r])
            else:
                a, b = B.bias_nested(D, r)
            P.append(a.argmax(1)); bb.append(np.asarray(b))
        P = np.stack(P)
        assert np.isclose((P[:, cepat] != 0).mean(), R["naskah"][k]["alarm_normal_cepat"]), k
        assert np.isclose((P[:, a83] != 0).mean(), R["naskah"][k]["alarm_08378"]), k
        assert np.allclose(np.stack(bb), R["bias"][k]["per_ulangan"]), k
    t3 = json.loads((REPO / "v3_evaluasi_robust/laporan/_build/tables.json").read_text(encoding="utf-8"))
    v1 = t3["old"]["rows"]["lama det"]
    ref = next(r for r in t3["results"] if r["key"] == "MicroTransformer +bias")
    assert abs(ref["Macro-F1"][0] - R["metrik"]["lama"]["Macro-F1"][0]) < 1e-9
    TMP.mkdir(exist_ok=True)
    (TMP / "v18.json").write_text(json.dumps({"R": R, "v1": v1, "nb": nb, "par": par}, indent=1, ensure_ascii=False), encoding="utf-8")
    grafik(R)
    print("extract selesai; assert alarm Normal ≥ 120 bpm, alarm 08378, bias per fold, dan referensi v3.1 cocok")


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


def grafik(R):
    import numpy as np
    from laporan_sihedaf import sumbu_koma
    plt = _gaya()
    # 1. bias AFL dan AFIB per (ulangan, fold): lama vs nested
    L, N = np.array(R["bias"]["lama"]["per_ulangan"]), np.array(R["bias"]["nested"]["per_ulangan"])
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 2.8), dpi=200)
    x = np.arange(25)
    for ax, kol, nama in ((axs[0], 2, "bias AFL"), (axs[1], 1, "bias AFIB")):
        ax.axhspan(-7.3, -7, color="#F3F6F9", zorder=0)
        ax.axhline(-7, color=INK, lw=.8, ls="--")
        ax.scatter(x - .15, L[..., kol].ravel(), s=16, color=BIRU, marker="o", label="lama (cross-fit v3)", zorder=3)
        ax.scatter(x + .15, N[..., kol].ravel(), s=18, color=ORANYE, marker="^", label="nested", zorder=3)
        for r in range(1, 5):
            ax.axvline(5 * r - .5, color="#E6ECF1", lw=.8)
        ax.set_xticks([2 + 5 * r for r in range(5)], [f"ulangan {r}" for r in range(5)], fontsize=7.5)
        ax.set_title(nama + " per fold uji", fontsize=9, color=INK)
        ax.set_ylim(-7.4, 1 if kol == 1 else -1.5)
        ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="y", color="#E6ECF1"); sumbu_koma(ax)
    axs[0].legend(frameon=False, fontsize=7.5, loc="upper left")
    axs[0].text(14.5, -6.85, "batas grid −7", ha="center", fontsize=7, color=GRAY)
    fig.tight_layout(); fig.savefig(TMP / "bias.png"); plt.close(fig)
    # 2. selisih nested − lama per metrik dengan CI
    fig, ax = plt.subplots(figsize=(7.6, 2.4), dpi=200)
    ms = list(METRIK)[::-1]
    for i, m in enumerate(ms):
        d = R["selisih"][m]
        ax.plot([d[1], d[2]], [i, i], color=ORANYE, lw=2)
        ax.plot(d[0], i, "D", color=ORANYE, ms=5)
    ax.axvline(0, color=INK, lw=.8)
    ax.set_yticks(range(len(ms)), ms, fontsize=8)
    ax.set_xlabel("nested − lama (CI 95% bootstrap pasien)", fontsize=8.5)
    ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="x", color="#E6ECF1"); sumbu_koma(ax, "x")
    fig.tight_layout(); fig.savefig(TMP / "selisih.png"); plt.close(fig)


def build():
    import numpy as np
    J = json.loads((TMP / "v18.json").read_text(encoding="utf-8"))
    R, v1, nb, par = J["R"], J["v1"], J["nb"], J["par"]
    M, S, Nk = R["metrik"], R["selisih"], R["naskah"]
    L = Laporan(OUT, "v18: bias P2 nested sepenuhnya", "SIHEDAF  /  V18  /  BIAS NESTED",
                "v18_bias_nested/bias_nested.ipynb, cache/v18/", TANGGAL)
    # 1. ringkasan
    y = L.page("Ringkasan: kebocoran pemilihan bias tidak mengubah angka AFDB",
               "Rancangan dikunci 29 November 2026 sebelum training; 50 model pasangan fold; revisi paper 2 (R5)")
    y = L.kartu([(sg(S["Macro-F1"][0]), "Δ Macro-F1 (nested − lama)", f"CI {ci(S['Macro-F1'][1], S['Macro-F1'][2], 3)}"),
                 (f"{pct(Nk['lama']['alarm_normal_cepat'])} → {pct(Nk['nested']['alarm_normal_cepat'])}", "alarm Normal ≥ 120 bpm",
                  f"{Nk['lama']['n_normal_cepat']} window, 7 pasien"),
                 (f"{pct(Nk['nested']['alarm_08378'], 0)}", "flutter 08378 dialarmkan", "lama dan nested sama"),
                 (f"{R['bias']['nested']['di_batas']} dari 25", "bias AFL nested di batas −7", "lama: 0 dari 25")], y)
    y = L.para("<b>Pertanyaan.</b> Paket produksi v3.1 (P2 di paper 2) memakai bias kelas yang dipilih <i>cross-fit</i>: bias untuk fold uji k "
               "dipilih dari prediksi OOF fold lain. Model fold-fold itu dilatih dengan pasien fold k, jadi pemilihan bias \"melihat\" pasien uji "
               "secara tidak langsung. Reviewer bisa menyebut ini kebocoran. Apakah angka AFDB berubah bila bias dipilih hanya dari model yang "
               "tidak pernah melihat pasien fold k?", y)
    y = L.para(f"<b>Jawaban singkat.</b> Tidak. Macro-F1 AFDB {fnum(M['lama']['Macro-F1'][0])} (lama) vs {fnum(M['nested']['Macro-F1'][0])} "
               f"(nested), selisih {sg(S['Macro-F1'][0])} {ci(S['Macro-F1'][1], S['Macro-F1'][2], 3)}, P(Δ&gt;0) = {fnum(S['Macro-F1'][3], 2)} "
               "→ tidak terbedakan. Dua angka yang dipakai naskah paper 2 juga hampir sama: alarm pada window Normal ≥ 120 bpm "
               f"{pct(Nk['lama']['alarm_normal_cepat'])} → {pct(Nk['nested']['alarm_normal_cepat'])}, dan flutter 2:1 pasien 08378 tetap "
               f"{pct(Nk['nested']['alarm_08378'], 0)} dialarmkan. Angka naskah tidak perlu diganti; versi nested dilaporkan sebagai analisis "
               "sensitivitas dalam jawaban reviewer.", y)
    dmf = abs(S["Macro-F1"][0])
    dn = abs(Nk["nested"]["alarm_normal_cepat"] - Nk["lama"]["alarm_normal_cepat"])
    d8 = abs(Nk["nested"]["alarm_08378"] - Nk["lama"]["alarm_08378"])
    rows = [["|Δ Macro-F1| &lt; 0,02", "ya" if dmf < .02 else "tidak", fnum(dmf)],
            ["Alarm Normal ≥ 120 bpm berubah &lt; 5 poin", "ya" if dn < .05 else "tidak", f"{fnum(dn * 100, 1)} poin"],
            ["Alarm 08378 berubah &lt; 5 poin", "ya" if d8 < .05 else "tidak", f"{fnum(d8 * 100, 1)} poin"],
            ["Tafsir yang dikunci", "", R["tafsir"]]]
    y = L.table(["Kriteria (RANCANGAN.md)", "Terpenuhi?", "Nilai"], rows, y, widths=[L.CW * .45, L.CW * .15, L.CW * .40])
    y = L.para("<b>Temuan.</b> (1) Uji paritas lolos: model standar yang dilatih ulang memberi prediksi identik dengan OOF tersimpan "
               f"(argmax {pct(par['argmax_sama'], 0)}, rata-rata |Δp| = {fnum(par['rata_abs_dp'], 0)}). (2) Bias nested lebih bervariasi "
               "(halaman 2) karena dipilih dari model yang dilatih dengan 3 dari 5 fold, bukan 4. (3) Recall Normal naik sedikit tetapi nyata "
               f"({sg(S['Normal R'][0])}, P = {fnum(S['Normal R'][3], 2)}) dan recall AFL turun tipis tanpa bukti ({sg(S['AFL R'][0])}, "
               f"P = {fnum(S['AFL R'][3], 2)}): bias nested sedikit lebih jarang memilih AFL.", y)
    # 2. hasil
    y = L.page("Hasil: lama vs nested, dan perbandingan dengan v1", "AFDB, window detektor 50 Hz; pooled OOF rata-rata 5 ulangan; CI 95% bootstrap pasien 2.000×")
    rows = []
    for m in METRIK:
        a, b, d = M["lama"][m], M["nested"][m], S[m]
        rows.append([m, f"{fnum(a[0])} {ci(a[1], a[2])}", f"{fnum(b[0])} {ci(b[1], b[2])}",
                     f"{sg(d[0])} {ci(d[1], d[2], 3)}", fnum(d[3], 2), f"{fnum(v1[m][0])} {ci(v1[m][1], v1[m][2])}"])
    y = L.table(["Metrik", "Lama = v3.1 (cross-fit)", "Nested", "Nested − lama", "P(Δ&gt;0)", "v1 (data uji sama)"], rows, y,
                widths=[L.CW * .12, L.CW * .2, L.CW * .2, L.CW * .2, L.CW * .1, L.CW * .18], sorot=(1,))
    y = L.chart(TMP / "selisih.png", y, 150)
    y = L.para("Kolom v1 = model v1 yang dilatih dan diuji ulang dengan fold dan window detektor yang sama (dari tabel v3, \"lama det\"). "
               f"Perbandingan berpasangan v3.1 vs v1 sudah dilaporkan di v3/v3.2 (P = 0,98; 0,94 tanpa pasien 04936); v18 tidak mengubahnya "
               f"karena Macro-F1 nested ({fnum(M['nested']['Macro-F1'][0])}) tetap jauh di atas v1 ({fnum(v1['Macro-F1'][0])}). "
               f"Trade-off yang sama dengan v3 tetap berlaku: recall AFL v1 lebih tinggi ({fnum(v1['AFL R'][0])}), tetapi presisi AFL-nya hanya "
               f"{fnum(v1['AFL P'][0])}, jadi sebagian besar alarm AFL v1 palsu.", y)
    y = L.chart(TMP / "bias.png", y, 190)
    Lb, Nb = np.array(R["bias"]["lama"]["per_ulangan"]), np.array(R["bias"]["nested"]["per_ulangan"])
    y = L.para(f"Bias lama: AFIB {fnum(Lb[..., 1].min(), 2)}…{fnum(Lb[..., 1].max(), 2)}, AFL {fnum(Lb[..., 2].min(), 2)}…"
               f"{fnum(Lb[..., 2].max(), 2)}. Bias nested: AFIB {fnum(Nb[..., 1].min(), 2)}…{fnum(Nb[..., 1].max(), 2)}, AFL "
               f"{fnum(Nb[..., 2].min(), 2)}…{fnum(Nb[..., 2].max(), 2)}; {R['bias']['nested']['di_batas']} bias AFL nested menempel di batas "
               "bawah grid (ulangan 1 fold 3, ulangan 4 fold 1). Bias di batas grid adalah tanda bahaya di AGENTS.md; di sini efeknya kecil "
               "karena hanya 2 dari 25 fold dan hasil agregat tidak berubah.", y, "small")
    # 3. metode + kesimpulan
    y = L.page("Metode, kesimpulan, batasan, reproduksi", "RANCANGAN.md dikunci; sha256 di logs/v18_praregistrasi.log")
    for tx in (
        "<b>Model pasangan.</b> Untuk setiap ulangan r (5) dan pasangan fold {j, k} (10), MicroTransformer resep v3 (30 epoch, batch 256, "
        "lr 0,001, weight decay 0,0001) dilatih pada tiga fold sisanya, lalu memprediksi fold j dan k. Seed 2026 + 100·r + 10·j + k. Data, fold, "
        "training, dan pemilihan bias diimpor dari v3 (sihedaf_cv), tidak disalin. Total 50 model, ±25 s per model di GPU.",
        "<b>Bias nested.</b> Bias fold uji k = fit_class_bias (grid −7…+3) pada gabungan prediksi fold j ≠ k dari model pasangan {j, k}; "
        "tidak satu pun model itu pernah melihat pasien fold k (di-assert). Bias itu diterapkan ke OOF standar v3 fold k. Prediksi model "
        "standar tidak berubah; yang berubah hanya cara memilih bias.",
        "<b>Evaluasi.</b> Protokol v3: pooled OOF rata-rata lima ulangan, CI 95% bootstrap pasien 2.000× (stratified, resample sama dengan "
        "v3), perbandingan berpasangan. Versi \"lama\" di-assert sama dengan referensi v3 MicroTransformer +bias. Laporan ini menghitung "
        "ulang prediksi lama dan nested, alarm Normal ≥ 120 bpm, alarm 08378, dan semua bias per fold dari cache (assert).",
        "<b>Kesimpulan.</b> Kebocoran pemilihan bias cross-fit v3 tidak memengaruhi kesimpulan paper 2 maupun angka AFDB paket v3.1. Ini "
        "sejalan dengan bootstrap bersarang v3.2 (P = 0,993): ketidakpastian pemilihan bias kecil dibanding ketidakpastian antar pasien.",
        "<b>Langkah berikutnya.</b> Tidak ada eksperimen lanjutan. Angka nested dipakai sebagai analisis sensitivitas bila reviewer HISS "
        "menanyakan kebocoran bias (R5 di publikasi/paper2/revisi/).",
        "<b>Batasan.</b> (1) Model pasangan dilatih dengan 3/5 data, model standar 4/5, jadi bias nested berasal dari model yang sedikit lebih "
        "lemah; nested CV penuh (melatih ulang model standar di setiap lipatan luar) tidak dijalankan. (2) Bootstrap bersarang (bias dipilih "
        "ulang di setiap sampel bootstrap) tidak diulang untuk versi nested. (3) Uji stres takikardia (protokol butir 9) tidak dijalankan "
        "ulang: bobot model tidak berubah, dan alarm sinus takikardia AFDB sudah dilaporkan di atas. Ini bukan kandidat produksi.",
        "<b>Reproduksi.</b> Dari root repo: python tools/run_notebook.py v18_bias_nested/bias_nested.ipynb (model pasangan yang ada di "
        "cache/v18/pasangan/ dilewati; tanpa cache ±22 menit GPU). Lalu python v18_bias_nested/laporan/build_report.py --extract, lalu "
        "python v18_bias_nested/laporan/build_report.py. Training asli 29 November 2026, Linux lokal, NVIDIA RTX 5060.",
    ):
        y = L.para(tx, y)
    y = L.para(f"Lingkungan notebook: commit {nb['commit']}, Python {nb['python']}, numpy {nb['numpy']}, torch {nb['torch']}, {nb['gpu']}; "
               f"notebook ±{fnum(nb['durasi_menit'], 1)} menit (model pasangan dari cache).", y, "small")
    L.selesai()
    print("PDF:", OUT, L.page_no, "halaman")


if __name__ == "__main__":
    if "--extract" in sys.argv:
        extract()
    else:
        build()
