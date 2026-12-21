"""
build_contoh_ciptaan.py — merakit "contoh ciptaan" untuk pencatatan hak cipta program komputer SIHEDAF-EF (paket v16.10:
deteksi episode AF dari bentuk gelombang EKG; DJKI: satu PDF ≤ 20 MB berisi cover, program, dan manual penggunaan; diajukan
lewat MyBTP, Bandung Techno Park).

Dua tahap, sama dengan hki/sihedaf_v3_1:
  python hki/sihedaf_v16_10/contoh_keluaran.py          # menjalankan paket v16.10 → _build/contoh.json + contoh_ekg.png
  python hki/sihedaf_v16_10/build_contoh_ciptaan.py     # merakit PDF dari metadata paket, contoh.json, dan kode sumber

Semua angka diambil dari file (metadata paket, contoh.json), bukan diketik ulang. Yang dicetak sebagai kode sumber hanya kode
tim. Model pralatih ECGFounder (net1d.py dan bobotnya; PKUDigitalHealth, lisensi MIT) adalah komponen pihak ketiga: tidak
dicetak dan tidak didaftarkan, hanya disebut sumber, lisensi, dan checksum-nya. Tata letak (cover, pembatas, nomor halaman)
mengikuti hki/sihedaf_v3_1/build_contoh_ciptaan.py; elemen desain diimpor dari komponen.py di folder itu.
Isi IDENTITAS di bawah sebelum diserahkan ke BTP.
"""
import hashlib
import json
import math
import sys
from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
HKI_MT = HERE.parent / "sihedaf_v3_1"
sys.path.insert(0, str(REPO / "tools"))
from report_fonts import font_path  # noqa: E402

BUILD = HERE / "_build"
OUT = HERE / "sihedaf_ef_v16_10.pdf"
PAKET_DIR = REPO / "v16.10_paket_deteksi_af"
PAKET = PAKET_DIR / "model_export"
NAMA = "sihedaf_af_d1"
KODE = [  # (path relatif repo, peran) — hanya kode tim
    ("v2_revisi/hrv_core.py", "Praproses: resampling ke 50 Hz, deteksi R-peak, IBI, cek kualitas window"),
    ("v16.10_paket_deteksi_af/predictor_af.py",
     "Kelas AFPredictor: memuat paket, verifikasi checksum, praproses gelombang, skor d1, aturan episode, format keluaran"),
    ("v16.10_paket_deteksi_af/siapkan_paket.py",
     "Menyiapkan komponen pihak ketiga (bobot, net1d.py, lisensi ECGFounder) dengan pemeriksaan SHA-256"),
]

# ── IDENTITAS: isi sebelum diserahkan (teks dalam [ ] = belum diisi) ──────────────────────────────────────────────────
IDENTITAS = {
    # Pola judul tim: "SIHEDAF-<kode>: ... Berbasis <model> dari <input> EKG Satu Lead". EF = ECGFounder.
    "judul": "SIHEDAF-EF: Program Deteksi Episode Fibrilasi Atrium Berbasis Model Fondasi ECGFounder dari Bentuk "
             "Gelombang EKG Satu Lead",
    "jenis": "Karya Lainnya – Program Komputer",
    "pencipta": ["[nama pencipta 1]", "[nama pencipta 2]"],
    "pemegang": "Universitas Telkom",
    "unit": "Research Center Human Centric Engineering (HUMIC), Universitas Telkom",
    "alamat": "Jl. Telekomunikasi No. 1, Terusan Buah Batu, Bandung 40257, Jawa Barat",
    "tanggal_publikasi": "21 Desember 2026",          # paket v16.10 selesai (metadata "created")
    "tempat_publikasi": "Bandung, Indonesia",
    "bahasa": "Python 3",
}

TEAL, NAVY, ORANGE, GRAY = "#008B83", "#172B43", "#eb6834", "#5b6675"


def koma(v, d=2):
    """Koma desimal, titik ribuan, minus "−" (gaya laporan AGENTS.md)."""
    s = f"{abs(v):,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return ("−" + s) if v < 0 else s


def font_mono(gaya="Regular"):
    """Liberation Mono (Regular/Bold/Italic); cadangan DejaVu Sans Mono dari matplotlib."""
    for d in ["/usr/share/fonts/liberation", "/usr/share/fonts/truetype/liberation",
              "/usr/share/fonts/truetype/liberation2", "/usr/share/fonts/liberation-mono"]:
        p = Path(d) / f"LiberationMono-{gaya}.ttf"
        if p.exists():
            return str(p)
    import matplotlib
    nama = {"Regular": "DejaVuSansMono.ttf", "Bold": "DejaVuSansMono-Bold.ttf", "Italic": "DejaVuSansMono-Oblique.ttf"}
    return str(Path(matplotlib.get_data_path()) / "fonts/ttf" / nama[gaya])


def muat():
    meta = json.loads((PAKET / f"{NAMA}.json").read_text())
    contoh = json.loads((BUILD / "contoh.json").read_text())
    assert contoh["weights_sha256"] == meta["model"]["weights_sha256"], "contoh.json dibuat dari paket lain; jalankan ulang"
    assert contoh["kode_sha256"] == meta["model"]["kode_sha256"]
    assert contoh["ambang_d1"] == meta["keputusan"]["ambang_d1"]
    assert contoh["episode_min_sec"] == meta["keputusan"]["episode_min_sec"]
    assert contoh["versi"] == meta["version"] and contoh["uji_cepat"]["lolos"]
    harap = {"N": False, "AFIB": True, "AFL": False}   # AFL 2:1 (08378) terlewat: batasan yang ditulis di manual
    for c in contoh["contoh"]:
        assert c["keluaran"]["summary"]["af_detected"] == harap[c["label_anotasi"]], c["rekaman"]
    # kode tim yang dicetak harus sama dengan yang dipakai paket; komponen pihak ketiga tidak boleh ikut tercetak
    for p, _ in KODE:
        teks = (REPO / p).read_text()
        assert "class Net1D" not in teks and hashlib.sha256(teks.encode()).hexdigest() != meta["model"]["kode_sha256"], p
    return meta, contoh


def build():
    from reportlab.lib.colors import HexColor, white
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfgen import canvas as rl_canvas
    from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Frame, Image, KeepTogether, NextPageTemplate, PageBreak,
                                    PageTemplate, Paragraph, Spacer, Table, TableStyle)

    sys.path[:0] = [str(HERE), str(HKI_MT)]
    import komponen as K
    import komponen_af
    komponen_af.pasang(K)

    meta, contoh = muat()
    for name, style in [("Arial", "regular"), ("Arial-Bold", "bold"), ("Arial-Italic", "italic")]:
        pdfmetrics.registerFont(TTFont(name, font_path(style)))
    pdfmetrics.registerFontFamily("Arial", normal="Arial", bold="Arial-Bold", italic="Arial-Italic",
                                  boldItalic="Arial-Bold")
    for name, gaya in [("Mono", "Regular"), ("Mono-Bold", "Bold"), ("Mono-Italic", "Italic")]:
        pdfmetrics.registerFont(TTFont(name, font_mono(gaya)))
    pdfmetrics.registerFontFamily("Mono", normal="Mono", bold="Mono-Bold", italic="Mono-Italic",
                                  boldItalic="Mono-Bold")

    ink = HexColor(NAVY)
    S = {
        "body": ParagraphStyle("body", fontName="Arial", fontSize=10, leading=14.2, textColor=ink, spaceAfter=5),
        "small": ParagraphStyle("small", fontName="Arial", fontSize=8.5, leading=11.5, textColor=HexColor(GRAY),
                                spaceAfter=4),
        "h1": ParagraphStyle("h1", fontName="Arial-Bold", fontSize=15, leading=19, textColor=HexColor(TEAL),
                             spaceBefore=4, spaceAfter=8),
        "h2": ParagraphStyle("h2", fontName="Arial-Bold", fontSize=11.5, leading=15, textColor=ink, spaceBefore=9,
                             spaceAfter=4, keepWithNext=1),
        "tbl": ParagraphStyle("tbl", fontName="Arial", fontSize=8.8, leading=11.6, textColor=ink),
        "tblh": ParagraphStyle("tblh", fontName="Arial-Bold", fontSize=8.8, leading=11.6, textColor=white),
        "bullet": ParagraphStyle("bullet", fontName="Arial", fontSize=10, leading=14.2, textColor=ink, leftIndent=14,
                                 bulletIndent=3, spaceAfter=2.5),
    }

    def P(t, s="body"):
        return Paragraph(t, S[s])

    def bullets(items):
        return [Paragraph(t, S["bullet"], bulletText="•") for t in items]

    def code(t, bahasa="python", label=None, info=None):
        return K.kode(t, bahasa, W, label=label, info=info)

    def note(judul, isi, warna=TEAL):
        return K.catatan(judul, isi, warna, W, S["body"])

    def tabel(rows, widths, head=True):
        data = [[Paragraph(str(c), S["tblh"] if (head and i == 0) else S["tbl"]) for c in r]
                for i, r in enumerate(rows)]
        t = Table(data, colWidths=widths, repeatRows=1 if head else 0)
        st = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 3.5),
              ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5), ("LINEBELOW", (0, 0), (-1, -1), 0.4, HexColor("#d5dbe1"))]
        if head:
            st.append(("BACKGROUND", (0, 0), (-1, 0), HexColor(NAVY)))
        t.setStyle(TableStyle(st))
        return t

    mono = lambda t: f"<font name='Mono'>{escape(t)}</font>"                 # noqa: E731
    W = A4[0] - 2 * 1.8 * cm
    cm_ = contoh["contoh"]
    lat, lap = contoh["latensi"], contoh["lapisan"]
    lab = {int(k): v for k, v in meta["labels_map"].items()}
    pre, hc, kep, mdl, ev = meta["preprocessing"], meta["preprocessing"]["hrv_core"], meta["keputusan"], meta["model"], \
        meta["evaluasi"]
    amb, span, langkah_s = kep["ambang_d1"], kep["episode_min_sec"], kep["langkah_sec"]
    p_amb = 1 / (1 + math.exp(-amb))
    n_run = int(math.ceil((span - hc["window_sec"]) / langkah_s)) + 1         # window berurutan minimum untuk ≥ span
    n_param = lap["total"]
    mb_bobot = (PAKET / mdl["weights_file"]).stat().st_size / 1e6 if (PAKET / mdl["weights_file"]).exists() else None
    kode_judul = IDENTITAS["judul"].split(": ", 1)[0]
    story = []

    # ── COVER ─────────────────────────────────────────────────────────────────────────────────────────────────────
    story += [Spacer(1, 1), NextPageTemplate("isi"), PageBreak()]

    # ── DAFTAR ISI ────────────────────────────────────────────────────────────────────────────────────────────────
    story += [P("Daftar isi", "h1")]
    isi = ["A. Manual penggunaan",
           "A.1 Deskripsi program", "A.2 Fitur", "A.3 Kebutuhan sistem", "A.4 Susunan file dan instalasi",
           "A.5 Alur kerja program", "A.6 Cara memakai", "A.7 Format keluaran", "A.8 Contoh keluaran",
           "A.9 Aturan episode 30 detik", "A.10 Penanganan status dan kesalahan",
           "A.11 Spesifikasi model dan kinerja", "A.12 Komponen pihak ketiga dan lisensi", "A.13 Batasan pemakaian",
           "B. Kode sumber program"] + [f"B.{i + 1} {Path(p).name}" for i, (p, _) in enumerate(KODE)] + \
          [f"B.{len(KODE) + 1} Metadata paket ({NAMA}.json)"]
    toc = ParagraphStyle("toc", parent=S["body"], leftIndent=16, spaceAfter=1.5)
    story += [Paragraph(f"<b>{escape(x)}</b>", S["body"]) if x[1:3] == ". " else Paragraph(escape(x), toc)
              for x in isi]
    sub_a = [x for x in isi if x.startswith("A.") and not x.startswith("A. ")]
    sub_b = [x for x in isi if x.startswith("B.") and not x.startswith("B. ")]
    story += [NextPageTemplate("pembatasA"), PageBreak(), Spacer(1, 1), NextPageTemplate("isi"), PageBreak()]

    # ── A. MANUAL ─────────────────────────────────────────────────────────────────────────────────────────────────
    story += [P("A.1 Deskripsi program", "h2")]
    story += [P(
        f"{escape(kode_judul)} adalah program komputer untuk mendeteksi <b>episode fibrilasi atrium (AF)</b> dari rekaman "
        "elektrokardiogram (EKG) satu lead. Program menerima sinyal EKG mentah dari perangkat, memotongnya menjadi "
        f"window {koma(hc['window_sec'], 0)} detik, menilai <b>bentuk gelombang</b> tiap window dengan sebuah model "
        "pralatih, lalu melaporkan episode AF: rentang waktu ketika window yang dinilai AF muncul berturut-turut selama "
        f"sedikitnya {koma(span, 0)} detik. Hasilnya dikembalikan dalam format data terstruktur (JSON) yang dapat "
        "ditampilkan oleh aplikasi atau server."),
        P("Program menjawab satu pertanyaan: <b>ada episode AF atau tidak</b>. Fibrilasi atrium (AFIB) dan flutter atrium "
          "(AFL) digabung menjadi satu kelas AF dan tidak dibedakan."),
        P(f"Penilaian window memakai <b>{escape(mdl['nama'].split(',')[0])}</b>, model fondasi EKG milik "
          f"{escape(mdl['pemilik'])} berlisensi {escape(mdl['lisensi'])}, yang dipakai apa adanya tanpa dilatih ulang "
          "(<i>zero-shot</i>). <b>Model itu komponen pihak ketiga dan bukan bagian dari ciptaan ini</b> (lihat A.12). "
          "Ciptaan ini adalah program di sekelilingnya: praproses untuk perangkat 50 Hz, pemeriksaan kualitas sinyal, "
          "penyiapan gelombang untuk model, aturan keputusan per window, aturan episode, pemeriksaan keaslian paket, "
          "dan format keluaran."),
        note("Catatan", "Program ini alat bantu skrining, <b>bukan</b> alat diagnosis medis. Episode AF yang dilaporkan "
                        "perlu dikonfirmasi tenaga medis.")]

    story += [P("A.2 Fitur", "h2")]
    story += bullets([
        f"Menerima sinyal EKG mentah satu lead dengan laju sampel berapa pun; sinyal diubah ke {hc['fs_device']} Hz di "
        "dalam program, sama dengan kondisi perangkat saat program dievaluasi.",
        f"Analisis per window {koma(hc['window_sec'], 0)} detik dengan pergeseran {koma(langkah_s, 0)} detik.",
        "Pemeriksaan kualitas: window dengan detak terlalu sedikit atau interval antar-detak tidak fisiologis dinyatakan "
        "<i>tidak terbaca</i>, tidak dinilai, dan memutus episode.",
        f"Skor per window <font name='Mono'>d1</font> (log-odds AF) dengan ambang tetap {koma(amb, 0)}.",
        f"Aturan episode: peringatan hanya untuk window AF berurutan yang membentang ≥ {koma(span, 0)} detik, sehingga "
        "satu window keliru tidak menjadi alarm.",
        "Keluaran berisi daftar episode (awal, akhir, durasi), keputusan tiap window, dan ringkasan rekaman.",
        f"Rekaman yang lebih pendek dari {koma(span, 0)} detik atau tanpa sinyal terbaca yang cukup dilaporkan dengan "
        "status tersendiri, tidak disebut \"Normal\".",
        "Paket diverifikasi dengan checksum SHA-256 (bobot model dan kode model) dan konstanta praproses; program menolak "
        "berjalan bila ada yang rusak, tertukar, atau tidak cocok.",
        "Uji cepat bawaan untuk memastikan server mereproduksi angka acuan setelah dipasang.",
    ])

    story += [P("A.3 Kebutuhan sistem", "h2")]
    story += [tabel([
        ["Komponen", "Kebutuhan"],
        ["Sistem operasi", "Linux, Windows, atau macOS (program murni Python)"],
        ["Python", f"Python 3 (diuji dengan Python {lat['python']})"],
        ["Pustaka", f"numpy (diuji {lat['numpy']}), scipy (diuji {lat['scipy']}), torch (diuji "
                    f"{escape(lat['torch'].split('+')[0])}, versi CPU sudah cukup), matplotlib (diimpor oleh kode model "
                    "pihak ketiga)"],
        ["Perangkat keras", f"CPU biasa; GPU tidak diperlukan (diuji di {escape(lat['cpu'])}, "
                            f"{lat['torch_threads']} thread)"],
        ["Penyimpanan", (f"±{koma(mb_bobot, 0)} MB untuk bobot model pihak ketiga" if mb_bobot else
                         "ruang untuk bobot model pihak ketiga")],
        ["Masukan", f"EKG satu lead (larik angka) beserta laju sampel aslinya, minimal {koma(span, 0)} detik"],
    ], [3.6 * cm, W - 3.6 * cm])]

    story += [P("A.4 Susunan file dan instalasi", "h2"),
              P("Program terdiri dari tiga file Python milik tim dan satu file metadata. Salin ke satu folder:")]
    story += code(f"""
sihedaf_ef/
├── hrv_core.py              praproses (resampling, deteksi R-peak, cek kualitas)
├── predictor_af.py          kelas AFPredictor (antarmuka utama)
├── siapkan_paket.py         menyiapkan komponen pihak ketiga
└── model_export/
    └── {NAMA}.json   metadata: sumber, checksum, konstanta, ambang, aturan
""", "text", label="Susunan folder")
    story += [P("Pasang pustaka, lalu jalankan skrip penyiapan satu kali. Skrip itu mengunduh tiga berkas pihak ketiga ke "
                f"{mono('model_export/')} dan mencocokkan SHA-256-nya dengan metadata: {mono(mdl['weights_file'])} "
                f"(bobot), {mono(mdl['kode_file'])} (kode model), dan {mono(mdl['lisensi_file'])} (teks lisensi).")]
    story += code("pip install numpy scipy matplotlib torch --index-url https://download.pytorch.org/whl/cpu\n"
                  "python siapkan_paket.py model_export", "bash", label="Terminal", info="sekali saat pemasangan")

    story += [P("A.5 Alur kerja program", "h2"),
              P(f"Setiap pemanggilan {mono('predict_ecg')} menjalankan delapan langkah berikut. Gambar 1 merangkum apa "
                "yang terjadi dari sinyal mentah sampai peringatan episode."), Spacer(1, 4)]
    langkah = [
        ("Resampling", "sampel", TEAL, f"Sinyal diubah ke {hc['fs_device']} Hz (polifase, anti-aliasing)."),
        ("Puncak R", "puncak", TEAL, "Deteksi puncak R untuk menghitung interval antar-detak."),
        ("Window", "window", TEAL, f"Potongan {koma(hc['window_sec'], 0)} s, bergeser {koma(langkah_s, 0)} s."),
        ("Cek kualitas", "cek", TEAL, f"Valid bila ≥ {hc['min_ibi']} interval dan ≤ {hc['max_outliers']} di luar "
                                       f"{koma(hc['ibi_min_ms'], 0)}–{koma(hc['ibi_max_ms'], 0)} ms."),
        ("Gelombang", "filter", NAVY, f"Ke {pre['fs_model']} Hz, notch {pre['notch_hz']} Hz, bandpass "
                                      f"{koma(pre['bandpass_hz'][0])}–{pre['bandpass_hz'][1]} Hz, z-score."),
        ("Model", "jaringan", ORANGE, f"ECGFounder (pihak ketiga), {koma(n_param / 1e6, 1)} juta parameter, "
                                      f"{lap['keluaran_dense'][0]} skor."),
        ("Skor d1", "ambang", NAVY, f"Log-odds AF dari 5 skor; window AF bila d1 > {koma(amb, 0)}."),
        ("Episode", "episode", NAVY, f"Peringatan bila window AF berurutan ≥ {koma(span, 0)} s."),
    ]
    story += [K.DiagramAlur([dict(judul=j, ikon=i, warna=w, isi=t) for j, i, w, t in langkah], W,
                            legenda=[(TEAL, "1–4: hrv_core.py"), (NAVY, "5, 7, 8: predictor_af.py"),
                                     (ORANGE, "6: model pihak ketiga (ECGFounder, MIT)")]),
              Spacer(1, 4),
              P("Gambar 1. Alur kerja program dari sinyal EKG mentah sampai peringatan episode AF. Window yang gagal di "
                "langkah 4 dilaporkan sebagai <i>tidak terbaca</i>, tidak diteruskan ke model, dan memutus episode.",
                "small")]

    story += [P("A.6 Cara memakai", "h2"),
              P("Muat paket <b>sekali</b> saat program atau server mulai, lalu panggil untuk setiap rekaman:")]
    story += code(f"""
from predictor_af import AFPredictor

P = AFPredictor("model_export", name="{NAMA}")   # muat sekali
P.uji_cepat()                                           # gagal bila angka acuan tidak tereproduksi

hasil = P.predict_ecg(sinyal_ekg, fs=fs_perangkat)     # satu lead, laju sampel ASLI
if hasil["summary"]["status"] == "ok":
    print(hasil["summary"]["af_detected"], hasil["episodes"])
""", label="Python", info="contoh pemakaian")
    story += [P(f"Parameter {mono('predict_ecg(ecg, fs, batch=64)')}: {mono('ecg')} larik satu dimensi (satuan bebas, "
                f"mis. mV), {mono('fs')} laju sampel asli perangkat dalam Hz, {mono('batch')} jumlah window yang "
                f"diproses sekaligus. Untuk window yang sudah dipotong sendiri ({koma(hc['window_sec'], 0)} detik pada "
                f"{hc['fs_device']} Hz), {mono('predict_windows(win50)')} mengembalikan skor dan keputusan per window "
                "tanpa cek kualitas dan tanpa aturan episode."),
              note("Penting", "Jangan me-resample atau memfilter sinyal sendiri; program melakukannya dengan cara yang "
                              "sama seperti saat dievaluasi. Kirim <b>satu lead</b>. Program ini tidak bisa bekerja dari "
                              "interval antar-detak saja: yang dinilai adalah bentuk gelombang.", ORANGE)]

    story += [P("A.7 Format keluaran", "h2"),
              P(f"{mono('predict_ecg')} mengembalikan kamus dengan tiga bagian: {mono('summary')} (ringkasan seluruh "
                f"rekaman), {mono('episodes')} (daftar episode AF), dan {mono('windows')} (hasil tiap window, urut "
                "waktu).")]
    story += [tabel([
        ["Kolom", "Arti"],
        ["summary.status", "\"ok\", \"terlalu_pendek\", atau \"tidak_terbaca\""],
        ["summary.af_detected", "true bila ada minimal satu episode AF. Ini keputusan program"],
        ["summary.class_id / class_name", f"0 = {escape(lab[0])}, 1 = {escape(lab[1])}"],
        ["summary.n_episodes, af_duration_sec", "Jumlah episode dan total durasinya (detik)"],
        ["summary.duration_sec, n_rpeaks, heart_rate_bpm", "Durasi rekaman, jumlah puncak R, detak rata-rata"],
        ["summary.n_windows, n_windows_valid", "Jumlah window dan jumlah window yang terbaca"],
        ["summary.n_windows_af, n_windows_alarm", "Window yang dinilai AF, dan yang masuk episode"],
        ["summary.longest_readable_sec", "Rentang sinyal terbaca terpanjang tanpa putus (detik)"],
        ["episodes[]", "start_sec, end_sec, duration_sec, n_windows, d1_median tiap episode"],
        ["windows[].d1", f"Skor log-odds AF window itu; af = d1 > {koma(amb, 0)}"],
        ["windows[].p_af", f"1 / (1 + exp(−d1)); ambang {koma(amb, 0)} setara p_af > {koma(p_amb)}. Bukan "
                           "probabilitas terkalibrasi"],
        ["windows[].alarm", "true bila window itu masuk episode. Window AF tunggal bukan peringatan"],
        ["windows[].reason", "(bila tidak terbaca) alasan penolakan"],
    ], [5.6 * cm, W - 5.6 * cm])]

    # contoh keluaran
    c_af = next(c for c in cm_ if c["label_anotasi"] == "AFIB")
    c_afl = next(c for c in cm_ if c["label_anotasi"] == "AFL")
    bulat = lambda d, n=3: {k: (round(v, n) if isinstance(v, float) else v) for k, v in d.items()}   # noqa: E731
    out = c_af["keluaran"]
    teks_json = json.dumps({"summary": bulat(out["summary"]), "episodes": [bulat(e) for e in out["episodes"]],
                            "windows": [bulat(out["windows"][0]), f"... ({len(out['windows']) - 1} window lainnya)"]},
                           indent=2, ensure_ascii=False)
    story += [CondPageBreak(15 * cm), P("A.8 Contoh keluaran", "h2"),
              P(f"Program dijalankan apa adanya pada tiga potongan 60 detik dari MIT-BIH Atrial Fibrillation Database "
                f"(PhysioNet), masing-masing dari tengah episode terpanjang tiap jenis irama. Sinyal asli "
                f"{koma(cm_[0]['fs_asli'], 0)} Hz diubah program ke {hc['fs_device']} Hz. Gambar 2 memperlihatkan 20 detik "
                "pertama, waktu puncak R yang terdeteksi (segitiga), serta skor dan keputusan dua window pertama."),
              Image(str(BUILD / "contoh_ekg.png"), width=W, height=W * 1050 / 1440),
              P("Gambar 2. Keluaran program pada tiga contoh irama. Warna batang: hijau = bukan AF, oranye = AF. Contoh "
                f"ketiga (rekaman {c_afl['rekaman']}, flutter atrium cepat dan teratur) <b>tidak terdeteksi</b>; ini "
                "batasan yang sudah diketahui (A.13) dan sengaja diperlihatkan. Contoh ini memperlihatkan cara kerja dan "
                "format keluaran, bukan bukti kinerja (kinerja ada di A.11).", "small")]
    story += [tabel([["Rekaman", "Anotasi dokter", "Keputusan program", "Episode", "Window AF", "Detak (bpm)"]] +
                    [[c["rekaman"], c["label_anotasi"],
                      "ada episode AF" if c["keluaran"]["summary"]["af_detected"] else "tidak ada episode AF",
                      f"{c['keluaran']['summary']['n_episodes']} ({koma(c['keluaran']['summary']['af_duration_sec'], 0)} s)",
                      f"{c['keluaran']['summary']['n_windows_af']} dari {c['keluaran']['summary']['n_windows_valid']}",
                      koma(c["keluaran"]["summary"]["heart_rate_bpm"], 1)] for c in cm_],
                    [2.0 * cm, 2.7 * cm, 4.4 * cm, 2.5 * cm, 2.6 * cm, W - 14.2 * cm])]
    story += [Spacer(1, 6), P(f"Keluaran JSON untuk rekaman {c_af['rekaman']} (dipersingkat):")]
    story += code(teks_json, "json", label="JSON", info=f"predict_ecg, rekaman {c_af['rekaman']}")
    story += [P(f"Waktu proses di CPU {escape(lat['cpu'])} ({lat['torch_threads']} thread): "
                f"{koma(lat['ms_per_panggilan_60s'], 0)} ms untuk satu rekaman 60 detik "
                f"({koma(lat['ms_per_window'], 1)} ms per window), termasuk deteksi puncak R dan praproses.")]

    story += [P("A.9 Aturan episode 30 detik", "h2"),
              P(f"Keputusan satu window belum menjadi peringatan. Program mencari <i>run</i>: window AF yang berurutan, "
                f"yaitu jarak awal antar-window tidak lebih dari {koma(langkah_s + kep['toleransi_langkah_sec'], 1)} "
                f"detik. Sebuah run menjadi episode bila rentangnya, dari awal window pertama sampai akhir window "
                f"terakhir, sedikitnya {koma(span, 0)} detik. Dengan window {koma(hc['window_sec'], 0)} detik yang "
                f"bergeser {koma(langkah_s, 0)} detik, itu berarti minimal {n_run} window AF berturut-turut."),
              P("Window yang gagal cek kualitas tidak ikut dinilai, sehingga ia memutus run. Batas 30 detik mengikuti "
                "definisi klinis episode AF dan ditetapkan sebelum diuji; nilainya tidak disetel pada data."),
              note("Akibat untuk aplikasi", bullets([
                  f"Rekaman harus memuat sedikitnya {koma(span, 0)} detik sinyal terbaca yang tidak terputus.",
                  f"{mono('windows[].af')} bernilai true tanpa {mono('alarm')} berarti window itu mirip AF tetapi "
                  "berdiri sendiri; jangan ditampilkan sebagai peringatan.",
              ]))]

    st_p, st_t = contoh["status_terlalu_pendek"], contoh["status_tidak_terbaca"]
    story += [P("A.10 Penanganan status dan kesalahan", "h2")]
    story += [tabel([
        ["Kondisi", "Perilaku program", "Yang dilakukan aplikasi"],
        [f"Ada ≥ {koma(span, 0)} detik sinyal terbaca berturut-turut", "summary.status \"ok\" + af_detected",
         "Tampilkan hasil"],
        [f"Rekaman lebih pendek dari {koma(span, 0)} detik",
         f"summary.status \"terlalu_pendek\" + reason (contoh: \"{escape(st_p['reason'])}\")",
         "Minta rekaman lebih panjang; jangan ditampilkan sebagai \"Normal\""],
        ["Tidak ada window valid, atau tidak ada rentang terbaca yang cukup",
         f"summary.status \"tidak_terbaca\" + reason (contoh: \"{escape(st_t['summary']['reason'])}\")",
         "Tampilkan \"sinyal tidak terbaca\"; minta pengukuran ulang"],
        ["Window dengan detak terlalu sedikit atau interval tidak fisiologis",
         f"windows[].status \"tidak_terbaca\" + reason (contoh: \"{escape(st_t['windows'][0]['reason'])}\")",
         "Tidak perlu tindakan; window itu memutus episode"],
        ["File hilang, checksum bobot atau kode model salah, konstanta praproses berbeda",
         "Exception saat AFPredictor(...) dibuat", "Server gagal mulai (disengaja); jalankan ulang siapkan_paket.py"],
        ["Angka acuan tidak tereproduksi", "ValueError dari uji_cepat()", "Periksa versi pustaka dan file paket"],
    ], [4.6 * cm, 6.2 * cm, W - 10.8 * cm])]

    story += [P("A.11 Spesifikasi model dan kinerja", "h2")]
    k7 = ev["konfirmasi_wearable_v16.7"]
    cp = ev["window_cpsc2021_v16.2"]["label_resmi"]["D-1"]
    ik = lambda a: f"IK 95%: {koma(a[0])}–{koma(a[1])}"                       # noqa: E731
    story += [K.KartuAngka([
        (koma(k7["pasien_AF"]["S1"]["se_episode_30"], 3), "SENSITIVITAS EPISODE", ik(k7["ci_se_episode_30"]), TEAL),
        (koma(k7["pasien_tanpa_AF"]["S1"]["palsu_per_jam"]), "ALARM PALSU PER JAM", ik(k7["ci_palsu_per_jam"]), ORANGE),
        (koma(cp["Macro-F1"][0], 3), "MACRO-F1 PER WINDOW", ik(cp["Macro-F1"][1:]), K.BLUE),
        (f"{koma(n_param / 1e6, 1)} juta", "PARAMETER MODEL", "komponen pihak ketiga", NAVY),
        (f"{koma(lat['ms_per_window'], 0)} ms", "PER WINDOW (CPU)", "termasuk praproses", K.GREEN),
    ], W), Spacer(1, 4),
        P("Dua kartu pertama: rekaman wearable satu lead Icentia11k (300 pasien dengan AF, 300 tanpa AF). Kartu ketiga: "
          "CPSC 2021, keputusan per window. IK = interval kepercayaan dari bootstrap pasien.", "small"), Spacer(1, 6)]

    th = lap["tahap"]
    cfg = mdl["config"]

    def grup(a, b, sorot=False):
        kanal = " → ".join(str(c) for c in dict.fromkeys(cfg["filter_list"][a:b]))
        blok = " + ".join(str(t["blok"]) for t in th[a:b])
        o = th[b - 1]["keluaran"]
        return (f"Tahap {a + 1}–{b}" if b - a > 1 else f"Tahap {a + 1}",
                f"blok residual {blok}; {kanal} kanal; panjang dibagi {cfg['stride']} tiap tahap",
                f"{o[0]} × {o[1]}", koma(sum(t["parameter"] for t in th[a:b]), 0), sorot)

    o0 = lap["keluaran_first_conv"]
    lapisan = [
        ("Masukan", f"window {koma(hc['window_sec'], 0)} s pada {pre['fs_model']} Hz, sudah difilter dan dinormalisasi",
         f"1 × {pre['n_model']}", "–", False),
        ("Konvolusi awal", f"{cfg['base_filters']} kanal, kernel {cfg['kernel_size']}, langkah {cfg['stride']}",
         f"{o0[0]} × {o0[1]}", koma(lap["first_conv"], 0), False),
        grup(0, 3), grup(3, 5), grup(5, 7, True),
        ("Rata-rata sepanjang waktu", "satu vektor ciri per window", f"{lap['fitur']}", "0", False),
        ("Linear keluaran", f"{lap['fitur']} → {lap['keluaran_dense'][0]} skor label diagnosis", f"{lap['keluaran_dense'][0]}",
         koma(lap["dense"], 0), False),
        ("Skor d1 (kode tim)", "softmax atas [maks(NSR, SR, ST), AF, AFL] → log((pAF + pAFL) / pN)", "1", "–", False),
    ]
    story += [KeepTogether([K.DiagramArsitektur(lapisan, W), Spacer(1, 4),
                            P(f"Gambar 3. Susunan model {escape(mdl['nama'].split(',')[0])} (komponen pihak ketiga) dan "
                              "langkah skor milik program ini di baris terakhir. Lapisan berwarna memuat sebagian besar "
                              f"parameter ({koma(100 * sum(t['parameter'] for t in th[5:7]) / n_param, 0)}%). Ukuran "
                              "keluaran dihitung untuk satu window.", "small")]), Spacer(1, 6)]

    e5, e6 = ev["episode_30s_v16.5"], ev["episode_data_baru_v16.6"]
    baris = [("AFDB (Holter)", e5["AFDB"]["S1"]), ("LTAFDB (Holter)", e5["LTAFDB"]["S1"]),
             ("MIT-BIH (Holter)", e5["MIT-BIH"]["S1"]), ("CPSC 2021 (Holter)", e5["CPSC 2021"]["S1"]),
             ("SHDB-AF (Holter)", e6["SHDB-AF"]["S1"]), ("Icentia11k, pasien AF (wearable)", k7["pasien_AF"]["S1"]),
             ("NSRDB (orang sehat)", e5["NSRDB"]["S1"]), ("Latihan fisik", e5["Latihan fisik"]["S1"]),
             ("Icentia11k, tanpa AF (wearable)", k7["pasien_tanpa_AF"]["S1"])]
    tanda = lambda v, d=3: "–" if v is None else koma(v, d)                   # noqa: E731
    story += [CondPageBreak(8 * cm), tabel([["Data uji", "Jam rekaman", f"Episode AF ≥ {koma(span, 0)} s", "Sensitivitas episode",
                      "Alarm palsu per jam"]] +
                    [[n, koma(h["jam"], 0), koma(h["n_ref_30"], 0) if h["n_ref_30"] else "–", tanda(h["se_episode_30"]),
                      koma(h["palsu_per_jam"])] for n, h in baris],
                    [5.3 * cm, 2.0 * cm, 3.4 * cm, 3.5 * cm, W - 14.2 * cm])]
    story += [P("Semua data uji adalah data publik yang tidak dipakai untuk melatih apa pun di program ini (modelnya "
                "dipakai tanpa dilatih ulang). Sensitivitas episode = bagian episode AF berdurasi ≥ 30 detik yang "
                "tertangkap; alarm palsu per jam = episode yang dilaporkan di luar AF. Icentia11k berlisensi CC BY-NC-SA "
                "dan hanya dipakai untuk evaluasi. Program belum diuji pada rekaman perangkat yang dilabeli dokter.",
                "small")]
    story += [CondPageBreak(6 * cm), tabel([
        ["Butir", "Nilai"],
        ["Model", f"{escape(mdl['nama'])}; {koma(n_param, 0)} parameter; {escape(mdl['pemilik'])}, lisensi "
                  f"{escape(mdl['lisensi'])}"],
        ["Skor per window", escape(kep["skor"])],
        ["Ambang", f"window AF bila d1 > {koma(amb, 0)} (setara p_af > {koma(p_amb)})"],
        ["Aturan episode", f"run window AF ≥ {koma(span, 0)} s; window {koma(hc['window_sec'], 0)} s, langkah "
                           f"{koma(langkah_s, 0)} s"],
        ["Checksum bobot (SHA-256)", f"<font name='Mono' size='7.5'>{mdl['weights_sha256']}</font>"],
        ["Checksum kode model (SHA-256)", f"<font name='Mono' size='7.5'>{mdl['kode_sha256']}</font>"],
    ], [4.6 * cm, W - 4.6 * cm])]

    story += [P("A.12 Komponen pihak ketiga dan lisensi", "h2"),
              P(f"Program ini memakai satu komponen pihak ketiga: model pralatih <b>ECGFounder</b> milik "
                f"{escape(mdl['pemilik'])}, berlisensi {escape(mdl['lisensi'])}. Komponen itu terdiri dari kode model "
                f"({mono(mdl['kode_file'])}) dan bobotnya ({mono(mdl['weights_file'])})."),
              tabel([
                  ["Bagian", "Pemilik", "Dicetak di dokumen ini"],
                  [f"{mono('hrv_core.py')}, {mono('predictor_af.py')}, {mono('siapkan_paket.py')}, metadata paket",
                   "Tim pencipta (ciptaan yang didaftarkan)", "Ya, utuh (bagian B)"],
                  [f"{mono(mdl['kode_file'])} dan {mono(mdl['weights_file'])}",
                   f"{escape(mdl['pemilik'])} (lisensi {escape(mdl['lisensi'])})",
                   "Tidak. Hanya sumber, lisensi, dan checksum"],
              ], [7.4 * cm, 5.4 * cm, W - 12.8 * cm]),
              Spacer(1, 4),
              P(f"Komponen pihak ketiga <b>tidak termasuk</b> ciptaan yang didaftarkan dan tidak disertakan dalam berkas "
                f"program; {mono('siapkan_paket.py')} mengunduhnya dari sumber resminya saat pemasangan, bersama teks "
                f"lisensinya ({mono(mdl['lisensi_file'])}), dan memeriksa SHA-256-nya. Lisensi "
                f"{escape(mdl['lisensi'])} mengizinkan pemakaian, termasuk komersial, dengan syarat pemberitahuan hak "
                "cipta dan teks izinnya ikut dalam setiap salinan."),
              tabel([
                  ["Berkas", "Sumber"],
                  [mono(mdl["weights_file"]), escape(mdl["weights_url"])],
                  [mono(mdl["kode_file"]), escape(mdl["kode_url"])],
                  [mono(mdl["lisensi_file"]), escape(mdl["lisensi_url"])],
                  ["Pustaka", escape(mdl["pustaka"])],
              ], [4.9 * cm, W - 4.9 * cm])]

    story += [P("A.13 Batasan pemakaian", "h2")]
    story += [note("Perhatian", bullets([
        "Program ini alat bantu skrining, bukan alat diagnosis. Episode AF perlu dikonfirmasi tenaga medis.",
        "Hanya dua kelas: fibrilasi atrium dan flutter atrium tidak dibedakan.",
        f"Flutter atrium yang cepat dan teratur sebagian besar <b>tidak terdeteksi</b> (contoh rekaman "
        f"{c_afl['rekaman']} di A.8).",
        "Detak lambat (sinus bradikardia, di bawah ±50 detak/menit) dapat menaikkan alarm palsu pada sebagian orang.",
        "Derau berat (gerak, otot) dapat memicu alarm palsu; cek kualitas hanya menyaring window tanpa detak yang wajar.",
        "Pada EKG pendek sesaat (10–30 detik) kepekaannya lebih rendah daripada pada rekaman kontinu.",
        f"Rekaman di bawah {koma(span, 0)} detik tidak bisa diputuskan.",
        "Kinerja diukur pada data publik; belum pada rekaman perangkat yang dilabeli dokter.",
    ]), ORANGE)]
    story += [NextPageTemplate("pembatasB"), PageBreak(), Spacer(1, 1), NextPageTemplate("isi"), PageBreak()]

    # ── B. KODE SUMBER ────────────────────────────────────────────────────────────────────────────────────────────
    story += [P("Berikut kode sumber lengkap program milik tim, dicetak apa adanya dengan nomor baris dan pewarnaan "
                f"sintaks. {mono('predictor_af.py')} mengimpor {mono('hrv_core.py')}; {mono('siapkan_paket.py')} berdiri "
                f"sendiri. Kode model pihak ketiga ({mono(mdl['kode_file'])}) tidak dicetak (lihat A.12).")]
    story += [tabel([["File", "Baris", "Peran"]] +
                    [[mono(Path(p).name), str(len((REPO / p).read_text().splitlines())), escape(r)] for p, r in KODE],
                    [3.6 * cm, 1.4 * cm, W - 5.0 * cm])]
    for i, (p, peran) in enumerate(KODE):
        src = (REPO / p).read_text()
        story += [CondPageBreak(5 * cm), P(f"B.{i + 1} {Path(p).name}", "h2"), P(escape(peran), "small")]
        story += K.kode(src, "python", W, label=Path(p).name, info=f"{len(src.splitlines())} baris · Python",
                        nomor=True, ukuran=6.6)
    js = (PAKET / f"{NAMA}.json").read_text()
    story += [CondPageBreak(5 * cm), P(f"B.{len(KODE) + 1} Metadata paket ({NAMA}.json)", "h2"),
              P("Dibaca predictor_af.py saat program mulai dan siapkan_paket.py saat pemasangan. Bobot model pihak ketiga "
                "berupa data biner dan tidak dicetak; keasliannya dijamin oleh checksum SHA-256 di metadata ini.",
                "small")]
    story += K.kode(js, "json", W, label=f"model_export/{NAMA}.json", info=f"{len(js.splitlines())} baris · JSON",
                    nomor=True, ukuran=6.6)

    # ── halaman: header + footer "Halaman x dari y" (sama dengan hki/sihedaf_v3_1) ───────────────────────────────
    class NomorCanvas(rl_canvas.Canvas):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            self._hal = []
            self._tanpa_header = False

        def showPage(self):
            self._hal.append(dict(self.__dict__))
            self._tanpa_header = False
            self._startPage()

        def save(self):
            n = len(self._hal)
            for st in self._hal:
                self.__dict__.update(st)
                if self._tanpa_header:
                    self.setFont("Arial", 8)
                    self.setFillColor(HexColor(GRAY))
                    self.drawRightString(A4[0] - 1.8 * cm, 1.0 * cm, f"Halaman {self._pageNumber} dari {n}")
                elif self._pageNumber > 1:
                    self.setFont("Arial", 8)
                    self.setFillColor(HexColor(GRAY))
                    self.drawString(1.8 * cm, A4[1] - 1.1 * cm, f"{kode_judul} — manual penggunaan dan kode sumber program")
                    self.drawRightString(A4[0] - 1.8 * cm, 1.0 * cm, f"Halaman {self._pageNumber} dari {n}")
                    self.setStrokeColor(HexColor(TEAL))
                    self.setLineWidth(0.8)
                    self.line(1.8 * cm, A4[1] - 1.25 * cm, A4[0] - 1.8 * cm, A4[1] - 1.25 * cm)
                super().showPage()
            super().save()

    def jejak_ekg(c, base, amp=1.05 * cm, per=2.7 * cm, alpha=0.55):
        """Jejak EKG dekoratif (PQRST sintetis, bukan data) selebar halaman."""
        p = c.beginPath()
        n = 900
        for i in range(n + 1):
            xx = A4[0] * i / n
            (p.moveTo if i == 0 else p.lineTo)(xx, base + amp * K.ekg((xx / per) % 1.0))
        c.setStrokeColor(HexColor("#5fd3c9"))
        c.setStrokeAlpha(alpha)
        c.setLineWidth(1.3)
        c.drawPath(p, stroke=1, fill=0)
        c.setStrokeAlpha(1)

    def gambar_pembatas(c, huruf, judul, uraian, daftar):
        """Halaman pembatas bagian: pita navy besar (huruf bagian, judul, uraian) + daftar subbagian di bawahnya."""
        Wp, Hp = A4
        c.saveState()
        c._tanpa_header = True
        y0 = Hp * 0.42
        c.setFillColor(HexColor(NAVY))
        c.rect(0, y0, Wp, Hp - y0, stroke=0, fill=1)
        c.setFillColor(HexColor(TEAL))
        c.rect(0, y0, Wp, 0.18 * cm, stroke=0, fill=1)
        c.setFillColor(HexColor("#22405f"))
        c.setFont("Arial-Bold", 260)
        c.drawRightString(Wp - 1.2 * cm, y0 + 2.4 * cm, huruf)
        x = 2.2 * cm
        c.setFillColor(HexColor("#5fd3c9"))
        c.setFont("Arial-Bold", 11)
        c.drawString(x, Hp - 5.2 * cm, f"BAGIAN {huruf}")
        c.setFillColor(HexColor(TEAL))
        c.rect(x, Hp - 5.65 * cm, 1.4 * cm, 0.1 * cm, stroke=0, fill=1)
        c.setFillColor(white)
        c.setFont("Arial-Bold", 32)
        c.drawString(x, Hp - 7.0 * cm, judul)
        st = ParagraphStyle("pb", fontName="Arial", fontSize=11.5, leading=16.5, textColor=HexColor("#c9d6e2"))
        p = Paragraph(uraian, st)
        _, ph = p.wrap(11.5 * cm, 6 * cm)
        p.drawOn(c, x, Hp - 7.9 * cm - ph)
        jejak_ekg(c, y0 + 1.1 * cm, alpha=0.45)
        c.setFillColor(HexColor(GRAY))
        c.setFont("Arial-Bold", 8.5)
        c.drawString(x, y0 - 1.4 * cm, "ISI BAGIAN INI")
        kol = 2 if len(daftar) > 6 else 1
        per_kol = math.ceil(len(daftar) / kol)
        for i, t in enumerate(daftar):
            k, r = divmod(i, per_kol)
            xx, yy = x + k * 8.6 * cm, y0 - 2.3 * cm - r * 0.72 * cm
            no, teks = t.split(" ", 1)
            c.setFillColor(HexColor(TEAL))
            c.setFont("Arial-Bold", 10)
            c.drawString(xx, yy, no)
            c.setFillColor(HexColor(NAVY))
            c.setFont("Arial", 10)
            c.drawString(xx + 1.1 * cm, yy, teks)
        c.restoreState()

    def gambar_cover(c, _doc):
        """Cover: baris logo → pita judul navy dengan jejak EKG → kaki halaman. Logo dipakai dari hki/sihedaf_v3_1/aset."""
        Wp, Hp = A4
        c.saveState()
        c.setFillColor(HexColor(TEAL))
        c.rect(0, Hp - 0.35 * cm, Wp, 0.35 * cm, stroke=0, fill=1)

        y_logo, h_logo = Hp - 4.1 * cm, 2.9 * cm
        telu = HKI_MT / "aset/logo_telkom_university.png"
        humic = HKI_MT / "aset/logo_humic.png"
        w_telu = h_logo * 900 / 1098
        h_humic = 2.0 * cm
        teks_humic = ["HUMIC", "Human Centric Engineering", "Research Center"]
        w_teks = max(c.stringWidth(teks_humic[0], "Arial-Bold", 17), c.stringWidth(teks_humic[1], "Arial", 9.5))
        from reportlab.lib.utils import ImageReader
        iw, ih = ImageReader(str(humic)).getSize()
        w_humic = h_humic * iw / ih
        w_grup = w_telu + 1.6 * cm + w_humic + 0.35 * cm + w_teks
        x = (Wp - w_grup) / 2
        c.drawImage(str(telu), x, y_logo, width=w_telu, height=h_logo, mask="auto")
        x += w_telu + 0.8 * cm
        c.setStrokeColor(HexColor("#c9d1d9"))
        c.setLineWidth(0.9)
        c.line(x, y_logo + 0.15 * cm, x, y_logo + h_logo - 0.15 * cm)
        x += 0.8 * cm
        y_mid = y_logo + h_logo / 2
        c.drawImage(str(humic), x, y_mid - h_humic / 2, width=w_humic, height=h_humic, mask="auto")
        x += w_humic + 0.35 * cm
        c.setFillColor(HexColor(NAVY))
        c.setFont("Arial-Bold", 17)
        c.drawString(x, y_mid + 0.25 * cm, teks_humic[0])
        c.setFillColor(HexColor(GRAY))
        c.setFont("Arial", 9.5)
        c.drawString(x, y_mid - 0.3 * cm, teks_humic[1])
        c.drawString(x, y_mid - 0.72 * cm, teks_humic[2])

        y1, y0 = Hp - 5.4 * cm, Hp - 14.6 * cm
        c.setFillColor(HexColor(NAVY))
        c.rect(0, y0, Wp, y1 - y0, stroke=0, fill=1)
        c.setFillColor(HexColor(TEAL))
        c.rect(0, y0, Wp, 0.18 * cm, stroke=0, fill=1)
        cx = Wp / 2
        c.setFillColor(HexColor("#5fd3c9"))
        c.setFont("Arial-Bold", 10)
        c.drawCentredString(cx, y1 - 1.75 * cm, "PROGRAM KOMPUTER")
        c.setFillColor(white)
        c.setFont("Arial-Bold", 44)
        c.drawCentredString(cx, y1 - 3.4 * cm, kode_judul)
        c.setFont("Arial", 14)
        sub = IDENTITAS["judul"].split(": ", 1)[-1]
        potong = sub.find(" dari ")
        baris_judul = [sub[:potong], sub[potong + 1:]] if potong > 0 else [sub]
        for k, b in enumerate(baris_judul):
            assert c.stringWidth(b, "Arial", 14) < Wp - 2 * cm, f"baris judul terlalu lebar: {b}"
            c.drawCentredString(cx, y1 - 4.4 * cm - k * 0.62 * cm, b)
        jejak_ekg(c, y0 + 1.25 * cm)

        c.setFillColor(HexColor(NAVY))
        c.rect(0, 0, Wp, 1.5 * cm, stroke=0, fill=1)
        c.setFillColor(white)
        c.setFont("Arial-Bold", 9.5)
        c.drawCentredString(cx, 0.82 * cm, f"{IDENTITAS['pemegang']}  ·  Bandung, {date.today().year}")
        c.setFont("Arial", 8)
        c.setFillColor(HexColor("#b8c4d0"))
        c.drawCentredString(cx, 0.42 * cm, "Diajukan melalui Unit KI dan Transfer Teknologi, Bandung Techno Park")
        c.restoreState()

    frame = Frame(1.8 * cm, 1.6 * cm, W, A4[1] - 1.7 * cm - 1.6 * cm, id="isi",
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    templat = [
        PageTemplate("cover", [frame], onPage=gambar_cover),
        PageTemplate("isi", [frame]),
        PageTemplate("pembatasA", [frame], onPage=lambda c, d: gambar_pembatas(
            c, "A", "Manual Penggunaan",
            f"Cara memasang, menjalankan, dan membaca keluaran {kode_judul}, beserta alur kerja, aturan episode, "
            "kinerja, komponen pihak ketiga, dan batasan pemakaiannya.", sub_a)),
        PageTemplate("pembatasB", [frame], onPage=lambda c, d: gambar_pembatas(
            c, "B", "Kode Sumber Program",
            f"Kode sumber lengkap {kode_judul} milik tim dalam bahasa Python, dicetak apa adanya dengan nomor baris, "
            "serta metadata paket.", sub_b)),
    ]
    doc = BaseDocTemplate(str(OUT), pagesize=A4, pageTemplates=templat,
                          title=f"{kode_judul} — manual penggunaan dan kode sumber program",
                          author=IDENTITAS["pemegang"], subject=IDENTITAS["judul"])
    doc.build(story, canvasmaker=NomorCanvas)
    ukuran = OUT.stat().st_size / 1e6
    assert ukuran < 20, f"PDF {ukuran:.1f} MB melebihi batas DJKI 20 MB"
    belum = [k for k, v in IDENTITAS.items() if isinstance(v, str) and "[" in v] + \
            (["pencipta"] if any("[" in p for p in IDENTITAS["pencipta"]) else [])
    print(f"PDF → {OUT.relative_to(REPO)} ({ukuran:.2f} MB, dibuat {date.today().isoformat()})")
    if belum:
        print("PERHATIAN: IDENTITAS belum lengkap:", ", ".join(belum))


if __name__ == "__main__":
    build()
