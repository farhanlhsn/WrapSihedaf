"""Laporan PDF v16.10: paket deteksi AF 2 kelas (S1 = D-1 + episode AF ≥ 30 s) untuk backend.

Dua tahap (pola v3_evaluasi_robust/laporan/build_report.py):
  1. --extract: baca cache/v16.10/ringkasan.json (sel akhir paket_af.ipynb) dan metadata paket; hitung ulang d1 paket pada window
     paritas AFDB dan cocokkan dengan ringkasan (assert); cocokkan metadata, demo, dan ringkasan evaluasi dengan sumbernya (assert);
     kumpulkan pembanding v3.1 dan v1 dari cache v16.1/v16.2/v16.4; gambar grafik.
  2. tanpa argumen: rakit laporan/laporan_v16_10_paket_deteksi_af.pdf.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
V = HERE.parent
REPO = V.parent
TMP = HERE / "_build"
OUT = HERE / "laporan_v16_10_paket_deteksi_af.pdf"
sys.path[:0] = [str(REPO / "tools"), str(V)]
from laporan_sihedaf import BIRU, ORANYE, HIJAU, INK, GRAY, Laporan, fnum, pct, sumbu_koma, thou  # noqa: E402

TANGGAL = "21 Desember 2026"
REK = ("08378", "04936")
# (label laporan, kunci bagian evaluasi metadata, kunci dataset) — urutan tabel dan grafik
DATA = [("AFDB", "episode_30s_v16.5", "AFDB"), ("LTAFDB", "episode_30s_v16.5", "LTAFDB"), ("MIT-BIH", "episode_30s_v16.5", "MIT-BIH"),
        ("CPSC 2021", "episode_30s_v16.5", "CPSC 2021"), ("SHDB-AF", "episode_data_baru_v16.6", "SHDB-AF"),
        ("Icentia AF", "konfirmasi_wearable_v16.7", "pasien_AF"), ("NSRDB", "episode_30s_v16.5", "NSRDB"),
        ("Latihan fisik", "episode_30s_v16.5", "Latihan fisik"), ("Icentia tanpa AF", "konfirmasi_wearable_v16.7", "pasien_tanpa_AF")]


def _r(v):
    return json.loads((REPO / f"cache/v{v}/ringkasan.json").read_text(encoding="utf-8"))


def extract():
    import numpy as np
    import paket as K
    R = json.loads((K.CACHE / "ringkasan.json").read_text(encoding="utf-8"))
    meta = json.loads((K.EKSPOR / f"{K.NAMA}.json").read_text(encoding="utf-8"))
    # 1. metadata paket memuat hasil notebook yang sama, dan ringkasan evaluasinya sama dengan sumbernya
    assert meta["paritas"] == R["paritas"] and meta["uji_cepat"] == R["uji_cepat"] and meta["latensi_ms_per_window"] == R["latensi"]
    assert meta["evaluasi"] == K.evaluasi_dari_cache(), "evaluasi di metadata tidak sama dengan cache/v16.x/ringkasan.json"
    # 2. hitung ulang d1 paket pada window paritas; keputusan vs cache v13 harus sama dengan ringkasan notebook
    P = K.PA.AFPredictor(str(K.EKSPOR), device="cpu")
    assert P.uji_cepat()["lolos"]
    titik = {}
    for rec in REK:
        w, d1c, y, _ = K.jendela_afdb(rec)
        d1 = P.predict_windows(w)[0]
        pc, ref = K.paritas_cache(d1, d1c), R["paritas"]["cache_v13"][rec]
        assert pc["n"] == ref["n"] and pc["n_beda"] == ref["n_beda"], (rec, pc, ref)
        assert abs(pc["selisih_maks"] - ref["selisih_maks"]) < 1e-3 and abs(pc["selisih_median"] - ref["selisih_median"]) < 1e-3, rec
        titik[rec] = {"paket": d1.tolist(), "cache": d1c.tolist(), "label": y.tolist()}
    # 3. demo: angka ringkasan = berkas demo per rekaman; label ritme dari .atr untuk grafik
    demo = {}
    for rec in REK:
        d = json.loads(next(K.CACHE.glob(f"demo_{rec}_*.json")).read_text(encoding="utf-8"))
        for k in ("se_durasi", "alarm_sec", "label_af_sec", "alarm_di_luar_af_sec", "n_episode_label_30_terdeteksi"):
            assert abs(d[k] - R["demo"][rec][k]) < 1e-9, (rec, k)
        iv, _, _ = K.interval_af_afdb(rec)
        al = [(e["start_sec"], e["end_sec"]) for e in d["episode"]]
        demo[rec] = {"label": [[a, b, n] for a, b, n in iv], "alarm": al,
                     "per_label": [[n, a, b, K._irisan([(a, b)], al) / (b - a)] for a, b, n in iv],
                     "window": [[w[0], w[1]] for w in d["window"] if w[1] is not None],
                     "durasi": d["ringkasan"]["duration_sec"]}
    # 4. pembanding per window (2 kelas) dengan v3.1 dan v1, dari cache versi yang menghitungnya
    r1, r2, r4 = _r("16.1"), _r("16.2"), _r("16.4")
    kur = next(k for k in r1["kurva"] if k["t"] == -1)
    assert abs(kur["se_afdb"] - r2["h4"]["afdb"]["D-1"]["Se"][0]) < 1e-9          # D-1 AFDB sama di v16.1 dan v16.2
    cp = r2["label_resmi"]
    banding = {
        "afdb": {"D-1": r2["h4"]["afdb"]["D-1"], "v3.1": r2["h4"]["afdb"]["v3.1"], "v1": r1["afdb"]["v1 (argmax)"]},
        "cpsc": {"D-1": cp["titik"]["D-1"], "v3.1": cp["titik"]["v3.1 paket"], "v1": cp["titik"]["v1 paket"],
                 "p_macro_f1_vs_v31": cp["banding"]["D-1"]["Macro-F1"][3], "n": cp["n_uji"]},
        "nsrdb": {"D-1": r4["nsrdb"]["alarm"]["D-1"], "v3.1": r4["nsrdb"]["alarm"]["v3.1 paket"], "v1": r4["nsrdb"]["alarm"]["v1 paket"]},
        "latihan_120": {"D-1": r2["h4"]["latihan"]["D-1"], "v3.1": r2["h4"]["latihan"]["v3.1 paket"]},
        "normal_afdb_pita": {"v1": r1["alarm_normal"]["v1 (argmax)"], "v3.1": r1["alarm_normal"]["v3.1"]},
    }
    r7 = _r("16.7")
    pita = {s: r7["pita"][k]["≥ 120"] for s, k in (("S1", "S1 = D-1 + 30 s"), ("R", "R = v3.1 + 30 s"))}
    TMP.mkdir(exist_ok=True)
    out = {"R": R, "meta": meta, "banding": banding, "pita_icentia_120": pita, "demo": demo}
    (TMP / "v16_10.json").write_text(json.dumps(K._bersih(out), indent=1, ensure_ascii=False), encoding="utf-8")
    grafik(out, titik)
    print("extract selesai; assert: metadata = ringkasan notebook, evaluasi = cache v16.x, d1 paket dihitung ulang = ringkasan "
          "(n_beda, selisih), demo = berkas demo")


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


def _ep(meta, bag, ds):
    return meta["evaluasi"][bag][ds]


def grafik(D, titik):
    import numpy as np
    plt = _gaya()
    meta, amb = D["meta"], D["meta"]["keputusan"]["ambang_d1"]
    # 1. paritas: d1 paket (CPU float32) vs cache v13 (GPU bfloat16)
    fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.1), dpi=200, sharex=True, sharey=True)
    for ax, rec in zip(axes, REK):
        a, b = np.array(titik[rec]["cache"]), np.array(titik[rec]["paket"])
        beda = (a > amb) != (b > amb)
        ax.plot([-9, 9], [-9, 9], color="#B8C4D0", lw=.8, zorder=1)
        ax.axvline(amb, color=INK, lw=.8, ls="--", zorder=1); ax.axhline(amb, color=INK, lw=.8, ls="--", zorder=1)
        ax.scatter(a[~beda], b[~beda], s=7, color=BIRU, marker="o", alpha=.55, linewidths=0, label="keputusan sama", zorder=2)
        ax.scatter(a[beda], b[beda], s=46, color=ORANYE, marker="s", edgecolors=INK, linewidths=.6,
                   label=f"keputusan beda ({int(beda.sum())})", zorder=3)
        ax.set_title(f"AFDB {rec}: {thou(len(a))} window", fontsize=9, loc="left")
        ax.set_xlabel("d1 cache v13 (GPU bfloat16)", fontsize=8.5)
        ax.set_xlim(-9, 9); ax.set_ylim(-9, 9)
        ax.legend(frameon=False, fontsize=7.5, loc="upper left"); ax.spines[["top", "right"]].set_visible(False)
        ax.grid(color="#E6ECF1"); sumbu_koma(ax); sumbu_koma(ax, "x")
    axes[0].set_ylabel("d1 paket (CPU float32)", fontsize=8.5)
    fig.tight_layout(); fig.savefig(TMP / "paritas.png"); plt.close(fig)
    # 2. S1 vs R: alarm palsu per jam dan Se episode per dataset
    fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.2), dpi=200)
    lab = [d[0] for d in DATA]
    yy = np.arange(len(DATA))[::-1]
    for ax, kunci, judul in ((axes[0], "palsu_per_jam", "alarm palsu per jam"), (axes[1], "se_episode_30", "Se episode AF ≥ 30 s")):
        for s, col, mk, dy in (("S1", ORANYE, "s", .16), ("R", BIRU, "o", -.16)):
            v = [_ep(meta, b, ds)[s][kunci] for _, b, ds in DATA]
            ada = [x is not None for x in v]
            ax.barh(yy[ada] + dy, np.array(v, float)[ada], .3, color=col, hatch="//" if s == "S1" else None, edgecolor="white",
                    label="S1 (D-1 + 30 s)" if s == "S1" else "R (v3.1 + 30 s)")
            ax.scatter(np.array(v, float)[ada], yy[ada] + dy, s=14, color=INK, marker=mk, zorder=3)
        ax.set_yticks(yy, lab if ax is axes[0] else [""] * len(lab), fontsize=8)
        ax.set_xlabel(judul, fontsize=8.5); ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="x", color="#E6ECF1")
        sumbu_koma(ax, "x")
    axes[0].axvline(1, color=INK, lw=.8, ls="--"); axes[1].axvline(.9, color=INK, lw=.8, ls="--"); axes[1].set_xlim(.8, 1.0)
    axes[0].legend(frameon=False, fontsize=7.5, ncol=2, loc="lower left", bbox_to_anchor=(0, 1.0))
    fig.tight_layout(); fig.savefig(TMP / "banding.png"); plt.close(fig)
    # 3. demo: label ritme, alarm paket, dan d1 sepanjang rekaman
    warna = {"(AFIB": ORANYE, "(AFL": BIRU}
    fig, axes = plt.subplots(2, 1, figsize=(7.6, 4.3), dpi=200)
    for ax, rec in zip(axes, REK):
        d = D["demo"][rec]
        w = np.array(d["window"])
        ax.scatter(w[:, 0] / 3600, w[:, 1], s=1.2, color="#8a97a6", linewidths=0, zorder=1)
        ax.axhline(amb, color=INK, lw=.7, ls="--", zorder=2)
        for a, b, n in d["label"]:
            ax.add_patch(plt.Rectangle((a / 3600, 11.6), (b - a) / 3600, 1.5, color=warna[n], hatch="//" if n == "(AFL" else None,
                                       ec="white", lw=0, zorder=3))
        for a, b in d["alarm"]:
            ax.add_patch(plt.Rectangle((a / 3600, 9.5), (b - a) / 3600, 1.5, color=INK, lw=0, zorder=3))
        ax.text(-.02, 12.35, "label", fontsize=7, ha="right", va="center", color=GRAY, transform=ax.get_yaxis_transform())
        ax.text(-.02, 10.25, "alarm", fontsize=7, ha="right", va="center", color=GRAY, transform=ax.get_yaxis_transform())
        ax.set_xlim(0, d["durasi"] / 3600); ax.set_ylim(-9.5, 13.6); ax.set_yticks([-8, -4, 0, 4, 8])
        ax.set_ylabel("d1", fontsize=8.5); ax.set_title(f"AFDB {rec}", fontsize=9, loc="left")
        ax.spines[["top", "right"]].set_visible(False); sumbu_koma(ax); sumbu_koma(ax, "x")
    axes[1].set_xlabel("waktu rekaman (jam)", fontsize=8.5)
    from matplotlib.patches import Patch
    axes[0].legend(handles=[Patch(color=ORANYE, label="label AFIB"), Patch(facecolor=BIRU, hatch="//", edgecolor="white", label="label AFL"),
                            Patch(color=INK, label="alarm paket (episode ≥ 30 s)")],
                   frameon=False, fontsize=7.5, ncol=3, loc="lower right", bbox_to_anchor=(1, 1.02))
    fig.tight_layout(); fig.savefig(TMP / "demo.png"); plt.close(fig)


def build():
    D = json.loads((TMP / "v16_10.json").read_text(encoding="utf-8"))
    R, meta, B = D["R"], D["meta"], D["banding"]
    pk, pc, al, lat = R["paritas"]["kode"], R["paritas"]["cache_v13"], R["alur"], R["latensi"]
    ev = meta["evaluasi"]
    k7 = ev["konfirmasi_wearable_v16.7"]
    n_kode, n_cache = sum(v["n"] for v in pk.values()), sum(v["n"] for v in pc.values())
    n_beda = sum(v["n_beda"] for v in pc.values())
    jarak = sorted(x for v in pc.values() for x in v["jarak_ambang_yang_beda"])
    tanda = lambda v, nd=3: "–" if v is None else fnum(v, nd)  # noqa: E731
    L = Laporan(OUT, "v16.10: paket deteksi AF 2 kelas untuk backend", "SIHEDAF  /  V16.10  /  PAKET DETEKSI AF",
                "v16.10_paket_deteksi_af/paket_af.ipynb, cache/v16.10/", TANGGAL)

    # 1. ringkasan
    y = L.page("Ringkasan: S1 dikemas untuk backend dan terbukti sama dengan kode riset", "Versi minor: tanpa training, ambang, atau "
               "evaluasi baru")
    y = L.kartu([(fnum(max(v["logit_selisih_maks"] for v in pk.values()), 1), "selisih logit vs kode riset", f"{thou(n_kode)} window AFDB, CPU"),
                 (pct(1 - n_beda / n_cache, 2), "keputusan sama vs cache GPU", f"{n_beda} dari {thou(n_cache)} window berbeda"),
                 (f"{fnum(lat['batch_1'], 0)} ms", "per window di CPU", f"batch 64: {fnum(lat['batch_64'], 0)} ms; {lat['thread']} thread"),
                 (f"{fnum(k7['pasien_tanpa_AF']['S1']['palsu_per_jam'], 2)}/jam", "alarm palsu S1 (Icentia)",
                  f"v3.1 + 30 s: {fnum(k7['pasien_tanpa_AF']['R']['palsu_per_jam'], 2)} (dari v16.7)")], y)
    y = L.para("<b>Pertanyaan.</b> S1 (D-1 + aturan episode AF ≥ 30 s) adalah sistem terbaik untuk deteksi AF 2 kelas sejak v16.6, tetapi "
               "hanya ada sebagai kode riset yang bergantung pada cache dan modul evaluasi. Bisakah S1 dikemas menjadi berkas yang bisa "
               "dipasang di server, dan apakah paket itu memberi angka yang sama dengan kode yang dievaluasi?", y)
    y = L.para(JAWABAN(D), y)
    rows = [["Praproses paket = v13 ecgfounder.praproses", "sama bit demi bit" if all(v["praproses_identik"] for v in pk.values()) else "BEDA",
             f"{thou(n_kode)} window (08378 dan 04936)"],
            ["Logit dan d1 paket = v16.1 DetektorAF + v16 tahap1 (CPU)", f"selisih {fnum(max(v['d1_selisih_maks'] for v in pk.values()), 1)}",
             "model, konfigurasi, dan indeks label sama"],
            ["Aturan episode paket = v16.5 episode.aturan", f"{R['paritas']['aturan_episode']['tidak_sama']} berbeda",
             f"{R['paritas']['aturan_episode']['n_urutan']} urutan acak, sebagian dengan window hilang"],
            ["d1 paket (CPU float32) vs cache v13 (GPU bfloat16), ambang −1", f"{pct(1 - n_beda / n_cache, 2)} sama",
             f"selisih d1 maks {fnum(max(v['selisih_maks'] for v in pc.values()), 2)}, median "
             f"{fnum(max(v['selisih_median'] for v in pc.values()), 3)}"],
            ["Alur penuh predict_ecg vs dataset v2 + cache v13", " / ".join(pct(al[r]["keputusan_sama"], 2) for r in REK),
             " / ".join(f"{r}: {thou(al[r]['window_sama'])} window" for r in REK)],
            ["Uji cepat setelah deploy (EKG buatan, angka di metadata)", "lolos" if meta["uji_cepat"] else "–",
             f"toleransi CPU {fnum(meta['uji_cepat']['toleransi_cpu'], 2)}"]]
    y = L.table(["Uji", "Hasil", "Keterangan"], rows, y, widths=[L.CW * .46, L.CW * .2, L.CW * .34])
    y = L.para(TEMUAN(D, jarak), y)
    y = L.para("<b>Status.</b> Paket <b>kandidat untuk uji perangkat</b>, bukan pengganti v3.1. Paket produksi aktif tetap "
               "v3.1_kalibrasi_produksi/model_export/; tidak ada paket lain yang diubah.", y)

    # 2. perbandingan dengan versi sebelumnya dan v1
    y = L.page("Perbandingan dengan v3.1 pada tingkat episode", "Angka disalin dari cache versi yang mengevaluasinya; tidak ada yang dihitung ulang di sini")
    y = L.chart(TMP / "banding.png", y, 205)
    rows = []
    for lab, bag, ds in DATA:
        h = _ep(meta, bag, ds)
        rows.append([lab, thou(h["S1"]["jam"]), fnum(h["S1"]["palsu_per_jam"], 2), fnum(h["R"]["palsu_per_jam"], 2),
                     tanda(h["S1"]["se_episode_30"]), tanda(h["R"]["se_episode_30"]), bag.rsplit("_", 1)[1]])
    y = L.table(["Data", "Jam", "Palsu/jam S1", "Palsu/jam R", "Se episode S1", "Se episode R", "Versi"], rows, y,
                widths=[L.CW * .22, L.CW * .1, L.CW * .15, L.CW * .15, L.CW * .15, L.CW * .14, L.CW * .09])
    y = L.para("S1 = D-1 + episode ≥ 30 s (paket ini). R = paket v3.1 dengan aturan episode yang sama. Se episode = bagian episode AF "
               "berdurasi ≥ 30 s yang tertangkap. Garis putus-putus = target produk (≤ 1,0 alarm palsu per jam; Se ≥ 0,90).", y, "small")
    y = L.para(EPISODE_TEKS(D), y)

    # 3. per window + uji stres takikardia
    y = L.page("Perbandingan per window dengan v3.1 dan v1; sinus takikardia", "2 kelas (Normal vs AF); CI 95% bootstrap pasien/subjek")
    f3 = lambda a: f"{fnum(a[0])} [{fnum(a[1], 2)}–{fnum(a[2], 2)}]"  # noqa: E731
    rows = []
    for nama, k in (("AFDB (fold resmi, 23 pasien)", "afdb"), (f"CPSC 2021 ({thou(B['cpsc']['n']['subjek'])} subjek)", "cpsc")):
        for s in ("D-1", "v3.1", "v1"):
            rows.append([nama if s == "D-1" else "", s, f3(B[k][s]["Macro-F1"]), fnum(B[k][s]["Se"][0]), fnum(B[k][s]["Sp"][0])])
    y = L.table(["Data", "Sistem", "Macro-F1 [CI 95%]", "Sensitivitas", "Spesifisitas"], rows, y,
                widths=[L.CW * .32, L.CW * .12, L.CW * .26, L.CW * .15, L.CW * .15], sorot=(1, 4))
    y = L.section("Alarm pada ritme bukan AF (pengganti uji stres takikardia, butir 9)", y)
    P7, e5 = D["pita_icentia_120"], ev["episode_30s_v16.5"]
    y = L.table(["Kondisi", "Satuan", "D-1 / S1", "v3.1", "v1", "Versi"], [
        ["Latihan fisik asli, ≥ 120 bpm", "% window dialarmkan", pct(B["latihan_120"]["D-1"]["alarm"], 1),
         pct(B["latihan_120"]["v3.1"]["alarm"], 1), "–", "v16.2"],
        ["Latihan fisik asli, semua detak, aturan 30 s", "alarm palsu per jam", fnum(e5["Latihan fisik"]["S1"]["palsu_per_jam"], 2),
         fnum(e5["Latihan fisik"]["R"]["palsu_per_jam"], 2), "–", "v16.5"],
        ["Icentia11k non-AF, ≥ 120 bpm, aturan 30 s", "% window dialarmkan", pct(P7["S1"]["alarm"], 1), pct(P7["R"]["alarm"], 1), "–", "v16.7"],
        ["Orang sehat 24 jam (NSRDB)", "% window dialarmkan", pct(B["nsrdb"]["D-1"]["alarm"], 1), pct(B["nsrdb"]["v3.1"]["alarm"], 1),
         pct(B["nsrdb"]["v1"]["alarm"], 1), "v16.4"],
        ["Normal AFDB, ≥ 120 bpm (hanya 100 window)", "% window dialarmkan", "–", pct(B["normal_afdb_pita"]["v3.1"]["≥ 120"]["alarm"], 1),
         pct(B["normal_afdb_pita"]["v1"]["≥ 120"]["alarm"], 1), "v16.1"],
    ], y, widths=[L.CW * .36, L.CW * .2, L.CW * .12, L.CW * .11, L.CW * .11, L.CW * .1])
    y = L.para(BANDING_TEKS(D), y)

    # 4. metode
    y = L.page("Metode: apa yang dikemas dan bagaimana dibuktikan", "Istilah dijelaskan di bawah; rincian di README dan BACKEND.md folder versi")
    for tx in METODE(D):
        y = L.para(tx, y)

    # 5. hasil paritas
    y = L.page("Hasil: paritas paket terhadap kode riset dan cache", "CPU float32 (paket di server) vs GPU bfloat16 (cache yang dipakai evaluasi)")
    y = L.chart(TMP / "paritas.png", y, 235)
    rows = [[r, thou(pc[r]["n"]), fnum(pk[r]["logit_selisih_maks"], 1), f"{pc[r]['n_beda']} ({pct(1 - pc[r]['keputusan_sama'], 2)})",
             fnum(pc[r]["selisih_maks"], 2), fnum(pc[r]["selisih_median"], 3),
             "; ".join(fnum(x, 3) for x in pc[r]["jarak_ambang_yang_beda"])] for r in REK]
    y = L.table(["Rekaman", "Window", "Selisih logit vs kode riset", "Keputusan beda vs cache", "Selisih d1 maks", "Median",
                 "Jarak d1 cache ke ambang (yang beda)"], rows, y,
                widths=[L.CW * .1, L.CW * .1, L.CW * .15, L.CW * .17, L.CW * .13, L.CW * .1, L.CW * .25])
    y = L.para(PARITAS_TEKS(D, jarak), y)
    y = L.section("Biaya pemasangan (CPU, tanpa GPU)", y)
    y = L.table(["Butir", "Nilai"], [
        ["Praproses + inferensi per window", f"{fnum(lat['batch_1'], 1)} ms (batch 1), {fnum(lat['batch_64'], 1)} ms (batch 64), {lat['thread']} thread"],
        ["Rekaman AFDB utuh ±10 jam, alur penuh", " / ".join(f"{r}: {fnum(R['demo'][r]['detik_proses'], 0)} s "
                                                             f"({thou(R['demo'][r]['ringkasan']['n_windows_valid'])} window)" for r in REK)],
        ["Model", f"{meta['model']['nama']}; bobot {meta['model']['weights_file']} (pihak ketiga, {meta['model']['lisensi']}), tidak di-commit"],
    ], y, widths=[L.CW * .34, L.CW * .66])

    # 6. per pasien (demo)
    y = L.page("Per pasien: demo alur penuh pada dua rekaman AFDB", "Demo, bukan evaluasi; angka resmi ada di halaman 2 dan 3")
    y = L.chart(TMP / "demo.png", y, 300)
    rows = []
    for r in REK:
        d = R["demo"][r]
        afl = [x for x in D["demo"][r]["per_label"] if x[0] == "(AFL"]
        afib = [x for x in D["demo"][r]["per_label"] if x[0] == "(AFIB"]
        bobot = lambda xs: sum((b - a) * f for _, a, b, f in xs) / max(sum(b - a for _, a, b, _ in xs), 1e-9)  # noqa: E731
        rows.append([r, fnum(d["label_af_sec"] / 60, 1), fnum(d["se_durasi"]), f"{d['n_episode_label_30_terdeteksi']} dari {d['n_episode_label_30']}",
                     pct(bobot(afib), 1), pct(bobot(afl), 1), fnum(d["alarm_di_luar_af_sec"] / 60, 1)])
    y = L.table(["Rekaman", "Label AF (menit)", "Se durasi", "Episode ≥ 30 s terdeteksi", "Waktu AFIB teralarm", "Waktu AFL teralarm",
                 "Alarm di luar label (menit)"], rows, y,
                widths=[L.CW * .11, L.CW * .13, L.CW * .11, L.CW * .17, L.CW * .16, L.CW * .15, L.CW * .17])
    y = L.para(DEMO_TEKS(D), y)

    # 7. kesimpulan
    y = L.page("Kesimpulan, langkah berikutnya, batasan, reproduksi", "")
    for tx in KESIMPULAN(D):
        y = L.para(tx, y)
    vs = meta["versions"]
    y = L.para(f"Lingkungan: container cloud Linux tanpa GPU ({lat['thread']} thread), commit {meta['git_commit'][:7]} (+ perubahan belum "
               f"di-commit saat notebook dijalankan), Python {vs['python']}, numpy {vs['numpy']}, scipy {vs['scipy']}, torch {vs['torch']}. "
               f"Notebook {fnum(R['durasi_menit'], 1)} menit.", y, "small")
    L.selesai()
    print("PDF:", OUT, L.page_no, "halaman")


# ── teks naratif (ditulis setelah hasil dilihat; angka dari ringkasan dan metadata) ──
def JAWABAN(D):
    R = D["R"]
    pc = R["paritas"]["cache_v13"]
    n, b = sum(v["n"] for v in pc.values()), sum(v["n_beda"] for v in pc.values())
    return ("<b>Jawaban singkat.</b> Ya. predictor_af.AFPredictor adalah satu berkas mandiri (numpy, scipy, torch, dan hrv_core.py v2) "
            "yang menerima EKG mentah dan mengembalikan skor per window, daftar episode, dan keputusan ada/tidaknya AF. Pada perangkat yang "
            "sama (CPU) paket ini <b>identik</b> dengan kode riset: praproses sama bit demi bit dan selisih logit nol. Terhadap cache GPU "
            f"yang dipakai semua evaluasi v16.x, {thou(n - b)} dari {thou(n)} keputusan window sama; {b} yang berbeda berada di dekat "
            "ambang. Angka evaluasi v16.2–v16.7 karena itu berlaku untuk paket ini, dengan catatan kecil soal CPU vs GPU.")


def TEMUAN(D, jarak):
    R = D["R"]
    d8 = R["demo"]["08378"]
    return ("<b>Temuan.</b> (1) Paket bisa dipasang tanpa modul riset dan tanpa GPU. (2) Bobot (370 MB) dan net1d.py ECGFounder tidak "
            "di-commit; siapkan_paket.py mengunduhnya dan mencocokkan SHA-256 dari metadata, dan paket menolak dimuat bila checksum salah. "
            f"(3) Dari {len(jarak)} keputusan yang berbeda antara CPU dan cache GPU, {sum(x <= .05 for x in jarak)} berjarak ≤ 0,05 dari ambang "
            f"dan satu {fnum(jarak[-1], 2)}. (4) Demo 08378 memperlihatkan batasan yang sudah diketahui: segmen AFL 2:1 tidak teralarm sama "
            f"sekali, sehingga hanya {d8['n_episode_label_30_terdeteksi']} dari {d8['n_episode_label_30']} episode berlabel ≥ 30 s yang "
            "tertangkap.")


def EPISODE_TEKS(D):
    ev = D["meta"]["evaluasi"]
    a = ev["episode_30s_v16.5"]["AFDB"]
    n = ev["episode_30s_v16.5"]["NSRDB"]
    return ("<b>Bacaan.</b> Dengan aturan episode yang sama, S1 memberi alarm palsu lebih sedikit daripada v3.1 di semua data pada tabel. "
            f"Se episode S1 lebih tinggi di lima dari enam data AF; di AFDB lebih rendah ({fnum(a['S1']['se_episode_30'])} vs "
            f"{fnum(a['R']['se_episode_30'])}), karena AFDB memuat flutter 2:1 yang terlewat oleh D-1. Target alarm palsu ≤ 1,0 per jam "
            f"tidak tercapai di orang sehat NSRDB ({fnum(n['S1']['palsu_per_jam'], 2)}; v16.5), tercapai di data lain pada tabel.")


def BANDING_TEKS(D):
    B, P = D["banding"], D["pita_icentia_120"]
    return ("<b>Bacaan.</b> Per window di CPSC 2021, D-1 lebih baik dari v3.1 "
            f"(P = {fnum(B['cpsc']['p_macro_f1_vs_v31'], 2)}) dan dari v1 dalam Macro-F1 dan spesifisitas, dengan sensitivitas yang sama. "
            f"Pada orang sehat (NSRDB) window yang dialarmkan: D-1 {pct(B['nsrdb']['D-1']['alarm'], 1)}, v3.1 "
            f"{pct(B['nsrdb']['v3.1']['alarm'], 1)}, v1 {pct(B['nsrdb']['v1']['alarm'], 1)}. "
            "<b>Uji stres takikardia (butir 9).</b> Uji RR sintetis v3.2 tidak bisa dipakai karena model ini membaca bentuk gelombang; "
            f"gantinya EKG sinus takikardia asli (tabel kedua): saat latihan fisik ≥ 120 bpm D-1 mengalarmkan "
            f"{pct(B['latihan_120']['D-1']['alarm'], 1)} window, v3.1 {pct(B['latihan_120']['v3.1']['alarm'], 1)}. "
            "<b>Yang belum ada:</b> v1 dengan aturan episode 30 s tidak pernah dihitung di v16.5–v16.7, jadi baris v1 hanya per window.")


def METODE(D):
    m = D["meta"]
    p, k, h = m["preprocessing"], m["keputusan"], m["preprocessing"]["hrv_core"]
    return [
        "<b>Yang dikemas.</b> S1 dari v16.5–v16.7 tanpa perubahan: (1) D-1, yaitu ECGFounder 1-lead yang dibekukan dan dipakai tanpa "
        f"dilatih ulang, dengan skor d1 = log((pAF + pAFL) / pN) dan ambang {fnum(k['ambang_d1'], 0)} yang dikunci di v16.2; (2) aturan "
        f"episode: alarm bila window AF berurutan membentang ≥ {fnum(k['episode_min_sec'], 0)} detik (v16.5). Tidak ada yang dilatih, "
        "disetel, atau dievaluasi ulang di versi ini.",
        f"<b>Alur paket.</b> EKG mentah → {h['fs_device']} Hz → window {fnum(h['window_sec'], 0)} s bergeser {fnum(k['langkah_sec'], 0)} s → cek "
        f"kualitas hrv_core (window gagal tidak dinilai dan memutus episode) → {p['fs_model']} Hz, notch {p['notch_hz']} Hz, bandpass "
        f"{fnum(p['bandpass_hz'][0], 2)}–{p['bandpass_hz'][1]} Hz, baseline median, z-score → Net1D → d1 → aturan episode → ringkasan. "
        "Rekaman di bawah 30 detik atau tanpa 30 detik sinyal terbaca berturut-turut diberi status tersendiri, bukan \"Normal\".",
        "<b>Mengapa berkas terpisah.</b> Kode riset (v13, v16.1) mengimpor modul evaluasi, LightGBM, dan cache, sehingga tidak bisa disalin "
        "ke server. predictor_af.py memuat <b>salinan</b> praproses, skor, dan aturan episode. AGENTS.md mewajibkan salinan dibuktikan "
        "identik sebelum dipakai; semua konstanta dibaca dari metadata paket, bukan ditulis ulang.",
        "<b>Paritas</b> berarti dua kode memberi angka yang sama pada masukan yang sama. Empat uji: (a) praproses, logit, dan d1 paket vs "
        "kode riset di CPU, harus sama persis (notebook gagal bila tidak); (b) aturan episode vs v16.5 pada urutan acak; (c) d1 paket vs "
        "cache v13, yaitu angka GPU bfloat16 yang dipakai semua evaluasi; (d) alur penuh predict_ecg pada rekaman utuh vs window dataset v2 "
        "+ cache v13 pada awal window yang sama.",
        "<b>Data paritas.</b> AFDB 08378 (AFL 2:1) dan 04936 (pasien dengan AFL terbanyak): semua window AFL ditambah 300 window lain "
        "berjarak tetap per rekaman, pola v16.1. Ini window yang paling sulit bagi D-1, jadi paling dekat ke ambang.",
        "<b>Angka evaluasi</b> di metadata paket dan di laporan ini <b>disalin</b> dari cache/v16.x/ringkasan.json (v16.2, v16.4–v16.7, "
        "v16.9). Protokolnya ada di README versi masing-masing. OOF dan fold AFDB tidak dipakai untuk memilih apa pun di sini.",
        "<b>Kendali mutu.</b> --extract menghitung ulang d1 paket pada window paritas dan mencocokkannya dengan ringkasan notebook, "
        "mencocokkan metadata dengan ringkasan, ringkasan evaluasi dengan cache sumbernya, dan angka demo dengan berkas demo (assert).",
    ]


def PARITAS_TEKS(D, jarak):
    return ("Titik di diagonal berarti CPU dan GPU memberi d1 yang sama. Garis putus-putus = ambang −1; keputusan hanya bisa berbeda bila "
            "titik jatuh di kuadran kiri-atas atau kanan-bawah. Selisih berasal dari presisi bfloat16 di GPU (v19 mencatat d1 juga bergeser "
            f"dengan ukuran batch). Dari {len(jarak)} window yang berbeda, d1 cache-nya berjarak {fnum(jarak[0], 3)}–{fnum(jarak[-1], 3)} dari "
            "ambang. Rekaman uji sengaja dipilih yang banyak window dekat ambang, jadi angka ini bukan perkiraan untuk rekaman biasa.")


def DEMO_TEKS(D):
    d8, d4 = D["demo"]["08378"]["per_label"], D["demo"]["04936"]["per_label"]
    afl8 = [x for x in d8 if x[0] == "(AFL"]
    afl4 = max((x for x in d4 if x[0] == "(AFL"), key=lambda x: x[2] - x[1])
    return ("Titik abu-abu = d1 tiap window; pita atas = label ritme dokter; pita hitam = episode yang dialarmkan paket. "
            f"<b>08378:</b> {len(afl8)} segmen AFL (terpanjang {fnum(max(b - a for _, a, b, _ in afl8) / 60, 1)} menit) semuanya teralarm "
            f"{pct(max(f for *_, f in afl8), 0)}: d1 flutter 2:1 berada jauh di bawah ambang, sama seperti temuan v13 dan v16. Segmen AFIB "
            "panjangnya tertangkap. "
            f"<b>04936:</b> AFIB tertangkap hampir seluruhnya; segmen AFL terakhir ({fnum((afl4[2] - afl4[1]) / 60, 1)} menit) hanya teralarm "
            f"{pct(afl4[3], 0)}. Alarm di luar label AF pada kedua rekaman kecil. Dua rekaman ini dipilih karena memuat AFL, jadi "
            "memperlihatkan kelemahan paket, bukan kinerja rata-rata.")


def KESIMPULAN(D):
    R, m = D["R"], D["meta"]
    lat, k7 = R["latensi"], m["evaluasi"]["konfirmasi_wearable_v16.7"]
    b = m["evaluasi"]["sinus_bradikardia_ltafdb_v16.9"]["laju"]
    return [
        "<b>Kesimpulan.</b> S1 kini tersedia sebagai paket yang bisa dipasang di backend, dan paket itu terbukti sama dengan kode yang "
        "dievaluasi. Hasil v16.2–v16.7 berlaku untuknya: di wearable kontinu (Icentia11k) Se episode "
        f"{fnum(k7['pasien_AF']['S1']['se_episode_30'])} dengan {fnum(k7['pasien_tanpa_AF']['S1']['palsu_per_jam'], 2)} alarm palsu per jam "
        f"(v3.1 + 30 s: {fnum(k7['pasien_AF']['R']['se_episode_30'])}; {fnum(k7['pasien_tanpa_AF']['R']['palsu_per_jam'], 2)}).",
        "<b>Yang tidak berubah.</b> Paket produksi aktif tetap v3.1. S1 hanya menjawab ada/tidaknya episode AF; klasifikasi 3 kelas (AFIB vs "
        "AFL) tetap dari v3.1. Menjadikan paket ini aktif butuh persetujuan pemilik repo dan data perangkat.",
        f"<b>Biaya.</b> ±{fnum(lat['batch_1'], 0)} ms per window di CPU ({lat['thread']} thread), dibanding ±0,3 ms untuk v3.1; bobot 370 MB; "
        "butuh sinyal EKG (tidak bisa dari interval RR saja) dan rekaman minimal 30 detik.",
        "<b>Langkah berikutnya.</b> (1) Uji paket pada rekaman perangkat SIHEDAF berlabel, termasuk tidur/detak rendah dan aktivitas. "
        "(2) Simpan sinyal mentah dan keluaran paket dari uji itu; titik kerja baru hanya boleh dipilih dari data perangkat. (3) Uji jalur "
        "GPU paket (di sini hanya CPU). (4) Gerbang derau berbasis fitur frekuensi tinggi (v16.8 gagal dengan SQI templat).",
        "<b>Batasan.</b> (a) AFL 2:1 cepat teratur sebagian besar terlewat (demo 08378). (b) Sinus bradikardia: "
        f"{fnum(b['nilai'], 2)} alarm palsu per jam di LTAFDB vs {fnum(b['nilai_b'], 2)} untuk v3.1 + 30 s (v16.9). (c) Derau SNR ≤ 6 dB: "
        "5–8 alarm palsu per jam (v16.7). (d) Sensitivitas per window lebih rendah di EKG pendek sesaat (v16.3, v16.4). (e) Paritas terhadap "
        "cache GPU hanya diukur pada dua rekaman AFDB, dan jalur GPU paket belum dijalankan. (f) v1 dengan aturan episode belum pernah "
        "dihitung. (g) Semua evaluasi dari data publik; belum ada data perangkat.",
        "<b>Yang tidak bisa disimpulkan.</b> Apakah S1 lebih baik dari v3.1 pada perangkat SIHEDAF, dan berapa banyak keputusan episode "
        "(bukan window) yang berubah antara CPU dan GPU; selisih per window kecil, tetapi efeknya pada episode tidak diukur.",
        "<b>Reproduksi.</b> Dari root repo: unduh bobot dan kode ECGFounder ke data/ecgfounder/ (perintah di README versi), siapkan "
        "data/afdb/{08378,04936}, cache/dataset_v2_detector.npz (Release v11-data), cache/v13/afdb_50hz/ dua rekaman itu dan "
        "cache/v16.{1,2,4,5,6,7,9}/ringkasan.json (Release cache-v12-v17). Lalu python tools/run_notebook.py "
        "v16.10_paket_deteksi_af/paket_af.ipynb, python v16.10_paket_deteksi_af/laporan/build_report.py --extract, dan python "
        "v16.10_paket_deteksi_af/laporan/build_report.py.",
    ]


if __name__ == "__main__":
    if "--extract" in sys.argv:
        extract()
    else:
        build()
