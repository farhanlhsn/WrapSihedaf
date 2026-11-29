"""
komponen.py — elemen desain manual HKI SIHEDAF-MT: diagram alur kerja, diagram arsitektur model, kartu angka, kotak
catatan, dan blok kode berwarna (pygments). Dipakai build_contoh_ciptaan.py; font "Arial*" dan "Mono*" didaftarkan di sana.
Semua angka datang dari pemanggil (metadata paket / contoh.json), bukan ditulis di sini.
"""
import math
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import CondPageBreak, Flowable, Paragraph, Table, TableStyle, XPreformatted

TEAL, NAVY, ORANGE, GRAY = "#008B83", "#172B43", "#eb6834", "#5b6675"
BLUE, GREEN = "#2a78d6", "#1baf7a"
TINT = {TEAL: "#e7f4f3", ORANGE: "#fdf1eb", NAVY: "#eef1f5", BLUE: "#eaf2fc", GREEN: "#e8f7f1"}


def ekg(u):
    """Satu detak PQRST sintetis (bentuk dekoratif, bukan data), fase u ∈ [0, 1)."""
    g = lambda m, s, a: a * math.exp(-((u - m) / s) ** 2)          # noqa: E731
    return (g(0.18, 0.035, 0.12) + g(0.36, 0.010, -0.14) + g(0.39, 0.012, 1.0) + g(0.42, 0.010, -0.25)
            + g(0.64, 0.06, 0.24))


def panah(c, x1, y1, x2, y2, warna, lw=1.1, k=4.2):
    c.setStrokeColor(HexColor(warna))
    c.setFillColor(HexColor(warna))
    c.setLineWidth(lw)
    a = math.atan2(y2 - y1, x2 - x1)
    c.line(x1, y1, x2 - 0.8 * k * math.cos(a), y2 - 0.8 * k * math.sin(a))
    p = c.beginPath()
    p.moveTo(x2, y2)
    p.lineTo(x2 - k * math.cos(a - 0.45), y2 - k * math.sin(a - 0.45))
    p.lineTo(x2 - k * math.cos(a + 0.45), y2 - k * math.sin(a + 0.45))
    p.close()
    c.drawPath(p, stroke=0, fill=1)


def _gelombang(c, x0, y0, w, h, n_detak, warna, lw=0.9):
    """Jejak EKG sintetis n_detak di kotak (x0, y0, w, h); kembalikan posisi x puncak R."""
    p = c.beginPath()
    n = 160
    for i in range(n + 1):
        x = x0 + w * i / n
        y = y0 + 0.18 * h + 0.75 * h * ekg((i / n * n_detak) % 1.0)
        (p.moveTo if i == 0 else p.lineTo)(x, y)
    c.setStrokeColor(HexColor(warna))
    c.setLineWidth(lw)
    c.drawPath(p, stroke=1, fill=0)
    return [x0 + w * (j + 0.39) / n_detak for j in range(n_detak)]


def ikon(c, nama, cx, cy, warna, w=62, h=22):
    """Ikon kecil tiap langkah alur kerja, digambar dari bentuk dasar (tanpa font simbol)."""
    x0, y0 = cx - w / 2, cy - h / 2
    c.saveState()
    if nama == "sampel":
        _gelombang(c, x0, y0, w, h, 2, warna)
        c.setFillColor(HexColor(warna))
        for i in range(0, 21):
            u = i / 20
            c.circle(x0 + w * u, y0 + 0.18 * h + 0.75 * h * ekg((u * 2) % 1.0), 0.9, stroke=0, fill=1)
    elif nama == "puncak":
        for xr in _gelombang(c, x0, y0, w, h - 5, 3, warna):
            c.setFillColor(HexColor(ORANGE))
            p = c.beginPath()
            p.moveTo(xr, y0 + h - 1.5)
            p.lineTo(xr - 2.6, y0 + h + 2.5)
            p.lineTo(xr + 2.6, y0 + h + 2.5)
            p.close()
            c.drawPath(p, stroke=0, fill=1)
    elif nama == "ibi":
        xs = _gelombang(c, x0, y0 - 3, w, h - 2, 2, warna)
        y = y0 + h + 0.5
        panah(c, (xs[0] + xs[1]) / 2, y, xs[1] - 1, y, ORANGE, lw=0.8, k=3)
        panah(c, (xs[0] + xs[1]) / 2, y, xs[0] + 1, y, ORANGE, lw=0.8, k=3)
        c.setFillColor(HexColor(ORANGE))
        c.setFont("Arial-Bold", 6)
        c.drawCentredString((xs[0] + xs[1]) / 2, y + 2.2, "ms")
    elif nama == "window":
        _gelombang(c, x0, y0, w, h, 4, warna, lw=0.7)
        c.setStrokeColor(HexColor(ORANGE))
        c.setLineWidth(0.9)
        c.rect(x0 + 1, y0 - 1, w * 0.55, h + 2, stroke=1, fill=0)
        c.setDash(2, 1.5)
        c.rect(x0 + w * 0.28, y0 - 3, w * 0.55, h + 6, stroke=1, fill=0)
        c.setDash()
    elif nama == "cek":
        for dx, ok in ((-13, True), (13, False)):
            c.setFillColor(HexColor(GREEN if ok else "#9aa5b1"))
            c.circle(cx + dx, cy, 9, stroke=0, fill=1)
            c.setStrokeColor(white)
            c.setLineWidth(1.8)
            if ok:
                p = c.beginPath()
                p.moveTo(cx + dx - 4, cy)
                p.lineTo(cx + dx - 1, cy - 3.5)
                p.lineTo(cx + dx + 4.5, cy + 3.5)
                c.drawPath(p, stroke=1, fill=0)
            else:
                c.line(cx + dx - 3.5, cy - 3.5, cx + dx + 3.5, cy + 3.5)
                c.line(cx + dx - 3.5, cy + 3.5, cx + dx + 3.5, cy - 3.5)
    elif nama == "sekuens":
        tinggi = [0.55, 0.6, 0.52, 0.9, 0.35, 0.7, 0.58, 0.62, 0.4, 0.8]
        bw = w / (len(tinggi) * 1.45)
        for i, t in enumerate(tinggi):
            c.setFillColor(HexColor(warna if i < 7 else "#c9d1d9"))
            c.rect(x0 + i * bw * 1.45, y0, bw, h * t, stroke=0, fill=1)
    elif nama == "jaringan":
        lapis = [3, 4, 4, 3]
        pos = [[(x0 + 6 + j * (w - 12) / 3, cy + (i - (n - 1) / 2) * 6.2) for i in range(n)] for j, n in enumerate(lapis)]
        c.setStrokeColor(HexColor("#b8c4d0"))
        c.setLineWidth(0.35)
        for a, b in zip(pos, pos[1:]):
            for pa in a:
                for pb in b:
                    c.line(pa[0], pa[1], pb[0], pb[1])
        for j, kol in enumerate(pos):
            c.setFillColor(HexColor(TEAL if j in (1, 2) else warna))
            for x, y in kol:
                c.circle(x, y, 2.1, stroke=0, fill=1)
    elif nama == "kelas":
        for i, (t, col) in enumerate((("N", GREEN), ("AFIB", ORANGE), ("AFL", BLUE))):
            yy = cy + 8 - i * 8.2
            c.setFillColor(HexColor(col))
            c.roundRect(cx - 17, yy - 3.4, 34, 6.8, 3.4, stroke=0, fill=1)
            c.setFillColor(white)
            c.setFont("Arial-Bold", 5.4)
            c.drawCentredString(cx, yy - 1.9, t)
    c.restoreState()


class DiagramAlur(Flowable):
    """Langkah alur kerja sebagai kotak berikon, 4 per baris, panah antar langkah (siku antar baris)."""

    def __init__(self, langkah, width, legenda, kolom=4):
        super().__init__()
        self.langkah, self.width, self.kolom, self.legenda = langkah, width, kolom, legenda
        self.gap, self.bh, self.vgap = 17.0, 88.0, 22.0
        self.bw = (width - (kolom - 1) * self.gap) / kolom
        self.baris = math.ceil(len(langkah) / kolom)
        self.height = self.baris * self.bh + (self.baris - 1) * self.vgap + 20

    def wrap(self, aw, ah):
        return self.width, self.height

    def _pos(self, i):
        r, k = divmod(i, self.kolom)
        return k * (self.bw + self.gap), self.height - r * (self.bh + self.vgap)

    def draw(self):
        c = self.canv
        isi = ParagraphStyle("al", fontName="Arial", fontSize=7, leading=8.7, textColor=HexColor(NAVY),
                             alignment=TA_CENTER)
        for i, l in enumerate(self.langkah):
            x, top = self._pos(i)
            col = l["warna"]
            c.setFillColor(HexColor(TINT[col]))
            c.setStrokeColor(HexColor(col))
            c.setLineWidth(0.6)
            c.roundRect(x, top - self.bh, self.bw, self.bh, 5, stroke=1, fill=1)
            c.setFillColor(HexColor(col))
            c.roundRect(x, top - 19, self.bw, 19, 5, stroke=0, fill=1)
            c.rect(x, top - 19, self.bw, 8, stroke=0, fill=1)
            c.setFillColor(white)
            c.circle(x + 11, top - 9.5, 6.2, stroke=0, fill=1)
            c.setFillColor(HexColor(col))
            c.setFont("Arial-Bold", 7.5)
            c.drawCentredString(x + 11, top - 12.1, str(i + 1))
            c.setFillColor(white)
            c.setFont("Arial-Bold", 7.9)
            c.drawString(x + 21, top - 12.4, l["judul"])
            ikon(c, l["ikon"], x + self.bw / 2, top - 37, col)
            p = Paragraph(l["isi"], isi)
            _, ph = p.wrap(self.bw - 10, 60)
            p.drawOn(c, x + 5, top - 56 - ph)
        for i in range(len(self.langkah) - 1):
            (x1, t1), (x2, t2) = self._pos(i), self._pos(i + 1)
            if t1 == t2:
                y = t1 - 37
                panah(c, x1 + self.bw + 2, y, x2 - 2, y, GRAY)
            else:
                xa, ya = x1 + self.bw / 2, t1 - self.bh
                ym = ya - self.vgap / 2
                c.setStrokeColor(HexColor(GRAY))
                c.setLineWidth(1.1)
                c.line(xa, ya - 1, xa, ym)
                c.line(xa, ym, x2 + self.bw / 2, ym)
                panah(c, x2 + self.bw / 2, ym, x2 + self.bw / 2, t2 + 1, GRAY)
        # legenda
        x = 0
        c.setFont("Arial", 7.5)
        for col, teks in self.legenda:
            c.setFillColor(HexColor(col))
            c.roundRect(x, 3, 9, 9, 2, stroke=0, fill=1)
            c.setFillColor(HexColor(GRAY))
            c.drawString(x + 13, 4.5, teks)
            x += 13 + c.stringWidth(teks, "Arial", 7.5) + 18


class DiagramArsitektur(Flowable):
    """Tumpukan lapisan model dari atas (masukan) ke bawah (probabilitas), dengan ukuran keluaran & jumlah parameter."""

    def __init__(self, lapisan, width):
        super().__init__()
        self.lapisan, self.width = lapisan, width
        self.bh, self.gap, self.head = 25.0, 8.0, 16.0
        self.height = self.head + len(lapisan) * self.bh + (len(lapisan) - 1) * self.gap
        self.x0, self.bw = 0.0, width * 0.60

    def wrap(self, aw, ah):
        return self.width, self.height

    def draw(self):
        c = self.canv
        xs, xp = self.x0 + self.bw + 0.06 * self.width, self.width
        c.setFont("Arial-Bold", 7.3)
        c.setFillColor(HexColor(GRAY))
        c.drawString(self.x0, self.height - 9, "LAPISAN")
        c.drawString(xs, self.height - 9, "UKURAN KELUARAN")
        c.drawRightString(xp, self.height - 9, "PARAMETER")
        for i, (judul, rinci, bentuk, n_par, sorot) in enumerate(self.lapisan):
            top = self.height - self.head - i * (self.bh + self.gap)
            fill, ink = (TEAL, "#ffffff") if sorot else (TINT[NAVY], NAVY)
            c.setFillColor(HexColor(fill))
            c.setStrokeColor(HexColor(TEAL if sorot else "#c9d1d9"))
            c.setLineWidth(0.6)
            c.roundRect(self.x0, top - self.bh, self.bw, self.bh, 4, stroke=1, fill=1)
            c.setFillColor(HexColor(ink))
            c.setFont("Arial-Bold", 8.3)
            c.drawString(self.x0 + 9, top - 10.8, judul)
            c.setFont("Arial", 6.9)
            c.setFillColor(HexColor("#dff3f1" if sorot else GRAY))
            c.drawString(self.x0 + 9, top - 20.3, rinci)
            c.setFillColor(HexColor(NAVY))
            c.setFont("Mono", 8)
            c.drawString(xs, top - self.bh / 2 - 3, bentuk)
            c.setFont("Arial", 8)
            c.drawRightString(xp, top - self.bh / 2 - 3, n_par)
            c.setStrokeColor(HexColor("#e3e8ee"))
            c.setLineWidth(0.5)
            c.setDash(1.5, 2)
            c.line(self.x0 + self.bw + 4, top - self.bh / 2, xs - 4, top - self.bh / 2)
            c.setDash()
            if i < len(self.lapisan) - 1:
                xm = self.x0 + self.bw / 2
                panah(c, xm, top - self.bh - 1, xm, top - self.bh - self.gap + 1, GRAY, lw=1, k=3.6)


class KartuAngka(Flowable):
    """Deretan kartu angka: (nilai, label, keterangan kecil, warna aksen)."""

    def __init__(self, kartu, width, height=60):
        super().__init__()
        self.kartu, self.width, self.height = kartu, width, height

    def wrap(self, aw, ah):
        return self.width, self.height

    def draw(self):
        c = self.canv
        n, gap = len(self.kartu), 7
        w = (self.width - (n - 1) * gap) / n
        for i, (nilai, label, sub, col) in enumerate(self.kartu):
            x = i * (w + gap)
            c.setFillColor(HexColor(TINT[col]))
            c.roundRect(x, 0, w, self.height, 5, stroke=0, fill=1)
            c.setFillColor(HexColor(col))
            c.rect(x, self.height - 3.2, w, 3.2, stroke=0, fill=1)
            c.setFillColor(HexColor(NAVY))
            c.setFont("Arial-Bold", 17)
            c.drawCentredString(x + w / 2, self.height - 25, nilai)
            c.setFont("Arial-Bold", 7.4)
            c.setFillColor(HexColor(col if col != ORANGE else "#b4501f"))
            c.drawCentredString(x + w / 2, self.height - 37, label)
            c.setFont("Arial", 6.6)
            c.setFillColor(HexColor(GRAY))
            c.drawCentredString(x + w / 2, 8, sub)


def catatan(judul, isi, warna, width, style):
    """Kotak catatan: latar muda, garis tepi kiri tebal berwarna. `isi` = teks markup atau list flowable."""
    jud = ParagraphStyle("cj", parent=style, fontName="Arial-Bold", textColor=HexColor(
        "#b4501f" if warna == ORANGE else warna), spaceAfter=2)
    badan = [Paragraph(judul, jud)] + ([Paragraph(isi, style)] if isinstance(isi, str) else list(isi))
    t = Table([[badan]], colWidths=[width])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), HexColor(TINT[warna])),
        ("LINEBEFORE", (0, 0), (0, -1), 3.2, HexColor(warna)),
        ("LEFTPADDING", (0, 0), (-1, -1), 11), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    t.spaceBefore, t.spaceAfter = 4, 8
    return t


# ── kode berwarna ────────────────────────────────────────────────────────────────────────────────────────────────────
def _gaya_token(tt):
    from pygments.token import Comment, Keyword, Name, Number, Operator, String
    if tt in Comment:
        return "#7a8591", "Mono-Italic"
    if tt in String:
        return "#b4501f", None
    if tt in Keyword or tt in Operator.Word:
        return TEAL, "Mono-Bold"
    if tt in Name.Function or tt in Name.Class:
        return BLUE, "Mono-Bold"
    if tt in Name.Builtin or tt in Name.Decorator:
        return "#6b3fa0", None
    if tt in Name.Tag:
        return BLUE, None
    if tt in Number or tt in Keyword.Constant:
        return "#15803d", None
    return None, None


def kode(teks, bahasa, width, label=None, info=None, nomor=False, ukuran=7.8, lebar=None):
    """Blok kode berwarna (pygments) + bilah label. lebar = batas karakter per baris (dibungkus tanpa nomor baru)."""
    from pygments import lex
    from pygments.lexers import BashLexer, JsonLexer, PythonLexer, TextLexer
    lexer = {"python": PythonLexer, "bash": BashLexer, "json": JsonLexer}.get(bahasa, TextLexer)()
    baris = [[]]
    for tt, v in lex(teks.strip("\n") + "\n", lexer):
        for j, bag in enumerate(v.split("\n")):
            if j:
                baris.append([])
            if bag:
                baris[-1].append((tt, bag))
    while baris and not baris[-1]:
        baris.pop()

    def markup(segs):
        out = []
        for tt, s in segs:
            warna, font = _gaya_token(tt)
            t = escape(s)
            if font:
                t = f'<font face="{font}">{t}</font>'
            if warna:
                t = f'<font color="{warna}">{t}</font>'
            out.append(t)
        return "".join(out)

    lebar = lebar or int((width - 14) / (0.6 * ukuran)) - (6 if nomor else 0)
    teks_baris = []
    for j, segs in enumerate(baris):
        potong, cur, n = [], [], 0                 # bungkus per `lebar` karakter, segmen dipecah bila perlu
        for tt, s in segs:
            while s:
                sisa = lebar - n
                if sisa <= 0:
                    potong.append(cur)
                    cur, n = [], 0
                    continue
                cur.append((tt, s[:sisa]))
                n += len(s[:sisa])
                s = s[sisa:]
        potong.append(cur)
        for k, seg in enumerate(potong):
            pre = ""
            if nomor:
                pre = f'<font color="#9aa5b1">{j + 1:4d}  </font>' if k == 0 else "      "
            elif k:
                pre = "  "
            teks_baris.append(pre + markup(seg))
    gaya = ParagraphStyle("kd", fontName="Mono", fontSize=ukuran, leading=ukuran * 1.24, textColor=HexColor(NAVY),
                          backColor=HexColor("#f5f7f9"), leftIndent=7, rightIndent=7, borderPadding=(5, 7, 6, 7),
                          # jarak atas lewat gaya (bukan atribut objek) agar tetap berlaku setelah listing dipotong
                          # antar halaman; 10 pt = borderPadding atas 5 pt + celah 5 pt di bawah bilah label
                          spaceBefore=10 if label else 4, spaceAfter=10)
    blok = XPreformatted("\n".join(teks_baris), gaya)
    if not label:
        return [blok]
    lab = ParagraphStyle("kl", fontName="Mono-Bold", fontSize=7.6, leading=9.5, textColor=white)
    inf = ParagraphStyle("ki", fontName="Arial", fontSize=7.2, leading=9.5, textColor=HexColor("#c9d6e2"),
                         alignment=2)
    bar = Table([[Paragraph(escape(label), lab), Paragraph(escape(info or ""), inf)]],
                colWidths=[width * 0.6, width * 0.4])
    bar.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), HexColor(NAVY)),
        ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    bar.spaceBefore = 5
    # Bilah label tidak boleh sendirian di dasar halaman. keepWithNext tidak dipakai: ia mengelompokkan bilah dengan
    # SELURUH blok kode sehingga listing panjang pindah utuh ke halaman berikutnya.
    return [CondPageBreak(bar.wrap(width, 100)[1] + 5 * ukuran * 1.24 + 20), bar, blok]
