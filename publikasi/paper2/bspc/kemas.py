"""Kemas berkas submisi BSPC: satu folder datar (tanpa ../) yang bisa dikompilasi sendiri, lalu zip.

Jalankan dari root repo (sesudah angka_revisi.py):
  python publikasi/paper2/bspc/kemas.py
Keluaran: publikasi/paper2/bspc/kirim/
  main.tex (angka*.tex disatukan, tanpa komentar), main.bbl, refs*.bib, main.pdf
  Figure_1..10.pdf (Elsevier: setiap gambar berkas terpisah, dari gambar.py dan versi sebelumnya), Highlights.docx + highlights.txt (3-5 butir <= 85 karakter,
  angka dari makro), Supplementary_Table_S1.pdf + .csv (CI alarm per pita detak)
dan bspc/submisi_bspc.zip.
"""
import csv
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
P2 = HERE.parent
OUT = HERE / "kirim"
GAMBAR = {"gambar/contoh_ekg.pdf": "Figure_1.pdf", "gambar/ruang_rr.pdf": "Figure_2.pdf", "../gambar/sintetis.pdf": "Figure_3.pdf",
          "../gambar/pita.pdf": "Figure_4.pdf", "../jurnal/gambar/pita_lintas.pdf": "Figure_5.pdf",
          "gambar/tiga_detektor.pdf": "Figure_6.pdf", "gambar/keterpisahan.pdf": "Figure_7.pdf", "../gambar/tradeoff.pdf": "Figure_8.pdf",
          "gambar/batas_detak.pdf": "Figure_9.pdf", "gambar/episode.pdf": "Figure_10.pdf"}       # urutan = urutan muncul di naskah
INPUTS = (("\\input{../angka.tex}", P2 / "angka.tex"), ("\\input{../jurnal/angka_jurnal.tex}", P2 / "jurnal/angka_jurnal.tex"),
          ("\\input{angka_revisi.tex}", HERE / "angka_revisi.tex"))


def makro_semua():
    m = {}
    for _, f in INPUTS:
        for k, v in re.findall(r"\\newcommand\{\\(\w+)\}\{([^{}\n]*)\}", f.read_text()):
            m[k] = v
    return m


def highlights(m):
    """3-5 butir, masing-masing <= 85 karakter termasuk spasi (BSPC). Angka dari makro, bukan diketik."""
    lo = round(float(m["JbPtwoMin"]))
    hl = [
        "AFDB has almost no fast sinus rhythm, so AFDB metrics hide tachycardia false alarms",
        f"An AFDB-trained RR model alarmed on {lo}-100% of fast non-AF windows in {m['JnDataB']} datasets",
        "A published entropy-based detector avoided these alarms but missed fast flutter",
        "Rate limits and tachycardia training traded false alarms for missed flutter",
        "A pretrained ECG waveform gate cut false alarms but lost most fast, regular flutter",
    ]
    for h in hl:
        assert len(h) <= 85, (len(h), h)
    assert 3 <= len(hl) <= 5
    return [h.replace("-100%", "\u2013100%") for h in hl]


def tulis_docx(path, judul, butir):
    """Highlights sebagai .docx minimal (tanpa pustaka tambahan): judul + daftar butir."""
    para = [f'<w:p><w:r><w:rPr><w:b/></w:rPr><w:t>{escape(judul)}</w:t></w:r></w:p>']
    para += [f'<w:p><w:r><w:t xml:space="preserve">\u2022 {escape(b)}</w:t></w:r></w:p>' for b in butir]
    doc = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
           '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'
           + "".join(para) + "</w:body></w:document>")
    ct = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
          '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="xml" ContentType="application/xml"/>'
          '<Override PartName="/word/document.xml" '
          'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" '
            'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
            'Target="word/document.xml"/></Relationships>')
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ct)
        z.writestr("_rels/.rels", rels)
        z.writestr("word/document.xml", doc)


def buat_suplemen(judul, csv_teks):
    """Supplementary Table S1 (CI alarm per pita detak) sebagai PDF, dikompilasi di folder sementara."""
    rows = list(csv.DictReader(csv_teks.splitlines()))
    pita = {"<100": "$<$100", ">=140": "$\\geq$140", ">=120 (Fig. 3)": "$\\geq$120$^{\\dagger}$"}
    catat = {"": "", "single unit: between-unit uncertainty not estimable": "a",
             "degenerate: all resampled units gave the same value; not a precise estimate": "b"}
    pendek = {"AFPDB (presumed AF-free by design, no rhythm labels)": "AFPDB (presumed AF-free)"}
    baris, sebelum = [], None
    for r in rows:
        if sebelum is not None and r["dataset"] != sebelum:
            baris.append("\\midrule")
        sebelum = r["dataset"]
        ci = "NA" if r["ci95_low"] == "NA" else f"{100 * float(r['ci95_low']):.1f}--{100 * float(r['ci95_high']):.1f}"
        baris.append(" & ".join([pendek.get(r["dataset"], r["dataset"]), pita.get(r["heart_rate_band_bpm"], r["heart_rate_band_bpm"]),
                                 r["system"], f"{int(r['non_af_windows']):,}", f"{int(r['units']):,}",
                                 f"{100 * float(r['alarm_fraction']):.1f}", ci, catat[r["ci_note"]]]) + " \\\\")
    tex = r"""\documentclass[10pt,a4paper]{article}
\usepackage[margin=2cm]{geometry}
\usepackage[T1]{fontenc}
\usepackage{lmodern,booktabs,longtable}
\pdfinfoomitdate=1
\pdftrailerid{}
\begin{document}
\noindent{\large\textbf{Supplementary Table S1}}\\[4pt]
\textbf{Article:} """ + judul + r"""\\
\textbf{Journal:} Biomedical Signal Processing and Control\\
\textbf{Author:} Muhammad Farhan Al Hasan, School of Computing, Telkom University, Bandung, Indonesia

\medskip\noindent Fraction of windows without an AF or AFL label, by heart-rate band, classified AF or AFL by the reference RR-interval
classifier (P2) and the waveform gate (D-1), with 95\% percentile bootstrap confidence intervals over subjects or records
(2{,}000 resamples, seed 2026). These are the values behind Table A.1 (five bands) and Fig.~3 (pooled band marked $\dagger$).
AFPDB has no rhythm annotations and is presumed AF-free by design; SVDB has beat annotations only, so its rhythm is not verified
and it is excluded from cross-dataset counts. D-1 was not run on Chapman.

\small
\begin{longtable}{@{}l l l r r r r c@{}}
\toprule
Dataset & Band (bpm) & System & Windows & Units & Alarm (\%) & 95\% CI (\%) & Note \\
\midrule
\endhead
\bottomrule
\endfoot
""" + "\n".join(baris) + r"""
\end{longtable}
\noindent Note a: a single unit; between-unit uncertainty cannot be estimated (CI not reported). Note b: zero-width bootstrap
interval; all resampled units gave the same value, which does not indicate precision.
\end{document}
"""
    tmp = OUT / "_sup"
    tmp.mkdir()
    (tmp / "S1.tex").write_text(tex)
    for _ in range(2):
        r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "S1.tex"], cwd=tmp, capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit("Gagal membuat Supplementary_Table_S1.pdf\n" + r.stdout[-2000:])
    shutil.copy(tmp / "S1.pdf", OUT / "Supplementary_Table_S1.pdf")
    shutil.rmtree(tmp)


def main():
    tex = (HERE / "main.tex").read_text()
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()

    def tanpa_komentar(path):
        return "\n".join(l for l in path.read_text().splitlines() if not l.lstrip().startswith("%"))

    for inp, src in INPUTS:                     # makro angka disatukan: paket berdiri sendiri, satu berkas .tex
        assert tex.count(inp) == 1, inp
        tex = tex.replace(inp, tanpa_komentar(src))
    for src, dst in GAMBAR.items():
        assert src in tex, src
        tex = tex.replace("{" + src + "}", "{" + dst + "}")
        shutil.copy(HERE / src, OUT / dst)
    tex = tex[tex.index("\\documentclass"):]
    tex = "\n".join(l for l in tex.splitlines() if not l.lstrip().startswith("%")) + "\n"      # tanpa komentar internal
    assert "../" not in tex and "\\input{" not in tex
    (OUT / "main.tex").write_text(tex)
    for src, dst in ((P2 / "refs.bib", "refs.bib"), (P2 / "jurnal/refs_tambahan.bib", "refs_tambahan.bib"),
                     (HERE / "refs_bspc.bib", "refs_bspc.bib")):
        isi = "\n".join(l for l in src.read_text().splitlines() if not l.lstrip().startswith("%"))
        (OUT / dst).write_text(isi + "\n")
    judul = re.sub(r"\s+", " ", re.search(r"\\title\{(.+?)\}", tex, re.S).group(1))
    buat_suplemen(judul, (P2 / "jurnal/ESM_1.csv").read_text())
    shutil.copy(P2 / "jurnal/ESM_1.csv", OUT / "Supplementary_Table_S1.csv")
    assert "Supplementary Table S1" in tex and "Online Resource" not in tex
    hl = highlights(makro_semua())
    (OUT / "highlights.txt").write_text("Highlights\n" + "\n".join("\u2022 " + h for h in hl) + "\n")
    tulis_docx(OUT / "Highlights.docx", "Highlights", hl)
    for cmd in (["pdflatex", "-interaction=nonstopmode", "main.tex"], ["bibtex", "main"],
                ["pdflatex", "-interaction=nonstopmode", "main.tex"], ["pdflatex", "-interaction=nonstopmode", "main.tex"]):
        r = subprocess.run(cmd, cwd=OUT, capture_output=True, text=True)
        if r.returncode != 0 and cmd[0] != "bibtex":
            sys.exit(f"Gagal: {' '.join(cmd)}\n{r.stdout[-2000:]}")
    log = (OUT / "main.log").read_text(errors="ignore")
    peringatan = [l for l in log.splitlines() if "Warning" in l or l.startswith("!") or "Overfull" in l]
    for f in OUT.iterdir():
        if f.suffix in (".aux", ".log", ".out", ".blg", ".fls", ".fdb_latexmk"):
            f.unlink()
    zp = HERE / "submisi_bspc.zip"
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(OUT.iterdir()):
            z.write(f, f.name)
    print(f"{len(list(OUT.iterdir()))} berkas di {OUT.relative_to(P2.parents[1])}, zip: {zp.name}")
    print("Highlights:")
    for h in hl:
        print(f"  ({len(h)}) {h}")
    print("Peringatan LaTeX:", peringatan or "tidak ada")


if __name__ == "__main__":
    main()
