"""
build_manual.py — merakit "contoh ciptaan" HKI program komputer SIHEDAF-Web (cover, manual penggunaan dengan
tangkapan layar, dan kode sumber inti). Format dan gaya sama dengan hki/sihedaf_v3_1/ (SIHEDAF-MT).

Dua tahap:
  python hki/sihedaf_web/ambil_layar.py --web ../WrapSihedaf-web     # stack web berjalan → aset/layar/*.png
  python hki/sihedaf_web/build_manual.py --web ../WrapSihedaf-web    # PDF dari tangkapan layar + file monorepo

Kode web ada di branch `web` (tanpa riwayat bersama dengan main), jadi monorepo-nya dibaca dari folder terpisah:
`--web`, env SIHEDAF_WEB, atau bawaan ../WrapSihedaf-web (worktree branch web di sebelah repo ini). Semua angka
(durasi rekam, laju sampel, ambang kualitas, bias model, checksum, jumlah baris) dibaca dari file monorepo, bukan
diketik ulang. Isi IDENTITAS sebelum diserahkan ke BTP (teks dalam [ ] masih kosong).
"""
import argparse
import ast
import contextlib
import hashlib
import json
import math
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
MT = HERE.parent / "sihedaf_v3_1"                       # komponen desain & logo dipakai bersama dengan HKI SIHEDAF-MT
sys.path.insert(0, str(REPO / "tools"))
sys.path.insert(0, str(MT))
from report_fonts import font_path  # noqa: E402

BUILD = HERE / "_build"
OUT = HERE / "sihedaf_web.pdf"
LAYAR = HERE / "aset/layar"
# Penyesuaian letak bulatan penanda (nomor → posisi) bila letak bawaan dari ambil_layar.py menutupi teks
ATUR_PENANDA = {
    "05_dashboard_awal": {1: "kanan-dalam"},      # menu selebar sidebar: bulatan di dalam sidebar, bukan di judul
    "03_masuk": {1: "kiri"},                      # "Lupa kata sandi?" menempel di tepi kanan potongan
}
# Potongan dipersempit (piksel CSS tiap sisi) bila jarak bawaan ikut memuat secuil latar di sekitar elemen
ATUR_POTONG = {"10b_riwayat_kalender": 10, "13b_ukuran_teks": 7}

IDENTITAS = {
    # Pola judul tim: "SIHEDAF-<kode>: ...". Web = aplikasi pemantauan yang memakai paket SIHEDAF-MT v3.1.
    "judul": "SIHEDAF-Web: Aplikasi Web Pemantauan Irama Jantung dan Deteksi Fibrilasi Atrium dari Wristband PPG",
    "jenis": "Karya Lainnya – Program Komputer",
    "pencipta": ["[nama pencipta 1]", "[nama pencipta 2]"],
    "pemegang": "Universitas Telkom",
    "unit": "Research Center Human Centric Engineering (HUMIC), Universitas Telkom",
    "alamat": "Jl. Telekomunikasi No. 1, Terusan Buah Batu, Bandung 40257, Jawa Barat",
    "tanggal_publikasi": "[tanggal pertama kali diumumkan]",
    "tempat_publikasi": "Bandung, Indonesia",
    "bahasa": "TypeScript, JavaScript (Node.js), Python 3",
}

# Kode sumber yang dicetak utuh di bagian B (path relatif monorepo, bahasa pygments, peran)
KODE = [
    ("services/measurement-service/src/routes/iot.js", "javascript",
     "Protokol wristband: poll tugas rekam, terima potongan PPG, selesaikan rekaman"),
    ("services/measurement-service/src/routes/measurement.js", "javascript",
     "API pengguna: ikat wristband, mulai/hentikan monitoring, hasil terakhir, riwayat, sinyal"),
    ("services/measurement-service/src/finalize.js", "javascript",
     "Menutup sesi rekam: memanggil layanan AI, menyimpan hasil, mengirim notifikasi"),
    ("services/measurement-service/src/analysis.js", "javascript",
     "Menerjemahkan jawaban AI menjadi kelas hasil, label, keyakinan, dan notifikasi"),
    ("services/ai-service/app/main.py", "python", "Layanan AI (FastAPI): memuat paket model, endpoint /predict"),
    ("services/ai-service/app/inference.py", "python",
     "Analisis rekaman: window 10 s, cek kualitas, model SIHEDAF v3.1, ringkasan, peringatan"),
    ("services/ai-service/app/ppg.py", "python", "Deteksi denyut dan gerbang kualitas sinyal PPG"),
    ("frontend/src/components/dashboard/ResultKind.ts", "typescript",
     "Satu-satunya sumber arti hasil di antarmuka (normal, AF, AFL, terlalu singkat, tidak tersedia)"),
    ("gateway/nginx.conf", "nginx", "API gateway: pembagian rute ke tiap layanan"),
    ("docker-compose.yml", "yaml", "Susunan layanan untuk menjalankan seluruh sistem"),
]

TEAL, NAVY, ORANGE, GRAY = "#008B83", "#172B43", "#eb6834", "#5b6675"
BLUE, GREEN = "#2a78d6", "#1baf7a"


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


# ── data dari monorepo web ────────────────────────────────────────────────────────────────────────────────────────
def _git(web, *args):
    return subprocess.run(["git", "-C", str(web), *args], capture_output=True, text=True, check=True).stdout.strip()


def _konstanta(path, nama):
    """Nilai konstanta tingkat modul di file Python (dibaca dengan ast, tanpa mengimpor modul)."""
    for node in ast.parse(path.read_text()).body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == nama for t in node.targets):
            return ast.literal_eval(node.value)
    raise KeyError(f"{nama} tidak ada di {path}")


def _bawaan_compose(teks, nama):
    m = re.search(r"\$\{" + nama + r":-([^}]*)\}", teks)
    assert m, f"{nama} tidak ada di docker-compose.yml"
    return m.group(1)


def _bawaan_js(teks, nama):
    m = re.search(r'num\("' + nama + r'",\s*([\d_]+)\)', teks)
    assert m, f"{nama} tidak ada di config.js"
    return int(m.group(1).replace("_", ""))


def muat(web: Path):
    assert (web / "services/ai-service").is_dir(), f"{web} bukan monorepo web (branch web)"
    info = {"web": web, "commit": _git(web, "rev-parse", "HEAD"), "cabang": _git(web, "rev-parse", "--abbrev-ref", "HEAD"),
            "tanggal_commit": _git(web, "log", "-1", "--format=%cs"),
            "berubah": [b[3:] for b in _git(web, "status", "--porcelain").splitlines() if b.strip()]}
    paket = web / "services/ai-service/sihedaf/model_export"
    meta = json.loads((paket / "sihedaf_v3_1.json").read_text())
    assert hashlib.sha256((paket / "sihedaf_v3_1.pt").read_bytes()).hexdigest() == meta["weights_sha256"], \
        "checksum paket model di monorepo web tidak cocok"
    # paket di web harus sama dengan paket produksi aktif di repo riset ini
    asli = json.loads((REPO / "v3.1_kalibrasi_produksi/model_export/sihedaf_v3_1.json").read_text())
    assert asli["weights_sha256"] == meta["weights_sha256"] and asli["class_bias"] == meta["class_bias"], \
        "paket v3.1 di monorepo web berbeda dengan v3.1_kalibrasi_produksi"
    info["meta"] = meta

    compose = (web / "docker-compose.yml").read_text()
    cfg = (web / "services/measurement-service/src/config.js").read_text()
    info["fs"] = int(_bawaan_compose(compose, "DEVICE_SAMPLING_RATE"))
    info["rekam_s"] = int(_bawaan_compose(compose, "MAX_RECORDING_SECONDS"))
    info["timeout_s"] = int(_bawaan_compose(compose, "MEASUREMENT_TIMEOUT_SECONDS"))
    info["min_valid"] = float(_bawaan_compose(compose, "AI_MIN_VALID_FRACTION"))
    info["port_fe"] = _bawaan_compose(compose, "FRONTEND_PORT")
    info["port_gw"] = _bawaan_compose(compose, "GATEWAY_PORT")
    info["port_mail"] = _bawaan_compose(compose, "MAILPIT_PORT")
    info["min_sampel"] = _bawaan_js(cfg, "MIN_ANALYSABLE_SAMPLES")
    info["maks_chunk"] = _bawaan_js(cfg, "MAX_CHUNK_SAMPLES")
    info["stale_s"] = _bawaan_js(cfg, "DEVICE_STALE_SECONDS")
    ppg = web / "services/ai-service/app/ppg.py"
    inf = web / "services/ai-service/app/inference.py"
    info["band"] = _konstanta(ppg, "MIN_BAND_RATIO")
    info["korelasi"] = _konstanta(ppg, "MIN_TEMPLATE_CORR")
    info["jarak_min"] = _konstanta(ppg, "MIN_DISTANCE_SEC")
    info["takikardia"] = _konstanta(inf, "TACHY_BPM")
    info["cv_teratur"] = _konstanta(inf, "REGULAR_CV")
    hrv = web / "services/ai-service/sihedaf/hrv_core.py"
    info["window_s"] = _konstanta(hrv, "WINDOW_SEC")
    info["max_beats"] = _konstanta(hrv, "MAX_BEATS")
    assert info["fs"] == meta["preprocessing"]["fs_device"], "laju sampel perangkat ≠ laju sampel model"

    # ukuran program per bagian (file yang dilacak git, tanpa paket model biner)
    files = _git(web, "ls-files").splitlines()
    kode_ext = (".ts", ".tsx", ".js", ".mjs", ".py", ".css", ".sql", ".sh", ".conf", ".yml")
    bagian = [("frontend/", "Antarmuka web (Next.js, TypeScript)"),
              ("services/auth-service/", "Layanan akun (Node.js)"),
              ("services/measurement-service/", "Layanan pengukuran dan wristband (Node.js)"),
              ("services/notification-service/", "Layanan notifikasi (Node.js)"),
              ("services/common/", "Kode bersama layanan Node.js"),
              ("services/ai-service/app/", "Layanan AI (Python, FastAPI)"),
              ("services/ai-service/sihedaf/", "Paket model SIHEDAF v3.1 (Python + bobot)"),
              ("gateway/", "API gateway (nginx)"),
              ("infra/", "Inisialisasi basis data"),
              ("tools/", "Simulator wristband (Python)"),
              ("scripts/", "Skrip penyiapan dan uji")]
    ukuran = []
    for awal, peran in bagian:
        fs_ = [f for f in files if f.startswith(awal)]
        baris = sum(len((web / f).read_text(errors="ignore").splitlines()) for f in fs_ if f.endswith(kode_ext))
        ukuran.append((awal.rstrip("/"), peran, len(fs_), baris))
    info["ukuran"] = ukuran
    info["n_file"] = len(files)
    info["n_baris"] = sum(len((web / f).read_text(errors="ignore").splitlines()) for f in files if f.endswith(kode_ext))
    return info


def muat_layar():
    """Daftar tangkapan layar + metadata potongan/penanda dari ambil_layar.py (aset/layar/layar.json)."""
    meta = json.loads((LAYAR / "layar.json").read_text())
    for nama in meta:
        assert (LAYAR / f"{nama}.png").exists(), f"{nama}.png hilang; jalankan ambil_layar.py"
    return meta


def penanda_png(n, warna):
    """Bulatan nomor kecil untuk dirujuk di teks (gambar inline Paragraph)."""
    from PIL import Image as PILImage, ImageDraw, ImageFont
    out = BUILD / "penanda"
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{n}.png"
    r = 60
    im = PILImage.new("RGBA", (2 * r, 2 * r), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=warna)
    d.text((r, r + 2), str(n), fill="white", font=ImageFont.truetype(font_path("bold"), 78), anchor="mm")
    im.save(path)
    return path


def olah_layar(nama, ml, pt_per_px, warna):
    """PNG → potong ke kotak `potong` → bulatan nomor di elemen `penanda` → JPEG (±220 dpi di PDF).
    pt_per_px = ukuran satu piksel CSS di PDF (pt), supaya bulatan berdiameter sama (±12 pt) di semua gambar."""
    from PIL import Image as PILImage, ImageDraw, ImageFont
    im = PILImage.open(LAYAR / f"{nama}.png").convert("RGB")
    sk = im.width / ml["lebar"]                                   # piksel gambar per piksel CSS
    x0 = y0 = 0.0
    if ml["potong"]:
        x, y, w, h = ml["potong"]
        d_ = ATUR_POTONG.get(nama, 0)
        x, y, w, h = x + d_, y + d_, w - 2 * d_, h - 2 * d_
        x0, y0 = max(0.0, x), max(0.0, y)
        x1, y1 = min(ml["lebar"], x + w), min(ml["tinggi"], y + h)
        im = im.crop((round(x0 * sk), round(y0 * sk), round(x1 * sk), round(y1 * sk)))
    d = ImageDraw.Draw(im)
    r = 6.0 / pt_per_px * sk
    huruf = ImageFont.truetype(font_path("bold"), round(r * 1.25))
    for i, pn in enumerate(ml["penanda"], 1):
        posisi = ATUR_PENANDA.get(nama, {}).get(i, pn["posisi"])
        x, y, w, h = pn["kotak"]
        x, y, w, h = (x - x0) * sk, (y - y0) * sk, w * sk, h * sk
        jarak = r * 0.55
        cx, cy = {"kiri": (x - r - jarak, y + h / 2), "kanan": (x + w + r + jarak, y + h / 2),
                  "atas": (x + w / 2, y - r - jarak), "bawah": (x + w / 2, y + h + r + jarak),
                  "dalam": (x + r + jarak, y + r + jarak),
                  "kanan-dalam": (x + w - r - jarak, y + h / 2)}[posisi]
        cx = min(max(cx, r * 1.2), im.width - r * 1.2)
        cy = min(max(cy, r * 1.2), im.height - r * 1.2)
        cincin = r * 0.18
        d.ellipse((cx - r - cincin, cy - r - cincin, cx + r + cincin, cy + r + cincin), fill="white")
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=warna)
        d.text((cx, cy + r * 0.04), str(i), fill="white", font=huruf, anchor="mm")
    lebar_css = im.width / sk
    target = round(lebar_css * pt_per_px / 72 * 220)
    if im.width > target:
        im = im.resize((target, round(im.height * target / im.width)), PILImage.LANCZOS)
    out = BUILD / "layar"
    out.mkdir(parents=True, exist_ok=True)
    jpg = out / f"{nama}.jpg"
    im.save(jpg, quality=87, optimize=True)
    return jpg, im.width, im.height


@contextlib.contextmanager
def lexer_tambahan(bahasa):
    """komponen.kode (dipakai bersama dengan HKI SIHEDAF-MT) hanya mengenal python/bash/json; bahasa lain jatuh ke
    TextLexer. Selama satu pemanggilan, TextLexer diganti lexer yang sesuai supaya kode web juga berwarna."""
    import pygments.lexers as L
    kelas = {"javascript": L.JavascriptLexer, "typescript": L.TypeScriptLexer, "yaml": L.YamlLexer,
             "nginx": L.NginxConfLexer}.get(bahasa)
    if kelas is None:
        yield
        return
    asli = L.TextLexer
    L.TextLexer = kelas
    try:
        yield
    finally:
        L.TextLexer = asli


def build(web: Path):
    from reportlab.lib.colors import HexColor, white
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfgen import canvas as rl_canvas
    from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Flowable, Frame, Image, KeepTogether,
                                    NextPageTemplate, PageBreak, PageTemplate, Paragraph, Spacer, Table, TableStyle)
    from reportlab.platypus.tableofcontents import TableOfContents

    import komponen as K

    info = muat(web)
    layar = muat_layar()
    perlu = ["01_beranda", "02_daftar", "03_masuk", "04_hubungkan_perangkat", "05_dashboard_awal",
             "06_dashboard_merekam", "07_hasil_normal_modal", "08_hasil_af_modal", "08_hasil_af_dashboard",
             "09_hasil_tidak_terbaca_modal", "09b_hasil_cepat_teratur_modal", "10_riwayat", "10b_riwayat_kalender", "11_detail_riwayat",
             "12_laporan_dokter", "13_profil", "13b_ukuran_teks", "14_ubah_sandi", "15_lupa_sandi",
             "15b_buat_sandi_baru", "16_ponsel_dashboard", "17_ponsel_menu"]
    kurang = [n for n in perlu if n not in layar]
    assert not kurang, f"tangkapan layar belum ada: {kurang}; jalankan ambil_layar.py"
    meta = info["meta"]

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
        "cap": ParagraphStyle("cap", fontName="Arial", fontSize=8.5, leading=11.5, textColor=HexColor(GRAY),
                              spaceBefore=3, spaceAfter=10),
        "h1": ParagraphStyle("h1", fontName="Arial-Bold", fontSize=15, leading=19, textColor=HexColor(TEAL),
                             spaceBefore=4, spaceAfter=8),
        "h2": ParagraphStyle("h2", fontName="Arial-Bold", fontSize=11.5, leading=15, textColor=ink, spaceBefore=9,
                             spaceAfter=4, keepWithNext=1),
        "tbl": ParagraphStyle("tbl", fontName="Arial", fontSize=8.8, leading=11.6, textColor=ink),
        "tblh": ParagraphStyle("tblh", fontName="Arial-Bold", fontSize=8.8, leading=11.6, textColor=white),
        "bullet": ParagraphStyle("bullet", fontName="Arial", fontSize=10, leading=14.2, textColor=ink, leftIndent=14,
                                 bulletIndent=3, spaceAfter=2.5),
        "langkah": ParagraphStyle("langkah", fontName="Arial", fontSize=10, leading=14.2, textColor=ink,
                                  leftIndent=18, bulletIndent=2, spaceAfter=3),
    }

    def P(t, s="body"):
        return Paragraph(t, S[s])

    def bullets(items):
        return [Paragraph(t, S["bullet"], bulletText="•") for t in items]

    def langkah(items):
        return [Paragraph(t, S["langkah"], bulletText=f"{i + 1}.") for i, t in enumerate(items)]

    def mono(t):
        return f"<font name='Mono'>{escape(t)}</font>"

    def mono_kecil(t):
        return f"<font name='Mono' size='7.2'>{escape(t)}</font>"

    def code(t, bahasa="text", label=None, info_=None, **kw):
        with lexer_tambahan(bahasa):
            hasil = K.kode(t, bahasa, W, label=label, info=info_, **kw)
        hasil[-1].style.allowWidows = 0           # baris terakhir listing tidak boleh sendirian di halaman baru
        hasil[-1].style.allowOrphans = 0
        return hasil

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
    no_gambar = [0]

    def bingkai(jpg, w, h):
        t = Table([[Image(str(jpg), width=w, height=h)]], colWidths=[w])
        t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.6, HexColor("#c9d1d9")),
                               ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                               ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
        t.hAlign = "CENTER"
        return t

    def ukuran_layar(nama, lebar_pt=None, tinggi_maks=19 * cm):
        """Lebar tampil (pt) dan pt per piksel CSS. Layar penuh: 86% lebar teks; potongan: 0,55 pt/px (teks UI
        ±1,9× lebih besar daripada layar penuh), dibatasi lebar teks dan tinggi maksimum."""
        ml = layar[nama]
        d_ = 2 * ATUR_POTONG.get(nama, 0)
        lw, lh = (ml["potong"][2] - d_, ml["potong"][3] - d_) if ml["potong"] else (ml["lebar"], ml["tinggi"])
        w = lebar_pt or (min(lw * 0.55, W) if ml["potong"] else W * 0.86)
        w = min(w, tinggi_maks * lw / lh)
        return w, w / lw

    def gambar(nama, judul, lebar_pt=None, keep=(), tinggi_maks=19 * cm, penanda=0):
        """Tangkapan layar (dipotong, diberi penanda) berbingkai tipis + keterangan bernomor; tidak dipisah."""
        assert len(layar[nama]["penanda"]) == penanda, f"{nama}: penanda di gambar ≠ yang dirujuk teks"
        w, pt_px = ukuran_layar(nama, lebar_pt, tinggi_maks)
        jpg, iw, ih = olah_layar(nama, layar[nama], pt_px, ORANGE)
        no_gambar[0] += 1
        cap = Paragraph(f"<b>Gambar {no_gambar[0]}.</b> {judul}", S["cap"])
        return [KeepTogether(list(keep) + [Spacer(1, 3), bingkai(jpg, w, w * ih / iw), cap])]

    def gambar_berdua(kiri, kanan, judul, lebar_pt=0.47 * W):
        """Dua tangkapan layar berdampingan (tinggi disamakan) dengan satu keterangan bernomor."""
        sel = []
        tinggi = None
        for nama in (kiri, kanan):
            assert not layar[nama]["penanda"], f"{nama}: gambar berdampingan tanpa penanda"
            w, pt_px = ukuran_layar(nama, lebar_pt)
            jpg, iw, ih = olah_layar(nama, layar[nama], pt_px, ORANGE)
            sel.append((jpg, w, w * ih / iw))
        tinggi = min(h for _, _, h in sel)
        isi = [bingkai(jpg, tinggi * w / h, tinggi) for jpg, w, h in sel]
        t = Table([isi], colWidths=[W / 2, W / 2])
        t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                               ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
        no_gambar[0] += 1
        return [KeepTogether([Spacer(1, 3), t, Paragraph(f"<b>Gambar {no_gambar[0]}.</b> {judul}", S["cap"])])]

    def pn(*nomor):
        """Bulatan nomor penanda di dalam teks."""
        return " ".join(f"<img src='{penanda_png(n, ORANGE)}' width='10.5' height='10.5' valign='-2'/>"
                        for n in nomor)

    class Bagian(Flowable):
        """Penanda bagian (A/B) untuk daftar isi; tidak tampil."""

        def __init__(self, teks):
            super().__init__()
            self.teks, self.width, self.height = teks, 0, 0

        def draw(self):
            pass

    kode_judul = IDENTITAS["judul"].split(": ", 1)[0]
    rekam_mnt = info["rekam_s"] // 60
    bias = meta["class_bias"]
    story = []

    # ── COVER (digambar di kanvas) ───────────────────────────────────────────────────────────────────────────────
    story += [Spacer(1, 1), NextPageTemplate("isi"), PageBreak()]

    # ── DAFTAR ISI ────────────────────────────────────────────────────────────────────────────────────────────────
    isi = ["A. Manual penggunaan",
           "A.1 Deskripsi program", "A.2 Fitur", "A.3 Arsitektur sistem", "A.4 Kebutuhan sistem",
           "A.5 Instalasi dan menjalankan", "A.6 Alur pemakaian", "A.7 Mendaftar dan masuk",
           "A.8 Menghubungkan wristband", "A.9 Dashboard dan monitoring", "A.10 Membaca hasil analisis",
           "A.11 Notifikasi", "A.12 Riwayat dan laporan dokter", "A.13 Profil dan kata sandi",
           "A.14 Tampilan ponsel", "A.15 Cara kerja analisis AI", "A.16 Protokol wristband",
           "A.17 Batasan pemakaian",
           "B. Kode sumber program", "B.1 Susunan program"] + \
          [f"B.{i + 2} {Path(p).name}" for i, (p, _, _) in enumerate(KODE)]
    story += [P("Daftar isi", "h1")]
    daftar_isi = TableOfContents(dotsMinLevel=0, rightColumnWidth=1.2 * cm)
    daftar_isi.levelStyles = [
        ParagraphStyle("toc0", fontName="Arial-Bold", fontSize=10, leading=14, textColor=ink, spaceBefore=7,
                       spaceAfter=2),
        ParagraphStyle("toc1", fontName="Arial", fontSize=10, leading=13.4, textColor=ink, leftIndent=16)]
    story += [daftar_isi]
    sub_a = [x for x in isi if x.startswith("A.") and not x.startswith("A. ")]
    sub_b = [x for x in isi if x.startswith("B.") and not x.startswith("B. ")]
    story += [NextPageTemplate("pembatasA"), PageBreak(), Bagian("A. Manual penggunaan"), NextPageTemplate("isi"),
              PageBreak()]

    # ── A.1 – A.2 ─────────────────────────────────────────────────────────────────────────────────────────────────
    story += [P("A.1 Deskripsi program", "h2"),
              P(f"<b>{kode_judul}</b> adalah aplikasi web untuk memantau irama jantung dari <b>wristband SiHEDAF</b>, "
                "gelang yang merekam sinyal <i>fotopletismografi</i> (PPG, perubahan volume darah yang terbaca cahaya "
                "di pergelangan tangan). Pengguna mendaftar, menghubungkan wristband ke akunnya, lalu menekan "
                f"<b>Mulai Monitoring</b>. Wristband merekam sinyal PPG {info['fs']} Hz selama paling lama "
                f"{rekam_mnt} menit dan mengirimkannya ke server."),
              P("Server menganalisis rekaman dengan model kecerdasan buatan <b>SIHEDAF v3.1</b> (MicroTransformer, "
                "paket yang sama dengan ciptaan SIHEDAF-MT) dan menampilkan hasilnya: <b>irama normal</b>, terindikasi "
                "<b>fibrilasi atrium (AFIB)</b>, atau terindikasi <b>flutter atrium (AFL)</b>. Setiap hasil disimpan "
                "sebagai riwayat, memicu notifikasi, dan dapat diringkas menjadi laporan untuk dokter."),
              P("Program terdiri dari antarmuka web, tiga layanan backend (akun, pengukuran, notifikasi), satu "
                "layanan AI, API gateway, dan basis data. Seluruhnya dijalankan bersama dengan Docker Compose."),
              note("Catatan", "Program ini alat bantu deteksi dini, <b>bukan</b> alat diagnosis medis. Hasil AFIB/AFL "
                              "perlu dikonfirmasi tenaga medis.")]

    story += [P("A.2 Fitur", "h2")]
    story += bullets([
        "Pendaftaran akun, masuk, serta lupa dan atur ulang kata sandi lewat email. Sesi disimpan di cookie "
        "<i>httpOnly</i>, sehingga token tidak dapat dibaca skrip di halaman.",
        "Menghubungkan wristband ke akun dengan <b>Device ID</b> (alamat MAC perangkat tanpa tanda titik dua).",
        f"Monitoring satu tombol: <b>Mulai Monitoring</b> dan <b>Hentikan Monitoring</b>. Rekaman otomatis selesai "
        f"setelah {rekam_mnt} menit.",
        "Analisis AI otomatis di server: deteksi denyut dari PPG, pemeriksaan kualitas sinyal, lalu klasifikasi "
        "Normal, AFIB, atau AFL beserta tingkat keyakinannya.",
        "Dashboard berisi hasil terakhir, grafik sinyal PPG, status wristband, dan panel notifikasi.",
        "Riwayat analisis dengan filter rentang tanggal, jumlah data per halaman, dan detail tiap rekaman.",
        "Laporan pemantauan untuk dokter yang siap dicetak atau disimpan sebagai PDF.",
        "Notifikasi saat terindikasi AF/AFL, saat rekaman selesai, dan saat sinyal tidak terbaca.",
        "Profil: ubah nama dan kata sandi, pilihan ukuran teks (Normal, Besar, Sangat besar), keluar akun.",
        "Tampilan responsif untuk ponsel dan dapat dipasang di layar utama seperti aplikasi (PWA).",
        "Simulator wristband untuk mencoba seluruh alur tanpa perangkat fisik.",
    ])

    # ── A.3 Arsitektur ────────────────────────────────────────────────────────────────────────────────────────────
    class DiagramSistem(Flowable):
        """Arsitektur: klien → frontend/gateway → layanan → AI & basis data."""

        def __init__(self, width):
            super().__init__()
            self.width, self.height = width, 5 * 1.25 * cm + 0.85 * cm + 5 * 0.6 * cm

        def wrap(self, aw, ah):
            return self.width, self.height

        def kotak(self, x, y, w, h, judul, sub, warna, isi_warna=None):
            c = self.canv
            c.setFillColor(HexColor(isi_warna or K.TINT[warna]))
            c.setStrokeColor(HexColor(warna))
            c.setLineWidth(0.8)
            c.roundRect(x, y, w, h, 5, stroke=1, fill=1)
            c.setFillColor(HexColor(NAVY))
            c.setFont("Arial-Bold", 8.6)
            c.drawCentredString(x + w / 2, y + h - 13.5 if sub else y + h / 2 - 3, judul)
            c.setFont("Arial", 7.1)
            c.setFillColor(HexColor(GRAY))
            for k, b in enumerate(sub.split("\n") if sub else []):
                c.drawCentredString(x + w / 2, y + h - 24.5 - 9 * k, b)
            return (x, y, w, h)

        def draw(self):
            c, Wd = self.canv, self.width
            bh, gap, hdb = 1.25 * cm, 0.6 * cm, 0.85 * cm
            y = [hdb + gap + k * (bh + gap) for k in range(4, -1, -1)]      # baris 1 (atas) … baris 5
            wr = self.kotak(0.04 * Wd, y[0], 0.36 * Wd, bh, "Wristband SiHEDAF", f"sensor PPG {info['fs']} Hz · Wi-Fi",
                            ORANGE)
            br = self.kotak(0.60 * Wd, y[0], 0.36 * Wd, bh, "Peramban pengguna", "laptop atau ponsel", BLUE)
            fe = self.kotak(0.60 * Wd, y[1], 0.36 * Wd, bh, "Frontend (Next.js)", "halaman web + route API server",
                            BLUE)
            gw = self.kotak(0.10 * Wd, y[2], 0.80 * Wd, bh, "API Gateway (nginx)",
                            "satu pintu API · jalur /internal dan layanan AI tidak diekspos", NAVY)
            au = self.kotak(0.02 * Wd, y[3], 0.29 * Wd, bh, "auth-service", "akun, masuk, kata sandi", TEAL)
            me = self.kotak(0.355 * Wd, y[3], 0.29 * Wd, bh, "measurement-service", "wristband, rekaman, riwayat",
                            TEAL)
            no = self.kotak(0.69 * Wd, y[3], 0.29 * Wd, bh, "notification-service", "notifikasi dalam aplikasi", TEAL)
            ai = self.kotak(0.40 * Wd, y[4], 0.20 * Wd, bh, "ai-service (Python)", "model SIHEDAF v3.1\nFastAPI",
                            GREEN)
            db = self.kotak(0.02 * Wd, 0, 0.96 * Wd, hdb, "PostgreSQL · satu basis data untuk setiap layanan", "",
                            GRAY, "#eef0f2")
            g = GRAY

            def turun(x, dari, ke, warna=g, lw=1.1):          # panah vertikal dari bawah kotak `dari` ke atas `ke`
                K.panah(c, x, dari[1], x, ke[1] + ke[3], warna, lw=lw)

            turun(0.78 * Wd, br, fe)
            turun(0.78 * Wd, fe, gw)
            turun(0.22 * Wd, wr, gw, ORANGE)
            c.setFont("Arial", 6.8)
            c.setFillColor(HexColor("#b4501f"))
            c.drawString(0.22 * Wd + 5, (wr[1] + gw[1] + gw[3]) / 2 - 2, "/api/v1/iot (HTTP polling)")
            for b in (au, me, no):
                turun(b[0] + b[2] / 2, gw, b)
            K.panah(c, me[0] + me[2] + 2, me[1] + me[3] * 0.45, no[0] - 2, no[1] + no[3] * 0.45, g)
            turun(0.50 * Wd, me, ai, GREEN)
            for x, b in ((au[0] + au[2] / 2, au), (0.375 * Wd, me), (no[0] + no[2] / 2, no)):
                turun(x, b, db, "#9aa5b1", lw=0.8)

    story += [P("A.3 Arsitektur sistem", "h2"),
              P("Gambar 1 menunjukkan bagian-bagian program dan arah komunikasinya. Wristband hanya berbicara dengan "
                "API gateway lewat jalur <font name='Mono'>/api/v1/iot</font>. Peramban hanya berbicara dengan "
                "frontend; frontend meneruskan permintaan ke gateway dari sisi server. Layanan AI dan jalur internal "
                "antarlayanan tidak dapat diakses dari luar."),
              KeepTogether([Spacer(1, 4), DiagramSistem(W), Spacer(1, 4),
                            P("<b>Gambar 1.</b> Arsitektur SIHEDAF-Web. Panah hijau: measurement-service memanggil "
                              "layanan AI setelah rekaman selesai.", "cap")])]
    no_gambar[0] = 1
    story += [tabel([
        ["Bagian", "Teknologi", "Tugas"],
        ["Frontend", "Next.js 16, React 19, TypeScript, Tailwind CSS", "Halaman web, dashboard, route API yang "
                                                                       "menyimpan sesi di cookie httpOnly"],
        ["API gateway", "nginx", "Membagi permintaan ke layanan; menutup jalur internal"],
        ["auth-service", "Node.js (Express 5), JWT, bcrypt", "Daftar, masuk, token akses dan refresh, profil, "
                                                             "ubah dan atur ulang kata sandi lewat email"],
        ["measurement-service", "Node.js (Express 5)", "Protokol wristband, pengikatan perangkat, sesi rekam, "
                                                       "pemanggilan AI, hasil, riwayat, sinyal"],
        ["notification-service", "Node.js (Express 5)", "Menyimpan dan menyajikan notifikasi pengguna"],
        ["ai-service", "Python 3, FastAPI, PyTorch (CPU)", f"Analisis rekaman dengan paket SIHEDAF v3.1 "
                                                           f"({escape(meta['model_name'])})"],
        ["Basis data", "PostgreSQL 17", "Satu basis data dan satu pengguna untuk setiap layanan"],
    ], [3.3 * cm, 5.2 * cm, W - 8.5 * cm])]

    # ── A.4 – A.5 ─────────────────────────────────────────────────────────────────────────────────────────────────
    story += [P("A.4 Kebutuhan sistem", "h2"), tabel([
        ["Komponen", "Kebutuhan"],
        ["Server", "Linux (atau Windows/macOS dengan Docker Desktop), Docker Engine dan Docker Compose v2, git. "
                   "Ruang disk ±3 GB untuk image (layanan AI memuat PyTorch versi CPU). GPU tidak diperlukan."],
        ["Pengguna", "Peramban web terbaru (Chrome, Edge, Firefox, atau Safari) di laptop atau ponsel."],
        ["Perangkat", f"Wristband SiHEDAF yang mengirim PPG {info['fs']} Hz lewat Wi-Fi, atau simulator wristband "
                      "bawaan program."],
        ["Jaringan (produksi)", "Domain dengan HTTPS (contoh: reverse proxy Caddy) dan server email SMTP untuk "
                                "tautan atur ulang kata sandi."],
    ], [3.6 * cm, W - 3.6 * cm])]

    story += [P("A.5 Instalasi dan menjalankan", "h2"),
              P("Ambil kode program, buat file konfigurasi berisi rahasia acak, lalu jalankan semua layanan:")]
    story += code("""
git clone -b web https://github.com/farhanlhsn/WrapSihedaf.git sihedaf
cd sihedaf
./scripts/init-env.sh             # sekali: membuat .env dengan rahasia acak
docker compose up -d --build      # build pertama sekitar 5 menit
docker compose ps                 # tunggu semua layanan berstatus (healthy)
""", "bash", label="Terminal", info_="menjalankan seluruh sistem")
    story += [tabel([
        ["Alamat (bawaan)", "Isi"],
        [f"http://localhost:{info['port_fe']}", "Aplikasi web untuk pengguna"],
        [f"http://localhost:{info['port_gw']}", "API gateway (untuk wristband dan frontend); cek: /healthz"],
        [f"http://localhost:{info['port_mail']}", "Kotak masuk email uji (tautan atur ulang kata sandi, mode "
                                                  "pengembangan)"],
    ], [4.6 * cm, W - 4.6 * cm]), Spacer(1, 6),
        P("Untuk mencoba tanpa wristband, nyalakan simulator. Device ID bawaannya "
          f"{mono('SIMULATOR01')}; ritme dapat dipilih {mono('normal')}, {mono('af')}, {mono('tachy')}, "
          f"{mono('noise')}, atau {mono('random')}:")]
    story += code("""
docker compose --profile simulator up -d device-simulator                 # ritme normal
SIM_RHYTHM=af docker compose --profile simulator up -d device-simulator   # pola fibrilasi atrium
""", "bash", label="Terminal", info_="wristband virtual")
    story += [note("Konfigurasi produksi",
                   "Semua pengaturan ada di file <font name='Mono'>.env</font> (contoh lengkap: "
                   "<font name='Mono'>.env.example</font>). Untuk server produksi: isi <font name='Mono'>SMTP_*</font> "
                   "dengan server email asli, set <font name='Mono'>FRONTEND_PUBLIC_URL</font> ke alamat domain, isi "
                   "<font name='Mono'>IOT_DEVICE_KEY</font> agar hanya wristband yang mengirim kunci ini yang "
                   "diterima, dan biarkan <font name='Mono'>ALLOW_DEVICE_TAKEOVER=false</font>. Perintah "
                   "<font name='Mono'>docker compose down -v</font> menghapus seluruh data pengguna; jangan dipakai "
                   "di server produksi.", ORANGE)]

    # ── A.6 Alur pemakaian ────────────────────────────────────────────────────────────────────────────────────────
    story += [P("A.6 Alur pemakaian", "h2"),
              P("Pemakaian sehari-hari mengikuti enam langkah berikut. Bagian A.7–A.14 menjelaskan tiap halaman "
                "dengan tangkapan layar dari program yang sedang berjalan.")]
    story += langkah([
        "<b>Daftar</b> akun dengan nama, email, dan kata sandi (A.7).",
        "<b>Masuk</b> dengan email dan kata sandi (A.7).",
        "<b>Hubungkan wristband</b>: nyalakan wristband, lalu ketik Device ID-nya (A.8).",
        f"<b>Mulai Monitoring</b> di dashboard dan biarkan wristband merekam sampai {rekam_mnt} menit (A.9).",
        "<b>Baca hasil</b> yang muncul otomatis: irama normal, terindikasi AF/AFL, atau hasil tidak tersedia (A.10).",
        "<b>Pantau riwayat</b> dan buat laporan untuk dokter bila diperlukan (A.12).",
    ])
    story += gambar("01_beranda", f"Halaman beranda. {pn(1)} <b>Daftar</b> untuk membuat akun, {pn(2)} <b>Masuk</b> "
                                  "bila sudah punya akun. Grafik di bagian bawah adalah ilustrasi sinyal PPG, bukan data "
                                  "pengguna.", penanda=2)

    # ── A.7 Daftar & masuk ────────────────────────────────────────────────────────────────────────────────────────
    story += [P("A.7 Mendaftar dan masuk", "h2"),
              P("Buka <b>Daftar</b>, isi nama lengkap, email, kata sandi, dan konfirmasi kata sandi, lalu tekan "
                "<b>Daftar</b>. Kata sandi minimal 8 karakter dan harus memuat huruf besar, huruf kecil, angka, dan "
                "simbol, tanpa spasi. Ikon mata di kolom kata sandi menampilkan isinya. Setelah berhasil, program "
                "membuka halaman <b>Masuk</b>.")]
    story += gambar("02_daftar", "Formulir <b>Daftar Akun</b>.")
    story += [P("Di halaman <b>Masuk</b>, isi email dan kata sandi lalu tekan <b>Masuk</b>. Bila wristband belum "
                "terhubung, program langsung membuka halaman <b>Hubungkan perangkat</b>; bila sudah, program membuka "
                f"dashboard. Tautan {pn(1)} <b>Lupa kata sandi?</b> dijelaskan di A.13.")]
    story += gambar("03_masuk", f"Formulir <b>Masuk ke Akun</b>. {pn(1)} Tautan lupa kata sandi.", penanda=1)

    # ── A.8 Hubungkan wristband ───────────────────────────────────────────────────────────────────────────────────
    story += [P("A.8 Menghubungkan wristband", "h2")]
    story += langkah([
        "Nyalakan wristband dan pastikan terhubung ke internet. Wristband langsung menghubungi server setiap "
        "beberapa detik dan tercatat otomatis.",
        "Ketik <b>Device ID</b> yang tertera pada perangkat, yaitu alamat MAC tanpa tanda titik dua (contoh: "
        f"{mono('24:6F:28:A1:B2:C3')} ditulis {mono('246F28A1B2C3')}). Huruf kecil dan titik dua juga diterima; "
        "program menyeragamkannya.",
        "Tekan <b>Hubungkan Perangkat</b>. Bila berhasil, dashboard terbuka dengan pesan "
        "<i>Perangkat berhasil terhubung ke akunmu</i>.",
    ])
    story += gambar("04_hubungkan_perangkat", "Formulir <b>Hubungkan Perangkat</b> dengan Device ID terisi.")
    story += [note("Bila gagal", "<i>Perangkat belum pernah tersambung ke server</i>: wristband belum menyala atau "
                                 "belum terhubung internet; tunggu sekitar 10 detik lalu coba lagi. "
                                 "<i>Perangkat sudah terhubung dengan akun lain</i>: satu wristband hanya untuk satu "
                                 "akun. Satu akun juga hanya memakai satu wristband; menghubungkan wristband baru "
                                 "melepas wristband lama.", ORANGE)]

    # ── A.9 Dashboard & monitoring ────────────────────────────────────────────────────────────────────────────────
    story += [P("A.9 Dashboard dan monitoring", "h2"),
              P("Dashboard adalah halaman utama setelah masuk (Gambar berikut). Bagian-bagiannya:")]
    story += bullets([
        f"{pn(1)} Menu: <b>Dashboard</b>, <b>Riwayat Analisis</b>, dan <b>Profil</b>. Tombol di kiri atas "
        "menciutkan menu menjadi deretan ikon.",
        f"{pn(2)} Panduan pemakaian pertama: pakai wristband, mulai monitoring, tunggu hasil AI. Panduan hilang "
        "setelah hasil pertama tersedia.",
        f"{pn(3)} Tombol <b>Mulai Monitoring</b> di kartu <b>Sinyal PPG Terbaru</b>.",
        f"{pn(4)} Panel notifikasi (A.11).",
        f"{pn(5)} Nama pengguna; klik untuk membuka Profil.",
    ])
    story += gambar("05_dashboard_awal", "Dashboard pada pemakaian pertama.", penanda=5)
    story += [P("Untuk merekam:")]
    story += langkah([
        "Kenakan wristband dengan pas di pergelangan tangan dan tetap diam selama merekam.",
        f"Tekan {pn(3)} <b>Mulai Monitoring</b>. Tombol ini hanya aktif bila wristband terhubung dan baru saja "
        f"menghubungi server (dalam {info['stale_s']} detik terakhir).",
        f"Kartu sinyal menampilkan {pn(1)} jam rekam (contoh: <i>Merekam · 00:12 / 0{rekam_mnt}:00</i>) dan "
        f"pengingat agar tangan tidak banyak bergerak. Wristband berhenti sendiri setelah {rekam_mnt} menit, lalu "
        "server langsung menganalisis rekaman.",
        f"Tekan {pn(2)} <b>Hentikan Monitoring</b> bila ingin selesai lebih awal. Rekaman minimal "
        f"{info['min_sampel'] // info['fs']} detik ({info['min_sampel']} sampel) agar bisa dianalisis; hasil lebih "
        "andal bila rekaman penuh.",
    ])
    story += gambar("06_dashboard_merekam", f"Kartu <b>Sinyal PPG Terbaru</b> saat wristband merekam: {pn(1)} status "
                                            f"dan jam rekam, {pn(2)} tombol Hentikan Monitoring.", penanda=2)
    story += [P(f"Bila wristband mati atau kehilangan sinyal di tengah rekaman, server menyelesaikan sesi itu "
                f"sendiri dengan data yang sudah ada setelah {info['timeout_s'] // 60} menit.", "small")]

    # ── A.10 Hasil ────────────────────────────────────────────────────────────────────────────────────────────────
    story += [P("A.10 Membaca hasil analisis", "h2"),
              P(f"Begitu analisis selesai, jendela hasil terbuka otomatis. Jendela ini memuat {pn(1)} judul hasil, "
                f"grafik PPG rekaman, waktu, durasi rekaman, {pn(2)} <b>keyakinan AI</b> (probabilitas kelas yang "
                "dipilih model, 0–100%), dan status analisis. Setelah ditutup, hasil yang sama tampil di bagian atas "
                "dashboard.")]
    story += gambar("07_hasil_normal_modal", f"Jendela hasil untuk irama normal: {pn(1)} judul hasil, {pn(2)} "
                                             "keyakinan AI.", penanda=2, lebar_pt=0.68 * W)
    story += gambar("08_hasil_af_modal", f"Jendela hasil saat AI menemukan pola yang mirip fibrilasi atrium: {pn(1)} "
                                         f"judul hasil dan pesan bahwa ini bukan diagnosis, {pn(2)} keyakinan AI, "
                                         f"{pn(3)} tombol <b>Buat laporan dokter</b> (A.12).", penanda=3,
                    lebar_pt=0.68 * W)
    story += [KeepTogether([P("Arti setiap hasil (judul seperti tampil di layar) dan tindakan yang disarankan:"), tabel([
        ["Hasil di layar", "Artinya", "Yang perlu dilakukan"],
        ["Irama Jantung Normal", "Jarak antar-detak pada rekaman terlihat teratur.", "Tetap pantau secara berkala."],
        ["Terdeteksi Potensi AF", "AI menemukan pola tidak teratur yang mirip fibrilasi atrium (AFIB).",
         "Tunjukkan hasil ke dokter, terutama bila ada keluhan. Buat laporan dokter (A.12)."],
        ["Terdeteksi Potensi Atrial Flutter", "AI menemukan pola yang mirip flutter atrium (AFL).",
         "Sama seperti AF."],
        ["Rekaman terlalu singkat", f"Rekaman kurang dari {info['min_sampel'] // info['fs']} detik.",
         "Rekam lagi dan biarkan berjalan lebih lama."],
        ["Sinyal tidak terbaca", "Denyut tidak terbaca jelas (wristband longgar atau tangan bergerak).",
         "Pasang wristband lebih pas dan tangan diam, lalu rekam lagi."],
        ["Hasil AI tidak tersedia", "Rekaman tersimpan, tetapi layanan AI tidak memberi hasil.",
         "Rekam lagi beberapa saat kemudian."],
    ], [3.9 * cm, 6.6 * cm, W - 10.5 * cm])])]
    story += [Spacer(1, 4), note("Penting", "Tiga hasil terakhir <b>tidak pernah</b> ditampilkan atau dihitung sebagai "
                                            "irama normal, supaya rekaman yang gagal tidak dianggap sehat.", TEAL)]
    story += gambar("09_hasil_tidak_terbaca_modal", "Rekaman yang denyutnya tidak terbaca (simulator mengirim derau "
                                                    "tanpa denyut): program tidak menebak hasil dan menyarankan cara "
                                                    "memperbaikinya.", lebar_pt=0.5 * W)
    story += [P("<b>Bila irama cepat dan teratur.</b> Model dapat membaca irama normal yang cepat dan teratur (sinus "
                f"takikardia, misalnya saat atau sesudah olahraga, mulai sekitar {koma(info['takikardia'], 0)} "
                "detak/menit) sebagai AFIB/AFL (A.17). Bila layanan AI melihat keadaan ini, hasil AF/AFL ditampilkan "
                "bersama catatan berwarna kuning: rekam ulang dalam keadaan istirahat sebelum menyimpulkan. Catatan "
                "yang sama muncul di dashboard dan detail riwayat.")]
    story += gambar("09b_hasil_cepat_teratur_modal", f"Hasil pada irama teratur ±130 detak/menit (simulator, mirip sinus "
                                                     f"takikardia): {pn(1)} model melaporkan AFL, {pn(2)} catatan bahwa "
                                                     "hasil ini bisa keliru.", penanda=2, lebar_pt=0.58 * W)

    # ── A.11 Notifikasi ───────────────────────────────────────────────────────────────────────────────────────────
    story += [P("A.11 Notifikasi", "h2"),
              P("Setiap rekaman yang selesai menghasilkan notifikasi di panel kanan dashboard, dikelompokkan per "
                "hari. Notifikasi hasil AF/AFL diberi tanda peringatan; notifikasi lain (rekaman selesai, sinyal "
                "tidak terbaca, rekaman terlalu singkat) memakai ikon informasi. Notifikasi baru ditandai titik "
                "merah sampai ditekan <b>Tandai dibaca</b>. Panel dapat ditutup dengan tombol di sebelah judulnya "
                "dan dibuka lagi dari tepi kanan layar.")]
    story += gambar("08_hasil_af_dashboard", f"Dashboard setelah hasil AF: {pn(1)} kalimat status dan saran konsultasi "
                                             f"dokter, {pn(2)} panel notifikasi.", penanda=2)

    # ── A.12 Riwayat & laporan ────────────────────────────────────────────────────────────────────────────────────
    story += [KeepTogether([P("A.12 Riwayat dan laporan dokter", "h2"),
                            P("Menu <b>Riwayat Analisis</b> menampilkan semua rekaman yang sudah dianalisis:")] + bullets([
        f"{pn(1)} <b>Pilih rentang tanggal</b>: kalender untuk menyaring riwayat.",
        f"{pn(2)} <b>Buat laporan dokter</b> untuk rentang yang dipilih.",
        f"{pn(3)} Ringkasan jumlah rekaman per hasil.",
        f"{pn(4)} Daftar rekaman; klik baris untuk melihat detailnya. Jumlah data per halaman dapat dipilih 5, 10, "
        "atau 20 di bawah daftar.",
    ]))]
    story += gambar("10_riwayat", "Halaman <b>Riwayat Analisis</b>.", penanda=4)
    story += gambar("11_detail_riwayat", "Detail satu rekaman: grafik sinyal, waktu, durasi rekaman, keyakinan AI, "
                                         "dan Device ID.", lebar_pt=0.62 * W)
    story += [P("Laporan pemantauan untuk dokter mencakup rentang tanggal yang dipilih (bawaan 30 hari terakhir): "
                "identitas, ringkasan jumlah rekaman per hasil, dan daftar kejadian AF/AFL beserta grafiknya. Laporan "
                "dirancang untuk dicetak atau disimpan sebagai PDF dari menu cetak peramban, lalu dibawa saat "
                "konsultasi.")]
    story += gambar("12_laporan_dokter", "Laporan pemantauan untuk dokter (siap cetak).", lebar_pt=0.58 * W)
    story += gambar("10b_riwayat_kalender", "Kalender rentang tanggal: pilih tanggal awal dan akhir, lalu tekan "
                                            "<b>Terapkan</b>.")

    # ── A.13 Profil ───────────────────────────────────────────────────────────────────────────────────────────────
    story += [P("A.13 Profil dan kata sandi", "h2"),
              P("Menu <b>Profil</b> menampilkan data akun dan Device ID wristband yang terhubung. Tindakan yang "
                "tersedia:")]
    story += bullets([
        f"{pn(1)} <b>Edit Profil</b>: mengubah nama lengkap.",
        f"{pn(2)} <b>Ukuran teks</b>: Normal, Besar, atau Sangat besar; langsung berlaku di semua halaman tanpa "
        "tombol simpan. Di bawahnya ada petunjuk memasang aplikasi di layar utama ponsel.",
        f"{pn(3)} <b>Ubah kata sandi</b>.",
        f"{pn(4)} <b>Keluar akun</b> (dengan konfirmasi).",
    ])
    story += gambar("13_profil", "Halaman <b>Profil</b>.", penanda=4, lebar_pt=0.7 * W)
    story += gambar("13b_ukuran_teks", "Pilihan <b>Ukuran teks</b> dengan pilihan <i>Besar</i>.")
    story += gambar("14_ubah_sandi", "Jendela <b>Ubah kata sandi</b>: isi kata sandi saat ini, kata sandi baru, dan "
                                     "konfirmasinya, lalu tekan <b>Simpan kata sandi</b>.")
    story += [P("Bila lupa kata sandi:")]
    story += langkah([
        "Tekan <b>Lupa kata sandi?</b> di halaman masuk, isi email akun, lalu tekan <b>Kirim Tautan Reset</b>.",
        "Buka email dari SiHEDAF dan klik tautan <b>Buat kata sandi baru</b>. Tautan hanya berlaku satu kali dan untuk "
        "waktu terbatas.",
        "Isi kata sandi baru dan konfirmasinya, lalu masuk dengan kata sandi baru.",
    ])
    story += gambar_berdua("15_lupa_sandi", "15b_buat_sandi_baru",
                           "Kiri: formulir <b>Lupa Kata Sandi</b>. Kanan: halaman yang terbuka dari tautan di email untuk "
                           "membuat kata sandi baru.")

    # ── A.14 Ponsel ───────────────────────────────────────────────────────────────────────────────────────────────
    wp = 5.3 * cm
    hp_ = []
    for nama in ("16_ponsel_dashboard", "17_ponsel_menu"):
        ml = layar[nama]
        jpg, iw, ih = olah_layar(nama, ml, wp / ml["lebar"], ORANGE)
        hp_.append(bingkai(jpg, wp, wp * ih / iw))
    assert len(layar["16_ponsel_dashboard"]["penanda"]) == 1
    no_gambar[0] += 1
    dua = Table([[hp_[0], hp_[1]]], colWidths=[wp + 1.2 * cm, wp + 1.2 * cm])
    dua.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("ALIGN", (0, 0), (-1, -1), "CENTER")]))
    story += [KeepTogether([
        P("A.14 Tampilan ponsel", "h2"),
        P(f"Semua halaman menyesuaikan diri dengan layar ponsel. Menu samping berubah menjadi laci yang dibuka dari "
          f"tombol {pn(1)} di kiri atas, dan kartu disusun satu kolom. Di ponsel, aplikasi dapat dipasang di layar "
          "utama: Safari iOS lewat <b>Bagikan → Tambahkan ke Layar Utama</b>, Chrome Android lewat menu <b>Instal "
          "aplikasi</b> (petunjuknya ada di halaman Profil). Pemasangan memerlukan alamat HTTPS."),
        Spacer(1, 4), dua,
        P(f"<b>Gambar {no_gambar[0]}.</b> Dashboard di layar ponsel (kiri, {pn(1)} tombol menu) dan menu yang "
          "terbuka (kanan).", "cap")])]

    # ── A.15 Cara kerja AI ────────────────────────────────────────────────────────────────────────────────────────
    langkah_ai = [
        ("Terima PPG", "sampel", TEAL, f"Seluruh rekaman {info['fs']} Hz dari wristband (paling lama {rekam_mnt} "
                                       "menit)."),
        ("Deteksi denyut", "puncak", TEAL, "Bandpass 0,5–4 Hz, polaritas otomatis, titik naik tercuram tiap denyut; "
                                           f"jarak minimum {koma(info['jarak_min'] * 1000, 0)} ms."),
        ("Interval (IBI)", "ibi", TEAL, "Selisih waktu denyut berurutan, dalam milidetik."),
        ("Window", "window", TEAL, f"Potongan {koma(info['window_s'], 0)} s, bergeser 5 s."),
        ("Cek kualitas", "cek", TEAL, f"Aturan IBI SIHEDAF + energi pita denyut ≥ {koma(info['band'], 1)} dan "
                                      f"kemiripan bentuk denyut ≥ {koma(info['korelasi'], 1)}."),
        ("Sekuens", "sekuens", NAVY, f"≤ {info['max_beats']} detak × [IBI, ΔIBI], dinormalisasi."),
        ("Model v3.1", "jaringan", NAVY, f"{meta['model_name']} + bias kelas; rata-rata probabilitas window valid."),
        ("Hasil", "kelas", NAVY, f"Normal / AFIB / AFL + keyakinan; tidak terbaca bila < "
                                 f"{koma(info['min_valid'] * 100, 0)}% window valid."),
    ]
    story += [P("A.15 Cara kerja analisis AI", "h2"),
              P("Layanan AI memakai paket model SIHEDAF v3.1 apa adanya (kode praproses, arsitektur, dan bobot yang "
                "sama dengan ciptaan SIHEDAF-MT). Karena model itu membaca <b>urutan interval antar-detak</b>, layanan "
                "AI lebih dulu mencari denyut pada gelombang PPG, lalu menerapkan aturan window dan kualitas yang "
                "sama persis dengan paket aslinya. Gerbang kualitas khusus PPG mencegah derau acak terbaca sebagai "
                "AF."), Spacer(1, 4),
              KeepTogether([K.DiagramAlur([dict(judul=j, ikon=i, warna=w, isi=t) for j, i, w, t in langkah_ai], W,
                                          legenda=[(TEAL, "langkah 1–5: app/ppg.py + hrv_core.py (praproses)"),
                                                   (NAVY, "langkah 6–8: paket SIHEDAF v3.1 (model dan keluaran)")]),
                            Spacer(1, 4),
                            P(f"<b>Gambar {no_gambar[0] + 1}.</b> Alur analisis satu rekaman di ai-service.", "cap")])]
    no_gambar[0] += 1
    story += [tabel([
        ["Paket model", "Nilai (dibaca dari services/ai-service/sihedaf/model_export/sihedaf_v3_1.json)"],
        ["Arsitektur", escape(meta["model_name"])],
        ["Versi paket", escape(str(meta.get("version")))],
        ["Bias kelas (Normal; AFIB; AFL)", "[" + "; ".join(koma(b, 1) for b in bias) + "]"],
        ["Checksum bobot (SHA-256)", f"<font name='Mono' size='7.5'>{meta['weights_sha256']}</font>"],
    ], [5.2 * cm, W - 5.2 * cm]), Spacer(1, 4),
        P("Layanan AI menolak berjalan bila checksum bobot atau konstanta praproses tidak cocok, dan bila uji cepat "
          "(deretan IBI ±800 ms harus terbaca Normal) gagal. Program tidak pernah berjalan dengan bobot acak.",
          "small")]

    # ── A.16 Protokol wristband ───────────────────────────────────────────────────────────────────────────────────
    story += [P("A.16 Protokol wristband", "h2"),
              P("Bagian ini untuk pengembang firmware wristband. Komunikasi memakai HTTP polling ke "
                "<font name='Mono'>/api/v1/iot/device/&lt;Device ID&gt;/…</font>; Device ID adalah alamat MAC tanpa "
                "pemisah. Wristband terdaftar otomatis saat poll pertama."), tabel([
        ["Tahap", "Permintaan", "Jawaban (data)"],
        ["Siaga, tiap 5 detik", "GET …/poll",
         f"{{ hasTask: false }} atau {{ hasTask: true, measurementId, samplingRate: {info['fs']}, "
         f"maxDurationSec: {info['rekam_s']} }}"],
        ["Merekam, tiap 2 detik", f"POST …/submit {{ rawPpgData: [≤ {koma(info['maks_chunk'], 0)} sampel] }}",
         "{ status: \"CONTINUE\" }, atau { status: \"STOP\" } bila dihentikan dari web"],
        [f"Selesai ({rekam_mnt} menit)", "POST …/submit { rawPpgData: [], isFinished: true }",
         "{ status: \"STOP\", resultClass, resultLabel, afibDetected, totalData }"],
    ], [3.3 * cm, 6.0 * cm, W - 9.3 * cm]), Spacer(1, 4),
        P("Bila <font name='Mono'>IOT_DEVICE_KEY</font> diisi di server, setiap permintaan wristband wajib membawa "
          "header <font name='Mono'>X-Device-Key</font> dengan nilai yang sama.", "small")]

    # ── A.17 Batasan ──────────────────────────────────────────────────────────────────────────────────────────────
    story += [P("A.17 Batasan pemakaian", "h2"), note("Batasan yang perlu diketahui pengguna dan pengelola", bullets([
        "Program ini alat bantu deteksi dini, bukan alat diagnosis. Hasil AFIB/AFL perlu dikonfirmasi tenaga medis "
        "dengan EKG.",
        "Model dilatih pada EKG dari 23 pasien (MIT-BIH AFDB) yang disimulasikan ke 50 Hz, belum pada rekaman "
        "wristband SiHEDAF berlabel dokter. Pada PPG, interval yang dibaca adalah jarak denyut nadi, bukan interval "
        "RR EKG; jalur PPG baru divalidasi dengan sinyal sintetis.",
        f"Irama cepat yang teratur (sinus takikardia, mis. saat atau sesudah olahraga, mulai sekitar "
        f"{koma(info['takikardia'], 0)} detak/menit) cenderung dilaporkan sebagai AFIB/AFL. Layanan AI menandai "
        f"keadaan ini dengan peringatan <font name='Mono'>takikardia_teratur</font> (detak ≥ "
        f"{koma(info['takikardia'], 0)}/menit dan variasi interval &lt; {koma(info['cv_teratur'] * 100, 0)}%), dan "
        "antarmuka menampilkannya sebagai catatan di samping hasil (A.10). Kelas hasil tidak diubah; sebaiknya "
        "merekam saat istirahat.",
        "Deteksi AFL lemah dan bervariasi antar pasien; hasil AFL sebaiknya dibaca sebagai indikasi.",
        "Gerakan tangan dan wristband yang longgar membuat sinyal tidak terbaca; program lalu tidak memberi hasil.",
    ]), ORANGE)]
    story += [NextPageTemplate("pembatasB"), PageBreak(), Bagian("B. Kode sumber program"), NextPageTemplate("isi"),
              PageBreak()]

    # ── B. KODE SUMBER ────────────────────────────────────────────────────────────────────────────────────────────
    story += [P("B.1 Susunan program", "h2"),
              P(f"Kode program diambil dari repositori {mono('farhanlhsn/WrapSihedaf')} branch "
                f"{mono(info['cabang'])}, commit {mono(info['commit'][:12])} ({info['tanggal_commit']})"
                + (f" ditambah perubahan yang belum di-commit pada {len(info['berubah'])} file" if info["berubah"] else "")
                + ". Program "
                f"terdiri dari {koma(info['n_file'], 0)} file dengan sekitar {koma(info['n_baris'], 0)} baris kode. "
                "Tabel berikut merangkum tiap bagian; file inti pengukuran, analisis AI, arti hasil, gateway, dan "
                "susunan layanan dicetak utuh di B.2 dan seterusnya. Kode paket model (praproses, arsitektur, dan "
                "predictor) dicetak lengkap di ciptaan SIHEDAF-MT."),
              tabel([["Folder", "Isi", "File", "Baris kode"]] +
                    [[mono_kecil(a), escape(p), koma(n, 0), koma(b, 0)] for a, p, n, b in info["ukuran"]],
                    [5.4 * cm, W - 9.0 * cm, 1.3 * cm, 2.3 * cm]), Spacer(1, 6),
              tabel([["File yang dicetak", "Baris", "Peran"]] +
                    [[mono_kecil(p), str(len((web / p).read_text().splitlines())), escape(r)] for p, _, r in KODE],
                    [8.4 * cm, 1.2 * cm, W - 9.6 * cm])]
    for i, (p, bahasa, peran) in enumerate(KODE):
        src = (web / p).read_text()
        nama_bahasa = {"javascript": "JavaScript", "typescript": "TypeScript", "python": "Python", "yaml": "YAML",
                       "nginx": "konfigurasi nginx"}[bahasa]
        story += [CondPageBreak(5 * cm), P(f"B.{i + 2} {Path(p).name}", "h2"), P(f"{mono(p)} — {escape(peran)}",
                                                                                   "small")]
        story += code(src, bahasa, label=p, info_=f"{len(src.splitlines())} baris · {nama_bahasa}", nomor=True,
                      ukuran=6.6)

    # ── kanvas: header, footer, cover, pembatas (gaya sama dengan HKI SIHEDAF-MT) ────────────────────────────────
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
                    self.drawString(1.8 * cm, A4[1] - 1.1 * cm, f"{kode_judul} — manual penggunaan dan kode sumber "
                                                                "program")
                    self.drawRightString(A4[0] - 1.8 * cm, 1.0 * cm, f"Halaman {self._pageNumber} dari {n}")
                    self.setStrokeColor(HexColor(TEAL))
                    self.setLineWidth(0.8)
                    self.line(1.8 * cm, A4[1] - 1.25 * cm, A4[0] - 1.8 * cm, A4[1] - 1.25 * cm)
                super().showPage()
            super().save()

    def jejak_ppg(c, base, amp=0.95 * cm, per=2.5 * cm, alpha=0.55):
        """Jejak PPG dekoratif (gelombang denyut + takik dikrotik, bentuk sintetis) selebar halaman."""
        def ppg(u):
            g = lambda m, s, a: a * math.exp(-((u - m) / s) ** 2)          # noqa: E731
            return g(0.30, 0.075, 1.0) + g(0.55, 0.10, 0.42) - 0.12
        p = c.beginPath()
        n = 900
        for i in range(n + 1):
            xx = A4[0] * i / n
            (p.moveTo if i == 0 else p.lineTo)(xx, base + amp * ppg((xx / per) % 1.0))
        c.setStrokeColor(HexColor("#5fd3c9"))
        c.setStrokeAlpha(alpha)
        c.setLineWidth(1.3)
        c.drawPath(p, stroke=1, fill=0)
        c.setStrokeAlpha(1)

    def gambar_pembatas(c, huruf, judul, uraian, daftar):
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
        jejak_ppg(c, y0 + 1.1 * cm, alpha=0.45)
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
        """Cover: baris logo → pita judul navy dengan jejak PPG → kaki halaman (hanya logo + judul, seperti
        HKI SIHEDAF-MT sejak 7 Des 2026)."""
        from reportlab.lib.utils import ImageReader
        Wp, Hp = A4
        c.saveState()
        c.setFillColor(HexColor(TEAL))
        c.rect(0, Hp - 0.35 * cm, Wp, 0.35 * cm, stroke=0, fill=1)
        y_logo, h_logo = Hp - 4.1 * cm, 2.9 * cm
        telu, humic = MT / "aset/logo_telkom_university.png", MT / "aset/logo_humic.png"
        w_telu = h_logo * 900 / 1098
        h_humic = 2.0 * cm
        teks_humic = ["HUMIC", "Human Centric Engineering", "Research Center"]
        w_teks = max(c.stringWidth(teks_humic[0], "Arial-Bold", 17), c.stringWidth(teks_humic[1], "Arial", 9.5))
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
        baris = [sub[:potong], sub[potong + 1:]] if potong > 0 else [sub]
        for k, b in enumerate(baris):
            c.drawCentredString(cx, y1 - 4.4 * cm - k * 0.62 * cm, b)
        jejak_ppg(c, y0 + 1.2 * cm)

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
            f"Cara memasang, menjalankan, dan memakai {kode_judul}: dari mendaftar dan menghubungkan wristband sampai "
            "membaca hasil, riwayat, dan laporan dokter, beserta cara kerja dan batasannya.", sub_a)),
        PageTemplate("pembatasB", [frame], onPage=lambda c, d: gambar_pembatas(
            c, "B", "Kode Sumber Program",
            f"Susunan program {kode_judul} dan kode sumber inti (pengukuran, analisis AI, arti hasil, gateway, "
            "susunan layanan), dicetak apa adanya dengan nomor baris.", sub_b)),
    ]
    BUILD.mkdir(parents=True, exist_ok=True)
    class Dok(BaseDocTemplate):
        def afterFlowable(self, f):
            if isinstance(f, Bagian):
                self.notify("TOCEntry", (0, f.teks, self.page))
            elif isinstance(f, Paragraph) and f.style.name == "h2":
                self.notify("TOCEntry", (1, f.getPlainText(), self.page))

    doc = Dok(str(OUT), pagesize=A4, pageTemplates=templat,
                          title=f"{kode_judul} — manual penggunaan dan kode sumber program",
                          author=IDENTITAS["pemegang"], subject=IDENTITAS["judul"])
    doc.multiBuild(story, canvasmaker=NomorCanvas)          # dua lintasan: nomor halaman daftar isi
    ukuran = OUT.stat().st_size / 1e6
    assert ukuran < 20, f"PDF {ukuran:.1f} MB melebihi batas DJKI 20 MB"
    belum = [k for k, v in IDENTITAS.items() if isinstance(v, str) and "[" in v] + \
            (["pencipta"] if any("[" in p for p in IDENTITAS["pencipta"]) else [])
    print(f"PDF → {OUT.relative_to(REPO)} ({ukuran:.2f} MB, web {info['commit'][:7]}, dibuat {date.today().isoformat()})")
    if info["berubah"]:
        print(f"PERHATIAN: kode web memuat {len(info['berubah'])} file yang belum di-commit; commit dan push branch web "
              "lalu rakit ulang agar bagian B menyebut commit yang benar")
    if belum:
        print("PERHATIAN: IDENTITAS belum lengkap:", ", ".join(belum))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--web", type=Path, default=Path(os.environ.get("SIHEDAF_WEB", REPO.parent / "WrapSihedaf-web")))
    build(ap.parse_args().web.resolve())
