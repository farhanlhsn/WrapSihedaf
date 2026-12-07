"""
build_contoh_ciptaan.py — merakit "contoh ciptaan" untuk pencatatan hak cipta program komputer SIHEDAF v3.1
(DJKI: satu PDF ≤ 20 MB berisi cover, program, dan manual penggunaan; diajukan lewat MyBTP, Bandung Techno Park).

Dua tahap, seperti build_report.py di folder versi:
  python hki/sihedaf_v3_1/contoh_keluaran.py          # menjalankan paket v3.1 → _build/contoh.json + contoh_ekg.png
  python hki/sihedaf_v3_1/build_contoh_ciptaan.py     # merakit PDF dari metadata paket, contoh.json, dan kode sumber

Semua angka diambil dari file (metadata paket, contoh.json), bukan diketik ulang. Kode program dilampirkan utuh dari
v2_revisi/ apa adanya. Isi IDENTITAS di bawah sebelum diserahkan ke BTP.
"""
import hashlib
import json
import math
import re
import sys
from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "tools"))
from report_fonts import font_path  # noqa: E402

BUILD = HERE / "_build"
OUT = HERE / "sihedaf_mt_v3_1.pdf"
PAKET = REPO / "v3.1_kalibrasi_produksi/model_export"
KODE = [  # (path relatif repo, peran)
    ("v2_revisi/hrv_core.py", "Praproses: resampling ke 50 Hz, deteksi R-peak, IBI, cek kualitas window, sekuens model"),
    ("v2_revisi/sihedaf_models.py", "Definisi arsitektur jaringan saraf (MicroTransformer dipakai paket v3.1)"),
    ("v2_revisi/predictor.py", "Kelas ECGPredictor: memuat paket, verifikasi checksum, inferensi, format keluaran"),
]

# ── IDENTITAS: isi sebelum diserahkan (teks dalam [ ] dicetak oranye sebagai penanda) ─────────────────────────────────
IDENTITAS = {
    # Pola judul tim (satu HKI per anggota per model): "SIHEDAF-<kode>: ... Berbasis <model> dari ...".
    # MT = MicroTransformer, model 3 kelas terbaik dan paket produksi aktif (v3.1).
    "judul": "SIHEDAF-MT: Program Deteksi Fibrilasi dan Flutter Atrium Berbasis MicroTransformer dari Interval RR "
             "EKG Satu Lead",
    "jenis": "Karya Lainnya – Program Komputer",
    "pencipta": ["Muhammad Farhan Al Hasan", "Satria Mandala"],
    "pemegang": "Universitas Telkom",
    "unit": "Research Center Human Centric Engineering (HUMIC), Universitas Telkom",
    "alamat": "Jl. Telekomunikasi No. 1, Terusan Buah Batu, Bandung 40257, Jawa Barat",
    "tanggal_publikasi": "13 Oktober 2026",           # paket v3.1 selesai (commit feat(v3.1), metadata "created")
    "tempat_publikasi": "Bandung, Indonesia",
    "bahasa": "Python 3",
}

TEAL, NAVY, ORANGE, GRAY = "#008B83", "#172B43", "#eb6834", "#5b6675"
COVER_TABEL_Y = 15.9 * 28.3465          # jarak dari tepi atas kertas ke tabel identitas di cover (15,9 cm, dalam pt)


def koma(v, d=2):
    """Koma desimal, titik ribuan, minus "−" (gaya laporan AGENTS.md)."""
    s = f"{abs(v):,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return ("−" + s) if v < 0 else s


def bias(b):
    return "[" + "; ".join(koma(x, 1) for x in b) + "]"


def penanda(teks):
    """Teks dalam [ ] dicetak oranye tebal, supaya bagian yang belum diisi terlihat."""
    return re.sub(r"\[([^\]]+)\]", rf'<font color="{ORANGE}"><b>[\1]</b></font>', escape(teks))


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
    meta = json.loads((PAKET / "sihedaf_v3_1.json").read_text())
    pt = PAKET / "sihedaf_v3_1.pt"
    assert hashlib.sha256(pt.read_bytes()).hexdigest() == meta["weights_sha256"], "checksum paket tidak cocok"
    contoh = json.loads((BUILD / "contoh.json").read_text())
    assert contoh["weights_sha256"] == meta["weights_sha256"], "contoh.json dibuat dari paket lain; jalankan ulang"
    assert contoh["class_bias"] == meta["class_bias"]
    for c in contoh["contoh"]:                       # contoh harus menampilkan kelas yang sesuai anotasinya
        assert c["keluaran"]["summary"]["class_name"].split()[0] == c["label_anotasi"].replace("N", "Normal"), c
    sys.path.insert(0, str(REPO / "v2_revisi"))
    from sihedaf_models import build_model, count_params
    model = build_model(meta["model_name"], **meta["model_config"])
    n_param = count_params(model)
    par = {nama: count_params(m) for nama, m in model.named_children()}      # per lapisan, untuk diagram arsitektur
    assert sum(par.values()) == n_param
    return meta, contoh, n_param, par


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

    sys.path.insert(0, str(HERE))
    import komponen as K

    meta, contoh, n_param, par = muat()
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
                             spaceAfter=4, keepWithNext=1),          # judul tidak boleh sendirian di dasar halaman
        "tbl": ParagraphStyle("tbl", fontName="Arial", fontSize=8.8, leading=11.6, textColor=ink),
        "tblh": ParagraphStyle("tblh", fontName="Arial-Bold", fontSize=8.8, leading=11.6, textColor=white),
        "bullet": ParagraphStyle("bullet", fontName="Arial", fontSize=10, leading=14.2, textColor=ink, leftIndent=14,
                                 bulletIndent=3, spaceAfter=2.5),
        "code": ParagraphStyle("code", fontName="Mono", fontSize=8, leading=10.2, textColor=ink, leftIndent=6,
                               backColor=HexColor("#f2f5f7"), borderPadding=(5, 6, 5, 6), spaceBefore=4,
                               spaceAfter=9),
        "listing": ParagraphStyle("listing", fontName="Mono", fontSize=6.7, leading=8.15, textColor=ink),
        "cov_t": ParagraphStyle("cov_t", fontName="Arial-Bold", fontSize=22, leading=28, textColor=ink,
                                alignment=TA_CENTER),
        "cov_s": ParagraphStyle("cov_s", fontName="Arial", fontSize=12.5, leading=17, textColor=HexColor(GRAY),
                                alignment=TA_CENTER),
        "cov_k": ParagraphStyle("cov_k", fontName="Arial-Bold", fontSize=10.5, leading=14, textColor=HexColor(TEAL),
                                alignment=TA_CENTER),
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

    W = A4[0] - 2 * 1.8 * cm
    cm_ = contoh["contoh"]
    cv = meta["cv_metrics"]
    lat = contoh["latensi"]
    lab = {int(k): v for k, v in meta["labels_map"].items()}
    pre = meta["preprocessing"]
    story = []

    # ── COVER ─────────────────────────────────────────────────────────────────────────────────────────────────────
    # Logo, pita judul, dan jejak EKG digambar langsung di kanvas (gambar_cover); di sini hanya tabel identitas.
    story += [Spacer(1, COVER_TABEL_Y - 1.7 * cm)]
    ident = [
        ["Judul ciptaan", penanda(IDENTITAS["judul"])],
        ["Jenis ciptaan", escape(IDENTITAS["jenis"])],
        ["Pencipta", "<br/>".join(penanda(p) for p in IDENTITAS["pencipta"])],
        ["Pemegang hak cipta", escape(IDENTITAS["pemegang"])],
        ["Unit pengusul", escape(IDENTITAS["unit"])],
        ["Alamat", escape(IDENTITAS["alamat"])],
        ["Tanggal dan tempat<br/>pertama kali diumumkan",
         f"{penanda(IDENTITAS['tanggal_publikasi'])}, {escape(IDENTITAS['tempat_publikasi'])}"],
        ["Bahasa pemrograman", escape(IDENTITAS["bahasa"])],
    ]
    t = tabel(ident, [4.6 * cm, W - 4.6 * cm - 1.6 * cm], head=False)
    t.hAlign = "CENTER"
    story += [t, NextPageTemplate("isi"), PageBreak()]

    # ── DAFTAR ISI ────────────────────────────────────────────────────────────────────────────────────────────────
    story += [P("Daftar isi", "h1")]
    isi = ["A. Manual penggunaan",
           "A.1 Deskripsi program", "A.2 Fitur", "A.3 Kebutuhan sistem", "A.4 Susunan file dan instalasi",
           "A.5 Alur kerja program", "A.6 Cara memakai", "A.7 Format keluaran", "A.8 Contoh keluaran",
           "A.9 Keluaran dua kelas (Normal vs AF/AFL)", "A.10 Penanganan status dan kesalahan",
           "A.11 Spesifikasi model dan kinerja", "A.12 Batasan pemakaian",
           "B. Kode sumber program"] + [f"B.{i + 1} {Path(p).name}" for i, (p, _) in enumerate(KODE)] + \
          [f"B.{len(KODE) + 1} Metadata paket model (sihedaf_v3_1.json)"]
    toc = ParagraphStyle("toc", parent=S["body"], leftIndent=16, spaceAfter=1.5)
    story += [Paragraph(f"<b>{escape(x)}</b>", S["body"]) if x[1:3] == ". " else Paragraph(escape(x), toc)
              for x in isi]
    sub_a = [x for x in isi if x.startswith("A.") and not x.startswith("A. ")]
    sub_b = [x for x in isi if x.startswith("B.") and not x.startswith("B. ")]
    # halaman pembatas: template "pembatasA" menggambar seluruh halaman; flowable-nya hanya pengisi
    story += [NextPageTemplate("pembatasA"), PageBreak(), Spacer(1, 1), NextPageTemplate("isi"), PageBreak()]

    # ── A. MANUAL ─────────────────────────────────────────────────────────────────────────────────────────────────
    story += [P("A.1 Deskripsi program", "h2")]
    story += [P(
        f"{escape(IDENTITAS['judul'].split(': ', 1)[0])} adalah program komputer untuk mendeteksi gangguan irama "
        "jantung <b>fibrilasi atrium (AFIB)</b> dan "
        "<b>flutter atrium (AFL)</b> dari rekaman elektrokardiogram (EKG) satu lead. Program menerima sinyal EKG mentah "
        "dari perangkat (atau deretan interval antar-detak), mendeteksi puncak gelombang R, menghitung interval "
        "antar-detak (IBI, <i>inter-beat interval</i>), lalu menggolongkan setiap potongan 10 detik ke dalam tiga kelas: "
        "<b>Normal</b>, <b>AFIB</b>, atau <b>AFL</b>. Hasilnya dikembalikan dalam format data terstruktur (JSON) yang "
        "dapat ditampilkan oleh aplikasi atau server."),
        P(f"Penggolongan dilakukan oleh jaringan saraf <b>{escape(meta['model_name'])}</b> berukuran kecil "
          f"({koma(n_param, 0)} parameter) yang membaca urutan interval antar-detak. Di antara semua model tiga kelas "
          "yang diuji tim dengan protokol evaluasi yang sama (termasuk BiGRU, TCN, InceptionTime, MiniRocket, XGBoost, "
          "dan SVM), tidak ada yang lebih baik dari model ini, sehingga model ini dipakai sebagai paket produksi."),
        P("Program ini dirancang untuk perangkat EKG wearable dengan laju sampel rendah (50 Hz) dan berjalan di CPU "
          "biasa tanpa GPU."),
        note("Catatan", "Program ini alat bantu skrining, <b>bukan</b> alat diagnosis medis. Hasil AFIB/AFL perlu "
                        "dikonfirmasi tenaga medis.")]

    story += [P("A.2 Fitur", "h2")]
    story += bullets([
        "Menerima sinyal EKG mentah dengan laju sampel berapa pun; sinyal diubah ke 50 Hz di dalam program, sama "
        "dengan kondisi saat model dilatih.",
        f"Detektor puncak R bergaya Pan-Tompkins yang tahan untuk 50 Hz (hingga 240 detak/menit).",
        f"Analisis per window {koma(pre['window_sec'], 0)} detik dengan pergeseran 5 detik, ditambah ringkasan "
        "seluruh rekaman.",
        "Pemeriksaan kualitas: window dengan detak terlalu sedikit atau interval tidak fisiologis dinyatakan "
        "<i>tidak terbaca</i>, bukan ditebak.",
        "Klasifikasi tiga kelas (Normal, AFIB, AFL) dengan probabilitas tiap kelas; dapat diringkas menjadi dua kelas "
        "(Normal vs AF/AFL).",
        "Paket model diverifikasi dengan checksum SHA-256 dan konstanta praproses; program menolak berjalan bila "
        "file model rusak, tertukar, atau tidak cocok.",
        "Bisa juga menerima deretan IBI (milidetik) langsung bila perangkat sudah menghitungnya.",
    ])

    story += [P("A.3 Kebutuhan sistem", "h2")]
    story += [tabel([
        ["Komponen", "Kebutuhan"],
        ["Sistem operasi", "Linux, Windows, atau macOS (program murni Python)"],
        ["Python", f"Python 3 (diuji dengan Python {lat['python']})"],
        ["Pustaka", f"numpy (diuji {lat['numpy']}), scipy (diuji {lat['scipy']}), torch (diuji "
                    f"{escape(lat['torch'].split('+')[0])}); torch versi CPU sudah cukup"],
        ["Perangkat keras", f"CPU biasa; GPU tidak diperlukan (diuji di {escape(lat['cpu'])})"],
        ["Masukan", "EKG satu lead (larik angka) beserta laju sampel aslinya, atau deretan IBI dalam milidetik"],
    ], [3.6 * cm, W - 3.6 * cm])]

    story += [P("A.4 Susunan file dan instalasi", "h2"),
              P("Program terdiri dari tiga file Python dan satu paket model (dua file). Salin ke satu folder:")]
    story += code(f"""
sihedaf/
├── hrv_core.py              praproses (deteksi R-peak, IBI, cek kualitas)
├── sihedaf_models.py        arsitektur jaringan saraf
├── predictor.py             kelas ECGPredictor (antarmuka utama)
└── model_export/
    ├── sihedaf_v3_1.pt      bobot model ({koma((PAKET / 'sihedaf_v3_1.pt').stat().st_size / 1024, 1)} KB)
    └── sihedaf_v3_1.json    metadata: konfigurasi, normalisasi, bias kelas, checksum
""", "text", label="Susunan folder")
    story += [P("Pasang pustaka yang dibutuhkan:")]
    story += code("pip install numpy scipy torch --index-url https://download.pytorch.org/whl/cpu", "bash",
                  label="Terminal", info="torch versi CPU")

    story += [P("A.5 Alur kerja program", "h2"),
              P("Setiap pemanggilan <font name='Mono'>predict_ecg</font> menjalankan delapan langkah berikut. "
                "Gambar 1 merangkum apa yang terjadi dari sinyal mentah sampai keputusan."), Spacer(1, 4)]
    langkah = [
        ("Resampling", "sampel", TEAL, f"Sinyal diubah ke {pre['fs_device']} Hz (polifase, anti-aliasing)."),
        ("Puncak R", "puncak", TEAL, "Bandpass 5–15 Hz, energi turunan, ambang adaptif; jarak minimum 250 ms."),
        ("Interval (IBI)", "ibi", TEAL, "Selisih waktu puncak R berurutan, dalam milidetik."),
        ("Window", "window", TEAL, f"Potongan {koma(pre['window_sec'], 0)} s, bergeser 5 s."),
        ("Cek kualitas", "cek", TEAL, f"Valid bila ≥ {pre['min_ibi']} IBI dan ≤ {pre['max_outliers']} IBI di luar "
                                       f"{koma(pre['ibi_min_ms'], 0)}–{koma(pre['ibi_max_ms'], 0)} ms."),
        ("Sekuens", "sekuens", NAVY, f"≤ {pre['max_beats']} detak × [IBI, ΔIBI], dinormalisasi, dengan mask."),
        ("Klasifikasi", "jaringan", NAVY, f"{meta['model_name']} ({koma(n_param, 0)} parameter) + bias kelas."),
        ("Ringkasan", "kelas", NAVY, "Rata-rata probabilitas window valid → kelas, keyakinan, detak."),
    ]
    story += [K.DiagramAlur([dict(judul=j, ikon=i, warna=w, isi=t) for j, i, w, t in langkah], W,
                            legenda=[(TEAL, "langkah 1–5: hrv_core.py (praproses)"),
                                     (NAVY, "langkah 6–8: predictor.py (model dan keluaran)")]),
              Spacer(1, 4),
              P("Gambar 1. Alur kerja program dari sinyal EKG mentah sampai keputusan Normal, AFIB, atau AFL. "
                "Window yang gagal di langkah 5 dilaporkan sebagai <i>tidak terbaca</i>, tidak diteruskan ke model.",
                "small")]

    story += [P("A.6 Cara memakai", "h2"),
              P("Muat paket <b>sekali</b> saat program atau server mulai, lalu panggil untuk setiap rekaman:")]
    story += code("""
from predictor import ECGPredictor

P = ECGPredictor("model_export", name="sihedaf_v3_1")   # muat sekali

hasil = P.predict_ecg(sinyal_ekg, fs=fs_perangkat)     # sinyal mentah 1-D + laju sampel ASLI
print(hasil["summary"]["class_name"], hasil["summary"]["confidence"])

hasil = P.predict_ibi([800, 810, 790, 805, 800, 795, 810])   # bila perangkat mengirim IBI (ms)
""", label="Python", info="contoh pemakaian")
    story += [P("Parameter <font name='Mono'>predict_ecg(ecg, fs, stride_sec=5.0)</font>: "
                "<font name='Mono'>ecg</font> larik satu dimensi (satuan bebas, mis. mV), "
                "<font name='Mono'>fs</font> laju sampel asli perangkat dalam Hz, "
                "<font name='Mono'>stride_sec</font> pergeseran window dalam detik."),
              note("Penting", "Jangan me-resample sinyal sendiri; program melakukannya dengan cara yang sama seperti "
                              "saat model dilatih. Untuk <font name='Mono'>predict_ibi</font>, IBI harus dalam "
                              "<b>milidetik</b> (mis. 800, bukan 0,8) dan mewakili satu window (±10 detik).", ORANGE)]

    story += [P("A.7 Format keluaran", "h2"),
              P("<font name='Mono'>predict_ecg</font> mengembalikan kamus dengan dua bagian: "
                "<font name='Mono'>summary</font> (ringkasan seluruh rekaman) dan "
                "<font name='Mono'>windows</font> (hasil tiap window 10 s, urut waktu).")]
    story += [tabel([
        ["Kolom", "Arti"],
        ["status", "\"ok\" atau \"tidak_terbaca\""],
        ["class_id / class_name", f"0 = {lab[0]}, 1 = {lab[1]}, 2 = {lab[2]}"],
        ["confidence", "Probabilitas kelas terpilih (0–1)"],
        ["probabilities", "Probabilitas ketiga kelas (jumlahnya 1)"],
        ["start_sec", "(per window) awal window dalam detik"],
        ["reason", "(bila tidak terbaca) alasan penolakan, mis. \"2 IBI di luar 300–2000 ms\""],
        ["duration_sec, n_rpeaks, heart_rate_bpm", "(ringkasan) durasi rekaman, jumlah puncak R, detak rata-rata"],
        ["n_windows, n_windows_valid", "(ringkasan) jumlah window dan jumlah window yang terbaca"],
    ], [5.2 * cm, W - 5.2 * cm])]

    # contoh keluaran
    c_afl = next(c for c in cm_ if c["label_anotasi"] == "AFL")
    ring = dict(c_afl["keluaran"]["summary"])
    ring["probabilities"] = {k: round(v, 3) for k, v in ring["probabilities"].items()}
    ring["confidence"] = round(ring["confidence"], 3)
    w0 = dict(c_afl["keluaran"]["windows"][0])
    w0["probabilities"] = {k: round(v, 3) for k, v in w0["probabilities"].items()}
    w0["confidence"] = round(w0["confidence"], 3)
    teks_json = json.dumps({"summary": ring, "windows": [w0, "… (10 window lainnya)"]}, indent=2,
                           ensure_ascii=False)
    story += [P("A.8 Contoh keluaran", "h2"),
              P(f"Program dijalankan apa adanya pada tiga potongan 60 detik dari MIT-BIH Atrial Fibrillation Database "
                f"(PhysioNet), masing-masing dari tengah episode terpanjang tiap jenis irama. Sinyal asli "
                f"{koma(cm_[0]['fs_asli'], 0)} Hz diubah program ke 50 Hz. Gambar 2 memperlihatkan 20 detik pertama, "
                "waktu puncak R yang terdeteksi (segitiga), dan keputusan dua window pertama."),
              Image(str(BUILD / "contoh_ekg.png"), width=W, height=W * 1040 / 1440),
              P("Gambar 2. Keluaran program pada tiga contoh irama. Warna batang: hijau = Normal, oranye = AFIB, "
                "biru = AFL. Contoh ini memperlihatkan cara kerja dan format keluaran, bukan bukti kinerja "
                "(kinerja ada di A.11).", "small")]
    story += [tabel([["Rekaman", "Anotasi dokter", "Keluaran ringkasan", "Keyakinan", "Detak (bpm)",
                      "Window terbaca"]] +
                    [[c["rekaman"], c["label_anotasi"], escape(c["keluaran"]["summary"]["class_name"]),
                      koma(c["keluaran"]["summary"]["confidence"]), koma(c["keluaran"]["summary"]["heart_rate_bpm"], 1),
                      f"{c['keluaran']['summary']['n_windows_valid']} dari {c['keluaran']['summary']['n_windows']}"]
                     for c in cm_],
                    [2.0 * cm, 2.6 * cm, 4.6 * cm, 2.2 * cm, 2.2 * cm, W - 13.6 * cm])]
    story += [Spacer(1, 6), P(f"Keluaran JSON untuk rekaman {c_afl['rekaman']} (dipersingkat):")]
    story += code(teks_json, "json", label="JSON", info=f"predict_ecg, rekaman {c_afl['rekaman']}")
    story += [P(f"Contoh <font name='Mono'>predict_ibi</font>: IBI [800, 810, 790, 805, 800, 795, 810] ms → "
                f"<b>{escape(contoh['predict_ibi_normal']['class_name'])}</b> (keyakinan "
                f"{koma(contoh['predict_ibi_normal']['confidence'])}). Waktu proses di CPU "
                f"{escape(lat['cpu'])}: {koma(lat['ms_per_panggilan_60s'], 1)} ms untuk satu rekaman 60 detik "
                f"({koma(lat['ms_per_window'], 2)} ms per window), termasuk deteksi puncak R.")]

    story += [P("A.9 Keluaran dua kelas (Normal vs AF/AFL)", "h2"),
              P("Bila aplikasi hanya membutuhkan peringatan \"ada AF atau tidak\", gabungkan AFIB dan AFL "
                "<b>setelah</b> keputusan tiga kelas: AF/AFL bila <font name='Mono'>class_id</font> 1 atau 2."),
              note("Penting", "Jangan membuat ambang baru dari jumlah probabilitas AFIB + AFL. Cara itu kehilangan "
                              "koreksi bias kelas AFL dan menaikkan alarm palsu pada irama normal yang teratur.",
                   ORANGE)]
    story += code('''
def ke_dua_kelas(hasil):
    """Keluaran tiga kelas (summary atau satu window) -> dua kelas."""
    if hasil["status"] != "ok":
        return hasil
    af = hasil["class_id"] in (1, 2)                 # keputusan tetap dari tiga kelas
    p = list(hasil["probabilities"].values())
    return {"status": "ok", "class_name": "AF/AFL" if af else "Normal",
            "p_af_afl": p[1] + p[2]}                  # informasi tambahan, bukan dasar keputusan
''', label="Python", info="di sisi aplikasi")

    story += [P("A.10 Penanganan status dan kesalahan", "h2")]
    story += [tabel([
        ["Kondisi", "Perilaku program", "Yang dilakukan aplikasi"],
        ["Sinyal terbaca", "status \"ok\" + kelas dan probabilitas", "Tampilkan hasil"],
        ["Window dengan detak terlalu sedikit atau IBI tidak fisiologis",
         f"status \"tidak_terbaca\" + reason (contoh: \"{escape(contoh['predict_ibi_tidak_terbaca']['reason'])}\")",
         "Tampilkan \"sinyal tidak terbaca\"; jangan diganti tebakan"],
        ["Semua window tidak terbaca", "summary.status = \"tidak_terbaca\"", "Minta pengukuran ulang"],
        ["IBI dikirim dalam detik", "ValueError: \"" + escape(contoh["predict_ibi_detik"].split(": ", 1)[1]) + "\"",
         "Perbaiki satuan di sisi pengirim"],
        ["File model hilang, checksum salah, atau konstanta praproses berbeda",
         "Exception saat ECGPredictor(...) dibuat", "Server gagal mulai (disengaja); periksa file paket"],
    ], [4.6 * cm, 6.0 * cm, W - 10.6 * cm])]

    story += [P("A.11 Spesifikasi model dan kinerja", "h2")]
    mc = meta["model_config"]
    tr = meta["training"]

    def m_ci(k):
        v = cv[k]
        return f"{koma(v['nilai'], 3)} [{koma(v['ci95'][0], 2)}–{koma(v['ci95'][1], 2)}]"

    def ci(k):
        return f"IK 95%: {koma(cv[k]['ci95'][0], 2)}–{koma(cv[k]['ci95'][1], 2)}"

    story += [K.KartuAngka([
        (koma(cv["Macro-F1"]["nilai"], 3), "MACRO-F1 (3 KELAS)", ci("Macro-F1"), TEAL),
        (koma(cv["AFIB F1"]["nilai"], 3), "F1 AFIB", ci("AFIB F1"), ORANGE),
        (koma(cv["AFL F1"]["nilai"], 3), "F1 AFL", ci("AFL F1"), K.BLUE),
        (koma(n_param, 0), "PARAMETER", "model berukuran kecil", NAVY),
        (f"{koma(lat['ms_per_window'], 2)} ms", "PER WINDOW (CPU)", "termasuk deteksi R", K.GREEN),
    ], W), Spacer(1, 10)]
    nb, dm, nc = pre["max_beats"], mc["d_model"], mc["num_classes"]
    lap = [
        ("Masukan", "urutan [IBI, ΔIBI] ternormalisasi + mask detak valid", f"{nb} × 2", "–", False),
        ("Embedding linear", f"2 → {dm} fitur per detak", f"{nb} × {dm}", koma(par["embedding"], 0), False),
        ("Positional encoding", "posisi detak (sinus–kosinus), tanpa parameter latih", f"{nb} × {dm}",
         koma(par["pos_enc"], 0), False),
        ("Encoder transformer", f"1 lapis, {mc['nhead']} head self-attention, feed-forward {mc['dim_ff']} (GELU)",
         f"{nb} × {dm}", koma(par["encoder"], 0), True),
        ("Rata-rata bermask", "dirata-rata hanya pada detak valid", f"{dm}", "0", False),
        ("Linear keluaran", f"{dm} → {nc} skor kelas", f"{nc}", koma(par["fc"], 0), False),
        ("Bias kelas + softmax", f"log-softmax + {bias(meta['class_bias'])} → probabilitas", f"{nc}", "–", False),
    ]
    story += [KeepTogether([K.DiagramArsitektur(lap, W), Spacer(1, 4),
                            P(f"Gambar 3. Arsitektur {meta['model_name']}. Lapisan berwarna memuat sebagian besar "
                              f"parameter ({koma(100 * par['encoder'] / n_param, 0)}%). Ukuran keluaran untuk satu "
                              f"window: {nb} detak × {dm} fitur.", "small")]), Spacer(1, 6)]
    story += [tabel([
        ["Butir", "Nilai"],
        ["Arsitektur", f"{meta['model_name']}: 1 lapis encoder transformer, d_model {mc['d_model']}, "
                       f"{mc['nhead']} head, feed-forward {mc['dim_ff']}; {koma(n_param, 0)} parameter"],
        ["Data latih", f"MIT-BIH Atrial Fibrillation Database (PhysioNet), {len(tr['records'])} pasien, disimulasikan "
                       f"ke 50 Hz; {koma(tr['n_windows'], 0)} window"],
        ["Bias kelas", f"{bias(meta['class_bias'])} untuk [Normal; AFIB; AFL], dipilih dengan validasi silang "
                       "pasien"],
        ["Macro-F1 (3 kelas)", m_ci("Macro-F1")],
        ["F1 AFIB", m_ci("AFIB F1")],
        ["F1 AFL", m_ci("AFL F1")],
        ["Recall Normal", m_ci("Normal R")],
        ["Checksum bobot (SHA-256)", f"<font name='Mono' size='7.5'>{meta['weights_sha256']}</font>"],
    ], [4.2 * cm, W - 4.2 * cm])]
    story += [P("Kinerja diukur dengan validasi silang per pasien (5 ulangan × 5 fold): pasien yang diuji tidak "
                "pernah ikut dilatih. Angka dalam kurung adalah interval kepercayaan 95% dari bootstrap pasien. "
                "Pengujian memakai data publik, belum data perangkat yang dilabeli dokter.", "small")]

    story += [P("A.12 Batasan pemakaian", "h2")]
    story += [note("Perhatian", bullets([
        "Program ini alat bantu skrining, bukan alat diagnosis. Hasil AFIB/AFL perlu dikonfirmasi tenaga medis.",
        "Detak cepat yang teratur (sinus takikardia, mis. saat olahraga, sekitar 115 detak/menit ke atas) dapat "
        "dilaporkan sebagai AFIB/AFL, karena data latih hampir tidak memuat irama normal yang cepat. Tampilkan hasil "
        "pada keadaan ini sebagai \"perlu dicek\".",
        "Deteksi AFL masih lemah dan sangat bervariasi antar pasien (lihat interval F1 AFL di A.11); hasil AFL "
        "sebaiknya ditampilkan sebagai indikasi.",
        "Sinyal dengan banyak derau gerak dapat memicu window tidak terbaca atau keputusan keliru.",
    ]), ORANGE)]
    story += [NextPageTemplate("pembatasB"), PageBreak(), Spacer(1, 1), NextPageTemplate("isi"), PageBreak()]

    # ── B. KODE SUMBER ────────────────────────────────────────────────────────────────────────────────────────────
    story += [P("Berikut kode sumber lengkap program, dicetak apa adanya dengan nomor baris dan pewarnaan sintaks. "
                "Ketiga file berada di satu folder dan saling mengimpor (<font name='Mono'>predictor.py</font> → "
                "<font name='Mono'>hrv_core.py</font>, <font name='Mono'>sihedaf_models.py</font>).")]
    story += [tabel([["File", "Baris", "Peran"]] +
                    [[f"<font name='Mono'>{Path(p).name}</font>",
                      str(len((REPO / p).read_text().splitlines())), escape(r)] for p, r in KODE],
                    [3.6 * cm, 1.4 * cm, W - 5.0 * cm])]
    for i, (p, peran) in enumerate(KODE):
        src = (REPO / p).read_text()
        story += [CondPageBreak(5 * cm), P(f"B.{i + 1} {Path(p).name}", "h2"), P(escape(peran), "small")]
        story += K.kode(src, "python", W, label=Path(p).name, info=f"{len(src.splitlines())} baris · Python",
                        nomor=True, ukuran=6.6)
    js = (PAKET / "sihedaf_v3_1.json").read_text()
    story += [CondPageBreak(5 * cm), P(f"B.{len(KODE) + 1} Metadata paket model (sihedaf_v3_1.json)", "h2"),
              P("Dibaca predictor.py saat program mulai. Bobot model (file .pt) berupa data biner dan tidak dicetak; "
                "keasliannya dijamin oleh checksum SHA-256 di metadata ini.", "small")]
    story += K.kode(js, "json", W, label="model_export/sihedaf_v3_1.json", info=f"{len(js.splitlines())} baris · JSON",
                    nomor=True, ukuran=6.6)

    # ── halaman: header + footer "Halaman x dari y" ──────────────────────────────────────────────────────────────
    class NomorCanvas(rl_canvas.Canvas):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            self._hal = []
            self._tanpa_header = False             # diset gambar_pembatas untuk halaman pembatas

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
                    self.drawString(1.8 * cm, A4[1] - 1.1 * cm, f"{IDENTITAS['judul'].split(': ', 1)[0]} — manual penggunaan dan kode sumber program")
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
        # daftar subbagian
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
            c.drawString(xx + 1.0 * cm, yy, teks)
        c.restoreState()

    def gambar_cover(c, _doc):
        """Cover: baris logo → pita judul navy dengan jejak EKG → (tabel identitas dari story) → kaki halaman."""
        Wp, Hp = A4
        c.saveState()
        # garis aksen atas
        c.setFillColor(HexColor(TEAL))
        c.rect(0, Hp - 0.35 * cm, Wp, 0.35 * cm, stroke=0, fill=1)

        # baris logo: Telkom University | HUMIC
        y_logo, h_logo = Hp - 4.1 * cm, 2.9 * cm
        telu = HERE / "aset/logo_telkom_university.png"
        humic = HERE / "aset/logo_humic.png"
        w_telu = h_logo * 900 / 1098
        h_humic = 2.0 * cm
        teks_humic = ["HUMIC", "Human Centric Engineering", "Research Center"]
        w_teks = max(c.stringWidth(teks_humic[0], "Arial-Bold", 17), c.stringWidth(teks_humic[1], "Arial", 9.5))
        if humic.exists():
            from reportlab.lib.utils import ImageReader
            iw, ih = ImageReader(str(humic)).getSize()
            w_humic = h_humic * iw / ih
        w_grup = w_telu + 1.6 * cm + (w_humic + 0.35 * cm if humic.exists() else 0) + w_teks
        x = (Wp - w_grup) / 2
        c.drawImage(str(telu), x, y_logo, width=w_telu, height=h_logo, mask="auto")
        x += w_telu + 0.8 * cm
        c.setStrokeColor(HexColor("#c9d1d9"))
        c.setLineWidth(0.9)
        c.line(x, y_logo + 0.15 * cm, x, y_logo + h_logo - 0.15 * cm)
        x += 0.8 * cm
        y_mid = y_logo + h_logo / 2
        if humic.exists():
            c.drawImage(str(humic), x, y_mid - h_humic / 2, width=w_humic, height=h_humic, mask="auto")
            x += w_humic + 0.35 * cm
        c.setFillColor(HexColor(NAVY))
        c.setFont("Arial-Bold", 17)
        c.drawString(x, y_mid + 0.25 * cm, teks_humic[0])
        c.setFillColor(HexColor(GRAY))
        c.setFont("Arial", 9.5)
        c.drawString(x, y_mid - 0.3 * cm, teks_humic[1])
        c.drawString(x, y_mid - 0.72 * cm, teks_humic[2])

        # pita judul
        y1, y0 = Hp - 5.4 * cm, Hp - 14.6 * cm
        c.setFillColor(HexColor(NAVY))
        c.rect(0, y0, Wp, y1 - y0, stroke=0, fill=1)
        c.setFillColor(HexColor(TEAL))
        c.rect(0, y0, Wp, 0.18 * cm, stroke=0, fill=1)
        cx = Wp / 2
        c.setFillColor(HexColor("#5fd3c9"))
        c.setFont("Arial-Bold", 10)
        lab = "PROGRAM KOMPUTER"
        c.drawCentredString(cx, y1 - 1.75 * cm, lab)
        c.setFillColor(white)
        c.setFont("Arial-Bold", 44)
        c.drawCentredString(cx, y1 - 3.4 * cm, IDENTITAS["judul"].split(": ", 1)[0])
        c.setFont("Arial", 14)
        sub = IDENTITAS["judul"].split(": ", 1)[-1]
        potong = sub.find(" dari ")
        baris = [sub[:potong], sub[potong + 1:]] if potong > 0 else [sub]
        for k, b in enumerate(baris):
            c.drawCentredString(cx, y1 - 4.4 * cm - k * 0.62 * cm, b)

        jejak_ekg(c, y0 + 1.25 * cm)

        # kaki halaman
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
    kode_judul = IDENTITAS["judul"].split(": ", 1)[0]
    templat = [
        PageTemplate("cover", [frame], onPage=gambar_cover),
        PageTemplate("isi", [frame]),
        PageTemplate("pembatasA", [frame], onPage=lambda c, d: gambar_pembatas(
            c, "A", "Manual Penggunaan",
            f"Cara memasang, menjalankan, dan membaca keluaran {kode_judul}, beserta alur kerja, arsitektur model, "
            "kinerja, dan batasan pemakaiannya.", sub_a)),
        PageTemplate("pembatasB", [frame], onPage=lambda c, d: gambar_pembatas(
            c, "B", "Kode Sumber Program",
            f"Kode sumber lengkap {kode_judul} dalam bahasa Python, dicetak apa adanya dengan nomor baris, serta "
            "metadata paket model.", sub_b)),
    ]
    doc = BaseDocTemplate(str(OUT), pagesize=A4, pageTemplates=templat,
                          title=f"{kode_judul} — manual penggunaan dan kode sumber program",
                          author=IDENTITAS["pemegang"], subject=IDENTITAS["judul"])
    doc.build(story, canvasmaker=NomorCanvas)
    if not (HERE / "aset/logo_humic.png").exists():
        print("CATATAN: aset/logo_humic.png tidak ada; cover hanya memakai teks HUMIC")
    ukuran = OUT.stat().st_size / 1e6
    assert ukuran < 20, f"PDF {ukuran:.1f} MB melebihi batas DJKI 20 MB"
    belum = [k for k, v in IDENTITAS.items() if isinstance(v, str) and "[" in v] + \
            (["pencipta"] if any("[" in p for p in IDENTITAS["pencipta"]) else [])
    print(f"PDF → {OUT.relative_to(REPO)} ({ukuran:.2f} MB, dibuat {date.today().isoformat()})")
    if belum:
        print("PERHATIAN: IDENTITAS belum lengkap:", ", ".join(belum))


if __name__ == "__main__":
    build()
