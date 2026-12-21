"""
komponen_af.py — tambahan elemen desain untuk manual HKI SIHEDAF-EF. Elemen dasarnya (diagram alur, diagram arsitektur,
kartu angka, kotak catatan, blok kode) dipakai langsung dari hki/sihedaf_v3_1/komponen.py; di sini hanya tiga ikon langkah
yang tidak ada di sana: "filter", "ambang", "episode". `pasang()` mendaftarkannya ke komponen.ikon.
"""
import math

from reportlab.lib.colors import HexColor, white


def pasang(K):
    """Perluas K.ikon dengan ikon baru; ikon lama tetap digambar oleh fungsi aslinya."""
    asli = K.ikon

    def ikon(c, nama, cx, cy, warna, w=62, h=22):
        if nama not in ("filter", "ambang", "episode"):
            return asli(c, nama, cx, cy, warna, w, h)
        x0, y0 = cx - w / 2, cy - h / 2
        c.saveState()
        if nama == "filter":                         # jejak dengan baseline bergelombang (abu) → jejak rata (berwarna)
            for drift, col, lw in ((1.0, "#b8c4d0", 0.8), (0.0, warna, 1.0)):
                p = c.beginPath()
                for i in range(161):
                    u = i / 160
                    y = y0 + 0.22 * h + 0.6 * h * K.ekg((u * 3) % 1.0) + drift * 0.32 * h * math.sin(2 * math.pi * u * 1.2)
                    (p.moveTo if i == 0 else p.lineTo)(x0 + w * u, y)
                c.setStrokeColor(HexColor(col))
                c.setLineWidth(lw)
                c.drawPath(p, stroke=1, fill=0)
        elif nama == "ambang":                       # skor per window terhadap garis ambang putus-putus
            nilai = [-0.75, -0.55, 0.5, 0.8, 0.35, -0.6, 0.65]
            bw = w / (len(nilai) * 1.5)
            ya = cy - 1
            for i, v in enumerate(nilai):
                c.setFillColor(HexColor(K.ORANGE if v > 0 else K.GREEN))
                c.rect(x0 + 3 + i * bw * 1.5, ya if v > 0 else ya + v * h * 0.5, bw, abs(v) * h * 0.5, stroke=0, fill=1)
            c.setStrokeColor(HexColor(warna))
            c.setLineWidth(0.9)
            c.setDash(2.2, 1.6)
            c.line(x0, ya, x0 + w, ya)
        else:                                        # deret window: run AF berurutan diberi kurung "≥ 30 s"
            pola = [0, 0, 1, 1, 1, 1, 1, 0, 1, 0]
            bw = w / len(pola)
            for i, a in enumerate(pola):
                c.setFillColor(HexColor(K.ORANGE if a else K.GREEN))
                c.roundRect(x0 + i * bw + 0.6, y0, bw - 1.2, 8, 1.5, stroke=0, fill=1)
            xa, xb, yk = x0 + 2 * bw, x0 + 7 * bw, y0 + 11.5
            c.setStrokeColor(HexColor(warna))
            c.setLineWidth(0.9)
            c.line(xa, yk, xb, yk)
            c.line(xa, yk, xa, yk - 2.5)
            c.line(xb, yk, xb, yk - 2.5)
            c.setFillColor(HexColor(warna))
            c.setFont("Arial-Bold", 6.2)
            c.drawCentredString((xa + xb) / 2, yk + 2.2, "≥ 30 s")
        c.restoreState()

    K.ikon = ikon
    return K
